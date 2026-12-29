"""Download verified Campus cinema films. Requires Python 3.11+ and authenticated gh."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from zipfile import BadZipFile, ZipFile

STORIES = Path(__file__).resolve().parents[1] / "stories"
PROOF_LIMITS = {"media.json": 65536, "timing.json": 8388608,
                "motion.json": 1048576, "proof.jpg": 16777216, "opening.jpg": 16777216}


def fetch(url, fp, *, metadata=False, digest=None):
    """Keep binary stdout away from PowerShell's text pipeline."""
    for attempt in range(4):
        fp.seek(0)
        fp.truncate()
        try:
            proc = subprocess.run(["gh", "api", "--hostname", "github.com", url],
                                  stdout=fp, stderr=subprocess.PIPE,
                                  timeout=60 if metadata else 480)
            if proc.returncode:
                raise OSError(proc.stderr.decode("utf-8", "replace").strip() or "gh api failed")
            fp.seek(0)
            if metadata:
                return json.load(fp)
            if digest:
                actual = "sha256:" + hashlib.file_digest(fp, "sha256").hexdigest()
                if actual != digest:
                    raise BadZipFile("成品压缩包的摘要与 GitHub 记录不一致")
                fp.seek(0)
            with ZipFile(fp) as z:
                if z.testzip() is not None:
                    raise BadZipFile("压缩包 CRC 校验失败")
            fp.seek(0)
            return
        except (OSError, subprocess.TimeoutExpired, BadZipFile, ValueError) as exc:
            if attempt == 3:
                raise
            print(f"重试 {attempt+1}/3 {url}  {exc}", file=sys.stderr, flush=True)
            time.sleep(2 ** attempt)


def pages(run_url, key):
    for page in range(1, 10001):
        with tempfile.TemporaryFile() as fp:
            data = fetch(f"{run_url}/{key}?per_page=100&page={page}", fp, metadata=True)
        batch = data[key]
        yield from batch
        if not batch or page * 100 >= data["total_count"]:
            return
    raise RuntimeError("分页过多")


@contextmanager
def artifact(root, item):
    with tempfile.TemporaryFile() as fp:
        fetch(f"{root}/artifacts/{int(item['id'])}/zip", fp, digest=item.get("digest"))
        with ZipFile(fp) as z:
            for entry in z.infolist():
                name = entry.orig_filename
                path = PureWindowsPath(name)
                if (path.anchor or ".." in path.parts or "\\" in name or ":" in name
                        or "\0" in name or stat.S_ISLNK(entry.external_attr >> 16)):
                    raise ValueError(f"压缩包中的路径无效 {name!r}")
            yield z


def matches(path, expected, sha):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != expected:
        return False
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest() == sha


def proof_file(z, name, *, optional=False):
    found = [i for i in z.infolist() if i.filename == name]
    if not found and optional:
        return None
    if len(found) != 1 or not 0 < found[0].file_size <= PROOF_LIMITS[name]:
        raise ValueError(f"校样附件无效 {name}")
    return z.read(found[0])


def keep_proof(z, directory, ep, *, legacy=False):
    """Retain known review files and never overwrite a different proof."""
    d = directory / ("proof-" + ep)
    if d.is_symlink() or (d.exists() and not d.is_dir()) or d.resolve().parent != directory:
        raise ValueError(f"校样目录无效 {d}")
    payloads = {}
    for name in PROOF_LIMITS:
        data = proof_file(z, name, optional=name == "motion.json" or (legacy and name == "opening.jpg"))
        if data is None:
            continue
        path = d / name
        if path.is_symlink() or (path.exists() and (not path.is_file() or path.read_bytes() != data)):
            raise FileExistsError(f"校样不同，请指定新的 --proof-dir 目录 {d}")
        payloads[path] = data
    d.mkdir(parents=True, exist_ok=True)
    for path, data in payloads.items():
        if not path.exists():
            with path.open("xb") as f:
                f.write(data)


