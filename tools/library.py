"""Publish the Wutong Primary narration collection as offline HTML and Markdown.

Run with Python 3.11+, e.g. python tools/library.py -o path/to/collection
"""
import argparse
from dataclasses import dataclass
from html import escape
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
TITLE = "梧桐小学 · 40篇校园寓言"
# Each list gives the first shot of a new paragraph after the opening.
EPISODES = (
    ("同伴压力", [7, 10, 15, 19, 23, 27, 31, 34]),
    ("加时竞赛", [5, 8, 11, 15, 21, 23, 28, 30, 34]),
    ("起点差异", [6, 11, 15, 17, 22, 27, 31, 35]),
    ("救助门槛", [4, 9, 14, 18, 21, 25, 29, 31, 34]),
    ("多数表决", [5, 9, 14, 20, 23, 26, 30, 32]),
    ("道德绑架", [5, 9, 15, 19, 23, 27, 31, 34]),
    ("集体荣誉", [7, 12, 17, 20, 22, 26, 29, 32]),
    ("资历特权", [6, 9, 13, 16, 20, 25, 28, 31, 35, 37]),
)
SECTIONS = ("第一季", "课堂内外", "校园活动", "校园生活", "家校之间")


@dataclass
class Entry:
    n: int
    title: str
    tag: str
    paragraphs: list[str]

    @property
    def count(self):
        return len(re.findall(r"[\u3400-\u9fff]", "".join(self.paragraphs)))

    @property
    def status(self):
        return "已分镜" if self.n <= 8 else "备用稿"

    @property
    def section(self):
        return SECTIONS[(self.n - 1) // 8]


def originals():
    for n, (tag, new_paragraph) in enumerate(EPISODES, 1):
        path = ROOT / "stories" / f"{n:02}.txt"
        title, *shots = path.read_text("utf-8-sig").strip().splitlines()
        paragraphs = []
        shot = 0
        for line in shots:
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            words, delim, _ = line.partition("|")
            if not delim or not words.strip():
                raise ValueError(f"{path.name} 分镜格式错误 {line!r}")
            shot += 1
            if shot == 1 or shot in new_paragraph:
                paragraphs.append("")
            paragraphs[-1] += words.strip().replace("/", "").replace("*", "")
        yield Entry(n, title.strip(), tag, paragraphs)


def drafts():
    for start in range(9, 41, 8):
        path = ROOT / "library" / f"{start:02}-{start + 7:02}.md"
        sections = re.split(r"(?m)^##\s+", path.read_text("utf-8-sig").strip())
        if sections[0] or len(sections) != 9:
            raise ValueError(f"{path.name} 应含 8 篇稿件")
        for n, section in enumerate(sections[1:], start):
            heading, _, text = section.strip().partition("\n")
            match = re.fullmatch(rf"{n:02}\s+([^｜]+)｜([^｜]+)", heading)
            if not match:
                raise ValueError(f"{path.name} 第 {n} 篇标题或编号有误")
            title, tag = (v.strip() for v in match.groups())
            paragraphs = [p.strip().replace("\n", "") for p in re.split(r"\n\s*\n", text.strip())]
            yield Entry(n, title, tag, paragraphs)


def markdown(items):
    lines = [f"# {TITLE}", "前 8 篇已有分镜，后 32 篇为备用旁白稿。字数只统计正文汉字。"]
    for entry in items:
        if entry.n % 8 == 1:
            lines.append(f"## {entry.n:02}–{entry.n + 7:02}　{entry.section}")
        lines += [f"### {entry.n:02}　{entry.title}",
                  f"{entry.status} · {entry.tag} · {entry.count} 字", *entry.paragraphs]
    return "\n\n".join(lines) + "\n"


def card(item):
    sid = f"{item.n:02}"
    paras = "\n".join(f"<p>{escape(p)}</p>" for p in item.paragraphs)
    return f"""<article id="s{sid}" data-status="{item.status}" data-section="{item.section}">
<header>
  <div class="chapter">第 {sid} 话　/　{item.section}</div>
  <h2>{escape(item.title)}</h2>
  <div class="meta">{escape(item.tag)}　·　{item.status}　·　{item.count} 字</div>
</header>
<div class="prose">{paras}</div>
</article>"""


PAGE = r"""<!doctype html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>梧桐小学 · 40篇校园寓言</title>
<style>
:root{--paper:#fffdf6;--ink:#282e28;--ink2:#69695a;--red:#9c432a;--green:#2d584d;--line:#ded8c7;
--serif:Georgia,"Songti SC",STSong,"Noto Serif CJK SC","Source Han Serif SC",SimSun,serif}
*{box-sizing:border-box}
body{margin:0;background:#ece8db;color:var(--ink);font:15px/1.6 system-ui,"Microsoft YaHei",sans-serif}
[hidden]{display:none!important}
button,select,input{font:inherit;color:inherit}
button,select{cursor:pointer}
button{display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:6px 12px;
background:none;border:1px solid var(--line);border-radius:5px}
button:hover,select:hover{border-color:var(--green);color:var(--green)}
button:disabled{cursor:default;opacity:.4}
button svg{width:17px;height:17px}
:focus-visible{outline:3px solid #bf682e;outline-offset:1px}
.book{display:grid;grid-template-columns:322px minmax(0,1fr);width:min(1200px,100%);margin:auto;
background:var(--paper);box-shadow:0 0 44px #55411b11;min-height:100vh}
aside{position:sticky;top:0;height:100vh;height:100dvh;display:flex;flex-direction:column;
background:#f6f3e8;border-right:1px solid var(--line)}
.cover{padding:25px 23px 17px}
.brand{display:flex;align-items:center;gap:13px}
.brand svg{width:46px;flex:none}
h1{font:700 27px/1.15 var(--serif);letter-spacing:.12em;color:var(--green);margin:0 0 4px}
.brand small{color:var(--ink2);font-size:13px;letter-spacing:.09em}
input,select{border:1px solid #d6d1c0;border-radius:5px;background:#fffef8;padding:8px 10px;width:100%}
input{margin-top:22px}
.filters{display:flex;gap:8px;margin-top:9px}
select{font-size:14px;min-width:0}
.summary{display:flex;justify-content:space-between;padding:0 24px 9px;font-size:13px;color:var(--ink2)}
#reset{border:none;color:var(--red);padding:0;text-decoration:underline;text-underline-offset:3px}
nav{overflow-y:auto;overscroll-behavior:contain;padding:0 13px 16px;scrollbar-width:thin;flex:1}
nav a{display:grid;grid-template-columns:34px 1fr;align-items:center;padding:11px 12px;color:inherit;
text-decoration:none;border-bottom:1px solid #e4dfd0;border-left:3px solid transparent}
nav a:hover{background:#eeeadd}
nav a[aria-current]{background:#e3e9dc;border-left-color:var(--green)}
nav b{font:italic 17px Georgia,serif;color:var(--red);grid-row:span 2}
nav strong{font-size:16px;font-weight:600}
nav small{color:var(--ink2);font-size:13px}
main{padding:0 clamp(32px,6vw,84px) 50px;min-width:0}
.toolbar{display:flex;align-items:center;gap:9px;padding:20px 0;border-bottom:1px solid var(--line);font-size:14px}
.toolbar>span{font-family:var(--serif);color:var(--ink2);font-size:16px;letter-spacing:.12em}
#copy{margin-left:auto;background:var(--green);color:white;border-color:var(--green);min-width:106px}
#copy:hover{background:#204438}
#toggle{display:none}
.page{position:relative;max-width:690px;margin:auto}
.drawing{position:absolute;top:36px;right:0;width:26%;pointer-events:none}
header{padding:40px 27% 24px 0}
.chapter{font-size:14px;letter-spacing:.12em;color:var(--red);font-weight:600}
h2{font:700 clamp(30px,3.2vw,42px)/1.35 var(--serif);margin:9px 0;letter-spacing:.05em;text-wrap:balance}
.meta{font-size:14px;color:var(--ink2)}
.prose{font:19px/1.95 var(--serif);text-align:justify;overflow-wrap:anywhere}
.prose p{margin:0 0 .94em}
mark{color:inherit;background:#fce5a5}
footer{border-top:1px solid var(--line);margin-top:32px;padding-top:19px;display:flex;
justify-content:space-between;align-items:center;font-size:14px}
#position{font:italic 16px Georgia,serif;color:var(--ink2)}
#none{padding:55px 0;text-align:center;color:var(--ink2)}
@media(max-width:820px){
  .book{display:flex;flex-direction:column}
  main{padding:0 5.8vw 36px}
  aside{position:static;height:auto;border-right:none;border-bottom:1px solid var(--line)}
  .brand svg{width:35px}
  h1{font-size:22px;margin:0}
  .brand{gap:9px}
  .brand small{font-size:12px}
  .cover{padding:14px 5.8vw}
  #toggle{display:inline-flex;font-size:14px;margin-left:auto}
  aside:not(.open) :is(.filters,.summary,nav,input){display:none}
  nav{flex:none;max-height:45vh;max-height:45dvh}
  .page{max-width:620px}
  .toolbar{padding:12px 0}
  .toolbar>span{font-size:14px}
  .drawing{top:30px}
  header{padding:23px 26% 21px 0}
  .prose{font-size:18px;line-height:1.92}
  .meta{font-size:13px}
  .chapter{font-size:13px}
}
@media(max-width:410px){.drawing{width:21%}header{padding-right:0}h2{padding-right:22%}
.toolbar>span{letter-spacing:0} .filters{gap:5px}}
@media print{aside,.toolbar,footer,.drawing{display:none}.book{display:block;box-shadow:none}main{padding:0}header{padding-top:0}}
</style>
</head>
<body>
<div class="book">
<aside id="side">
  <div class="cover">
    <div class="brand">
      <svg viewBox="0 0 52 60" aria-hidden="true">
        <path fill="#2d584d" d="M2 2H50V36Q48 51 26 58Q4 51 2 36Z"/>
        <path fill="#f3cc7e" d="M26 8L33 21 43 16 40 28 46 29 34 38 27 37 28 48 24 48 25 37 18 38 6 29 12 28 9 16 19 21Z"/>
        <path fill="none" stroke="#2d584d" stroke-width="1.6" d="M26 39V17M15 24L26 34 37 24"/>
      </svg>
      <div><h1>梧桐小学</h1><small>校园寓言　共 40 篇</small></div>
      <button type="button" id="toggle" aria-controls="index" aria-expanded="false">目录与搜索</button>
    </div>
    <input type="search" id="query" placeholder="搜索篇名、标签或正文" aria-label="搜索篇名、标签或正文" autocomplete="off">
    <div class="filters">
      <select id="status" aria-label="按分镜状态筛选">
        <option value="">所有稿件</option><option value="已分镜">已分镜 8</option><option value="备用稿">备用稿 32</option>
      </select>
      <select id="section" aria-label="按分组筛选">
        <option value="">全部分组</option>__GROUPS__
      </select>
    </div>
  </div>
  <div class="summary"><span id="count" role="status"></span><button id="reset" type="button">清除筛选</button></div>
  <nav id="index" aria-label="故事目录"></nav>
</aside>
<main>
  <div class="page">
    <div class="toolbar">
      <span>旁白手册</span>
      <button id="copy" type="button">
        <svg viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="1.7" aria-hidden="true">
          <path d="M7 16H3V3H16V7"/><rect x="8" y="8" width="13" height="13" rx="2"/>
        </svg>
        <span id="result" role="status">复制旁白</span>
      </button>
      <button id="print" type="button">打印</button>
    </div>
    <div id="none" hidden>没有符合条件的故事，请调整关键词或筛选条件。</div>
    <div id="reading">
      <svg class="drawing" viewBox="0 0 200 133" aria-hidden="true">
        <path fill="#f0dbac" d="M12 108Q14 23 93 19Q156 5 183 58L192 108Z"/>
        <path fill="#fffdf6" d="M10 53Q21 39 33 43Q49 19 69 40Q86 37 91 53M122 29Q127 18 143 21Q157 1 172 22Q187 18 193 29"/>
        <path fill="#d69162" d="M25 58H173V111H25Z"/>
        <path fill="#a84b34" d="M18 61L29 47H168L179 61Z"/>
        <path fill="#fbedd2" d="M78 109V43L100 26L122 43V109Z"/>
        <path stroke="#7b4539" stroke-width="5" fill="none" d="M70 48L100 24L130 48"/>
        <circle cx="100" cy="51" r="12" fill="#fffdf6" stroke="#8b5542" stroke-width="2"/>
        <path stroke="#805944" stroke-width="2" fill="none" d="M100 43V51L106 54"/>
        <path fill="#435d56" d="M88 111V85A12 12 0 0 1 112 85V111Z"/>
        <path stroke="#f5dcae" stroke-width="11" stroke-dasharray="10 6" d="M33 73H75M33 93H75M128 73H170M128 93H170"/>
        <path fill="#678775" d="M4 110Q-3 86 15 87Q-1 65 18 62Q30 48 39 69Q49 80 33 87Q51 86 54 110M144 110Q145 89 159 94Q157 73 171 76Q174 48 188 69Q202 75 191 96Q201 102 199 110Z"/>
        <path stroke="#475846" stroke-width="2" fill="none" d="M22 83V111M181 79V111M1 111H199M77 116H123M68 121H132"/>
      </svg>
      __ARTICLES__
      <footer><button id="prev" type="button">← 上一篇</button><span id="position"></span><button id="next" type="button">下一篇 →</button></footer>
    </div>
  </div>
</main>
</div>
<script>
"use strict";
const $=id=>document.getElementById(id);
const menu=$("index"), input=$("query"), side=$("side");
const entries=Array.from(document.querySelectorAll("article"), article=>{
  const title=article.querySelector("h2").textContent;
  const prose=article.querySelector(".prose");
  const body=Array.from(prose.children,p=>p.textContent).join("\n\n");
  const id=article.id.slice(1);
  const link=document.createElement("a");
  link.href="#"+article.id;
  for (const [tag,text] of [["b",id],["strong",title],["small",article.querySelector(".meta").textContent]]) {
    const label=document.createElement(tag);
    label.textContent=text;
    link.append(label);
  }
  menu.append(link);
  const text=(id+" "+title+" "+article.textContent).toLowerCase();
  return {article,body,link,prose,text,title};
});
let visible=entries, active=null, timer;
function expand(open){
  side.classList.toggle("open",open);
  $("toggle").setAttribute("aria-expanded",String(open));
  $("toggle").textContent=open?"收起目录":"目录与搜索";
}
function highlight(entry){
  if (!entry) return;
  const q=input.value.trim();
  const paras=entry.body.split("\n\n");
  Array.from(entry.prose.children).forEach((p,i)=>{
    const parts=q?paras[i].split(q):[paras[i]];
    p.textContent=parts[0];
    for (const rest of parts.slice(1)){
      const m=document.createElement("mark");
      m.textContent=q;
      p.append(m,rest);
    }
  });
}
function show(entry,goTop=true){
  active=entry;
  for (const item of entries){
    item.article.hidden=item!==entry;
    if (item===entry) item.link.setAttribute("aria-current","page");
    else item.link.removeAttribute("aria-current");
  }
  $("reading").hidden=!entry;
  $("none").hidden=!!entry;
  $("copy").disabled=$("print").disabled=!entry;
  $("result").textContent="复制旁白";
  if(!entry) return;
  const i=visible.indexOf(entry);
  $("prev").disabled=!i;
  $("next").disabled=i===visible.length-1;
  $("position").textContent=String(i+1).padStart(2,"0")+" / "+visible.length;
  highlight(entry);
  document.title=entry.title+" · 梧桐小学";
  const href="#"+entry.article.id;
  if(location.hash!==href) {
    try {history.replaceState(null,"",href)} catch {}
  }
  const rect=entry.link.getBoundingClientRect(), parent=menu.getBoundingClientRect();
  if (rect.bottom>parent.bottom) menu.scrollTop+=rect.bottom-parent.bottom;
  else if (rect.top<parent.top) menu.scrollTop+=rect.top-parent.top;
  if (goTop) window.scrollTo(0,0);
}
function filter(){
  const q=input.value.trim().toLowerCase();
  const s=$("status").value, g=$("section").value;
  visible=entries.filter(({article,link,text})=>{
    const match=(!s||s===article.dataset.status)&&(!g||g===article.dataset.section)&&text.includes(q);
    link.hidden=!match;
    return match;
  });
  $("count").textContent=visible.length+" 篇";
  $("reset").hidden=!(q||s||g);
  show(visible.includes(active)?active:visible[0],!side.classList.contains("open"));
}
function move(offset){
  const item=visible[visible.indexOf(active)+offset];
  if (item){expand(false);show(item)}
}
entries.forEach(entry=>entry.link.onclick=event=>{
  event.preventDefault();
  expand(false);
  show(entry);
});
$("toggle").onclick=()=>{expand(!side.classList.contains("open"));show(active,false)};
input.oninput=$("status").onchange=$("section").onchange=filter;
$("reset").onclick=()=>{input.value=$("status").value=$("section").value="";filter()};
$("prev").onclick=()=>move(-1);
$("next").onclick=()=>move(1);
$("print").onclick=()=>window.print();
document.addEventListener("keydown",e=>{
  if (e.altKey||e.ctrlKey||e.metaKey||e.isComposing) return;
  if (e.target===input && e.key==="Enter" && active){input.blur();expand(false);show(active)}
  if (e.target.matches("input,select")) return;
  if (e.key==="ArrowLeft") move(-1);
  if (e.key==="ArrowRight") move(1);
});
$("copy").onclick=async()=>{
  if (!active) return;
  const item=active;
  let ok=false;
  try {await navigator.clipboard.writeText(item.body);ok=true}
  catch{
    if (item!==active) return;
    const selection=window.getSelection(), range=document.createRange();
    range.selectNodeContents(item.prose);
    selection.removeAllRanges();
    selection.addRange(range);
    try {ok=document.execCommand("copy")} catch {}
    if (ok) selection.removeAllRanges();
  }
  if (item!==active) return;
  $("result").textContent=ok?"已复制":"已选中，请手动复制";
  clearTimeout(timer);
  timer=setTimeout(()=>$("result").textContent="复制旁白",2500);
};
active=entries.find(item=>"#"+item.article.id===location.hash)||entries[0];
filter();
</script>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description="导出梧桐小学离线阅读稿库")
    parser.add_argument("-o", "--output", type=Path, required=True, help="保存 HTML 和 Markdown 的文件夹")
    output = parser.parse_args().output
    items = [*originals(), *drafts()]
    for x in items:
        if not x.count or not x.title or not x.tag or not all(x.paragraphs):
            raise ValueError(f"第 {x.n} 篇缺少标题、标签或正文")
    groups = "".join(f"<option>{name}</option>" for name in SECTIONS)
    page = PAGE.replace("__GROUPS__", groups).replace("__ARTICLES__", "\n".join(map(card, items)))
    output.mkdir(parents=True, exist_ok=True)
    for ext, text in [("html", page), ("md", markdown(items))]:
        (output / f"{TITLE}.{ext}").write_text(text, encoding="utf-8")
    print(f"{len(items)} stories, {sum(item.count for item in items)} Chinese characters")


if __name__ == "__main__":
    main()
