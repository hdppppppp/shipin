"""34 · 关系那一栏. The same box on two forms, three sightings of a mended stool."""
from functools import lru_cache
from math import cos, pi, sin
from PIL import Image, ImageDraw
from puppets import CAST, person

CUTS = {
    'two_forms', 'question', 'grandmother', 'holding', 'stool', 'repair',
    'no_box', 'gone', 'van', 'left_stool', 'scissors', 'save', 'portrait',
    'move_down', 'fill', 'answer',
}

RED = '#a43f34'
TEAL = '#366c68'
BLUE = '#294a69'
LINEN = '#ffefce'
SKIN = CAST['me'][0]


def _line(d, pts, color, width):
    w = max(1, round(width))
    d.line(pts, color, w, joint='curve')
    for x, y in pts:
        r = w*.49
        d.ellipse((x-r, y-r, x+r, y+r), color)


def _lay(im, piece, x, y, s=1, roll=0):
    if s != 1:
        size = tuple(round(n*s) for n in piece.size)
        piece = piece.resize(size, Image.Resampling.BICUBIC)
    if roll:
        piece = piece.rotate(roll, Image.Resampling.BICUBIC, expand=True)
    im.alpha_composite(piece, (round(x-piece.width/2), round(y-piece.height/2)))


@lru_cache(maxsize=2)
def _photo():
    # Keep the plum jacket and its little red blossom in the photograph.
    art = Image.new('RGBA', (208, 236), '#99b4ae')
    person(art, 104, 438, 'gran', 1.31, 'stand', 'happy', t=.92, gaze=0)
    return art


@lru_cache(maxsize=4)
def _card(state):
    from acts33 import block, dot, text
    art = Image.new('RGBA', (492, 660))
    d = ImageDraw.Draw(art)
    block(d, 5, 9, 486, 650, '#855437', 28)
    block(d, 0, 0, 486, 650, '#376760', 28)
    block(d, 8, 8, 470, 634, '#7da392', 22)
    block(d, 17, 17, 452, 616, LINEN, 17)
    block(d, 26, 26, 434, 598, '#e5d6ac', 12)
    block(d, 29, 29, 428, 592, '#fff1cd', 10)
    block(d, 185, 37, 116, 16, '#d3b98b', 8)
    block(d, 188, 39, 110, 11, '#725239', 6)
    text(d, 243, 88, '学生放学', 34, TEAL)
    text(d, 243, 148, '接 送 卡', 58, TEAL)
    for x in (60, 382):
        d.line((x, 143, x+44, 143), '#67988a', 3)
        d.line((x, 149, x+44, 149), '#67988a', 1)
    block(d, 129, 191, 228, 256, '#cebc94')
    block(d, 130, 188, 226, 254, '#fffbde')
    art.alpha_composite(_photo(), (139, 197))
    # Photo corners and abrasions distinguish the old card from the new one.
    for x, sx in ((133, 1), (353, -1)):
        for y, sy in ((191, 1), (439, -1)):
            d.polygon([(x, y), (x+26*sx, y), (x, y+26*sy)], '#b79463')
    text(d, 243, 481, '与学生关系', 38, TEAL)
    d.line((85, 593, 401, 593), '#769380', 3)
    if state == 'signed':
        text(d, 198, 550, '奶', 78, BLUE)
        text(d, 287, 547, '奶', 78, BLUE)
    if state != 'new':
        for x, y, dx, dy in ((38, 74, 42, 34), (443, 604, -23, -31),
                             (394, 260, 34, 12), (82, 401, 16, -5)):
            d.line((x, y, x+dx, y+dy), '#dbc49f', 2)
        for j in range(5):
            dot(d, 43+4*j, 592+7*sin(j), 2+j*.6, '#dbc49f')
        for y in (205, 212, 236, 244, 389):
            d.line((5, y, 15, y+5), '#b7bf98', 2)
    return art


