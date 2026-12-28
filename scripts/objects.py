"""Cut-paper tabletop close-ups. Local coordinates use the 720 by 1280 stage."""
from functools import lru_cache
from math import cos, sin, pi, tau, sqrt
import os
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

INK = "#3f3831"
PEN = "#37577a"
RED = "#ab4334"
PAPER = "#f5e8ce"
OX, OY, W, H, AA = 24, 207, 672, 714, 2


@lru_cache(maxsize=64)
def _font(size, print_type):
    kai = [os.getenv("CAMPUS_KAI"), "/usr/share/fonts/truetype/arphic/ukai.ttc",
           "C:/Windows/Fonts/simkai.ttf", "/System/Library/Fonts/STKaiti.ttc"]
    printed = ["/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
               "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "C:/Windows/Fonts/msyhbd.ttc"]
    for f in (printed + kai if print_type else kai + printed):
        if f and Path(f).is_file():
            return ImageFont.truetype(f, size * AA, index=2 if "CJK" in f and f.endswith(".ttc") else 0)
    raise FileNotFoundError("Install fonts-arphic-ukai and fonts-noto-cjk or set CAMPUS_KAI")


def _pt(x, y):
    return round(AA * (x - OX)), round(AA * (y - OY))


def _curve(a, b, c, n=24):
    pts = []
    for k in range(n + 1):
        u = k / n
        pts.append(tuple((1-u)**2*x + 2*u*(1-u)*y + u*u*z for x, y, z in zip(a, b, c)))
    return pts


def _radial(x, y, radius, count, cut=1):
    return [(x + radius * (cut if i % 2 else 1) * sin(i * pi / count),
             y - radius * (cut if i % 2 else 1) * cos(i * pi / count)) for i in range(2 * count)]


class Art:
    def __init__(self):
        self.im = Image.new("RGBA", (W * AA, H * AA))
        self.d = ImageDraw.Draw(self.im)
        self.rng = Random(221)

    def box(self, l, t, r, b, color, radius=0, edge=None, thick=1):
        self.d.rounded_rectangle((*_pt(l, t), *_pt(r, b)), radius=radius * AA,
                                 fill=color, outline=edge, width=round(thick * AA))

    def dot(self, x, y, r, color, ry=None, edge=None, thick=1):
        h = ry if ry is not None else r
        self.d.ellipse((*_pt(x-r, y-h), *_pt(x+r, y+h)), fill=color, outline=edge, width=round(thick*AA))

    def poly(self, pts, color):
        self.d.polygon([_pt(*p) for p in pts], fill=color)

    def line(self, pts, color, width=1):
        self.d.line([_pt(*p) for p in pts], fill=color, width=max(1, round(width*AA)), joint="curve")

    def word(self, x, y, s, size, color=INK, width=406, printed=False, stroke=0.3):
        if not s:
            return
        size = min(size, int(width/max(1, len(s))))
        font = _font(max(10, size), printed)
        l, top, r, b = self.d.textbbox((0, 0), s, font=font)
        u, v = _pt(x, y)
        self.d.text((u-(l+r)/2, v-(top+b)/2), s, fill=color, font=font, stroke_width=round(stroke*AA))

    def finish(self, shadow=True):
        img = self.im.resize((W, H), Image.Resampling.LANCZOS)
        if not shadow:
            return img
        a = img.getchannel("A")
        panel = Image.new("RGBA", img.size)
        for dx, dy, blur, alpha in [(7, 13, 11, 0.32), (3, 5, 3, 0.21)]:
            sh = Image.new("RGBA", img.size, "#351e11")
            sh.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda x: int(x*alpha)))
            panel.alpha_composite(sh, (dx, dy))
        panel.alpha_composite(img)
        return panel


def _fold(p, x, y, sz=32):
    p.poly([(x-sz-4, y-3), (x-sz, y-sz-3), (x, y-sz)], "#c6ad8a")
    p.poly([(x-sz, y), (x-sz, y-sz), (x, y-sz)], "#e5cba1")
    p.line([(x-sz, y), (x, y-sz)], "#fff1d7", 1.8)


