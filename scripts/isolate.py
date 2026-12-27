"""Isolate a short authorized prompt in a temporary GitHub runner directory.

Run python scripts/isolate.py source.m4a prompt.wav [--rate 24000].
Use RUNNER_TEMP for both files. Only cache ~/.cache/torch/hub/torchaudio/models.
"""
import argparse
import os
from pathlib import Path
import subprocess
import time
import wave


def isolate(source, output, rate, threads):
    from imageio_ffmpeg import get_ffmpeg_exe
    import torch
    from torchaudio.functional import resample
    from torchaudio.pipelines import HDEMUCS_HIGH_MUSDB_PLUS as bundle

    torch.set_num_threads(threads)
    sr = bundle.sample_rate
    # Keep decoded PCM and all non-vocal sources in memory, never in artifacts.
    decoded = subprocess.run(
        [get_ffmpeg_exe(), "-nostdin", "-v", "quiet", "-protocol_whitelist", "file,pipe",
         "-i", str(source.resolve()), "-map", "0:a:0", "-t", "21", "-ac", "2",
         "-ar", str(sr), "-f", "f32le", "pipe:1"],
        capture_output=True, timeout=45)
    if decoded.returncode or not decoded.stdout:
        raise ValueError("Cannot decode the reference clip")
    mix = torch.frombuffer(bytearray(decoded.stdout), dtype=torch.float32).view(-1, 2).T
    if not sr <= mix.size(1) <= sr * 20:
        raise ValueError("Expected a short reference clip of 1 to 20 seconds")
    ref = mix.mean(0)
    scale = ref.std()
    if not torch.isfinite(scale) or scale < 1e-5:
        raise ValueError("Silent or invalid reference clip")

    for attempt in range(3):
        try:
            model = bundle.get_model().eval()
            break
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** (attempt + 1))

    with torch.inference_mode():
        # Run one contiguous segment with margins to protect first and last syllables.
        pad = sr // 4
        signal = torch.nn.functional.pad((mix - ref.mean()) / scale, (pad, pad))
        tracks = model(signal.unsqueeze(0))
        vocals = tracks[0, model.sources.index("vocals"), :, pad:-pad].mean(0) * scale
        vocals = resample(vocals - vocals.mean(), sr, rate, lowpass_filter_width=24)
        peak = vocals.abs().max()
        if not torch.isfinite(peak) or peak < 0.001 or vocals.std() < scale * 0.025:
            raise ValueError("No usable speech was isolated")
        # Constant gain leaves the speaker's dynamics and timing intact.
        data = (vocals * (29000 / peak)).round().to(torch.int16).numpy().tobytes()

    output.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with output.open("wb") as stream, wave.open(stream, "wb") as wav:
        wav.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        wav.writeframes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--rate", type=int, default=24000, choices=[16000, 22050, 24000, 32000, 44100, 48000])
    parser.add_argument("--threads", type=int, default=min(4, os.cpu_count() or 1))
    args = parser.parse_args()
    if args.threads < 1 or args.source.resolve() == args.output.resolve():
        parser.error("Use positive threads and two distinct files")
    os.umask(0o077)
    isolate(args.source, args.output, args.rate, args.threads)


if __name__ == "__main__":
    main()