def _forms(im, k, t, u):
    from acts33 import block, dot, go, pencil, slip, table, text
    d = table(im)
    if k in ('two_forms', 'question'):
        # Match the two headings exactly, but keep the old answers folded away.
        for i, (name, col) in enumerate((('请 假 条', RED), ('接 送 卡', TEAL))):
            v = go(u, .04+.18*i, .43+.18*i) if k == 'two_forms' else 1
            x = 91+(1-v)*(2*i-1)*647
            y = 307+264*i if k == 'two_forms' else 246+round(289*i)
            if i:
                block(d, x+6, y+7, 538, 238, '#885736', 14)
                block(d, x, y, 538, 238, TEAL, 14)
                block(d, x+9, y+9, 520, 220, LINEN, 9)
            else:
                slip(d, x, y, 538, 238)
            text(d, x+269, y+54, name, 47, col)
            d.line((x+32, y+95, x+505, y+95), col, 2)
            text(d, x+154, y+155, '与学生关系', 40, col)
            d.line((x+284, y+183, x+486, y+183), '#a58d65', 2)
            if k == 'question':
                a = go(u, .12+i*.23, .51+i*.24)
                if a:
                    _line(d, [(x+54+j*20*a, y+190+2*sin(.82*j))
                              for j in range(11)], '#ce7b43', 5)
        return
    slip(d, 67, 171, 588, 674)
    text(d, 360, 260, '请 假 条', 67, RED)
    for y in (319, 325, 434, 577, 738):
        d.line((102, y, 620, y), '#ad805f', 3 if y == 319 else 2)
    for j in range(10):
        dot(d, 82, 233+58*j, 5, '#b58458')
    text(d, 171, 382, '姓名', 37, RED)
    text(d, 321, 381, '小满', 49, BLUE)
    text(d, 487, 382, '三天', 46, BLUE)
    text(d, 225, 508, '与学生关系', 42, RED)
    d.line((351, 435, 351, 577), '#ad805f', 2)
    stroke = go(u, .02, .63) if k == 'grandmother' else 1
    for j in range(2):
        if stroke > .5*j:
            text(d, 432+95*j, 507+6*j, '奶', 77, BLUE)
    for j, words in enumerate(('父母', '祖父母', '外祖父母')):
        x = (126, 259, 433)[j]
        d.rectangle((x, 641, x+24, 665), outline=RED, width=3)
        text(d, x+36+len(words)*17, 653, words, 34, '#795349')
    if k == 'grandmother':
        lift = go(u, .64, 1)
        pencil(d, 408+168*stroke+96*lift, 530+17*sin(34*stroke)-85*lift,
               135, -180, 26, '#d79a34')
    else:
        # The pencil tries each check box, then runs out of paper.
        a, b, c = (go(u, j*.23, j*.23+.18) for j in range(3))
        x = 141+133*a+174*b+162*c
        pencil(d, x, 701-18*(sin(pi*a)+sin(pi*b)+sin(pi*c)), 110, 192, 23, RED)
        if c:
            d.line((115, 537, 115+212*c, 537), RED, 3)


@lru_cache(maxsize=1)
def _bench():
    """Both repairs stay on the stool in the empty courtyard."""
    from acts33 import block, bloom, dot
    art = Image.new('RGBA', (310, 238))
    d = ImageDraw.Draw(art)
    for sign in (-1, 1):
        x = 155+83*sign
        _line(d, [(x, 51), (x+sign*11, 186)], '#6d4230', 25)
    block(d, 53, 121, 209, 21, '#895034', 4)
    block(d, 53, 124, 209, 6, '#bd7b47', 2)
    for sign in (-1, 1):
        x = 155+97*sign
        _line(d, [(x, 69), (x+sign*17, 216)], '#673928', 40)
        _line(d, [(x, 66), (x+sign*17, 214)], '#ac653b', 34)
        _line(d, [(x-9, 79), (x-9+sign*17, 214)], '#c48448', 6)
        _line(d, [(x+10, 92), (x+9+sign*13, 199)], '#935438', 3)
        yy = 149 if sign == 1 else 107
        xx = x+sign*(yy-69)*.115
        d.line([(xx-16, yy-14), (xx+4, yy-9), (xx-2, yy+5),
                (xx+14, yy+15)], '#562b26', 4)
        for j in range(-2, 3):
            _line(d, [(xx-19+j*sign, yy+7*j+6), (xx+19+j*sign, yy+7*j-3)],
                  '#d6b477' if j%2 else '#fce7ad', 6)
        dot(d, xx+11, yy, 6, '#926442')
        dot(d, xx+10, yy-2, 3, '#ffe8ae')
    block(d, 6, 34, 298, 43, '#703728', 14)
    block(d, 7, 28, 295, 39, '#aa4832', 12)
    d.polygon([(7, 40), (29, 1), (281, 1), (302, 40)], '#ce6a43')
    d.line((28, 3, 281, 3), '#f4a466', 4)
    d.line((8, 39, 299, 39), '#df8055', 3)
    for j in range(5):
        x = 21+59*j
        d.line((x, 32-5*j, x+30, 32-5*j), '#b15639', 2)
    bloom(d, 157, 54, 16)
    for x in (56, 254):
        dot(d, x, 54, 5, '#602e28')
        dot(d, x-1, 53, 2, '#f6bd61')
    return art


