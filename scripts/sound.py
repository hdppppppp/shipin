"""Time Mandarin shots against their actual narration, score and mix to PCM."""
from __future__ import annotations

import math
import json
import re
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np

SR = 44100
TAU = 2 * np.pi


def _time(seconds):
    return np.arange(round(seconds * SR), dtype=np.float32) / SR


def _level(x, rms):
    return x * (rms / max(1e-8, float(np.sqrt(np.mean(x * x)))))


def _fade(x, up=0.006, down=0.02):
    a, b = min(len(x), round(up * SR)), min(len(x), round(down * SR))
    if a:
        x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b:
        x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x


def _add(dst, pos, src, gain=1):
    n = min(len(dst) - pos, len(src))
    first = max(0, -pos)
    if n > first:
        dst[pos + first:pos + n] += gain * src[first:n]


def _energy(x, window):
    blocks = np.pad(x, (0, -len(x) % window)).reshape(-1, window)
    return np.sqrt((blocks ** 2).mean(axis=1))


def _narration(path, aligned):
    with wave.open(str(path), "rb") as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ValueError(f"{path} must be mono PCM16")
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
    if not len(x) or np.max(np.abs(x)) < 0.0001:
        raise ValueError(f"Empty voice in {path}")
    if sr != SR:
        x = np.interp(np.arange(round(len(x) * SR / sr)) * sr / SR,
                      np.arange(len(x)), x).astype(np.float32)
    x -= np.mean(x)
    if not aligned:
        # A supplied recording can include long silence. Generated WAVs are
        # already trimmed, and any further trim would invalidate the time map.
        env = _energy(x, 441)
        nz = np.flatnonzero(env >= np.max(env) * 0.013)
        a, b = max(0, (nz[0] - 5) * 441), (nz[-1] + 7) * 441
        x = _fade(x[a:b])
    env = _energy(x, 441)
    active = env[env > env.max() * 0.085]
    x *= 0.146 / max(1e-6, float(np.sqrt(np.mean(active ** 2))))
    return x


def _mouth(x, start, frames, fps):
    """Open on vowel energy, close during breaths and silent handles."""
    env = _energy(x, round(SR/fps))
    reference = max(1e-5, float(np.percentile(env, 93)))
    opening = np.clip((env/reference - 0.055) / 0.945, 0, 1) ** 0.67
    # A little anticipation and decay, without moving during a long pause.
    padded = np.pad(opening, 1)
    opening = np.maximum(opening, 0.21*padded[2:] + 0.13*padded[:-2])
    # The jaw follows the envelope over roughly 80 ms. Avoid a chattering
    # chin when fine transients straddle two 60 Hz samples.
    radius = max(1, round(.033 * fps))
    kernel = np.hanning(2*radius+3)[1:-1]
    smooth = np.convolve(np.pad(opening, radius), kernel/kernel.sum(), mode='valid')
    opening = .23*opening + .77*smooth
    result = [0.0] * frames
    for i, value in enumerate(opening[:frames-start], start):
        result[i] = round(float(value), 3)
    return result


def _pause(text, following, joined, final):
    if final:
        return 2.0
    if joined:
        return 0.092 if text.endswith("。") else 0.04
    if text.endswith(("，", "、", "：")):
        return 0.055
    if text.endswith(("？", "！", "……")):
        return 0.25
    if following.startswith(("有一天", "从那以后", "第二天", "后来", "等到", "那天", "一个月", "放暑假")):
        return 0.22
    if following.startswith(("可是", "可我", "却", "原来", "我才")):
        return 0.19
    if following.startswith(("他", "她", "就", "也", "我也", "还", "只", "再", "又")):
        return 0.085
    return 0.165


