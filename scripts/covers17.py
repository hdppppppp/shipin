"""Text-free cover illustrations for the eight school event stories."""
from math import cos, sin, pi, tau
from PIL import Image, ImageDraw
from puppets import person
from acts17 import (
    _arm, _body, _bowl, _corrugated, _dot, _hand, _palm, _photographer,
    _piggy, _pot, _spade, _stroke, _violin, _watch,
)

RED = '#b74334'
NAVY = '#33445c'
TEAL = '#306860'
HONEY = '#efb63a'
INK = '#432f2c'
OAT = '#ffeabe'


def _glints(d, x, y, r, start, color=HONEY):
    for j in (-1, 0, 1):
        a = start + j*.44
        _stroke(d, [(x+q*cos(a), y+q*sin(a)) for q in (r, r+(22 if j else 34))],
                color, 7 if j else 9)


def _garden(im, d):
    # Small Qing stands outside the group she is about to photograph.
    person(im, 593, 514, 'red', 1.30, 'stand', 'happy', gaze=-.7)
    person(im, 428, 524, 'me', 1.54, 'wave', 'happy', .17, True, gaze=-.83)
    _pot(d, 591, 550, 1.46, .25)
    _pot(d, 435, 558, 1.38, .64)
    _photographer(im, 194, 557, 1.91, .08)
    _spade(d, 77, 526, 1.32, .16)
    _glints(d, 225, 239, 89, -.25)
    _glints(d, 476, 172, 79, -.83, RED)


def _race(im, d):
    # One medal at the top of the triangle. Two hands on the baton.
    d.polygon([(291, 59), (328, 49), (379, 145), (344, 161)], TEAL)
    d.polygon([(387, 49), (425, 58), (375, 163), (339, 148)], RED)
    for r, fill in ((64, '#a96228'), (59, '#ffdf75'), (51, '#c7802c'), (46, '#f4b33c')):
        _dot(d, 357, 181, r, fill)
    d.arc((321, 145, 393, 217), 188, 275, '#ffeaaa', 6)
    _glints(d, 357, 181, 76, -.34)
    _body(im, 168, 556, 'me', 1.84, .4, 'worry', (1,))
    _body(im, 540, 550, 'mint', 1.63, .25, 'happy', (-1,))
    _arm(d, 'me', 1.84, (224, 261), (277, 327), (339, 318))
    _arm(d, 'mint', 1.63, (489, 292), (446, 336), (366, 372))
    _stroke(d, [(316, 269), (390, 421)], '#76382f', 32)
    _stroke(d, [(316, 265), (390, 417)], '#d24936', 27)
    _stroke(d, [(317, 276), (376, 400)], '#ff9e62', 5)
    for x, y in ((338, 315), (366, 371)):
        _dot(d, x, y, 20, '#efb888', 17)
        _stroke(d, [(x-14, y-6), (x+4, y-14)], '#f7c593', 12)
    for j in range(3):
        _stroke(d, [(302-j*9, 390+j*17), (265-j*16, 405+j*17)], TEAL, 5)


