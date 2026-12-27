"""Download verified Campus cinema films. Requires Python 3.11+ and authenticated gh."""
import argparse
import hashlib
import json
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


def receive(root, items, ep, directory):
    with artifact(root, items["proof-" + ep]) as z:
        entries = [f for f in z.infolist() if f.filename == "media.json"]
        if len(entries) != 1 or entries[0].file_size > 65536:
            raise ValueError("需要唯一的 media.json 校验文件")
        info = json.loads(z.read(entries[0]))
    name, length, sha = info["file"], info["bytes"], info["sha256"]
    if (not re.fullmatch(ep + r' [^<>:"/\\|?*\x00-\x1f]+\.mp4', name)
            or PureWindowsPath(name).name != name
            or type(length) is not int or length <= 0
            or not re.fullmatch(r"[0-9a-f]{64}", sha)):
        raise ValueError("media.json 的片名、大小或摘要无效")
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
    parser.add_argument("--repo", default="hdppppppp/shipin", help="OWNER/REPO")
    parser.add_argument("--episodes", help="如 01,03。默认下载本次成功的全部集数")
    args = parser.parse_args()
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
            pending = {pool.submit(receive, root, items, ep, args.output.resolve()): ep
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
