"""Mandarin narration on an Actions runner. No text leaves the runner.

Python 3.11+, requirements-voice.txt. Model: hexgrad/Kokoro-82M-v1.1-zh
(Apache 2.0), ONNX package by the k2-fsa/sherpa-onnx project.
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
import onnxruntime as ort

NAME = "kokoro-multi-lang-v1_1"
URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/{NAME}.tar.bz2"
SHA256 = "6875844c082121da6e448dcb1e7f22f579042589e48611907a7d4913e88bed62"
DEFAULT_CACHE = Path(os.environ.get("CAMPUS_VOICE_CACHE", "~/.cache/campus-fables/voices"))
RATE = 24000

# Mixtures of stock, built-in speaker embeddings. No reference audio,
# speaker extraction or training data is involved.
READERS = {
    103: ((59, .70), (62, .30)),
    104: ((59, .43), (62, .42), (76, .15)),
    105: ((59, .60), (72, .24), (76, .16)),
    106: ((62, .64), (59, .20), (76, .16)),
}


def presence(x):
    """Broad, zero-phase speech EQ. Restore consonants without extending ends."""
    n = len(x) + 1024
    hz = np.fft.rfftfreq(n, 1 / RATE)
    gain = np.interp(hz,
                     [0, 45, 85, 145, 240, 420, 760, 1300, 2200, 3300, 4900, 6600, 9300, 12000],
                     [-32, -14, -2, -1.8, 1.4, .6, -.6, 2.1, 4.5, 5.4, 6.4, 4.5, 1, -6])
    z = np.fft.irfft(np.fft.rfft(x, n) * 10 ** (gain / 20), n)[:len(x)]
    return z.astype(np.float32)


def model_dir(cache):
    cache = cache.expanduser().resolve()
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / f"{NAME}-{SHA256[:12]}"
    files = {"model.onnx", "lexicon-zh.txt", "tokens.txt", "voices.bin", "LICENSE"}
    if all((target / name).is_file() for name in files):
        return target
    with tempfile.TemporaryDirectory(dir=cache) as scratch:
        archive = Path(scratch) / "model.tar.bz2"
        print(f"Downloading {NAME} (365 MB)", flush=True)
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
        with tarfile.open(archive, "r|bz2") as package:
            for item in package:
                name = Path(item.name).name
                if item.isfile() and name in files:
                    with package.extractfile(item) as src, (ready / name).open("wb") as dst:
                        shutil.copyfileobj(src, dst)
        missing = sorted(f for f in files if not (ready / f).is_file())
        if missing:
            raise RuntimeError(f"Missing model files: {missing}")
        try:
            ready.rename(target)
        except OSError:
            if not all((target / name).is_file() for name in files):
                raise
    return target


PUNCT = str.maketrans("。！？；，、：", ".!?;,,:")
PAUSES = ".?!,;:…"


def spoken(cue):
    s = re.sub(r'[“”‘’「」『』《》"\s*/]', "", cue).translate(PUNCT)
    s = re.sub(r"[…]+|[.]{2,}|[—]+", "…", s)
    # Commas sometimes just mark a change of shot or subtitle.
    s = re.sub(r"^(老师说|我说|我觉得|他跟我说|我问她|刚开始|本来|后来|有一天|这回|那天),", r"\1", s)
    s = s.replace("有时候,连", "有时候连").replace("一直讲到,", "一直讲到")
    if not s:
        raise ValueError("Empty narration")
    return s if s[-1] in PAUSES else s + "."


class Narrator:
    def __init__(self, path, threads):
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = threads
        opts.inter_op_num_threads = 1
        self.model = ort.InferenceSession(str(path / "model.onnx"), sess_options=opts,
                                          providers=["CPUExecutionProvider"])
        self.styles = np.memmap(path / "voices.bin", dtype="<f4", mode="r", shape=(103, 510, 256))
        self.tokens = {}
        for line in (path / "tokens.txt").read_text("utf8").splitlines():
            if line.strip():
                sym, idx = line.rsplit(" ", 1)
                self.tokens[sym] = int(idx)
        self.lex = {}
        for line in (path / "lexicon-zh.txt").read_text("utf8").splitlines():
            if line.strip():
                key, *phonemes = line.split()
                self.lex[key] = phonemes
        # Model-native Mandarin phonemes. Do not substitute similar-looking
        # Chinese characters; each entry here is a contextual pronunciation.
        corrections = {
            "就得": "ㄐ 又 4 ㄉ ㄟ 3", "都得": "ㄉ ㄡ 1 ㄉ ㄟ 3",
            "还得": "ㄏ ㄞ 2 ㄉ ㄟ 3", "得再": "ㄉ ㄟ 3 ㄗ ㄞ 4",
            "得换": "ㄉ ㄟ 3 ㄏ 万 4", "我得": "我 3 ㄉ ㄟ 3",
            "坐得": "ㄗ 我 4 ㄉ ㄜ 5", "考得": "ㄎ ㄠ 3 ㄉ ㄜ 5",
            "得到": "ㄉ ㄜ 2 ㄉ ㄠ 4", "没得": "ㄇ ㄟ 2 ㄉ ㄜ 2",
            "一行": "ㄧ 4 ㄏ ㄤ 2", "卷子": "ㄐ 元 4 ㄗ ㄭ 5",
            "试卷": "ㄕ 十 4 ㄐ 元 4", "数了数": "ㄕ ㄨ 3 ㄌ ㄜ 5 ㄕ ㄨ 3",
            "数完": "ㄕ ㄨ 3 万 2", "数一数": "ㄕ ㄨ 3 ㄧ 5 ㄕ ㄨ 3",
            "一只": "ㄧ 4 ㄓ 十 1", "两只": "ㄌ 阳 3 ㄓ 十 1",
            "只手": "ㄓ 十 1 ㄕ ㄡ 3", "那只": "ㄋ ㄚ 4 ㄓ 十 1",
            "哭了": "ㄎ ㄨ 1 ㄌ ㄜ 5", "背起": "ㄅ ㄟ 1 ㄑ ㄧ 3",
            "的地": "ㄉ ㄜ 5 ㄉ ㄧ 4", "扫地": "ㄙ ㄠ 3 ㄉ ㄧ 4",
            "一会儿": "ㄧ 2 ㄏ 为 R 4", "一阵": "ㄧ 2 ㄓ ㄣ 4",
            "空着": "ㄎ 中 4 ㄓ ㄜ 5", "空的": "ㄎ 中 1 ㄉ ㄜ 5",
            "阿远": "ㄚ 1 元 3", "小胖": "ㄒ 要 3 ㄆ ㄤ 4",
            "奔头": "ㄅ ㄣ 4 ㄊ ㄡ 5", "朋友": "ㄆ ㄥ 2 又 5",
            "干干净净": "ㄍ ㄢ 1 ㄍ ㄢ 1 ㄐ 应 4 ㄐ 应 4",
            "一份": "ㄧ 2 ㄈ ㄣ 4", "答应": "ㄉ ㄚ 1 应 5",
            "下来": "ㄒ 压 4 ㄌ ㄞ 5", "起来": "ㄑ ㄧ 3 ㄌ ㄞ 5",
            "下雨": "ㄒ 压 4 ㄩ 3", "一年级": "ㄧ 1 ㄋ 言 2 ㄐ ㄧ 2",
            "扇底": "ㄕ ㄢ 4 ㄉ ㄧ 3", "雨衣": "ㄩ 3 ㄧ 1",
            "馒头": "ㄇ ㄢ 2 ㄊ ㄡ 5", "桌子": "ㄓ 我 1 ㄗ ㄭ 5",
            "教室": "ㄐ 要 4 ㄕ 十 4", "孩子": "ㄏ ㄞ 2 ㄗ ㄭ 5",
        }
        self.lex.update({k: v.split() for k, v in corrections.items()})
        self.maxword = max(map(len, self.lex))

    def phones(self, text):
        seq = []
        i = 0
        while i < len(text):
            if text[i] in PAUSES:
                seq.append([text[i]])
                i += 1
                continue
            for count in range(min(self.maxword, len(text)-i), 0, -1):
                word = text[i:i+count]
                if word not in self.lex:
                    continue
                parts, syllable = [], []
                for sym in self.lex[word]:
                    syllable.append(sym)
                    if sym in ("1", "2", "3", "4", "5"):
                        parts.append(syllable)
                        syllable = []
                # A fused erhua final absorbs 儿 and needs no second syllable.
                if len(parts) == count-1 and word.endswith("儿") and parts:
                    parts.append([])
                if len(parts) != count or syllable:
                    continue
                seq.extend(parts)
                i += count
                break
            else:
                raise ValueError(f"No pronunciation for {text[i]!r} in {text!r}. Use Chinese numerals.")
        # Sandhi across word boundaries for 一 and 不, and connected third tones.
        for i, (ch, syllable) in enumerate(zip(text[:-1], seq[:-1])):
            after = seq[i+1]
            if not syllable or not after or after[-1] not in ("1","2","3","4","5"):
                continue
            if ch == "一" and (i == 0 or text[i-1] not in "第十百千周期初") and text[i:i+3] != "一年级":
                syllable[-1] = "2" if after[-1] in ("4", "5") else "4"
            elif ch == "不" and syllable[-1] != "5":
                syllable[-1] = "2" if after[-1] == "4" else "4"
            elif syllable[-1] == "3" and after[-1] == "3":
                syllable[-1] = "2"
        return seq

    def say(self, text, sid, speed):
        seq = self.phones(text)
        ids = [0] + [self.tokens[t] for syl in seq for t in syl] + [0]
        n = len(ids)
        if n > 509:
            raise ValueError("Narration group exceeds the model's token limit")
        style = sum(self.styles[voice, n-2] * np.float32(weight)
                    for voice, weight in READERS.get(sid, ((sid, 1.),)))
        result = self.model.run(None, {
            "tokens": np.asarray([ids], dtype=np.int64),
            "style": style[None, :],
            "speed": np.array([speed], dtype=np.float32),
        })
        x = result[0].ravel().copy()
        if len(x) < RATE/10 or not np.isfinite(x).all() or np.abs(x).max() < .001:
            raise RuntimeError("Invalid synthesized speech")
        # This export returns its token lengths alongside audio. In older
        # exports, fall back to locating breaths from a syllable-length prior.
        dur = result[1].ravel() if len(result) > 1 else np.empty(0)
        exact = len(dur) == n and dur.min() >= 0 and dur.sum() > 0
        if exact:
            offsets = np.cumsum([1, *map(len, seq)])
            marks = np.rint(np.insert(dur.cumsum(), 0, 0)[offsets] * len(x) / dur.sum())
        else:
            weights = [0.80 if ch in PAUSES else 1.0 for ch in text]
            marks = np.cumsum([0, *weights]) * len(x) / sum(weights)
        return x, marks.astype(int), bool(exact)


def _trim(x):
    w = RATE // 100
    frame = np.pad(x, (0, -len(x) % w)).reshape(-1, w)
    env = np.sqrt(np.mean(frame ** 2, axis=1))
    active = np.flatnonzero(env > max(0.0003, env.max() * 0.010))
    if not active.size:
        raise ValueError("No speech detected")
    a = max(0, (active[0] - 4) * w)
    b = min(len(x), (active[-1] + 6) * w)
    z = x[a:b].copy()
    z[:96] *= np.linspace(0, 1, min(len(z), 96))
    z[-144:] *= np.linspace(1, 0, min(len(z), 144))
    return z, a


def _write(path, x):
    with wave.open(str(path), "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        f.writeframes(np.rint(x / max(1, np.abs(x).max() / .965) * 32767).astype("<i2").tobytes())


def _tempo(i, total, text):
    if i == 0:
        return 0.96
    if i == total-1:
        return 0.87
    if i >= total-3:
        return 0.92
    if text.endswith("?"):
        return 0.94
    if text.startswith(("后来", "我才发现", "有一天", "那天", "可")):
        return 0.96
    if len(text) < 8:
        return 0.92
    return 0.99


def _groups(lines):
    """Give related clauses a shared contour, even across a camera cut."""
    i = 0
    while i < len(lines):
        first = lines[i]
        n = 1
        if 0 < i < len(lines)-2:
            second = lines[i+1]
            contrast = first.startswith(("考得越好", "我看了看", "小胖也看", "那盏灯", "我才发现",
                                          "小安凑过来", "第二天", "四年级", "五年级", "有人说"))
            connected = second.startswith(("我也", "小胖也", "就只", "也想起", "那人", "还夸",
                                           "后来才", "才发现", "就拿", "黑板也", "第三天", "第四天"))
            short = min(len(first), len(second)) < 7 and first.endswith(".") and second.endswith(".")
            if (len(first + second) <= 33 and not first.endswith(("?", "!", "…"))
                    and (first.endswith(",") or contrast or connected or short)):
                n = 2
        yield i, lines[i:i+n]
        i += n


def _divide(x, at):
    """Find a low-energy 20 ms window near the predicted punctuation."""
    radius = round(RATE*.14)
    a, b = max(round(RATE*.32), at-radius), min(len(x)-round(RATE*.32), at+radius)
    if a >= b:
        return None
    w = round(RATE*.010)
    indices = np.arange(a, b, RATE//250)
    cum = np.insert(np.cumsum(x*x, dtype=np.float64), 0, 0.0)
    rms = np.sqrt(np.maximum(0, (cum[indices+w]-cum[indices-w])/(2*w)))
    ref = max(1e-5, float(np.sqrt(np.mean(x*x))))
    score = rms/ref + .10*((indices-at)/radius)**2
    best = np.argmin(score)
    if rms[best]/ref > .14:
        return None
    return int(indices[best])


def _read_group(tts, lines, sid, tempo):
    text = "".join(lines)
    x, marks, exact = tts.say(text, sid, tempo)
    if len(lines) == 1:
        return [(x, marks, exact)]
    # Never cut through a phone if the engine has no reliable alignment.
    n = len(lines[0])
    split = _divide(x, (marks[n-1]+marks[n])//2) if exact else None
    if split is None:
        return [tts.say(s, sid, tempo) for s in lines]
    return [(x[:split], np.minimum(marks[:n+1], split), True),
            (x[split:], np.maximum(0, marks[n:] - split), True)]


def _caption_cuts(cue, text, marks, shift, duration):
    cuts = []
    count = 0
    spoken_indices = [i for i, c in enumerate(text) if c not in PAUSES]
    for chunk in cue.split("/")[:-1]:
        count += len(re.findall(r"[\u3400-\u9fff]", chunk))
        if not 0 < count < len(spoken_indices):
            return []
        i = spoken_indices[count]
        change = (marks[i]-shift)/RATE - 0.040
        cuts.append(round(float(np.clip(change, .055, duration-.055)), 4))
    return cuts


def render(tts, cues, sid, speed, directory=None):
    selected, records = [], []
    sentences = [spoken(cue) for cue in cues]
    if sid in READERS:
        # The pause between shots is timed in sound.py. Keep the narrator
        # moving through short phrases that belong to one breath.
        sentences = [re.sub(r"^(每考完一次试|考得越好|考得越差|我坐在第一排|五年级的学生|只要站到食堂门口),",
                            r"\1", s) for s in sentences]
    for first, lines in _groups(sentences):
        tempo = speed * _tempo(first, len(cues), lines[0])
        if sid in READERS:
            tempo *= 1.075 if first == 0 else 1.035 if first < len(cues)-3 else 1.0
        group = _read_group(tts, lines, sid, tempo)
        for j, (x, marks, exact) in enumerate(group):
            i, text = first + j, lines[j]
            if sid in READERS:
                x = presence(x)
            for span in re.findall(r"\*([^*]+)\*", cues[i]):
                k = text.find(span)
                if k >= 0:
                    a, b = marks[k], marks[k+len(span)]
                    x[a:b] *= 1 + 0.15 * np.hanning(b-a)
            x, head = _trim(x)
            duration = len(x)/RATE
            print(f"{i:03}  {sid=}  {tempo:.2f}x  {duration:.2f}s  aligned={exact}  {text}", flush=True)
            if directory is None:
                env = np.sqrt(np.mean(x*x))
                silence = .075 if j+1 < len(group) else .19
                selected.extend([x * (.095 / max(env, .001)), np.zeros(round(silence * RATE), np.float32)])
            else:
                _write(directory / f"{i:04d}.wav", x)
                cuts = _caption_cuts(cues[i], text, marks, head, duration) if exact else []
                records.append(dict(joined=j+1 < len(group), breaks=cuts))
    if selected:
        return np.concatenate(selected)
    (directory / "alignment.json").write_text(json.dumps(records), "utf8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path, nargs="?")
    p.add_argument("output", type=Path, nargs="?")
    p.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE)
    p.add_argument("--prepare", action="store_true")
    p.add_argument("--audition", action="store_true")
    p.add_argument("--speaker", type=int, default=59)
    p.add_argument("--speed", type=float, default=1.0)
    p.add_argument("--threads", type=int, default=2)
    args = p.parse_args()
    if args.threads < 1 or not 0.5 <= args.speed <= 2 or not 3 <= args.speaker <= 106:
        p.error("Expected 3 <= speaker <= 106, 0.5 <= speed <= 2, threads >= 1")
    if not args.prepare:
        if not args.input or not args.output:
            p.error("Provide input JSON and output directory or use --prepare")
        cues = json.loads(args.input.read_text(encoding="utf-8-sig"))
        if not isinstance(cues, list) or not cues or not all(isinstance(c, str) and c.strip() for c in cues):
            p.error("Expected a nonempty JSON list of nonempty strings")
    tts = Narrator(model_dir(args.cache_dir), args.threads)
    print("Kokoro Mandarin ready", flush=True)
    if args.prepare:
        return
    args.output.mkdir(parents=True, exist_ok=True)
    if args.audition:
        subset = cues[:4] + (cues[-1:] if len(cues)>4 else [])
        for sid in [*READERS, 59, 62, 60, 61, 63, 64, 66, 67, 70, 71, 73, 74]:
            x = render(tts, subset, sid, args.speed)
            _write(args.output / f"sid-{sid}.wav", x)
    else:
        render(tts, cues, args.speaker, args.speed, args.output)


if __name__ == "__main__":
    main()