def _painting(im, d):
    # A child's drawing on a school easel, before the jury has a say.
    for x, tip in ((273, 237), (446, 489)):
        _stroke(d, [(x, 83), (tip, 553)], '#84543b', 26)
        _stroke(d, [(x-5, 85), (tip-5, 550)], '#bc8250', 6)
    d.rounded_rectangle((326, 41, 396, 139), 7, '#815135')
    d.polygon([(165, 93), (551, 93), (559, 415), (157, 415)], '#f5d896')
    d.rectangle((173, 103, 543, 285), '#a6cdc1')
    for j in range(8):
        d.line([(184+19*i, 115+21*j+3*sin(i+j)) for i in range(19)], '#bfdacd', 3)
    _dot(d, 489, 151, 31, HONEY)
    for j in range(8):
        a = tau*j/8
        _stroke(d, [(489+r*cos(a), 151+r*sin(a)) for r in (37, 45)], '#dd8943', 4)
    d.polygon([(322, 392), (337, 286), (431, 286), (463, 392)], '#467b93')
    _stroke(d, [(341, 305), (273, 349), (252, 270)], '#467b93', 35)
    _palm(d, 252, 228, .68)
    _stroke(d, [(424, 302), (447, 333), (472, 327)], '#467b93', 26)
    _dot(d, 474, 326, 16, '#e8a470')
    _dot(d, 386, 237, 62, '#eda578', 64)
    d.pieslice((321, 166, 451, 259), 180, 360, INK)
    d.polygon([(326, 204), (334, 238), (356, 205), (360, 219), (406, 202),
               (439, 215), (449, 202)], INK)
    for x in (365, 405):
        _dot(d, x, 239, 5, INK)
    d.arc((364, 239, 409, 277), 13, 167, RED, 5)
    d.rectangle((146, 406, 568, 430), '#875135')
    d.rectangle((145, 399, 569, 411), '#be8451')
    person(im, 126, 565, 'girl', 1.31, 'point', 'surprise', .21, gaze=.93)
    person(im, 586, 561, 'me', 1.49, 'hold', 'worry', .14, prop='pencil', gaze=-1)


def _choir(im, d):
    # Mouths and microphone share the same axis.
    person(im, 136, 542, 'girl', 1.40, 'stand', 'happy', voice=.89, gaze=.51)
    person(im, 568, 542, 'fat', 1.43, 'stand', 'happy', voice=.82, gaze=-.42)
    person(im, 353, 565, 'me', 1.89, 'stand', 'surprise', voice=.98)
    _glints(d, 159, 280, 64, .14)
    _glints(d, 545, 284, 63, 3.12)
    _stroke(d, [(354, 504), (354, 298)], NAVY, 14)
    d.rounded_rectangle((325, 248, 383, 341), 24, '#283d4b')
    d.rounded_rectangle((332, 253, 376, 325), 18, '#819492')
    for j in range(5):
        _stroke(d, [(338, 267+11*j), (370, 267+11*j)], NAVY, 5)
    d.arc((311, 249, 397, 355), 0, 180, NAVY, 7)
    d.rounded_rectangle((53, 463, 658, 576), 10, '#72392d')
    d.rectangle((60, 469, 651, 484), RED)
    for j in range(14):
        x = 64+42*j
        d.rectangle((x, 486, x+39, 556), '#d3ad7f')
        d.rectangle((x, 486, x+39, 549), '#ffeeca')
    for j in (1, 2, 4, 5, 6, 8, 9, 11, 12, 13):
        x = 64+42*j
        d.rounded_rectangle((x-12, 484, x+9, 526), 3, '#322c31')