def check_motion(ep, info, timeline, motion):
    if motion is None and "motion" not in info:
        return  # Legacy proof. There is no raw-exposure evidence for this job.
    if not isinstance(motion, list) or motion != info.get("motion") or len(motion) != len(timeline):
        raise ValueError(f"{ep} 逐镜连续帧统计缺失或与成片记录不符")
    for n, (row, cue) in enumerate(zip(motion, timeline), 1):
        if (not isinstance(row, dict)
                or any(type(row.get(k)) is not int for k in ("shot", "frames", "longest", "duplicates"))
                or row["shot"] != n or row["frames"] != cue["frames"]
                or not 0 <= row["longest"] <= row["duplicates"] < row["frames"]
                or bool(row["longest"]) != bool(row["duplicates"])):
            raise ValueError(f"{ep} 第 {n} 镜连续帧统计无效")


def check_story(ep, mode, info, timeline, expected_fps=60):
    # Match scripts/movie.py exactly, including the final newline. Text mode
    # normalizes Windows CRLF to the runner's LF before hashing.
    source = (STORIES / (ep + ".txt")).read_text(encoding="utf-8-sig")
    rows = source.strip().splitlines()
    shots = [row.split("|", 1)[0].strip() for row in rows[1:]
             if row.strip() and not row.startswith("#")]
    if not shots or info["file"] != f"{ep} {rows[0].strip()}.mp4":
        raise ValueError(f"{ep} 缺少分镜或片名与本地分镜不符")
    if mode == "render":
        if info.get("story_sha256") != hashlib.sha256(source.encode("utf-8")).hexdigest():
            raise ValueError(f"{ep} 完整分镜摘要缺失或与本地版本不符")
    else:
        # studio.yml rewrites the source to the first eight shots for previews.
        shots = shots[:8]
    if info.get("opening") != shots[0]:
        raise ValueError(f"{ep} 开场与本地首镜不符")
    if info.get("shots") != len(shots) or len(timeline) != len(shots):
        raise ValueError(f"{ep} 镜数与本地分镜不符，请检查运行模式和版本")
    for n, (cue, caption) in enumerate(zip(timeline, shots), 1):
        frames, breaks = cue["frames"], cue["breaks"]
        start, end, voice = cue["start"], cue["end"], cue["voice"]
        if (any(type(v) is not int for v in (frames, start, end))
                or not 0 <= start < end <= frames
                or not isinstance(voice, list) or len(voice) != frames
                or any(type(v) not in (float, int) or not 0 <= v <= 1 for v in voice)
                or not isinstance(breaks, list) or len(breaks) != caption.count("/")
                or any(type(k) is not int or not start < k < end for k in breaks)
                or breaks != sorted(set(breaks))):
            raise ValueError(f"{ep} 第 {n} 镜字幕或配音时间有误")
    fps = info["fps"]
    if type(fps) is not int or fps != expected_fps or fps not in (30, 60):
        raise ValueError(f"{ep} 实际帧率 {fps}，预期 {expected_fps}")
    if (not math.isfinite(info["seconds"])
            or abs(sum(x["frames"] for x in timeline) / fps - info["seconds"]) > .01):
        raise ValueError(f"{ep} 时间表与成片时长不符")


def receive(root, items, ep, directory, proof_dir=None, check_mode=None, expected_speaker=None,
            expected_fps=60):
    with artifact(root, items["proof-" + ep]) as z:
        info = json.loads(proof_file(z, "media.json"))
        name, length, sha = info["file"], info["bytes"], info["sha256"]
        if (not re.fullmatch(ep + r' [^<>:"/\\|?*\x00-\x1f]+\.mp4', name)
                or PureWindowsPath(name).name != name
                or type(length) is not int or length <= 0
                or not re.fullmatch(r"[0-9a-f]{64}", sha)):
            raise ValueError("media.json 的片名、大小或摘要无效")
        if expected_speaker is not None and info.get("speaker") != expected_speaker:
            raise ValueError(f"{ep} 成片音色与所选工作流不符")
        if check_mode:
            timeline = json.loads(proof_file(z, "timing.json"))
            check_story(ep, check_mode, info, timeline, expected_fps)
            motion = proof_file(z, "motion.json", optional=True)
            check_motion(ep, info, timeline, json.loads(motion) if motion else None)
            if motion is None:
                print(f"{ep} 旧版附件无逐镜重复帧统计，需另行抽查", file=sys.stderr)
        if proof_dir is not None:
            keep_proof(z, proof_dir, ep, legacy="opening" not in info)
    target = directory / name
    if target.is_symlink() or target.exists():
        if matches(target, length, sha):
            return f"已校验，跳过 {name}"
        raise FileExistsError(f"同名文件不同，保留原文件 {target}")
    with artifact(root, items["film-" + ep]) as z:
        entries = [f for f in z.infolist() if not f.is_dir()]
        if len(entries) != 1 or entries[0].filename != name or entries[0].file_size != length:
            raise ValueError("成片文件或大小与校验记录不一致")
        # Stage on the same filesystem so an interrupted download never looks complete.
        with tempfile.TemporaryDirectory(dir=directory, prefix=".receive-") as tmp:
            staged = Path(tmp) / "checked.mp4"
            with z.open(entries[0]) as src, staged.open("xb") as dst:
                shutil.copyfileobj(src, dst, length=1024*1024)
            if not matches(staged, length, sha):
                raise ValueError("成片 SHA-256 校验失败")
            if os.name == "nt":
                os.rename(staged, target)  # Windows rejects an existing destination.
            else:
                os.link(staged, target)  # POSIX rename would overwrite other files.
    return f"已校验并保存 {name}  {length:,} bytes"


