"""Offline text-only checks for the Campus cinema storyboard format."""
from __future__ import annotations

import argparse
import ast
from functools import lru_cache
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
STORIES = ROOT / "stories"


def literal(filename: str, name: str):
    """Read the renderer's data tables without importing the media stack."""
    tree = ast.parse((SCRIPTS / filename).read_text(encoding="utf-8-sig"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError(f"{filename} 缺少数据表 {name}")


CAST = set(literal("puppets.py", "CAST"))
CUES = literal("choreography.py", "_CUES")
PLACES = set("class hall yard canteen stage office park seat room note track grove stop shop crossing notice stairs lunch library clinic campus home bedroom kitchen blocks noodle".split())
DEFAULT_ORDER = "boy,red,girl,violet,fat,mint,me,pink,brown"
POSES = set(("stand sit walk run raise wave point talk read write cry clap sleep shrug "
             "back umbrella bag raincoat hold give reach bow nod empty").split())
MOODS = set("neutral happy sad angry shy surprise shut left right worry".split())
PROPS = set("paper book bread money mic broom ball bottle bag flower eraser badge folded mop pencil".split())
OPTIONS = {
    "time": "day evening night rain",
    "side": "normal reverse broken dim fan twofans",
    "kind": "note exam sign vote cash black flower badge list meal umbrella",
    "desk": "book red stack paper papers bottle money bag bread flower ball none",
    "fx": "bell tick page chalk ding clap step drop none",
    "bin": "left right",
    "cam": "still push pull wide close follow",
    "lights": "normal late dark early study",
    "memory": "rain",
}
KEYS = set(OPTIONS) | set("title order clock label board focus speak gap drift pass beat cut".split())
IDEOGRAPH = re.compile(r"[\u3400-\u9fff]")
PUNCT = set('“”‘’「」『』《》"。！？；，、：.?!,;:…—')


def require(ok, message):
    if not ok:
        raise ValueError(message)


@lru_cache(maxsize=32)
def cut_names(ep):
    require(re.fullmatch(r"[0-9]{2,4}", ep) and int(ep) > 0, "专属镜头需要数字集号")
    group = 1 + (int(ep) - 1) // 8 * 8
    filename = f"acts{group:02d}.py"
    if int(ep) in (44, 45):
        filename = f'acts{int(ep)}.py'
    if int(ep) == 43:
        filename = 'acts43.py'
    if int(ep) == 34:
        filename = 'card34.py'
    if 35 <= int(ep) <= 40:
        filename = f"family{35 + (int(ep)-35)//2*2}.py"
    require((SCRIPTS / filename).is_file(), f"缺少专属镜头脚本 {filename}")
    return set(literal(filename, "CUTS"))


def caption(text: str):
    for part in text.split("/"):
        require(IDEOGRAPH.search(part), "每段字幕都要有可读的汉字")
        require(part.count("*") % 2 == 0 and "**" not in part, "高亮需成对，不能跨段或留空")
        bad = sorted({ch for ch in part if not (IDEOGRAPH.match(ch) or ch in PUNCT or ch == "*" or ch.isspace())})
        require(not bad, f"旁白存在非中文符号 {''.join(bad)}，数字请写出读法")
        visible = part.strip("“”。，、！：；").replace("*", "")
        require(len(visible) <= 21, "字幕超过 21 字，请用 / 分段")


def actor(spec: str):
    fields = spec.removeprefix("-").removesuffix("+").split(".")
    require(1 <= len(fields) <= 4 and all(fields), f"角色格式有误 {spec}")
    who = fields[0]
    require(who in CAST, f"未知角色 {who}")
    pose = fields[1] if len(fields) > 1 else "stand"
    require(pose in POSES, f"未知动作 {pose}")
    if len(fields) >= 3:
        require(fields[2] in MOODS, f"未知表情 {fields[2]}")
    if len(fields) == 4:
        require(fields[3] in PROPS, f"未知手持道具 {fields[3]}")
        require(pose in {"hold", "read", "give", "reach"}, f"动作 {pose} 无法手持道具")
    return who, pose


def options(tokens: list[str]):
    opts = {}
    for token in tokens:
        key, sep, value = token.partition("=")
        require(sep and value and "=" not in value, f"参数需写成 键=值，收到 {token}")
        require(key in KEYS, f"未知参数 {key}")
        require(key not in opts, f"重复参数 {key}")
        if key in OPTIONS:
            require(value in OPTIONS[key].split(), f"{key} 可选 {OPTIONS[key]}")
        elif key == "clock":
            require(re.fullmatch(r"(?:[01]?[0-9]|2[0-3]):[0-5][0-9]", value), "时钟请用 24 小时制，如 16:10")
        elif key in ("gap", "drift"):
            try:
                number = float(value)
            except ValueError:
                raise ValueError(f"{key} 需要数字") from None
            require(math.isfinite(number) and (key != "gap" or number >= 0), f"{key} 数值不合法")
        elif key == "board":
            require(value.isdecimal() and int(value) <= 14, "走廊黑板可放 0 至 14 个叉")
        elif key == "beat":
            require(value in CUES.values(), f"未知剧情动作 {value}，请查 choreography.py 的 _CUES")
        opts[key] = value
    return opts


def scene(place: str, cast: list[str], opts: dict[str, str], text: str):
    require(place in PLACES, f"未知场景 {place}")
    require("lights" not in opts or place == 'campus', "lights 只用于 campus")
    if "memory" in opts:
        require(opts.get('time')=='rain' and len(cast)==1 and cast[0].startswith('me.umbrella'), "memory=rain 需雨中独自打伞的 me")
    if opts.get('cam') in {'wide','close','follow'}:
        require(place not in ('note','room'), '特写道具或全班使用 still/push/pull')
        require(opts['cam'] != 'close' or len(cast)==1, 'close 只拍一人')
        require(opts['cam'] != 'follow' or 'focus' in opts, 'follow 需要 focus 跟随角色')
    if place == "note":
        wrong = opts.keys() - {"kind", "gap", "fx", "cam", "beat", "time", "cut"}
        require(not wrong, f"道具特写不使用参数 {', '.join(sorted(wrong))}")
        words = " ".join(cast)
        if words:
            lines = words.split("~")
            require(all(s.strip() for s in lines), "特写文字有空行")
            require(len(lines) <= 4 and max(map(len, lines)) <= 9, "特写限 4 行，每行 9 字，用 ~ 换行")
        else:
            require(opts.get("kind") in {"umbrella", "flower", "badge", "meal", "cash"}, "请写特写文字")
        return
    require("kind" not in opts, "kind 仅用于 note")
    require("desk" not in opts or place in ("room", "seat"), "desk 仅用于 room 或 seat")
    require("order" not in opts or place == "room", "order 仅用于 room")
    require("side" not in opts or place in ("class", "room", "seat"), "side 仅用于教室")
    require("clock" not in opts or place in ("class", "room", "seat"), "clock 仅用于教室")
    require("board" not in opts or place == "hall", "board 仅用于走廊黑板")
    require("label" not in opts or "focus" in opts, "人物标注 label 需要 focus")
    if place == "room":
        general = cast[0] if cast else "sit"
        require(general in POSES, "room 的第一项请写全班动作，如 room sit")
        order = opts.get("order", DEFAULT_ORDER).split(",")
        require(len(order) == len(set(order)) == 9 and set(order) <= CAST, "order 需要 9 个不同且已知的角色")
        actors = dict.fromkeys(order, general)
        overrides = [actor(spec) for spec in cast[1:]]
        require(len(dict(overrides)) == len(overrides), "同一角色重复覆盖")
        require(dict(overrides).keys() <= actors.keys(), "覆盖的角色不在座位表中")
        actors.update(overrides)
    else:
        limit = 3 if place == "seat" else 5
        require(len(cast) <= limit, f"{place} 最多放 {limit} 人")
        actors = dict(actor(spec) for spec in cast)
        require(len(actors) == len(cast), "同一角色重复出镜，请更换角色名")
    for key in ("focus", "speak"):
        if key in opts:
            require(opts[key] in actors, f"{key} 指向画面外的角色 {opts[key]}")
    if "speak" in opts:
        require(actors[opts["speak"]] != "empty", "空座位无法说话")
    if "pass" in opts:
        pair = opts["pass"].split(":")
        require("beat" not in opts, "pass 已控制交接动作，请去掉 beat")
        require(place != "room" and len(actors) == 2 and len(pair) == 3 and set(pair[:2]) == set(actors)
                and pair[2] in PROPS and "empty" not in actors.values(),
                "pass 需要两位同框人物，格式为 递出者:接收者:道具")
    # Some staged cues index fixed slots, including ones triggered by the text.
    plain = text.replace("*", "").replace("/", "")
    event = opts.get("beat", next((v for k, v in CUES.items() if k in plain), ""))
    slots = {"change_seats": 4, "turn": 3}.get(event)
    if slots and "pass" not in opts:
        require(len(actors) <= slots, f"动作 {event} 最多支持 {slots} 人")


def check(path: Path) -> bool:
    try:
        lines = path.read_text(encoding="utf-8-sig").strip().splitlines()
    except (OSError, UnicodeError) as exc:
        print(f"{path}  {exc}", file=sys.stderr)
        return False
    errors = []
    if not lines or not re.fullmatch(r"[\w·，？！、 ]{1,32}", lines[0].strip()):
        errors.append((1, "首行需单独写 1 至 32 字的片名"))
    shots = chars = 0
    for n, row in enumerate(lines[1:], 2):
        if not row.strip() or row.startswith("#"):
            continue
        shots += 1
        try:
            fields = row.split("|")
            require(len(fields) >= 2 and fields[1].strip(), "缺少 | 或画面字段")
            text = fields[0].strip()
            caption(text)
            place, *cast = fields[1].split()
            opts = options(" ".join(fields[2:]).split())
            if "cut" in opts:
                cut = opts["cut"]
                require(re.fullmatch(r"[a-z][a-z0-9_]{0,31}", cut) and cut in cut_names(path.stem), f"未知专属镜头 {cut}")
            scene(place, cast, opts, text)
            chars += len(IDEOGRAPH.findall(text))
        except ValueError as exc:
            errors.append((n, str(exc)))
    if not shots:
        errors.append((2, "至少需要一个镜头"))
    if errors:
        for line, msg in errors:
            print(f"{path}:{line}  {msg}", file=sys.stderr)
        return False
    print(f"通过  {path.name}  {lines[0]}  {shots} 镜  {chars} 字")
    return True


def main():
    parser = argparse.ArgumentParser(description="离线检查分镜文本，无须安装媒体依赖")
    parser.add_argument("selection", nargs="*", help="默认 all，也可指定 01,03 或文件路径")
    args = parser.parse_args()
    paths = []
    for selector in args.selection or ["all"]:
        if selector == "all":
            paths.extend(sorted(p for p in STORIES.glob("*.txt") if re.fullmatch(r"[0-9]{2,4}", p.stem)))
        elif re.fullmatch(r"[0-9]{2,4}(?:,[0-9]{2,4})*", selector):
            paths.extend(STORIES / f"{ep}.txt" for ep in selector.split(","))
        else:
            paths.append(Path(selector))
    if not paths:
        parser.error("没有找到分镜，请检查 stories/ 下的文件名")
    results = [check(path) for path in dict.fromkeys(paths)]
    return int(not all(results))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