def _stool(im, x, y, s):
    from acts33 import dot
    dot(ImageDraw.Draw(im), x+6*s, y-7*s, 155*s, '#86563f', 18*s)
    _lay(im, _bench(), x, y-119*s, s)


def _memory(im, k, t, u):
    from acts33 import block, dot, go, place
    d = ImageDraw.Draw(im)
    if k == 'holding':
        # Small enough to take her extended hand at almost exactly hip height.
        a = go(u, 0, .40)
        b = go(u, .35, .66)
        x, y = 260, 810
        place(im, x, y, 1.31, 'gran', t, 'stand', 'happy')
        if u < .36:
            place(im, 622-195*a, y, .98, 'me', t, 'walk', 'happy', True)
        else:
            place(im, 427, y, .98, 'me', t, 'reach', 'happy', True, a=b)
        if b > .82:
            dot(d, 335, 670, 14, CAST['gran'][0], 13)
            dot(d, 341, 667, 9, SKIN)
            _line(d, [(330, 666), (338, 674)], CAST['gran'][0], 7)
        # The same leaf will blow across the empty forecourt.
        _leaf(d, 570-230*u, 236+362*u+21*sin(7*u), 17, 6*u)
    elif k == 'stool':
        _stool(im, 355, 836, 1.38+.13*go(u))
        # A hand traces the two repairs, never covering either binding.
        x = 184+335*go(u, .32, .65)
        y = 706+58*go(u, .25, .72)+44*sin(pi*go(u, .32, .65))
        _line(d, [(x+27, y+245), (x+12, y+84)], SKIN, 75)
        _line(d, [(x+7, y+101), (x, y)], SKIN, 32)
        for i in range(3):
            _line(d, [(x+26+i*21, y+138), (x+24+i*19, y+65+8*i)], SKIN, 28)
        _line(d, [(x+65, y+698), (x+23, y+178)], CAST['me'][2], 105)
        _line(d, [(x-22, y+168), (x+64, y+164)], '#ffe3a0', 17)
    else:
        # Fit a seated torso on the low stool, with both feet free to swing.
        x, y, s = 436, 820, .77
        _stool(im, x, y, s)
        place(im, 194, 821, 1.28, 'gran', t, 'bow', 'happy', a=.7+.27*sin(3*t))
        top = Image.new('RGBA', im.size)
        seat = y-211*s
        person(top, x, seat+97, 'me', 1.09, 'stand', 'shy', t*.36, t=t, gaze=-.78)
        im.alpha_composite(top.crop((x-115, 302, x+115, round(seat+2))), (x-115, 302))
        for i in (-1, 1):
            z = 9*sin(6*t+i*pi/2)
            a, b = x+18*i, seat-3
            e, f = x+23*i+z, seat+81-.09*z*z
            _line(d, [(a, b), (a+4*i, b+29), (e, f)], '#33405b', 24)
            _line(d, [(e, f-13), (e, f)], '#f5e6c7', 18)
            block(d, e-15, f-7, 30, 15, RED, 5)
            block(d, e-15, f+5, 30, 4, '#f3dfbb', 2)



def _leaf(d, x, y, r, a):
    def p(h, w):
        return x+r*(h*cos(a)-w*sin(a)), y+r*(h*sin(a)+w*cos(a))
    d.polygon([p(-1, 0), p(-.43, -.44), p(.23, -.5), p(1, .05),
               p(.14, .45), p(-.45, .32)], '#d49b44')
    d.line([p(-1.31, 0), p(.7, 0)], '#935a37', 2)


