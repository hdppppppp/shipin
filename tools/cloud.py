"""Preflight a checked-out Campus cinema repo, run Actions and receive results.

python tools/cloud.py 01,03 -o outputs
python tools/cloud.py all --mode proof -o work/proofs --dry-run

No media generation, pushes, or commits happen on the client. Requires Python
3.11+, git and an authenticated gh that returns the workflow dispatch URL.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.parse import quote


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ".github/workflows/campus.yml"


def capture(*cmd, timeout=90):
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, encoding="utf-8",
                       errors="replace", timeout=timeout)
    if p.returncode:
        raise RuntimeError(p.stderr.strip() or p.stdout.strip() or f"{cmd[0]} 执行失败")
    return p.stdout.strip()


def api(repo, endpoint):
    # Only GETs are retried. Never repeat a potentially successful dispatch.
    for attempt in range(4):
        try:
            return json.loads(capture("gh", "api", "--hostname", "github.com",
                                      f"repos/{repo}/{endpoint}"))
        except (RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError):
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


def preflight(args):
    if args.episodes == "all":
        ids = sorted(p.stem for p in (ROOT / "stories").glob("*.txt")
                     if re.fullmatch("[0-9]{2,4}", p.stem))
    else:
        ids = list(dict.fromkeys(s.strip() for s in args.episodes.split(",")))
    if not ids or not all(re.fullmatch("[0-9]{2,4}", i) for i in ids):
        raise ValueError("请指定 all 或用逗号分隔的集号，如 01,03")
    if not re.fullmatch(r"[\w-]+/[\w.-]+", args.repo) or args.repo.endswith(("/.", "/..")):
        raise ValueError("仓库名格式应为 OWNER/REPO")
    if args.ref.startswith("-") or args.ref in (".", ".."):
        raise ValueError("无效的分支或标签")
    capture("git", "check-ref-format", "refs/heads/" + args.ref)
    target = ",".join(ids)
    if subprocess.run([sys.executable, "-B", "tools/preflight.py", target], cwd=ROOT).returncode:
        raise ValueError("分镜预检未通过")
    paths = [WORKFLOW, "scripts", *(f"stories/{ep}.txt" for ep in ids)]
    capture("git", "ls-files", "--error-unmatch", "--", *paths)
    dirty = capture("git", "status", "--porcelain", "--untracked-files=all", "--", *paths)
    if dirty:
        raise ValueError(f"以下制作文件尚未提交\n{dirty}")
    sha = api(args.repo, "commits/" + quote(args.ref, safe=""))["sha"]
    if not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("无法校验远程版本")
    # Allow docs-only commits. A SHA missing from the clone requires a fetch.
    if capture("git", "rev-parse", "HEAD") != sha:
        if capture("git", "diff", "--name-only", sha, "HEAD", "--", *paths):
            raise ValueError(f"制作文件与 {args.repo}@{args.ref} 不一致，请先同步")
    print(f"远程版本 {args.repo}@{args.ref}  {sha}", flush=True)
    # Pin the actual episode set even for 'all', excluding unrelated remote files.
    return target, sha


def dispatch(args, target):
    cmd = ["gh", "workflow", "run", "campus.yml", "-R", args.repo, "--ref", args.ref,
           "-f", f"episodes={target}", "-f", f"mode={args.mode}", "-f", f"speaker={args.speaker}"]
    if args.dry_run:
        print(subprocess.list2cmdline(cmd))
        print("试运行完成，未触发构建或下载")
        return None
    result = capture(*cmd)
    match = re.search(r"https://github\.com/" + re.escape(args.repo)
                      + r"/actions/runs/([0-9]+)\b", result, re.I)
    if not match:
        raise RuntimeError("GitHub 未返回运行链接。请检查 Actions，避免重复触发。\n" + result)
    print(match[0], flush=True)
    return match[1]


def watch(args, run_id, sha):
    prev = None
    while True:
        state = api(args.repo, f"actions/runs/{run_id}")
        if (state["head_sha"] != sha or state["path"].split("@")[0] != WORKFLOW
                or state["event"] != "workflow_dispatch"):
            raise ValueError("构建版本或工作流已变化，请核对运行链接")
        status = state["status"]
        if status != prev:
            print(f"{run_id}  {status}", flush=True)
            prev = status
        if status == "completed":
            print(f"{run_id}  {state['conclusion']}", flush=True)
            return state["conclusion"] == "success"
        time.sleep(15)


def receive(args, target, run_id):
    if args.mode == "render":
        return subprocess.run([sys.executable, "-B", "tools/receive.py", run_id,
                               "--repo", args.repo, "--episodes", target,
                               "-o", str(args.output)], cwd=ROOT).returncode
    # One folder per episode. gh run download extracts a single artifact
    # directly into its destination, omitting the artifact name.
    failed = []
    for ep in target.split(","):
        path = args.output / f"proof-{ep}"
        if path.exists() or path.is_symlink():
            print(f"保留已有目录 {path}，请选择新输出目录", file=sys.stderr)
            failed.append(ep)
            continue
        cmd = ["gh", "run", "download", run_id, "-R", args.repo,
               "-n", f"proof-{ep}", "-D", str(path)]
        if subprocess.run(cmd, cwd=ROOT).returncode:
            failed.append(ep)
        else:
            print(f"已接收 {path}", flush=True)
    return int(bool(failed))


def main():
    parser = argparse.ArgumentParser(description="检查远程分镜版本，在 GitHub Actions 制作并下载")
    parser.add_argument("episodes", help="集号，如 01,03 或 all")
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--mode", choices=["render", "proof", "voice", "audition"], default="render")
    parser.add_argument("--speaker", default="59", choices="59 62 3 49 52 55 65 72 76 80 89 98".split())
    parser.add_argument("--repo", default="hdppppppp/shipin")
    parser.add_argument("--ref", default="main")
    parser.add_argument("--dry-run", action="store_true", help="只预检并读取远程版本")
    args = parser.parse_args()
    args.output = args.output.expanduser().resolve()
    if args.output.exists() and not args.output.is_dir():
        parser.error("输出路径必须是目录")
    target, sha = preflight(args)
    run_id = dispatch(args, target)
    if run_id is None:
        return 0
    success = watch(args, run_id, sha)
    if not success:
        print(f"部分任务未成功。查看日志 gh run view {run_id} -R {args.repo} --log-failed",
              file=sys.stderr)
    # Preserve successful episodes even if another matrix job failed.
    rc = receive(args, target, run_id)
    return rc or int(not success)


if __name__ == "__main__":
    if os.name == "nt":
        for stream in (sys.stdout, sys.stderr):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, KeyError, subprocess.TimeoutExpired) as exc:
        sys.exit(f"云端制作未完成  {exc}")
