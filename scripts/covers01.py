"""Eight cutouts for the lower half of the first Wutong covers."""
from math import cos, sin, tau
from PIL import ImageDraw
from puppets import person, chair, desk

INK = '#393032'
NAVY = '#324a61'
SEA = '#30655e'
JADE = '#6e9984'
CLAY = '#b74735'
HONEY = '#eeb448'
OAT = '#ffefca'
WATER = '#5592a8'


def oval(d, x, y, r, c, h=None):
    h = r if h is None else h
    d.ellipse((x-r, y-h, x+r, y+h), c)


def box(d, x, y, w, h, c, radius=0):
    d.rounded_rectangle((x, y, x+w, y+h), radius, c)


def line(d, coords, c, w):
    d.line(coords, c, w, joint='curve')
    for x, y in coords:
        oval(d, x, y, w*.45, c)


def shadow(d, x, y, w, h=11):
    oval(d, x+4, y+3, w, '#87533c46', h)


def pupil(im, x, y, s, who, pose, mood, prop='paper', flip=False, look=None):
    shadow(ImageDraw.Draw(im), x, y, s*85)
    chair(im, x, y, s)
    person(im, x, y, who, s, pose, mood, .18, flip, t=.48, gaze=look, seated=True)
    desk(im, x, y, s, prop)


def flower(d, x, y, r):
    for i in range(6):
        a = tau*i/6-tau/4
        oval(d, x+.61*r*cos(a), y+.61*r*sin(a)+4, r*.47, '#8d3027')
    for i in range(6):
        a = tau*i/6-tau/4
        oval(d, x+.61*r*cos(a), y+.61*r*sin(a), r*.45,
             '#ca4134' if i % 2 else '#e0553d')
    oval(d, x, y, r*.43, '#ab3629')
    oval(d, x, y-2, r*.36, HONEY)
    oval(d, x-r*.1, y-r*.18, r*.13, OAT)


def hands(im, d):
    # The two rows of arms all point up except for a single pair of hands.
    for i, who in enumerate(('violet', 'boy', 'red')):
        x = (151, 355, 566)[i]
        pupil(im, x, 349, 1.06, who, 'raise', 'neutral', 'book', i == 0,
              .82 if i == 0 else -.82)
    pupil(im, 136, 509, 1.12, 'me', 'raise', 'neutral', 'paper', True, .89)
    pupil(im, 582, 509, 1.12, 'girl', 'raise', 'neutral', 'paper', False, -.91)
    pupil(im, 358, 563, 1.54, 'fat', 'sit', 'worry', 'none', False, -.48)
    for x, direction in ((71, -1), (631, 1)):
        for i in range(3):
            y = 89+i*19
            line(d, [(x+direction*12, y), (x+direction*26, y-13+12*i)], HONEY, 5)


def overtime(im, d):
    # The prize replaces a clock pendulum.
    x, y = 358, 198
    oval(d, x+5, y+9, 163, '#85563c')
    oval(d, x, y, 163, SEA)
    oval(d, x, y, 151, JADE)
    oval(d, x, y, 144, OAT)
    for i in range(60):
        a = tau*i/60
        r = 115 if i % 5 == 0 else 130
        line(d, [(x+r*cos(a), y+r*sin(a)), (x+138*cos(a), y+138*sin(a))],
             NAVY if i % 5 == 0 else '#b69666', 6 if i % 5 == 0 else 2)
    line(d, [(x+12, y-7), (x-71, y+42)], NAVY, 14)
    line(d, [(x+3, y+12), (x-10, y-110)], NAVY, 9)
    line(d, [(x-25, y+10), (x+105, y-42)], CLAY, 4)
    oval(d, x, y, 14, CLAY)
    oval(d, x, y, 6, HONEY)
    pupil(im, 189, 553, 1.62, 'boy', 'write', 'shut', 'paper')
    pupil(im, 530, 553, 1.62, 'me', 'sit', 'left', 'book', False, -.95)
    line(d, [(x, 355), (x, 418)], '#aa6b40', 9)
    flower(d, x, 429, 57)
    for xx in (96, 617):
        direct = 1 if xx < 360 else -1
        for i in range(3):
            line(d, [(xx+direct*17*i, 64+12*i),
                     (xx+direct*(i*17+10), 88+12*i)], '#c88943', 5)