def _page(p, left, top, right, bottom, fold=34, lined=False):
    p.poly([(left, top+1.5), (right, top), (right, bottom-fold), (right-fold, bottom),
            (left+2, bottom-1), (left-1, top+92)], PAPER)
    if lined:
        for y in range(top+132, bottom-30, 51):
            p.line([(left+16, y), (right-20, y+1)], "#b6c6bd", 1.2)
        p.line([(left+45, top+12), (left+46, bottom-14)], "#dca7a0", 1.1)
        for y in (top+50, bottom-55):
            p.dot(left+20, y, 7.2, "#ffefd1")
            p.dot(left+20, y-1.4, 6.6, "#987456")
            p.dot(left+20, y-3, 5, "#b2926a")
    _fold(p, right, bottom, fold)


def _flower(p, x, y, r):
    for i in range(7):
        a = i * tau / 7
        dx, dy = r * 0.58 * sin(a), -r * 0.58 * cos(a)
        p.dot(x+dx+1, y+dy+2.5, r*0.43, "#9a3027")
    for i in range(7):
        a = i * tau / 7
        dx, dy = r * 0.58 * sin(a), -r * 0.58 * cos(a)
        p.dot(x+dx, y+dy, r*0.42, "#ca4130" if i % 2 else "#de5039")
        p.line([(x+dx*0.4, y+dy*0.4), (x+dx*1.22, y+dy*1.22)], "#ae3128", max(1, r/30))
    p.dot(x, y+2, r*0.34, "#b03427")
    p.dot(x, y, r*0.30, "#f0b749")
    p.poly(_radial(x, y, r*0.19, 5, 0.48), "#fff0b9")


def _small_note(p, lines):
    h = max(235, 100 + len(lines) * 76)
    l, t, r, b = 111, 557-h/2, 609, 557+h/2
    p.poly([(l, t), (r, t+1), (r-1, b), (l, b-3)], PAPER)
    p.line([(l+3, t+7), (r-5, t+8)], "#fef7e0", 2)
    p.line([(l+12, b-8), (r-15, b-6)], "#d6c3a6", 1.3)
    p.line([(309, t), (317, b-2)], "#dfcbae", 1.7)
    p.line([(311, t), (319, b-2)], "#fcf2dd", 1.4)
    for i, line in enumerate(lines):
        y = 557 + 76 * (i-(len(lines)-1)/2)
        if line == "笨蛋":
            p.word(292, y+3, "笨", 115, "#30251f", stroke=2)
            p.word(427, y-5, "蛋", 112, "#30251f", stroke=2)
        else:
            p.word(360, y, line, 80 if len(lines) == 1 else 61, stroke=0.9)


def _exam(p, lines):
    p.poly([(112, 333), (595, 323), (609, 799), (133, 817)], "#d4bc93")
    p.poly([(113, 322), (605, 334), (591, 812), (113, 805)], "#e6d6b7")
    _page(p, 120, 310, 598, 796)
    p.line([(147, 331), (147, 778)], "#baad96")
    for y in range(344, 765, 12):
        p.line([(141, y), (141, y+5)], "#baad96", 1)
    p.word(371, 368, lines[0], 48, width=390, printed=True)
    p.line([(168, 419), (574, 419)], INK, 1.5)
    p.line([(168, 425), (574, 425)], INK)
    if any("名" in s for s in lines[1:]):
        for y in [494, 525, 686, 717]:
            for x, w in [(185, 133), (334, 89), (446, 100)]:
                p.line([(x, y), (x+w, y)], "#c3b9a6", 2)
        p.word(370, 604, "　".join(lines[1:]), 65, RED, 347, stroke=1.3)
        p.line([(378+190*cos(i*tau/80), 604+70*sin(i*tau/80)-8*cos(i*tau/80))
                for i in range(82)], RED, 2.5)
        p.line([(522, 474), (534, 487), (571, 450)], RED, 4)
    else:
        for i, s in enumerate(lines[1:]):
            if s == "解":
                p.word(218, 574, "解：", 42, PEN, 101)
            else:
                p.word(368, 481 + 71*i, s, 42, INK, 378)
        for y in [626, 684, 742]:
            p.line([(182, y), (562, y)], "#d3c7ad", 1.5)
        if lines[0] == "数学练习":
            p.line([(266, 544), (266, 590), (480, 590), (480, 544), (266, 544)], "#766b5a", 2)
            p.box(268, 546, 334, 588, "#acc0bb")
            for x in (337, 409):
                p.line([(x, 544), (x, 590)], "#766b5a", 2)