def main():
    parser = argparse.ArgumentParser(description="下载 GitHub Actions 中已通过校验的成片")
    parser.add_argument("run_id", type=int, help="Actions 运行 ID")
    parser.add_argument("-o", "--output", type=Path, required=True, help="输出目录")
    parser.add_argument("--proof-dir", type=Path, help="另存 opening.jpg、proof.jpg、media.json、timing.json 和可用的 motion.json")
    parser.add_argument("--check-mode", choices=("render", "preview"), help="按本地分镜复核完整片或前八镜，旧版无摘要可省略")
    parser.add_argument("--expected-fps", type=int, choices=(30, 60), default=60,
                        help="配合 --check-mode 使用，默认 60，仅复核旧片时指定 30")
    parser.add_argument("--expected-speaker", help="复核旁白来源，如 authorized-zipvoice 或 59")
    parser.add_argument("--repo", default="hdppppppp/shipin", help="OWNER/REPO")
    parser.add_argument("--episodes", help="如 01,03。默认下载本次成功的全部集数")
    args = parser.parse_args()
    if args.proof_dir is not None:
        args.proof_dir = args.proof_dir.expanduser().resolve()
        if args.proof_dir.exists() and not args.proof_dir.is_dir():
            parser.error("--proof-dir 必须指定目录")
    if args.run_id <= 0 or not re.fullmatch(r"[\w-]+/[\w.-]+", args.repo) or args.repo.endswith(("/.", "/..")):
        parser.error("无效的运行 ID 或仓库名")
    selected = {s.strip() for s in args.episodes.split(",")} if args.episodes is not None else None
    if selected and not all(re.fullmatch(r"[0-9]{2,4}", ep) for ep in selected):
        parser.error("--episodes 需要两到四位集号，用逗号分隔")
    root = f"repos/{args.repo}/actions"
    run = f"{root}/runs/{args.run_id}"
    success = {m[1] for job in pages(run, "jobs") if job["conclusion"] == "success"
               and (m := re.fullmatch(r"movie \(([0-9]{2,4})\)", job["name"]))}
    items = {}
    for item in pages(run, "artifacts"):
        if item["expired"]:
            continue
        name = item["name"]
        if name in items:
            raise ValueError(f"不止一个有效的同名附件 {name}")
        items[name] = item
    wanted = selected if selected is not None else success
    if not wanted:
        raise ValueError("没有成功的 movie 作业，请确认运行 ID 和执行状态")
    ready = {ep for ep in wanted & success if "film-"+ep in items and "proof-"+ep in items}
    failed = wanted - ready
    for ep in sorted(failed):
        print(f"{ep} 未成功，或缺少有效的 film/proof 附件", file=sys.stderr)
    if ready:
        args.output.mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(max_workers=4) as pool:
            pending = {pool.submit(receive, root, items, ep, args.output.resolve(), args.proof_dir,
                                   args.check_mode, args.expected_speaker, args.expected_fps): ep
                       for ep in sorted(ready)}
            for future in as_completed(pending):
                try:
                    print(future.result(), flush=True)
                except Exception as exc:
                    failed.add(pending[future])
                    print(f"{pending[future]} 下载失败  {exc}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    if os.name == "nt":
        for stream in (sys.stdout, sys.stderr):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        sys.exit(main())
    except Exception as exc:
        sys.exit(f"无法接收成片  {exc}")