def _breaks(text, x, start, end, fps):
    chunks = text.split("/")
    if len(chunks) < 2:
        return []
    if end - start < len(chunks):
        raise ValueError(f"Too many captions for voice duration: {text}")
    weights = []
    for part in chunks:
        spoken = re.sub(r"[\W_]+", "", part)
        pauses = len(re.findall(r"[，；。！？、…,.!?]", part))
        weights.append(max(1, len(spoken)) + 0.68 * pauses)
    env = _energy(x, 441)
    smooth = np.convolve(env, np.ones(5) / 5, "same")
    smooth /= max(1e-6, float(np.percentile(smooth, 85)))
    times = (np.arange(len(smooth)) + 0.5) / 100
    length = len(x) / SR
    result = []
    for j, frac in enumerate(np.cumsum(weights)[:-1] / sum(weights)):
        # Prefer a breath near the proportional split, constrained to each phrase.
        radius = min(0.46, 0.44 * length * min(weights[j:j + 2]) / sum(weights))
        distance = np.abs(times - frac * length) / max(0.05, radius)
        score = 0.55 * distance ** 2 + np.minimum(1, smooth)
        pick = times[np.argmin(np.where(distance <= 1, score, np.inf))]
        lo = (result[-1] if result else start) + 1
        hi = end - (len(chunks) - j - 1)
        result.append(max(lo, min(hi, start + round(float(pick) * fps))))
    return result


# Eight minor-key miniatures. Entries are tonic, tempo, four-bar harmonic
# cycle in scale degrees, and a four-note contour varied on alternate passes.
_SCORES = [
    (57, 78, (0, 5, 2, 4), (4, 5, 2, 1)),
    (62, 92, (0, 3, 5, 4), (2, 4, 3, 4)),
    (55, 73, (0, 2, 6, 3), (7, 4, 2, 1)),
    (60, 67, (5, 2, 0, 3), (2, 1, 0, 4)),
    (59, 82, (0, 6, 3, 5), (4, 1, 4, 2)),
    (57, 76, (2, 3, 0, 5), (0, 2, 4, 3)),
    (61, 80, (0, 5, 3, 4), (4, 3, 1, 0)),
    (58, 71, (3, 0, 5, 6), (7, 5, 4, 2)),
]


@lru_cache(maxsize=96)
def _note(midi, timbre):
    hz = 440 * 2 ** ((midi - 69) / 12)
    # Soft hammer, slightly detuned strings, individual partial decays.
    partials, life, rise = {
        "felt": ((1, 0.30, 0.13, 0.055, 0.023), 0.79, 0.011),
        "bass": ((0.71, 0.50, 0.22, 0.12), 1.30, 0.045),
        "box":  ((1, 0.075, 0.01, 0.13, 0.03), 0.47, 0.005),
    }[timbre]
    t = _time(5 * life)
    s = np.zeros_like(t)
    for k, volume in enumerate(partials, 1):
        f = hz * k * np.sqrt(1 + k ** 2 * 0.00011)
        if f > 7600:
            continue
        osc = np.sin(TAU * f * t + k * 0.09)
        if k < 3:
            osc = 0.69 * osc + 0.31 * np.sin(TAU * (f + k * 0.69) * t)
        s += volume * osc * np.exp(-t * (1 + 0.55 * (k - 1)) / life)
    s *= 1 - np.exp(-t / rise)
    return _fade(s, 0.001, 0.15)