def _blackboard(p, lines):
    p.box(90, 372, 630, 769, "#6a4229", 5)
    p.box(90, 358, 630, 759, "#b17b47", 4)
    p.box(100, 368, 620, 747, "#e0b379", 2)
    p.box(107, 375, 614, 745, "#593e29")
    p.box(113, 383, 610, 741, "#2c4840")
    for i in range(125):
        x, y = p.rng.randrange(120, 542), p.rng.randrange(391, 730)
        p.line([(x, y), (x+p.rng.randrange(4, 65), y+p.rng.randint(-3, 4))], "#314e45", 1.7)
    for i, s in enumerate(lines):
        y = 554 + (i-(len(lines)-1)/2) * 90
        if s and s.strip("×") == "":
            step = min(62, 420/len(s))
            for j in range(len(s)):
                x = 360+(j-(len(s)-1)/2)*step
                r = min(29, 0.32*step) + p.rng.randint(-2, 2)
                p.line([(x-r+2, y-r-2), (x+r-3, y+r)], "#f18e72", 6)
                p.line([(x+r, y-r), (x-r, y+r+2)], "#f3a288", 5)
        else:
            col = "#f6d17c" if i > 0 and i == len(lines)-1 else "#f5eed8"
            p.word(360, y, s, 72 if len(lines) == 1 else 57, col, 444,
                   printed=any(c in s for c in "＋．"), stroke=0.8)
            if i == 0 and len(lines) > 1:
                p.line([(239, y+40), (481, y+39)], "#c5ccb4", 1.7)
    p.box(171, 731, 221, 740, "#e9bd7e", 3)
    p.box(216, 728, 292, 740, "#ece9d6", 3)
    p.box(476, 716, 572, 741, "#61615a", 2)
    p.box(473, 708, 574, 726, "#c18a54", 3)


def _listing(p, lines, pen):
    _page(p, 114, 321, 606, 804, lined=True)
    arithmetic = any("＋" in text for text in lines)
    if arithmetic:
        p.word(367, 526, lines[0], 57, PEN, 403, True)
        return
    repeated = len(set(lines)) == 1 and len(lines) > 1
    if repeated:
        for i, s in enumerate(lines):
            p.word(363+(i*5), 420+i*102, s, 54, ["#536476", "#687788", "#9f9b8e"][min(i, 2)], 389)
        p.poly([(449, 676), (544, 663), (557, 710), (458, 724)], "#c6ad92")
        p.poly([(448, 668), (540, 655), (554, 706), (457, 719)], "#e2ac9f")
        p.poly([(448, 668), (481, 663), (490, 713), (457, 719)], "#f6efdc")
        for _ in range(14):
            x, y = p.rng.uniform(358, 442), p.rng.uniform(673, 722)
            p.line([(x, y), (x+2, y+4)], "#b8a390", 2.5)
        return
    title = lines[0]
    if not (pen and len(lines) == 1):
        p.word(371, 390, title, 49, INK, 405, printed=len(title) > 3)
        p.line([(178, 434), (567, 434)], "#aa6351", 2.6)
        p.line([(178, 440), (568, 440)], "#aa6351", 1)
    if "光荣榜" in title:
        for k in range(5):
            _flower(p, 213+78*k, 699, 32)
    if "值日" in title:
        p.line([(248, 610), (464, 609)], RED, 3)
    isrule = title == "放学新规定"
    for i, line in enumerate(lines[1:-1] if pen else lines[1:]):
        top = 516 if isrule or len(lines) != 2 else 573
        p.word(370, top+102*i, line, 53, RED if isrule and i else PEN, 405, stroke=0.6)
    if title == "请假条":
        p.dot(497, 695, 46, None, edge="#bd6957", thick=2.3)
        p.dot(497, 695, 40, None, edge="#bd6957", thick=1)
        p.word(497, 695, "已阅", 29, "#b55c4d", 70)
    if pen:
        s = lines[-1]
        y = 621 if len(lines) <= 3 else 719
        size = min(73, int(387/max(len(s), 1)))
        left = 370-len(s)*size/2
        p.line([(left-16, y+size*0.58), (740-left+16, y+size*0.58)], "#a28b71", 1.6)
        writing = Art()
        for j, c in enumerate(s):
            writing.word(left+(j+0.5)*size, y+(-1, 1, 0)[j%3], c, size-2,
                         RED if isrule else PEN, size, stroke=1)
        return writing.finish(False), left, y, size, len(s)