def last_row(im, d):
    # Three progressively smaller desks retreat into the unlit corner.
    d.polygon([(165, 123), (249, 123), (382, 538), (43, 538)], '#f7c35265')
    for x, y, lit in ((208, 102, True), (560, 79, False)):
        box(d, x-4, 31, 8, y-31, NAVY)
        box(d, x-19, y-16, 38, 29, NAVY, 6)
        oval(d, x, y+34, 24, '#fff4b0' if lit else '#807e71')
        d.polygon([(x-35, y), (x+35, y), (x+82, y+41), (x-82, y+41)],
                  SEA if lit else '#526476')
        box(d, x-84, y+37, 168, 10, '#31524d', 5)
    for i in (-1, 0, 1):
        line(d, [(208+i*33, 171), (208+i*42, 187)], HONEY, 5)
    line(d, [(492, 167), (503, 149), (514, 163), (523, 143)], '#6f7a80', 4)
    pupil(im, 554, 383, .94, 'boy', 'sit', 'sad', 'paper', False, -.78)
    pupil(im, 416, 462, 1.20, 'girl', 'write', 'neutral', 'stack')
    pupil(im, 195, 564, 1.69, 'me', 'write', 'happy', 'paper')


def lunch(im, d):
    # The same microphone as the film, opposite an untouched hot meal.
    shadow(d, 205, 558, 117)
    person(im, 205, 558, 'girl', 1.88, 'hold', 'shy', .19, prop='mic', t=.51, gaze=.8)
    for i in range(3):
        x, y = 320+30*i, 231-i*10
        line(d, [(x, y), (x+13, y-17-i*7)], CLAY, 6)
    for j in range(3):
        x = 444+55*j
        line(d, [(x+10*sin(i*.42+j), 265-6*i-j*5)
                 for i in range(17+4*j)], '#b97942', 5)
    shadow(d, 505, 517, 161, 25)
    box(d, 348, 320, 317, 193, '#385e60', 23)
    box(d, 346, 309, 316, 188, '#8ab4a5', 23)
    box(d, 356, 318, 296, 167, '#bfd0b5', 19)
    box(d, 364, 326, 162, 150, SEA, 16)
    box(d, 535, 326, 109, 68, SEA, 12)
    box(d, 535, 402, 109, 74, SEA, 12)
    for j in range(4):
        for i in range(4):
            oval(d, 393+i*35+5*sin(i+j), 355+j*31+5*sin(i*3+j), 22,
                 '#fff6d9' if (i+j) % 2 else '#f6e4bf')
    for j in range(33):
        x, y = 385+((j*71) % 118), 344+((j*17) % 116)
        line(d, [(x, y), (x+6, y-3)], '#e2cba2', 3)
    for i in range(8):
        x, y = 553+i%4*23, 346+i//4*26
        oval(d, x, y, 16, '#83a05b' if i % 3 else '#acbd70')
        oval(d, x+2, y-5, 9, '#587947')
        oval(d, x-2, y+89, 14, HONEY if i % 2 else '#cc5f37')
    line(d, [(550, 444), (607, 425)], OAT, 11)
    oval(d, 553, 442, 7, OAT)
    oval(d, 552, 452, 7, OAT)
    oval(d, 600, 435, 34, '#924826', 28)
    oval(d, 596, 429, 33, '#bd642e', 25)
    oval(d, 605, 422, 18, '#eb9950', 9)
    for y in (527, 540):
        line(d, [(381, y+12), (632, y)], '#773f2f', 7)
        line(d, [(559, y+3), (630, y)], CLAY, 8)