def _carton(d, x, y, s):
    from acts33 import block
    block(d, x, y, 140*s, 102*s, '#935e3d', 3)
    block(d, x+2, y, 135*s, 96*s, '#d3a363', 3)
    block(d, x+1, y+7*s, 137*s, 5*s, '#ba824d')
    block(d, x+60*s, y, 22*s, 49*s, '#efd28f')
    block(d, x+13*s, y+58*s, 39*s, 25*s, '#f6deb1')
    for i in range(3):
        d.line((x+19*s, y+(64+5*i)*s, x+(46-i*5)*s, y+(64+5*i)*s), '#977860', 2)


def _van(d):
    from acts33 import block, dot
    dot(d, 634, 669, 204, '#8d7967', 30)
    block(d, 455, 338, 386, 304, '#536264', 26)
    block(d, 463, 330, 380, 299, '#b8cdc3', 25)
    block(d, 475, 347, 231, 243, '#67948c', 10)
    block(d, 484, 355, 214, 225, '#384749', 7)
    block(d, 494, 363, 196, 213, '#493f39')
    _carton(d, 522, 461, .99)
    _carton(d, 562, 378, .85)
    _carton(d, 492, 489, .85)
    block(d, 463, 578, 264, 18, '#e6dbc4')
    block(d, 440, 603, 326, 24, '#404449', 9)
    block(d, 456, 556, 19, 45, '#a24232', 7)
    block(d, 457, 558, 17, 16, '#ec9f52', 4)
    block(d, 520, 631, 101, 30, '#49413f', 7)
    dot(d, 662, 632, 58, '#343438')
    dot(d, 662, 632, 37, '#908e82')
    dot(d, 662, 632, 25, '#dbd2b5')
    dot(d, 662, 632, 11, '#5b6461')
    d.polygon([(468, 368), (400, 284), (631, 284), (708, 366)], '#557975')
    d.polygon([(467, 357), (396, 275), (633, 275), (705, 357)], '#afc3b4')
    d.line((430, 293, 664, 293), '#dae1c9', 6)
    _line(d, [(468, 440), (426, 309)], '#3e5152', 6)


def _courtyard(im, k, t, u):
    from acts33 import dot, go, place
    d = ImageDraw.Draw(im)
    if k == 'gone':
        # Chalk marks, two loose ties and a white petal remain from the canopy.
        for x in (115, 548):
            for y in (606, 801):
                d.ellipse((x-20, y-9, x+20, y+9), outline='#efdfc4', width=3)
                dot(d, x, y, 7, '#867563', 3)
            d.line((x-1, 606, x, 803), '#ded1b7', 2)
        d.line((115, 801, 541, 801), '#dfd1b9', 2)
        for x, y in ((196, 625), (571, 704)):
            _line(d, [(x+i*4, y+7*sin(.4*i+.7*sin(5*t)*i/23))
                      for i in range(24)], '#f5ebd6', 8)
        z = go(u, 0, .32)
        place(im, 58+85*z, 863, 1.04, 'me', t, 'stand', 'worry')
        _leaf(d, 585-305*u, 438+277*u+23*sin(8*u), 19, 7*u)
    elif k == 'van':
        _van(d)
        a, b = go(u, 0, .7), go(u, .60, .91)
        x, y = 107+275*a, 740-32*a
        place(im, x, y, 1.02, 'uncle', t, 'walk' if a < 1 else 'stand', 'shy')
        left, top = x-63+155*b, y-210-40*b+4*sin(11*t)*(1-b)
        if b:
            for i in (-1, 1):
                _line(d, [(x+i*54, y-119), (left+(70+58*i), top+77)],
                      CAST['uncle'][2], 24)
        _carton(d, left, top, 1.08)
        for i in (-1, 1):
            dot(d, left+75+i*73, top+84, 12, CAST['uncle'][0])
        _stool(im, 227, 864, .51)
    else:
        _van(d)
        # Match the repaired seat. No owner enters this held composition.
        _stool(im, 326, 857, 1.10+go(u)*.06)
        _leaf(d, 589-131*go(u), 815+16*sin(5*u), 14, pi*1.35*u)