def _ballot(p, lines):
    is_ticket = "游乐园" in lines[0]
    if is_ticket:
        p.box(92, 425, 628, 696, "#f4d79d", 8)
        p.box(102, 435, 617, 686, None, 7, "#af5041", 3)
        p.box(109, 442, 610, 679, None, 5, "#af5041")
        for y in range(439, 686, 14):
            p.line([(485, y), (485, y+6)], "#a66447", 2.5)
        for y in (424, 697):
            p.dot(485, y, 14, (0, 0, 0, 0))
        p.dot(296, 515, 57, None, edge="#527877", thick=3)
        p.line([(260, 572), (296, 513), (332, 572)], "#527877", 4)
        for i in range(8):
            x, y = 296+57*cos(tau*i/8), 515+57*sin(tau*i/8)
            p.line([(296, 515), (x, y)], "#527877", 1.6)
            p.box(x-8, y-4, x+8, y+9, "#bc5041" if i % 2 else "#c39141", 4)
        p.dot(296, 515, 9, "#ba5947")
        p.word(296, 625, lines[0], 60, RED, 320, True)
        for i, c in enumerate("".join(lines[1:])):
            p.word(549, 480+i*39, c, 34, "#824333")
        return
    t, b = 367, 745
    p.poly([(103, t), (619, t+1), (616, b), (105, b-3)], "#f4e2c0")
    p.box(119, t+13, 601, b-16, None, 3, "#a05743", 2)
    p.box(125, t+19, 595, b-22, None, 2, "#bf8868")
    for x in range(146, 582, 13):
        p.line([(x, 487), (x+6, 487)], "#bf8868", 1.8)
    header = len(lines) >= 3 or len(lines) == 2 and not lines[0].endswith("票")
    p.word(360, 436, lines[0] if header else "表决结果", 48, "#934733", 405, True)
    options = lines[1:] if header else lines
    for i, line in enumerate(options):
        y = 594 + (i-(len(options)-1)/2)*74
        if "票" in line:
            p.box(160, y-17, 195, y+18, None, 2, "#74654c", 2)
            if i == 0 and "零票" not in line:
                p.line([(162, y), (173, y+12), (203, y-23)], RED, 4.3)
            p.word(388, y, line, 48, PEN, 349, stroke=0.7)
        else:
            p.word(360, y, line, 56, PEN, 408, stroke=0.6)


def _cash(p, lines):
    p.box(93, 416, 627, 694, "#bed2ab", 5)
    p.box(105, 429, 615, 681, None, 2, "#466b53", 3)
    p.box(112, 435, 608, 674, None, 2, "#76956d", 1.6)
    for i in range(17):
        p.line([(132+k*3, 463+i*12+6*sin(k*0.26+i*0.55)) for k in range(153)], "#98b187", 1.1)
    for x in (129, 591):
        for y in (451, 658):
            p.poly(_radial(x, y, 18, 8, 0.59), "#658858")
            p.dot(x, y, 7, "#cdddAF")
    p.dot(254, 555, 97, "#547d61")
    p.dot(254, 555, 90, "#dfe3ba")
    p.dot(254, 555, 83, None, edge="#86a372", thick=1.5)
    leaf = [(254, 481), (268, 510), (279, 506), (273, 533), (313, 514), (306, 536),
            (321, 537), (307, 553), (321, 561), (287, 574), (304, 594), (270, 591),
            (254, 585), (230, 596), (208, 595), (220, 575), (189, 562), (203, 554),
            (189, 536), (204, 537), (195, 515), (236, 534), (229, 505), (241, 510)]
    p.poly(leaf, "#618451")
    p.line([(254, 503), (254, 582), (242, 616)], "#a9bb80", 3)
    for x, y in [(208, 530), (212, 572), (301, 530), (298, 572)]:
        p.line([(254, 573), (x, y)], "#a9bb80", 2)
    p.box(366, 494, 558, 604, "#d5dfb4", 9)
    p.word(462, 549, "".join(lines), 72, "#2f5747", 174, True)