def _relay(im, d):
    # The runner and the child on his back use the film's piggyback rig.
    _stroke(d, [(71, 118), (188, 131), (302, 124), (472, 87), (640, 77)], TEAL, 4)
    for i, (x, y) in enumerate(((87, 120), (146, 127), (407, 101),
                                (470, 87), (536, 83), (592, 80))):
        d.polygon([(x, y), (x+37, y-2), (x+20, y+39)], (RED, HONEY, TEAL)[i%3])
    _piggy(im, 303, 548, 1.31, .31, 'boy')
    for j in range(3):
        _stroke(d, [(63+j*7, 346+j*26), (129+j*15, 346+j*26)], '#cd7943', 7)
    _body(im, 551, 561, 'me', 1.49, .19, 'happy')
    _arm(d, 'me', 1.49, (501, 323), (459, 375), (506, 393))
    _arm(d, 'me', 1.49, (603, 322), (626, 376), (589, 387))
    for j, (x, y, a) in enumerate(((501, 337, 19), (591, 329, -19), (545, 322, -3))):
        card = Image.new('RGBA', (73, 104))
        p = ImageDraw.Draw(card)
        p.rounded_rectangle((0, 0, 72, 103), 6, '#f8d48d')
        p.rectangle((5, 6, 67, 94), (TEAL, RED, NAVY)[j])
        _dot(p, 36, 41, 24, OAT)
        p.regular_polygon((36, 41, 10), 5, 0, INK)
        for i in range(5):
            b = tau*i/5
            p.line((36+10*cos(b), 41+10*sin(b), 36+23*cos(b), 41+23*sin(b)), INK, 2)
        card = card.rotate(a, Image.Resampling.BICUBIC, expand=True)
        im.alpha_composite(card, (x-card.width//2, y-card.height//2))
    for x in (503, 589):
        _dot(d, x, 380, 16, '#edac75')


def _sound(im, d):
    # A red lamp and a moving needle, between two very different performers.
    violin = Image.new('RGBA', (720, 880))
    _violin(violin, .28, .45)
    violin = violin.resize((626, 765), Image.Resampling.LANCZOS)
    im.alpha_composite(violin, (-139, -164))
    _body(im, 561, 554, 'violet', 1.52, .37, 'happy')
    _arm(d, 'violet', 1.52, (506, 309), (460, 325), (486, 231), False)
    _hand(d, 486, 231, 1.53, -.27, '#e8ad88')
    _arm(d, 'violet', 1.52, (615, 309), (651, 340), (587, 351), False)
    _hand(d, 587, 351, 1.51, -1.45, '#e8ad88')
    d.rounded_rectangle((276, 158, 448, 216), 13, NAVY)
    _dot(d, 362, 131, 54, '#822e2c', 59)
    _dot(d, 362, 127, 45, '#ed5a37', 50)
    _dot(d, 347, 105, 12, '#ffc77b', 17)
    _glints(d, 362, 129, 72, -.43, RED)
    _glints(d, 362, 129, 72, -2.71, RED)
    d.rounded_rectangle((240, 195, 479, 389), 18, NAVY)
    d.rounded_rectangle((248, 201, 470, 379), 14, '#587e76')
    d.rounded_rectangle((258, 213, 460, 343), 9, '#f6d797')
    for j in range(15):
        a = pi*(1.09+.82*j/14)
        _stroke(d, [(359+r*cos(a), 326+r*sin(a)) for r in (77, 92)],
                RED if j>=11 else NAVY, 6)
    _stroke(d, [(359, 325), (415, 246)], RED, 7)
    _dot(d, 359, 324, 11, INK)
    for j in range(7):
        _dot(d, 297+j*21, 360, 5, '#344f53')
    # The front row is cropped at the shoulder, just below the stage.
    d.rounded_rectangle((35,526,684,581),12,'#8d4b35')
    d.rounded_rectangle((28,523,691,543),8,'#cc8d4e')
    for x, c, sleeve, skin in ((188,'#402e38',TEAL,'#edb682'),
                                (528,'#513336','#b74232','#d99671')):
        for side in (-1,1):
            u=x+side*106
            _stroke(d, [(u,461),(u-side*5,525)], skin, 29)
            _stroke(d, [(u-side*4,512),(u-side*15,574),(x+side*53,590)], sleeve, 42)
            _hand(d, u, 461, 1.55, .33*side, skin)
        d.rounded_rectangle((x-81,570,x+81,652),34,sleeve)
        d.rectangle((x-81,612,x+81,652),sleeve)
        _dot(d,x,577,36,skin,25)
        for side in (-1,1):_dot(d,x+side*64,531,14,skin,19)
        _dot(d, x, 514, 73, c, 70)
        _dot(d, x-23, 455, 22, c, 17)
        d.arc((x-46,458,x+46,541),209,282,'#785055',4)
        d.line((x-58,625,x+58,625),'#ffdf92',5)


def _bridge(im, d):
    # The stopwatch and the prize sit on opposite sides of the paper bridge.
    _body(im, 149, 551, 'me', 1.62, .34, 'happy', (1,))
    _arm(d, 'me', 1.62, (200, 294), (234, 339), (248, 267))
    _watch(d, 257, 336, .89, 9)
    _dot(d, 251, 260, 13, '#f0ad76')
    _body(im, 565, 556, 'girl', 1.48, .32, 'shy')
    _arm(d, 'girl', 1.48, (520, 323), (467, 371), (499, 394))
    _arm(d, 'girl', 1.48, (617, 323), (654, 381), (611, 400))
    for j in range(3):
        x, y = 457+j*8, 305+j*11
        d.polygon([(x, y), (x+158, y-21), (x+166, y+80), (x+8, y+100)],
                  ('#a76a3b', '#e2a558', '#b77844')[j])
    d.polygon([(532, 322), (564, 316), (575, 413), (542, 418)], '#f8cb80')
    for x in (486, 622):
        _dot(d, x, 390, 16, '#f3ba91')
    for i in (-1, 1):
        x = 365+i*89
        d.ellipse((x-45, 99, x+45, 203), outline='#b97022', width=18)
        d.ellipse((x-42, 101, x+42, 198), outline=HONEY, width=8)
    _stroke(d, [(365, 168), (365, 260)], '#bb732a', 27)
    d.polygon([(273, 75), (456, 75), (439, 176), (400, 207),
               (365, 216), (325, 204), (294, 176)], '#d1892f')
    d.polygon([(276, 78), (409, 78), (394, 188), (357, 212),
               (324, 202), (298, 173)], HONEY)
    d.polygon([(298, 86), (325, 86), (324, 170), (311, 164)], '#ffdc70')
    d.rounded_rectangle((262, 61, 466, 85), 6, '#f9ca4e')
    d.rectangle((330, 241, 400, 257), HONEY)
    d.rounded_rectangle((308, 254, 421, 277), 6, INK)
    for x in (120, 531):
        d.rectangle((x, 488, x+74, 562), '#865230')
        d.rectangle((x+7, 495, x+63, 559), '#c1874d')
    for j in range(5):
        x = 151+84*j
        _corrugated(d, x, 495, x+42, 426)
        _corrugated(d, x+42, 426, x+84, 495)
    _corrugated(d, 140, 496, 581, 496)
    _corrugated(d, 140, 425, 581, 425)


def _reading(im, d):
    # The microphone points to the open magazine. The bowl is the cover art.
    person(im, 167, 548, 'mom', 1.18, 'clap', 'happy', .27, gaze=.85)
    _body(im, 450, 559, 'me', 1.91, .31, 'worry')
    _arm(d, 'me', 1.91, (390, 255), (307, 328), (304, 395))
    _arm(d, 'me', 1.91, (512, 255), (604, 327), (611, 393))
    d.polygon([(276, 272), (451, 298), (631, 266), (625, 442), (452, 469), (288, 437)], '#7f382c')
    d.polygon([(284, 256), (453, 289), (453, 451), (295, 426)], '#d68d50')
    d.polygon([(624, 248), (452, 289), (452, 451), (618, 426)], TEAL)
    for i in range(3):
        _stroke(d, [(293, 252+i*5), (370, 259+i*5), (451, 279+i*5),
                    (523, 255+i*5), (617, 244+i*5)], OAT, 4)
    _bowl(d, 535, 355, .48, .24, hot=False)
    _stroke(d, [(452, 290), (452, 457)], '#bd5436', 10)
    for x in (296, 621):
        _dot(d, x, 376, 19, '#f0ae7d', 24)
    d.rectangle((222, 456, 636, 562), '#884031')
    d.rectangle((242, 480, 615, 562), '#a9573d')
    d.rounded_rectangle((201, 443, 657, 477), 6, '#b76b45')
    d.rectangle((204, 443, 652, 451), '#d89956')
    _stroke(d, [(268, 442), (263, 255), (342, 206)], NAVY, 13)
    _stroke(d, [(312, 224), (346, 201)], '#252a34', 32)
    _dot(d, 350, 199, 23, NAVY)
    d.arc((330, 177, 371, 219), 195, 273, '#8fa9a6', 5)


_COVERS = (_garden, _race, _painting, _choir, _relay, _sound, _bridge, _reading)


def paint(im, n):
    if not 17 <= n <= 24:
        raise ValueError(n)
    _COVERS[n-17](im, ImageDraw.Draw(im))