def fan(d, x, y):
    oval(d, x+5, y+8, 108, '#274b4d')
    oval(d, x, y, 108, SEA)
    oval(d, x, y, 98, '#c5d6b9')
    for j in range(4):
        a = j*tau/4-.61
        def p(h, w):
            return x+h*cos(a)-w*sin(a), y+h*sin(a)+w*cos(a)
        d.polygon([p(0, 0), p(44, -22), p(75, -21), p(91, 1), p(82, 24),
                   p(57, 34), p(37, 30), p(19, 13)], '#48877c')
        d.line((p(25, -6), p(63, -14)), '#7eae91', 6)
    for i in range(16):
        a = tau*i/16
        d.line((x, y, x+100*cos(a), y+100*sin(a)), '#365e58', 2)
    for r in (58, 94):
        d.ellipse((x-r, y-r, x+r, y+r), outline=SEA, width=3)
    oval(d, x, y, 24, NAVY)
    oval(d, x, y, 17, HONEY)
    oval(d, x-3, y-5, 8, '#ffda80')


def ballot(im, d):
    fan(d, 185, 158)
    for i in range(3):
        y = 158+26*i
        line(d, [(298, y), (322+9*i, y+1), (345+9*i, y+13),
                 (354+9*i, y+44), (349+9*i, y+59)], '#549587', 5)
    box(d, 428, 66, 207, 214, '#7c523a', 4)
    box(d, 440, 78, 183, 185, '#90b1b7')
    box(d, 453, 85, 10, 169, '#c2d5ce')
    box(d, 521, 71, 12, 197, '#ce9259')
    box(d, 431, 147, 199, 12, '#aa794c')
    box(d, 412, 264, 240, 23, '#bb8251', 5)
    d.polygon([(556, 195), (570, 164), (603, 188), (609, 240), (569, 218),
               (545, 234)], NAVY)
    line(d, [(607, 228), (618, 241), (608, 249)], '#fff1cb', 3)
    line(d, [(565, 194), (544, 186), (551, 173)], '#fff1cb', 3)
    for j in range(3):
        for i in range(4):
            x, y = 572+38*j-8*i, 252+56*i+15*(j % 2)
            line(d, [(x, y), (x-10, y+28)], WATER, 5)
    shadow(d, 205, 557, 98)
    shadow(d, 495, 557, 94)
    oval(d, 542, 560, 115, '#92b8b8', 16)
    oval(d, 592, 558, 32, '#cbdecc', 3)
    person(im, 205, 555, 'me', 1.33, 'raise', 'happy', .3, True, t=.32)
    person(im, 495, 555, 'girl', 1.34, 'hold', 'worry', .2, prop='book', t=.49, gaze=-.82)



def kind(im, d):
    # The shoulders of the two queueing pupils stay below the hero's face.
    shadow(d, 124, 504, 72)
    shadow(d, 598, 504, 72)
    person(im, 128, 500, 'me', 1.15, 'give', 'happy', .18, prop='paper', t=.68, gaze=.97)
    person(im, 593, 500, 'red', 1.16, 'give', 'neutral', .22, flip=True,
           prop='bottle', t=.26, gaze=-.94)
    shadow(d, 359, 560, 127)
    person(im, 354, 559, 'boy', 1.87, 'hold', 'worry', .05, badge=True,
           prop='broom', t=.31, gaze=-.43)
    for x, y, w, c in ((60, 528, 184, SEA), (74, 503, 179, CLAY),
                       (54, 479, 189, HONEY), (65, 454, 172, NAVY)):
        box(d, x, y, w, 27, c, 5)
        box(d, x+10, y+5, w-11, 17, OAT, 2)
        line(d, [(x+14, y+15), (x+w-14, y+15)], '#d9b584', 2)
    for j in range(3):
        x = 533+48*j
        box(d, x, 469-9*j, 36, 84+9*j, '#3e687b' if j != 1 else '#be5741', 9)
        box(d, x+7, 458-9*j, 23, 18, NAVY, 3)
        box(d, x+3, 480-9*j, 30, 8, '#e3d799', 3)
        box(d, x+6, 496-9*j, 6, 31, '#ffdf9d', 2)
    # Small paper-cut rays catch the badge's glint.
    for dx, dy in ((0, -1), (1, 0), (1, -1)):
        line(d, [(386+32*dx, 286+32*dy), (386+46*dx, 286+46*dy)], HONEY, 5)


