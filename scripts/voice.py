"""Render a UTF-8 JSON list of Mandarin cues into numbered mono PCM WAVs.

On a clean Actions runner, install requirements-voice.txt and run
    python scripts/voice.py lines.json build/voice
Only the verified model archive needs network access. Text stays on the runner.
Upstream model: https://github.com/myshell-ai/MeloTTS (MIT)
ONNX release: https://github.com/k2-fsa/sherpa-onnx/releases/tag/tts-models
"""
from __future__ import annotations

import argparse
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
import wave

import numpy as np
import sherpa_onnx as sherpa

NAME = "vits-melo-tts-zh_en"
URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/{NAME}.tar.bz2"
SHA256 = "826530766943389dad1512371db97997f51676922039268178105d79b5db8217"
DEFAULT_CACHE = Path(os.environ.get("CAMPUS_VOICE_CACHE", "~/.cache/campus-fables/voices"))


def model_dir(cache: Path) -> Path:
    """Cache one immutable model revision. Unpack only regular files."""
    cache = cache.expanduser().resolve()
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / f"{NAME}-{SHA256[:12]}"
    if all((target / name).is_file() for name in ("model.onnx", "lexicon.txt", "tokens.txt")):
        return target
    with tempfile.TemporaryDirectory(dir=cache) as scratch:
        archive = Path(scratch) / "model.tar.bz2"
        print(f"Downloading {NAME} (167 MB)", flush=True)
        for attempt in range(3):
            try:
                with urllib.request.urlopen(URL, timeout=120) as source, archive.open("wb") as output:
                    shutil.copyfileobj(source, output)
                with archive.open("rb") as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != SHA256:
                        raise OSError("Model checksum mismatch")
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(3 * (attempt + 1))
        ready = Path(scratch) / "ready"
        ready.mkdir()
        files = {"model.onnx", "lexicon.txt", "tokens.txt"}
        with tarfile.open(archive, "r|bz2") as package:
            for item in package:
                name = Path(item.name).name
                if item.isfile() and (name in files or name.endswith(".fst")):
                    with package.extractfile(item) as src, (ready / name).open("wb") as dst:
                        shutil.copyfileobj(src, dst)
        missing = sorted(f for f in files if not (ready / f).is_file())
        if missing:
            raise RuntimeError(f"Missing required model files: {missing}")
        try:
            ready.rename(target)
        except OSError:
            if not all((target / name).is_file() for name in files):
                raise
    return target


def load_voice(model: Path, threads: int):
    vits = sherpa.OfflineTtsVitsModelConfig(
        model=str(model / "model.onnx"),
        tokens=str(model / "tokens.txt"),
        lexicon=str(model / "lexicon.txt"),
        noise_scale=0.56,
        noise_scale_w=0.65,
    )
    rules = [model / name for name in ("date.fst", "phone.fst", "number.fst")]
    config = sherpa.OfflineTtsConfig(
        model=sherpa.OfflineTtsModelConfig(vits=vits, num_threads=threads, provider="cpu"),
        rule_fsts=",".join(str(p) for p in rules if p.is_file()),
        max_num_sentences=1,
    )
    if not config.validate():
        raise RuntimeError(f"Invalid MeloTTS configuration for {model}")
    return sherpa.OfflineTts(config)


# Some versions of the exported Mandarin lexicon use a character fallback.
# Use unambiguous homophones for selected readings, never in the captions.
READINGS = {
    "重新": "崇新", "重复": "崇复", "重来": "崇来",
    "长大": "掌大", "校长": "校掌", "班长": "班掌", "家长": "家掌",
    "归还": "归环", "还书": "环书", "还钱": "环钱",
    "只好": "纸好", "行不行": "形不形",
    "倒数第": "道鼠第", "几乎": "机乎",
}


def spoken(text: str) -> str:
    text = re.sub(r'[“”‘’「」『』《》"\s]', "", text)
    text = re.sub(r"[…]{1,}|[。]{2,}|[—]{1,}", "，", text).strip("，、")
    for original, replacement in READINGS.items():
        text = text.replace(original, replacement)
    if not text:
        raise ValueError("Empty narration")
    return text if text[-1] in "。？！.?!，,；" else text + "。"


def synthesize(tts, cue: str, output: Path, speed: float) -> float:
    audio = tts.generate(spoken(cue), sid=0, speed=speed)
    rate = int(audio.sample_rate)
    x = np.asarray(audio.samples, dtype=np.float32)
    if rate <= 0 or len(x) < 0.1 * rate or not np.all(np.isfinite(x)) or np.max(np.abs(x)) < 0.001:
        raise RuntimeError(f"Empty or invalid speech for {output.name}")
    # Protect peaks while retaining the original prosody and silence.
    x = x / max(1.0, float(np.max(np.abs(x))) / 0.97)
    with wave.open(str(output), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(np.round(x * 32767.0).astype("<i2").tobytes())
    return len(x) / rate


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path, nargs="?")
    p.add_argument("output", type=Path, nargs="?")
    p.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE)
    p.add_argument("--prepare", action="store_true", help="Download, verify, and load the model only")
    p.add_argument("--speed", type=float, default=1.0)
    p.add_argument("--threads", type=int, default=2)
    args = p.parse_args()
    if args.threads < 1 or not 0.5 <= args.speed <= 2.0:
        p.error("Choose --speed from 0.5 to 2 and at least one inference thread")
    if not args.prepare:
        if not args.input or not args.output:
            p.error("Provide input JSON and output directory, or use --prepare")
        cues = json.loads(args.input.read_text(encoding="utf-8-sig"))
        if not isinstance(cues, list) or not cues or not all(isinstance(c, str) and c.strip() for c in cues):
            p.error("Expected a nonempty JSON list of nonempty strings")
    tts = load_voice(model_dir(args.cache_dir), args.threads)
    print(f"Mandarin voice ready, {tts.sample_rate} Hz", flush=True)
    if args.prepare:
        return
    args.output.mkdir(parents=True, exist_ok=True)
    seconds = 0.0
    for i, cue in enumerate(cues):
        seconds += synthesize(tts, cue, args.output / f"{i:04d}.wav", args.speed)
        if (i + 1) % 10 == 0 or i + 1 == len(cues):
            print(f"Voiced {i + 1}/{len(cues)} lines, {seconds:.1f}s", flush=True)


if __name__ == "__main__":
    main()
