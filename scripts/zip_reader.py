"""Authorized Mandarin narration with ZipVoice and Vocos.

python scripts/zip_reader.py prompt.wav lines.json build/voice

Read the prompt transcript from the TRANSCRIPT environment variable. Only the
public model files in CACHE are suitable for a shared Actions cache.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tarfile
import tempfile
import time
import urllib.request

import numpy as np


CACHE = Path("~/.cache/campus-fables/zipvoice")
BASE = "https://github.com/k2-fsa/sherpa-onnx/releases/download/"
DIGEST = {
    "fp32": "3b6729d03bf4ba64deeec113048bdbbe55dbc30580b609be76342e0099fd23a8",
    "int8": "77219c8b40f4ee8d73a7f902305ff6c1128ef9b54461c41b4ca6ed890b6c2803",
}
VOCODER = "bcb3b970e384161c4d634f0bb9e999ff1c471b34c9bc0b1049a5014065ed3cc0"
ENGLISH = "8b67ae549a465eee78f92ecb74644ad90c3c58ce65f19c68baf85878a10ef73a"


def download(asset, target, digest):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(BASE + asset, timeout=120) as response, target.open("wb") as dest:
                shutil.copyfileobj(response, dest, 1 << 20)
            with target.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                    raise OSError("Model checksum mismatch")
            return
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def models(cache, precision):
    cache = cache.expanduser().resolve()
    cache.mkdir(parents=True, exist_ok=True)
    root = cache / f"distill-{precision}-{DIGEST[precision][:12]}"
    needed = {"tokens.txt", "lexicon.txt", "encoder.onnx", "decoder.onnx",
              "vocos_24khz.onnx", "lexicon-en-us.txt"}
    if all((root / name).is_file() for name in needed):
        return root
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        folder = Path(tmp) / "models"
        folder.mkdir()
        archive = Path(tmp) / "model.tar.bz2"
        package = f"sherpa-onnx-zipvoice-distill-{precision}-zh-en-emilia.tar.bz2"
        print(f"Preparing ZipVoice {precision} and Vocos", flush=True)
        with ThreadPoolExecutor(max_workers=3) as pool:
            files = [
                pool.submit(download, "tts-models/" + package, archive, DIGEST[precision]),
                pool.submit(download, "vocoder-models/vocos_24khz.onnx", folder / "vocos_24khz.onnx", VOCODER),
                pool.submit(download, "tts-models/lexicon-en-us.txt", folder / "lexicon-en-us.txt", ENGLISH),
            ]
            for request in files:
                request.result()
        with tarfile.open(archive, "r|bz2") as source:
            for entry in source:
                name = Path(entry.name).name
                name = name.replace("." + precision + ".onnx", ".onnx")
                if entry.isfile() and name in {"tokens.txt", "lexicon.txt", "encoder.onnx", "decoder.onnx"}:
                    with source.extractfile(entry) as src, (folder / name).open("wb") as dest:
                        shutil.copyfileobj(src, dest, 1 << 20)
        missing = sorted(name for name in needed if not (folder / name).is_file())
        if missing:
            raise ValueError(f"Missing ZipVoice files: {missing}")
        folder.rename(root)
    return root


def normalize(line):
    text = re.sub(r'[\s/*“”‘’「」《》"]', "", line)
    text = text.translate(str.maketrans("，。？！：；、", ",.?!:;,"))
    text = re.sub(r"[…—]+", ",", text)
    if not re.search(r"\w", text):
        raise ValueError("Empty narration")
    return text if text[-1] in ".!?,:;" else text + "."


def groups(lines, pair):
    """Keep connected short clauses in the same prosodic context."""
    i = 0
    while i < len(lines):
        a = lines[i]
        n = 1
        # Keep the fixed opening intact. Do not split it at a guessed breath.
        if pair and i + 1 < len(lines) and not (i == 0 and a == "我们学校有一个规矩."):
            b = lines[i+1]
            if (a[-1] not in "?!"
                    and len(a+b) <= 39
                    and (min(len(a), len(b)) <= 12 or a[-1] in ",:;")):
                n = 2
        yield i, lines[i:i+n]
        i += n


def rms(x, rate):
    hop = rate // 200
    frames = np.pad(x, (0, -len(x) % hop)).reshape(-1, hop)
    return np.sqrt(np.mean(frames ** 2, axis=1)), hop


def split_at_breath(x, rate, lines):
    """Accept a cut only inside a quiet interval near the expected boundary."""
    env, hop = rms(x, rate)
    quiet = env < np.percentile(env, 95) * .055
    starts, stops = np.flatnonzero(np.diff(np.r_[False, quiet, False])).reshape(-1, 2).T
    counts = [sum(1 if ch.isalnum() else .65 for ch in line) for line in lines]
    estimate = counts[0] / sum(counts) * len(env)
    limit = min(105, .105 * len(env))
    candidates = []
    for start, stop in zip(starts, stops):
        center = (start+stop) // 2
        delta = abs(estimate-center)
        if stop-start >= 11 and delta < limit and 70 < center < len(env)-70:
            candidates.append((delta - .50 * min(50, stop-start), int(center * hop)))
    return min(candidates)[1] if candidates else None


def trim(x, rate):
    env, hop = rms(x, rate)
    active = np.flatnonzero(env > max(1e-5, .012 * np.max(env)))
    if not len(active):
        raise ValueError("Silent narration")
    result = x[max(0, active[0]-8)*hop:(active[-1]+15)*hop].copy()
    if len(result) < rate * .15:
        raise ValueError("Unexpectedly short narration")
    edge = rate // 200
    ramp = np.linspace(0, 1, edge, dtype=np.float32)
    result[:edge] *= ramp
    result[-edge:] *= ramp[::-1]
    return result / max(1., np.max(np.abs(result)) / .965)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", type=Path)
    parser.add_argument("lines", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--model", choices=tuple(DIGEST), default="fp32")
    parser.add_argument("--cache-dir", type=Path, default=CACHE)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--speed", type=float, default=1.)
    parser.add_argument("--steps", type=int, default=4)
    parser.add_argument("--single", action="store_true", help="Synthesize each supplied line separately")
    args = parser.parse_args()
    transcript = os.environ.pop('TRANSCRIPT', '').strip()
    if not transcript:
        parser.error('Missing reference transcript')
    if not .5 <= args.speed <= 1.75 or args.threads < 1 or not 1 <= args.steps <= 32:
        parser.error("Invalid speed, threads or steps")
    cues = json.loads(args.lines.read_text("utf-8-sig"))
    if not isinstance(cues, list) or not cues or not all(isinstance(s, str) for s in cues):
        parser.error("Expected a JSON array of narration strings")
    lines = [normalize(s) for s in cues]
    import sherpa_onnx
    import soundfile as sf

    reference, sr = sf.read(args.prompt, dtype="float32", always_2d=True)
    reference = reference.mean(axis=1)
    if (not 1 <= len(reference)/sr <= 30 or not np.isfinite(reference).all()
            or np.max(np.abs(reference)) < .001):
        raise ValueError("Expected 1–30 seconds of clean, audible reference speech")
    model = models(args.cache_dir, args.model)
    engine = sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            zipvoice=sherpa_onnx.OfflineTtsZipvoiceModelConfig(
                tokens=str(model / "tokens.txt"), encoder=str(model / "encoder.onnx"),
                decoder=str(model / "decoder.onnx"), vocoder=str(model / "vocos_24khz.onnx"),
                lexicon=f"{model / 'lexicon.txt'},{model / 'lexicon-en-us.txt'}"),
            debug=False, num_threads=args.threads, provider="cpu"))
    if not engine.validate():
        raise ValueError("Invalid ZipVoice configuration")
    reader = sherpa_onnx.OfflineTts(engine)
    config = sherpa_onnx.GenerationConfig()
    config.reference_audio = reference
    config.reference_sample_rate = sr
    config.reference_text = normalize(transcript)
    config.num_steps = args.steps
    config.speed = args.speed
    # Keep punctuation inside a group. Assign the full pybind map at once.
    config.extra = {"min_words_in_sentence": "48", "max_words_in_sentence": "64"}

    def speak(text):
        audio = reader.generate(text, config)
        x = np.asarray(audio.samples, dtype=np.float32)
        if not len(x) or not np.isfinite(x).all() or np.max(np.abs(x)) < .001:
            raise ValueError("Invalid ZipVoice output")
        return x, audio.sample_rate

    args.output.mkdir(parents=True, exist_ok=True)
    alignment = []
    for first, group in groups(lines, not args.single):
        x, rate = speak("".join(group))
        cut = split_at_breath(x, rate, group) if len(group) == 2 else None
        if cut:
            takes = [(x[:cut], rate), (x[cut:], rate)]
        elif len(group) == 2:
            takes = [speak(line) for line in group]
        else:
            takes = [(x, rate)]
        for j, (signal, rate) in enumerate(takes):
            take = trim(signal, rate)
            n = first+j
            sf.write(args.output / f"{n:04}.wav", take, rate, subtype="PCM_16")
            alignment.append({"joined": bool(cut and j == 0), "breaks": []})
            print(f"cue {n:04} {len(take)/rate:.2f}s", flush=True)
    (args.output / "alignment.json").write_text(json.dumps(alignment), encoding="utf8")


if __name__ == "__main__":
    main()