def _award(p, lines, badge):
    if not badge:
        _page(p, 138, 339, 582, 774, fold=25)
        p.word(360, 413, "".join(lines), 51, RED, 365, True)
        p.line([(193, 464), (528, 464)], "#c48d65", 1.7)
        for s in (-1, 1):
            p.poly([(360+s*18, 581), (360+s*69, 563), (360+s*120, 730),
                    (360+s*81, 712), (360+s*55, 744)], "#ac3530")
        _flower(p, 360, 583, 104)
        return
    for s in (-1, 1):
        p.poly([(360+s*14, 579), (360+s*110, 550), (360+s*157, 807),
                (360+s*89, 766), (360+s*52, 820)], "#9b352d")
        p.line([(360+s*91, 616), (360+s*140, 777)], "#df9a58", 4)
    p.poly(_radial(360, 528, 187, 24, 0.92), "#9b6025")
    p.poly(_radial(360, 521, 185, 24, 0.93), "#efbd55")
    p.dot(360, 521, 163, "#ad6b27")
    p.dot(360, 518, 158, "#ffdd81")
    p.dot(360, 520, 148, "#dda044")
    p.dot(360, 519, 139, "#f7cf6b")
    p.dot(360, 518, 131, None, edge="#bc8032", thick=1.6)
    p.poly(_radial(360, 451, 43, 5, 0.50), "#b46b27")
    p.poly(_radial(360, 446, 41, 5, 0.50), "#c34930")
    for s in (-1, 1):
        for i in range(5):
            x, y = 360+s*(14+17*i), 623-2*i*i
            p.line([(x, y), (x+s*19, y-4*i-2)], "#a26a2a", 2.7)
            p.poly([(x, y), (x+s*5, y-18), (x+s*12, y-12), (x+s*10, y-5)], "#af702d")
    p.word(360, 539, "".join(lines), 58, "#884020", 240, True)