def _music(size, ending, index, rng):
    tonic, bpm, chords, motif = _SCORES[index]
    bed = np.zeros(size, np.float32)
    beat = SR * 60 / bpm
    scale = (0, 2, 3, 5, 7, 8, 10)

    def play(position, degree, gain, timbre="felt"):
        when = round(position * beat + rng.uniform(-0.012, 0.012) * SR)
        pitch = tonic + 12 * (degree // 7) + scale[degree % 7]
        _add(bed, when, _note(pitch, timbre), gain * rng.uniform(0.92, 1.07))

    for bar in range(math.ceil(ending / (beat * 4))):
        p = bar * 4 + 0.10
        degree = chords[bar % 4]
        root = degree - 7 if degree > 3 else degree
        # Omit a whole bar periodically. Avoid constant chords under narration.
        if bar % 8 == 7:
            continue
        play(p, root - 7, 0.031, "bass")
        play(p + 0.055, root + 2, 0.020)
        play(p + 1.48, root + 4, 0.017)
        if index == 1:
            play(p + 2.48, root + 4, 0.012, "box")
        if bar % 2 == 0:
            seq = motif if bar % 8 != 4 else (motif[0], motif[2], motif[1], 0)
            for k, (offset, d) in enumerate(zip((0.42, 1.0, 2.5, 4.0), seq)):
                if bar % 8 == 6 and k > 1:
                    break
                play(p + offset, d + 7, (0.025, 0.017, 0.021, 0.016)[k],
                     "box" if bar % 8 in (2, 6) else "felt")
    # Two quiet room reflections. The punch line gets the room to itself.
    for delay, gain in ((0.073, 0.11), (0.176, 0.056)):
        lag = round(delay * SR)
        if lag < len(bed):
            bed[lag:] += gain * bed[:-lag]
    cut = max(0, ending - round(0.14 * SR))
    bed[cut:] = 0
    _fade(bed[:cut], 0.09, 1.85)
    # After the last word, one unresolved note decays into the cut.
    if size - ending > SR:
        _add(bed, size - round(1.65 * SR), _note(tonic + 14, "box"), 0.018)
    return _fade(bed, 0.01, 0.33)


def _noise(rng, n, low, high):
    """Band-limited noise for paper, wood, applause and rainfall."""
    m = 1 << max(1, (int(n) - 1).bit_length())
    bins = np.fft.rfftfreq(m, 1 / SR)
    spectrum = np.fft.rfft(rng.standard_normal(m, dtype=np.float32))
    spectrum *= (1 - np.exp(-(bins / low) ** 2)) * np.exp(-(bins / high) ** 2)
    return _level(np.fft.irfft(spectrum, n=m)[:n].astype(np.float32), 1)


def _effect(kind, rng):
    if kind in ("bell", "ding"):
        t = _time(1.38)
        freq = 716 if kind == "bell" else 988
        x = np.zeros_like(t)
        for ratio, strength in ((1, 1), (2.02, 0.46), (2.72, 0.29), (4.25, 0.12)):
            x += strength * np.sin(TAU * freq * ratio * t) * np.exp(-t * (3 + ratio))
        x *= 1 - np.exp(-t * 290)
        if kind == "bell":
            lag = round(0.34 * SR)
            x[lag:] += x[:-lag].copy() * 0.68
        return _fade(0.047 * x)
    if kind == "drop":
        t = _time(0.24)
        x = np.sin(TAU * (480 * t + 3150 * t ** 2)) * np.exp(-25 * t)
        return _fade(0.079 * x, 0.002)
    if kind in ("tick", "step"):
        out = np.zeros(round(1.25 * SR), np.float32)
        for j in range(2 if kind == "tick" else 3):
            t = _time(0.19)
            hz = (1120 - 270 * j) if kind == "tick" else 121 + 14 * (j % 2)
            rate = 96 if kind == "tick" else 27
            x = (np.sin(TAU * hz * t) + 0.34 * _noise(rng, len(t), 230, 2900)) * np.exp(-rate * t)
            _add(out, round(j * (1 if kind == "tick" else 0.39) * SR),
                 _fade(x, 0.001), 0.078)
        return out
    if kind in ("page", "chalk"):
        t = _time(0.71)
        x = _noise(rng, len(t), 640, 5100)
        if kind == "page":
            x *= np.exp(-((t - 0.18) / 0.086) ** 2) + 0.44 * np.exp(-((t - 0.36) / 0.061) ** 2)
        else:
            x *= np.maximum(0, np.sin(TAU * (4 * t + 1.2 * t ** 2))) ** 0.65
        return _fade(x * 0.024)
    if kind == "clap":
        out = np.zeros(round(SR * 1.57), np.float32)
        t = _time(0.115)
        for _ in range(40):
            noise = _noise(rng, len(t), rng.uniform(320, 810), rng.uniform(1900, 4700))
            tap = _fade(noise * np.exp(-41 * t), 0.002)
            _add(out, round(SR * rng.uniform(0, 1.43)), tap, rng.uniform(0.018, 0.041))
        return _fade(out, 0.09, 0.32)
    raise ValueError(f"Unknown sound effect {kind!r}")


def _rain(track, first, last, rng):
    segment = track[first:last]
    if len(segment) == 0:
        return
    # Small overlapping clouds keep rain continuous without a repeating loop.
    hop = round(SR * 1.5)
    window = np.hanning(2 * hop).astype(np.float32)
    attack = min(round(SR * 0.26), len(segment) // 2)
    for pos in range(-hop, len(segment), hop):
        cloud = _noise(rng, 2 * hop, 170, 4900) + 0.58 * _noise(rng, 2 * hop, 95, 840)
        cloud *= 0.0085 * window
        at = np.arange(pos, pos + 2 * hop)
        cloud *= np.clip(np.minimum(at, len(segment) - at) / max(1, attack), 0, 1)
        _add(segment, pos, cloud)


def build(episode, shots, voicedir, outwav, fps):
    """Return integer shot-local cue bounds, with an exclusive voice end."""
    if not shots or fps < 1:
        raise ValueError("Expected at least one shot and a positive frame rate")
    index = (int(episode) - 1) % len(_SCORES)
    rng = np.random.default_rng(4407 + index)
    timeline, voices, offsets = [], [], [0]
    alignment = Path(voicedir) / "alignment.json"
    marks = json.loads(alignment.read_text("utf8")) if alignment.is_file() else [{} for _ in shots]
    if len(marks) != len(shots):
        raise ValueError("Voice timing does not match shot count; regenerate narration.")
    for i, shot in enumerate(shots):
        record = marks[i]
        x = _narration(Path(voicedir) / f"{i:04d}.wav", bool(record))
        opts = shot.get("opts", {})
        text = shot["text"]
        final = i == len(shots) - 1
        incoming = i > 0 and marks[i-1].get("joined")
        start = 0 if incoming else round((0.18 if final else 0.12 if i == 0 else 0.0) * fps)
        end = start + math.ceil(len(x) * fps / SR)
        gap = float(opts.get("gap", 0))
        if gap < 0 or not math.isfinite(gap):
            raise ValueError(f"Bad pause in shot {i + 1}")
        following = "" if final else shots[i+1]["text"].replace("*", "")
        tail = _pause(text, following, record.get("joined"), final)
        frames = end + round((tail + gap) * fps)
        if len(record.get("breaks", [])) == text.count("/"):
            times = record.get("breaks", [])
            breaks = []
            for j, second in enumerate(times):
                first = breaks[-1] + 1 if breaks else start + 1
                last = end - (len(times)-j)
                breaks.append(min(last, max(first, round(second*fps) + start)))
        else:
            breaks = _breaks(text, x, start, end, fps)
        timeline.append(dict(frames=frames, start=start, end=end, breaks=breaks,
                             voice=_mouth(x, start, frames, fps)))
        offsets.append(offsets[-1] + frames)
        voices.append(x)

    positions = [round(frame * SR / fps) for frame in offsets]
    mix = _music(positions[-1], positions[-2], index, rng)
    wet = None
    for i, (shot, timing, x) in enumerate(zip(shots, timeline, voices)):
        pos = positions[i]
        opts = shot.get("opts", {})
        if opts.get("time") == "rain":
            if wet is None:
                wet = pos
        elif wet is not None:
            _rain(mix, wet, pos, rng)
            wet = None
        fx = opts.get("fx")
        if fx and fx != "none":
            _add(mix, pos + round(0.04 * SR), _effect(fx, rng))
        _add(mix, round((offsets[i] + timing["start"]) * SR / fps), x)
    if wet is not None:
        _rain(mix, wet, len(mix), rng)
    _fade(mix, 0.009, 0.32)

    # Soft knee only on the highest transients, with 1 dB of AAC headroom.
    hot = np.abs(mix) > 0.62
    peaks = np.abs(mix[hot])
    mix[hot] = np.sign(mix[hot]) * (0.62 + 0.26 * np.tanh((peaks - 0.62) / 0.26))
    Path(outwav).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(outwav), "wb") as f:
        f.setparams((1, 2, SR, 0, "NONE", "not compressed"))
        f.writeframes(np.rint(mix * 32767).astype("<i2").tobytes())
    return timeline