def _scissors(d, x, y, spread):
    from acts33 import dot
    for sign, metal in ((-1, '#798782'), (1, '#bcc6ba')):
        def p(l, w):
            return x+l*cos(spread)-sign*w*sin(spread), y+sign*(l*sin(spread)+w*cos(spread))
        d.polygon([p(-169, 2), p(-133, -11), p(8, -13), p(80, -7),
                   p(80, 8), p(10, 12), p(-140, 5)], metal)
        d.line((p(-157, 1), p(-4, 4)), '#ecf0de', 3)
        _line(d, [p(33, 0), p(77, 0)], '#344947', 16)
        a, b = p(107, 5)
        d.ellipse((a-51, b-41, a+51, b+41), outline='#294d51', width=16)
        d.ellipse((a-49, b-39, a+47, b+37), outline='#3f7776', width=9)
    dot(d, x, y, 14, '#344544')
    dot(d, x, y, 10, '#eac986')
    d.line((x-5, y+4, x+5, y-4), '#715441', 3)


def _hand(d, x, y, slope=0):
    # The thumb holds the answer under the pad of the finger until the last cut.
    _line(d, [(x-233, y+246), (x-176, y+120), (x-182, y+15)], SKIN, 122)
    _line(d, [(x-164, y+55), (x-116, y+20), (x, y+slope)], '#c1825e', 99)
    _line(d, [(x-164, y+49), (x-116, y+15), (x, y-4+slope)], SKIN, 99)
    from acts33 import block
    block(d, x-46, y-30+slope, 71, 49, '#f8c79d', 20)
    _line(d, [(x-81, y-16), (x-76, y+17)], '#d98f6a', 3)
    _line(d, [(x-229, y+229), (x-531, y+903)], CAST['me'][2], 156)
    _line(d, [(x-287, y+184), (x-163, y+241)], '#ffe1a0', 29)


def _keepsake(im, k, t, u):
    from acts33 import block, go, pencil, table
    d = table(im)
    if k in ('scissors', 'save'):
        # The scissors stop just short of the laminate. Both cuts meet mid-gesture.
        a = go(u, .34, .96) if k == 'scissors' else 1
        b = go(u, .02, .35) if k == 'scissors' else 1
        c = go(u, .28, .78) if k == 'save' else 0
        _lay(im, _card('old'), 236-65*c, 514+84*c, .74+.04*c, 5+5*c)
        _scissors(d, 873-291*a+254*c, 486-4*a-58*c, .52-.28*a+.13*c)
        seize=go(u,.02,.32) if k=='save' else 0
        _hand(d,133-305*(1-b)+140*seize-74*c,659+124*(1-b)+18*seize+100*c,-5)
    elif k in ('portrait', 'move_down'):
        v = go(u, .04, .82) if k == 'move_down' else 0
        push = go(u) if k == 'portrait' else 1
        s = 1.33+.17*push-.31*v
        x, y = 360, 555-240*v
        _lay(im, _card('old'), x, y, s)
        _hand(d, x+65, y+223*s, -6)
    elif k == 'fill':
        # A new card, before the laminate is worn. The teacher's curled fingers
        # obscure the freshly written characters in this brief flashback.
        _lay(im, _card('new'), 360, 444, 1.14)
        v = go(u, .02, .8)
        x, y = 275+174*v, 700+13*sin(49*v)
        _line(d, [(769, 986), (634, 799)], '#f8e2c1', 177)
        _line(d, [(701, 854), (558, 743), (x+58, y+24)], CAST['teacher'][0], 131)
        pencil(d, x, y, 212, -243, 26, TEAL)
        _line(d, [(x+112, y+5), (x+75, y-52)], '#d29570', 59)
        _line(d, [(x+109, y+1), (x+73, y-56)], CAST['teacher'][0], 56)
        block(d, x+49, y-75, 40, 35, '#f7c69f', 14)
    else:
        # Only this shot ever accesses the signed version.
        a = go(t, .02, .51)
        _lay(im, _card('signed'), 360, 482, 1.11)
        _hand(d, 434-306*a, 731+84*a, -7)


def paint(im, shot, t, u):
    k = shot['opts']['cut']
    if k in ('two_forms', 'question', 'grandmother', 'no_box'):
        _forms(im, k, t, u)
    elif k in ('holding', 'stool', 'repair'):
        _memory(im, k, t, u)
    elif k in ('gone', 'van', 'left_stool'):
        _courtyard(im, k, t, u)
    elif k in CUTS:
        _keepsake(im, k, t, u)
    else:
        raise ValueError(k)