def _meal(p, lines):
    p.box(236, 315, 484, 389, PAPER, 2)
    p.word(360, 350, " ".join(lines), 41, INK, 223)
    if any(token in "".join(lines) for token in ("早餐", "馒头")):
        p.dot(360, 609, 214, "#697e77", 188)
        p.dot(360, 598, 213, "#deded0", 184)
        p.dot(360, 598, 197, "#f3edda", 170, "#648987", 4)
        p.dot(360, 598, 161, "#cfccb7", 139)
        p.dot(360, 601, 156, "#e7e1cf", 136)
        p.dot(352, 644, 122, "#bfa882", 42)
        rind = [(251, 640), (245, 609), (257, 557), (283, 530), (318, 512), (376, 505),
                (403, 514), (416, 543), (395, 555), (406, 569), (392, 587), (398, 611),
                (419, 626), (410, 660), (377, 673), (309, 670), (267, 658)]
        p.poly(rind, "#d4b37d")
        p.poly([(x, y-9) for x, y in rind], "#ffedc7")
        p.poly([(392, 507), (408, 535), (385, 547), (397, 568), (374, 583), (402, 625),
                (398, 650), (362, 650), (363, 614), (351, 570), (374, 521)], "#ecd29e")
        for _ in range(24):
            p.dot(p.rng.randint(364, 391), p.rng.randint(531, 644), p.rng.uniform(0.8, 3.2), "#d4b98d")
        for x, y, r in [(429, 631, 9), (459, 621, 4), (438, 591, 5), (404, 687, 7), (471, 588, 2)]:
            p.poly(_radial(x, y, r, 3, 0.68), "#cfaa7e")
        return
    p.box(102, 423, 618, 795, "#718482", 39)
    p.box(102, 413, 618, 784, "#ccd0bf", 39, "#e5e4d7", 5)
    for bounds in [(127, 438, 344, 760), (364, 438, 593, 580), (364, 599, 593, 760)]:
        x, y, r, b = bounds
        p.box(x, y, r, b, "#9caea5", 28)
        p.box(x+3, y+7, r-2, b-1, "#b8beb0", 26)
    p.dot(235, 595, 94, "#f6edce", 132)
    for _ in range(148):
        a, r = p.rng.random()*tau, sqrt(p.rng.random())
        x, y = 235+89*r*cos(a), 594+123*r*sin(a)
        p.line([(x-3, y), (x+3, y+p.rng.randint(-4, 4))], p.rng.choice(["#fff7df", "#dfccad"]), 3)
    for _ in range(42):
        x, y = p.rng.randint(395, 564), p.rng.randint(466, 555)
        p.dot(x, y, p.rng.randint(10, 18), p.rng.choice(["#618242", "#91a14c", "#476945"]), 12)
    for x, y in [(411, 533), (461, 491), (538, 524), (561, 468), (482, 550), (393, 474)]:
        p.poly(_radial(x, y, 16, 4, 0.77), "#dd733c")
    for _ in range(24):
        x, y = p.rng.randint(398, 554), p.rng.randint(629, 728)
        p.box(x-19, y-13, x+20, y+11, p.rng.choice(["#dfa14c", "#c35132", "#efbd55"]), 7)
    p.line([(294, 638), (369, 572)], "#a06536", 25)
    p.line([(298, 633), (373, 568)], "#fff0c9", 19)
    p.dot(369, 558, 14, "#fff0c9")
    p.dot(384, 573, 15, "#fff0c9")
    p.poly([(207, 620), (332, 581), (355, 611), (279, 709)], "#a3532d")
    p.dot(249, 664, 67, "#994526", 62)
    p.dot(248, 651, 64, "#c96f33", 55)
    p.poly([(230, 598), (333, 581), (345, 598), (283, 654)], "#ca7337")
    p.line(_curve((204, 650), (202, 617), (251, 610)), "#ec9e50", 7)


def _umbrella(p, lines):
    p.line([(360, 323), (360, 749)], "#473e39", 13)
    p.line([(363, 596), (363, 737)], "#dbcaac", 4)
    p.line([(360, 728), (360, 752)] + [(317+43*cos(a*pi/32), 752+43*sin(a*pi/32))
            for a in range(33)] + [(274, 718)], "#365271", 20)
    p.dot(274, 718, 10, "#365271")
    p.dot(360, 322, 9, "#423a36")
    points = [94, 204, 360, 516, 626]
    controls = [121, 223, 360, 497, 599]
    for i, color in enumerate(("#2e608e", "#4388bc", "#539bce", "#356d9f")):
        a, b = points[i:i+2]
        edge = _curve((360, 340), (controls[i], 344), (a, 593), 40)
        scallop = _curve((a, 593), ((a+b)/2, 530), (b, 593))
        right = _curve((b, 593), (controls[i+1], 344), (360, 340), 40)
        p.poly(edge+scallop+right, color)
        p.line(edge, "#2b5683", 2.6)
        p.line(scallop, "#244f77", 5)
    p.line(right, "#2b5683", 3)
    for x in points:
        p.dot(x, 595, 6, "#473935")
    p.line(_curve((230, 476), (246, 417), (315, 374)), "#8cb9d6", 6)
    for x, y in [(165, 523), (269, 482), (476, 519), (539, 474), (319, 534)]:
        p.dot(x, y, 5, "#b2d8e9", 8)
        p.dot(x-1, y-3, 1.8, "#f8f6de")
    if any(lines):
        p.word(360, 496, "".join(lines), 48, "#fff3d9", 333)