def tell(im, d):
    # A slate suspended over the excursion bus, with one loose piece of chalk.
    line(d, [(211, 147), (414, 40), (609, 147)], '#855033', 6)
    oval(d, 414, 40, 10, '#754a33')
    oval(d, 411, 37, 4, HONEY)
    box(d, 226, 124, 431, 254, '#744729', 9)
    box(d, 220, 115, 431, 254, '#b17241', 9)
    box(d, 233, 129, 407, 225, '#243f3c', 3)
    box(d, 241, 136, 391, 210, SEA, 3)
    for j in range(6):
        x, y = 322+118*(j % 3), 191+93*(j//3)
        c = OAT if j != 5 else '#f3ab77'
        line(d, [(x-27, y-24), (x+1, y), (x+25, y+26)], c, 11)
        line(d, [(x+28, y-28), (x+3, y-3), (x-25, y+28)], c, 10)
    box(d, 438, 334, 210, 17, '#aa6b3e', 5)
    box(d, 469, 318, 66, 15, OAT, 4)
    box(d, 556, 310, 72, 24, '#763f32', 3)
    box(d, 556, 310, 72, 11, '#dc8656', 2)
    shadow(d, 199, 559, 117)
    person(im, 194, 557, 'boy', 1.69, 'stand', 'worry', .38, t=.43, gaze=.92)
    shadow(d, 492, 553, 167)
    box(d, 338, 383, 290, 149, '#a96427', 22)
    box(d, 343, 376, 281, 147, HONEY, 20)
    box(d, 343, 413, 306, 112, HONEY, 12)
    box(d, 353, 390, 258, 63, NAVY, 6)
    for i in range(4):
        x = 360+i*63
        box(d, x, 397, 54, 48, '#9ac4bc', 3)
        d.polygon([(x+5, 439), (x+27, 401), (x+40, 401), (x+17, 439)], '#d2e3ce')
    box(d, 345, 465, 299, 13, CLAY)
    box(d, 628, 488, 20, 18, OAT, 3)
    box(d, 327, 507, 335, 17, '#754c34', 7)
    for x in (404, 579):
        oval(d, x, 524, 34, NAVY)
        oval(d, x, 524, 17, '#d8b773')
        oval(d, x, 524, 8, OAT)


def umbrella(im, d):
    # The umbrella and the raincoat are on the same path as the running child.
    for j in range(12):
        for i in range(6):
            x = 62+j*55+13*sin(3*j+i)
            y = 40+i*77+((j*11+i*19) % 32)
            line(d, [(x, y), (x-11, y+31)], '#6593a6', 4)
    oval(d, 369, 555, 309, '#89b1b2', 31)
    oval(d, 150, 564, 51, '#bed2c2', 5)
    oval(d, 382, 574, 79, '#bed2c2', 3)
    oval(d, 623, 551, 41, '#bed2c2', 4)
    person(im, 594, 509, 'boy', 1.11, 'raincoat', 'shy', .22, t=.84, gaze=-.7)
    person(im, 266, 557, 'me', 1.48, 'umbrella', 'neutral', .24, t=.45, gaze=.82)
    person(im, 435, 562, 'girl', 1.12, 'run', 'worry', .15, prop='shelter', t=.36)
    for x, y in ((383, 552), (467, 548), (603, 529)):
        for j in (-1, 1):
            line(d, [(x+12*j, y-9), (x+22*j, y-19)], '#d5e0ce', 5)
            oval(d, x+27*j, y-28, 3, '#d5e0ce', 4)


_PAINT = {1: hands, 2: overtime, 3: last_row, 4: lunch,
          5: ballot, 6: kind, 7: tell, 8: umbrella}


def paint(im, n):
    _PAINT[n](im, ImageDraw.Draw(im))
