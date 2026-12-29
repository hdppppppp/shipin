"""Preflight a checked-out Campus cinema repo, run Actions and receive results.

python tools/cloud.py 01,03 -o outputs
python tools/cloud.py all --mode proof -o work/proofs --dry-run
python tools/cloud.py 33,34 --studio --proof-dir ../review -o ../films --dry-run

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


def workflow(args):
    return ".github/workflows/" + ("studio.yml" if args.studio else "campus.yml")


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
    paths = [workflow(args), "scripts", "tools/preflight.py", *(f"stories/{ep}.txt" for ep in ids)]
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
    cmd = ["gh", "workflow", "run", Path(workflow(args)).name, "-R", args.repo,
           "--ref", args.ref, "-f", f"mode={args.mode}"]
    if args.studio:
        cmd.extend(["-f", f"episode={target}", "-f", f"speed={args.speed}", "-f", f"steps={args.steps}"])
    else:
        cmd.extend(["-f", f"episodes={target}", "-f", f"speaker={args.speaker}"])
    if args.studio and args.mode == "render":
        cmd.extend(["-f", f"reuse_run={args.reuse_run or 'auto'}"])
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
        if (state["head_sha"] != sha or state["path"].split("@")[0] != workflow(args)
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
    if args.mode in ("render", "preview"):
        speaker = "authorized-zipvoice" if args.studio else args.speaker
        cmd = [sys.executable, "-B", "tools/receive.py", run_id,
               "--repo", args.repo, "--episodes", target, "-o", str(args.output),
               "--check-mode", args.mode, "--expected-speaker", speaker]
        if args.proof_dir:
            cmd.extend(["--proof-dir", str(args.proof_dir)])
        return subprocess.run(cmd, cwd=ROOT).returncode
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
    parser.add_argument("--mode", choices=["render", "proof", "voice", "audition", "sample", "preview"],
                        default="render", help="默认在 GitHub Actions 渲染完整成片")
    parser.add_argument("--studio", action="store_true", help="使用已授权音色的 studio.yml")
    parser.add_argument("--reuse-run", metavar="auto|fresh|RUN_ID",
                        help="授权音色完整成片可自动复用、全新制作或校验指定的正式运行")
    parser.add_argument("--speed", type=float, help="授权旁白语速，默认 1.0")
    parser.add_argument("--steps", choices=("4", "8", "12"), help="授权旁白推理步数，默认 4")
    parser.add_argument("--proof-dir", type=Path, help="同步保存成片或预览的校样和时间表")
    parser.add_argument("--speaker", choices="59 62 3 49 52 55 65 72 76 80 89 98".split(),
                        help="内置音色，默认 59。使用授权音色请改用 --studio")
    parser.add_argument("--repo", default="hdppppppp/shipin")
    parser.add_argument("--ref", default="main")
    parser.add_argument("--dry-run", action="store_true", help="只预检并读取远程版本")
    args = parser.parse_args()
    if args.reuse_run is not None:
        if not args.studio or args.mode != "render":
            parser.error("--reuse-run 仅用于 --studio --mode render")
        if not re.fullmatch(r"auto|fresh|[1-9][0-9]{0,17}", args.reuse_run):
            parser.error("--reuse-run 需要 auto、fresh 或数字运行 ID")
    if args.studio:
        if args.repo != "hdppppppp/shipin" or args.ref != "main":
            parser.error("studio.yml 仅在 hdppppppp/shipin 的 main 分支运行")
        if args.mode not in ("sample", "preview", "render") or args.speaker is not None:
            parser.error("--studio 可用 sample、preview、render，不接受 --speaker")
        args.steps = args.steps or "4"
        args.speed = 1.0 if args.speed is None else args.speed
        if not .5 <= args.speed <= 1.75:
            parser.error("--speed 的范围为 0.5 至 1.75")
    else:
        if args.mode in ("sample", "preview") or args.speed is not None or args.steps is not None:
            parser.error("sample、preview、--speed 和 --steps 需指定 --studio")
        args.speaker = args.speaker or "59"
    if args.proof_dir:
        if args.mode not in ("render", "preview"):
            parser.error("--proof-dir 用于 render 或 preview")
        args.proof_dir = args.proof_dir.expanduser().resolve()
        if args.proof_dir.exists() and not args.proof_dir.is_dir():
            parser.error("校样路径必须是目录")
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