@lru_cache(maxsize=24)
def _still(text, kind):
    p = Art()
    lines = text.split("~")
    signature = None
    if kind == "exam":
        _exam(p, lines)
    elif kind in ("list", "sign"):
        signature = _listing(p, lines, kind == "sign")
    elif kind == "black":
        _blackboard(p, lines)
    elif kind == "vote":
        _ballot(p, lines)
    elif kind == "cash":
        _cash(p, lines)
    elif kind in ("flower", "badge"):
        _award(p, lines, kind == "badge")
    elif kind == "meal":
        _meal(p, lines)
    elif kind == "umbrella":
        _umbrella(p, lines)
    else:
        _small_note(p, lines)
    return p.finish(), signature


def _handwrite(im, signature, t):
    ink, start, y, size, n = signature
    # Write each character in two passes and lift the tip between characters.
    value = min(1.0, max(0.0, (t-0.10)/0.64)) * n
    if value >= n:
        im.alpha_composite(ink, (OX, OY))
        return
    if value <= 0:
        return
    i = int(value)
    f = value - i
    x = start + i * size
    l = round(x - OX)
    if i:
        im.alpha_composite(ink.crop((0, 0, l, H)), (OX, OY))
    # Reserve time for the return arc between strokes. The tip travels
    # back across the character while the visible ink stays put.
    def smooth(v):
        v=max(0,min(1,v))
        return v*v*(3-2*v)
    split=.5
    span=.34
    # Reveal an upper stroke group, then a lower group.
    for part in range(2):
        fill = smooth((f-split*part)/span)
        right = round(x + fill * size - OX)
        a = round(y - OY) + (-size if part == 0 else 0)
        b = round(y - OY) + (0 if part == 0 else size)
        if l < right:
            im.alpha_composite(ink.crop((l, a, right, b)), (l+OX, a+OY))
    part=int(f>=split)
    k=f-part*split
    lift=smooth((k-span)/(split-span))
    tipx=x+size*(smooth(k/span)-(1-part)*lift)
    tipy=y+size*((2*part-1)*(.22-.44*lift)-.18*sin(pi*lift))+4*sin(tau*4*f)
    pen = Image.new("RGBA", (137, 153))
    d = ImageDraw.Draw(pen)
    d.polygon([(5, 5), (42, 27), (128, 136), (111, 150), (23, 48)], "#4e36214a")
    d.polygon([(0, 0), (38, 22), (130, 129), (110, 145), (18, 36)], "#f2c38b")
    d.polygon([(0, 0), (12, 7), (6, 12)], "#36373c")
    d.polygon([(18, 36), (38, 22), (124, 119), (103, 137)], "#d99426")
    d.polygon([(18, 36), (25, 31), (110, 130), (103, 137)], "#a06020")
    d.line([(34, 26), (112, 116)], "#ffdc68", 3)
    d.polygon([(103, 137), (124, 119), (130, 127), (110, 145)], "#59686c")
    im.alpha_composite(pen, (round(tipx), round(tipy)))


def insert(im, text, kind, progress):
    """Paint a close-up in place. The caller controls camera and paper grain."""
    picture, signature = _still(text or "", kind or "note")
    im.alpha_composite(picture, (OX, OY))
    if signature:
        _handwrite(im, signature, progress)
    elif kind == "badge" and 0.19 < progress < 0.51:
        # A short reflection follows the upper rim, leaving the letters clear.
        v = (progress-0.19)/0.32
        a = -pi * (0.87 - v*0.22)
        x, y = 360+151*cos(a), 519+151*sin(a)
        r = 21*sin(pi*v)
        ImageDraw.Draw(im).polygon(_radial(x, y, r, 4, 0.17), fill="#fff3bb")
    elif kind == "umbrella":
        # Two drops gather at the tips before falling free.
        d = ImageDraw.Draw(im)
        for x, delay in [(204, 0.12), (516, 0.49)]:
            v = (progress-delay) / 0.35
            if not 0 < v < 1:
                continue
            fall = max(0, (v-0.44)/0.56)
            y = 601+198*fall**2
            r = 6*min(1, v*3, (1-v)*12)
            d.ellipse((x-r, y-r, x+r, y+r*1.5), fill="#a3cbda")
            d.polygon([(x-r, y), (x, y-r*1.9), (x+r, y)], fill="#a3cbda")
