"""Text-free cut paper cover illustrations for episodes 25 through 32."""
from math import sin, cos, pi
from PIL import Image, ImageDraw
from puppets import person, chair
from acts25 import box, dot, line, mount, _dino, _seat, _orange, _bin, _tree, _pail

INK = '#42312f'
DARK = '#264e4d'
TEAL = '#407e77'
NAVY = '#33485f'
RED = '#b74a36'
CLAY = '#d9754c'
GOLD = '#e6a73a'
PAPER = '#ffedc7'
WOOD = '#a3633e'
SKIN = '#f0ae7d'


def shade(d, x, y, r):
    dot(d, x, y, r, (109, 70, 42, 46), 12)


def glint(d, x, y, r, c=GOLD):
    d.polygon([(x+r*sin(j*pi/4)*(.3 if j%2 else 1),
                y-1.24*r*cos(j*pi/4)*(.3 if j%2 else 1)) for j in range(8)], c)


def rays(d, x, y, angle, c=RED):
    for i in (-1, 0, 1):
        a = angle+i*.53
        points = [(x+v*cos(a), y+v*sin(a)) for v in (18, 49-9*abs(i))]
        line(d, points, c, 7)
        for pt in points:
            dot(d, *pt, 3, c)


def kid(im, x, s, who='me', pose='stand', mood='neutral',
        *, flip=False, prop=None, gaze=None, phase=.13, y=555):
    shade(ImageDraw.Draw(im), x, y+2, 54*s)
    person(im, x, y, who, s, pose, mood, phase, flip=flip,
           prop=prop, t=.42, gaze=gaze, action=1)


def dial(d, x, y, r, angle):
    dot(d, x, y+4, r+7, DARK)
    dot(d, x, y, r+5, '#86a799')
    dot(d, x, y, r, PAPER)
    for j in range(-9, 10):
        a = j*pi/12
        line(d, [(x+k*r*sin(a), y-k*r*cos(a))
                 for k in ((.66, .92) if j%3==0 else (.78, .92))],
             RED if j>5 else INK, 4 if j%3==0 else 2)
    line(d, [(x-.2*r*sin(angle), y+.2*r*cos(angle)),
             (x+.8*r*sin(angle), y-.8*r*cos(angle))], RED, 6)
    dot(d, x, y, 8, INK)
    dot(d, x-1, y-1, 3, GOLD)


def _satchel(im, d):
    # A conspicuously heavy bag balanced on the teacher's bathroom scales.
    shade(d, 232, 552, 178)
    box(d, 62, 341, 345, 214, DARK, 33)
    box(d, 62, 331, 335, 209, TEAL, 33)
    for side in (87, 346):
        for j in range(8):
            box(d, side, 393+14*j, 25, 6, '#65958c', 3)
    dial(d, 229, 441, 86, 1.99)
    box(d, 52, 314, 356, 39, DARK, 10)
    box(d, 47, 310, 356, 32, '#90b2a4', 9)
    box(d, 62, 315, 321, 5, '#c5d3b3', 2)
    d.arc((173, 44, 283, 154), 180, 360, '#793b2d', 24)
    d.arc((179, 51, 276, 148), 180, 360, '#d7804c', 6)
    for x in (76, 334):
        box(d, x, 131, 43, 156, '#873d2d', 18)
        box(d, x+8, 139, 27, 104, '#be6240', 11)
    box(d, 98, 101, 269, 216, '#743827', 39)
    box(d, 98, 99, 260, 208, RED, 38)
    box(d, 95, 94, 265, 101, '#983927', 30)
    box(d, 95, 91, 263, 94, CLAY, 29)
    box(d, 140, 211, 180, 79, '#853b2a', 16)
    box(d, 138, 207, 177, 75, '#d16b3f', 15)
    box(d, 151, 229, 151, 7, '#743827', 3)
    box(d, 264, 229, 15, 25, GOLD, 5)
    for x in (141, 289):
        box(d, x, 153, 22, 62, '#653a2b', 4)
        box(d, x-5, 177, 32, 22, '#f3bd53', 4)
        box(d, x+1, 183, 20, 9, '#784731', 2)
    rays(d, 346, 96, -.7)
    kid(im, 548, 1.8, pose='point', mood='surprise', flip=True, gaze=-.9)


def _borrow(im, d):
    # A dinosaur runs right off the page towards the little reader.
    shade(d, 221, 553, 174)
    for j, (x, w, h, colour) in enumerate((
            (50, 325, 94, DARK), (82, 300, 63, RED), (55, 339, 96, TEAL))):
        y = (461, 398, 302)[j]
        box(d, x, y, w, h, colour, 9)
        box(d, x+16, y+9, w-17, h-18, '#e1be86', 5)
        box(d, x+23, y+9, w-24, h-25, PAPER, 4)
        for k in range(3):
            line(d, [(x+30, y+15+(h-27)*(.22+.27*k)),
                     (x+w-8, y+15+(h-27)*(.22+.27*k))], '#d9bb8d', 2)
        if j!=1:
            a = x+69+136*(j==0)
            d.polygon([(a, y+9), (a+32, y+9), (a+32, y+71),
                       (a+15, y+58), (a, y+71)], GOLD if j else RED)
    din = Image.new('RGBA', (720, 800))
    _dino(ImageDraw.Draw(din), .085, .5)
    cut = din.crop(din.getbbox())
    im.alpha_composite(cut, (70, 303-cut.height))
    glint(d, 137, 123, 20)
    glint(d, 211, 63, 11, TEAL)
    glint(d, 367, 223, 11)
    shade(d, 526, 555, 116)
    chair(im, 526, 555, 1.81)
    person(im, 526, 555, 'white', 1.72, 'read', 'happy',
           .14, prop='book', t=.34, seated=True)


def _boiler(im, d):
    shade(d, 223, 552, 175)
    box(d, 64, 61, 321, 491, DARK, 26)
    box(d, 54, 54, 316, 485, TEAL, 25)
    box(d, 70, 71, 285, 365, '#9eb7a8', 19)
    box(d, 80, 82, 265, 338, '#d3d8ba', 14)
    box(d, 104, 281, 221, 169, DARK, 12)
    box(d, 114, 299, 201, 151, '#4b6b6a', 8)
    dial(d, 216, 161, 64, .88)
    for j in range(3):
        box(d, 96, 145+13*j, 35, 6, '#809c88', 2)
    dot(d, 311, 151, 15, DARK)
    dot(d, 311, 151, 10, RED)
    dot(d, 308, 148, 4, CLAY)
    dot(d, 213, 273, 42, DARK)
    box(d, 194, 243, 39, 88, '#86a59d', 7)
    box(d, 200, 251, 11, 70, '#c8d6c8', 4)
    box(d, 184, 317, 58, 18, '#aec2b6', 5)
    box(d, 157, 233, 115, 23, '#80352c', 8)
    box(d, 156, 229, 115, 19, RED, 7)
    box(d, 172, 231, 73, 5, '#eea176', 2)
    box(d, 206, 335, 15, 69, '#9dcfd5', 7)
    box(d, 213, 338, 4, 65, '#d3e5d4', 2)
    d.rounded_rectangle((251, 393, 299, 439), 14, outline=GOLD, width=12)
    box(d, 158, 386, 108, 77, '#d1882d', 12)
    box(d, 160, 387, 95, 75, GOLD, 9)
    box(d, 169, 394, 9, 56, '#f7d17b', 4)
    box(d, 154, 380, 117, 13, PAPER, 5)
    box(d, 54, 462, 309, 15, '#b5c6b2', 4)
    for j in range(8):
        box(d, 96+30*j, 482, 15, 34, DARK, 6)
    kid(im, 531, 1.90, pose='hold', mood='left', prop='bottle', gaze=-1)
    for x, y in ((276, 345), (298, 326)):
        line(d, [(x+4*sin(k*.52), y-k*2) for k in range(17)], '#e1debb', 4)

def _socks(im, d):
    # Everything depends on the tiny specks on the clean pair of socks.
    kid(im, 174, 1.79, who='boy', pose='hold', mood='worry',
        prop='mop', gaze=1, phase=.07)
    line(d, [(307, 74), (499, 98), (673, 70)], WOOD, 6)
    for j in (0, 1):
        sock = Image.new('RGBA', (193, 402))
        p = ImageDraw.Draw(sock)
        for shift, col in ((5, '#bbaa88'), (0, '#fff8e4')):
            box(p, 82+shift, 38+shift, 98, 285, col, 14)
            p.polygon([(84+shift, 220+shift), (180+shift, 264+shift),
                       (180+shift, 298+shift), (74+shift, 381+shift),
                       (15+shift, 310+shift)], col)
            dot(p, 49+shift, 347+shift, 44, col)
            dot(p, 134+shift, 286+shift, 46, col)
        box(p, 78, 38, 106, 61, '#f9ebcd', 8)
        for x in range(87, 179, 10):
            box(p, x, 44, 3, 50, '#e6d9b8', 1)
        for y in (68, 83):
            box(p, 78, y, 106, 8, '#648e91', 2)
        for x, y in ([(70, 325), (139, 291)] if j else [(59, 343)]):
            dot(p, x, y, 8, INK)
            dot(p, x+10, y-5, 3, INK)
        x, y = (291, 49) if not j else (478, 41)
        im.alpha_composite(sock, (x, y))
        box(d, x+113, y+8, 26, 68, '#92512f', 4)
        box(d, x+113, y+6, 20, 66, GOLD, 4)
        dot(d, x+124, y+37, 5, WOOD)
    rays(d, 583, 420, 1.15)
    glint(d, 366, 224, 17, TEAL)
    glint(d, 499, 166, 13)


def _chair(im, d):
    kid(im, 179, 1.83, pose='point', mood='worry', gaze=1)
    shade(d, 495, 550, 168)
    mount(im, _seat(True, False), 496, 316, -7, 1.02)
    # The empty screw hole and the missing screw are on the same side.
    rays(d, 618, 330, -.66)
    for j in range(2):
        d.arc((304-j*15, 99-j*15, 429+j*15, 245+j*15), 198, 263, TEAL, 5)
    screw = Image.new('RGBA', (130, 65))
    p = ImageDraw.Draw(screw)
    p.polygon([(23, 18), (108, 18), (128, 33), (108, 46), (23, 46)], NAVY)
    box(p, 27, 20, 78, 10, '#a4bbb1', 3)
    for j in range(6):
        x = 51+10*j
        line(p, [(x, 17), (x-11, 47)], '#839990', 5)
    dot(p, 27, 32, 25, DARK, 31)
    dot(p, 23, 30, 21, '#aabfb1', 28)
    line(p, [(21, 12), (25, 48)], NAVY, 7)
    line(p, [(10, 32), (37, 28)], NAVY, 6)
    mount(im, screw, 358, 528, 12, .78)


def _scarves(im, d):
    # The lost-property counter hides an entire row of matching scarves.
    shade(d, 254, 552, 198)
    box(d, 67, 58, 18, 496, WOOD, 4)
    box(d, 411, 58, 18, 496, WOOD, 4)
    box(d, 67, 88, 359, 17, '#70452b', 5)
    for j in range(6):
        x = 109+54*j
        y = (133, 141, 124, 139, 131, 135)[j]
        d.arc((x-10, 79, x+12, 106), 155, 449, '#bb8741', 4)
        line(d, [(x+1, 101), (x+1, y-12), (x-21, y), (x+21, y), (x+1, y-12)], WOOD, 4)
        box(d, x-20, y, 40, 225, '#903424', 9)
        box(d, x-19, y, 31, 215, RED, 7)
        for k in range(3):
            box(d, x-13+9*k, y+8, 3, 201, '#c95b3e', 1)
        box(d, x-20, y+204, 38, 7, '#dc7554')
        for k in range(6):
            a = x-16+k*6
            line(d, [(a, y+219), (a+3*sin(j+k), y+247)], RED, 4)
    for sign in (-1, 1):
        x = 247+142*sign
        for j in range(4):
            a = x+sign*(j-1.5)*24
            b = a+sign*(3-j)*14
            d.polygon([(a-16, 53), (a+16, 53), (b+16, 453), (b-16, 453)],
                      (DARK, '#356963', TEAL, '#538c7c')[j])
        box(d, x+sign*19-36, 275, 74, 21, GOLD, 6)
    box(d, 45, 41, 400, 24, '#694230', 8)
    box(d, 48, 43, 395, 8, '#b97c48', 3)
    for x in (51, 442):
        dot(d, x, 53, 15, WOOD)
        dot(d, x-3, 48, 5, '#dba763')
    box(d, 55, 438, 386, 114, '#945132', 6)
    box(d, 65, 457, 364, 82, '#b77144', 4)
    box(d, 44, 430, 410, 28, '#79442d', 6)
    box(d, 44, 430, 410, 12, '#d5985b', 4)
    kid(im, 537, 1.57, pose='shrug', mood='worry', gaze=-1)


def _oranges(im, d):
    shade(d, 195, 553, 161)
    box(d, 54, 376, 286, 181, DARK, 22)
    box(d, 47, 365, 287, 180, '#749b90', 20)
    for x in (68, 280):
        for k in range(7):
            box(d, x, 413+14*k, 34, 6, TEAL, 3)
    dial(d, 190, 463, 71, -1.58)
    box(d, 37, 350, 306, 36, DARK, 7)
    box(d, 36, 345, 306, 27, '#799f96', 7)
    box(d, 48, 351, 280, 6, '#bdd1b0', 3)
    d.arc((96, 37, 282, 224), 180, 360, NAVY, 10)
    box(d, 149, 30, 82, 24, RED, 8)
    _bin(d, 190, 347, .93, None)
    for x in (107, 273):
        dot(d, x, 122, 9, DARK)
        dot(d, x, 122, 5, PAPER)
    for j in range(4):
        a = 138+j*34
        line(d, [(a, 170), (a+(189-a)*.19, 316)], '#619180', 8)
    kid(im, 511, 1.83, pose='stand', mood='happy', gaze=-.4)
    # The hero grips the full orange crate at both corners.
    box(d, 383, 391, 257, 119, '#77472c', 6)
    for j in range(4):
        _orange(d, 417+63*j, 353+7*sin(j*5), 37)
    for j in range(3):
        _orange(d, 440+72*j, 395, 40)
    for j in range(2):
        y = 402+54*j
        box(d, 378, y, 266, 46, '#c88849', 3)
        box(d, 380, y, 262, 6, '#e5af6a', 2)
        box(d, 431, y+22, 69+j*48, 3, '#b6743c', 1)
    for sign in (-1, 1):
        x = 511+sign*113
        box(d, x-13, 394, 26, 116, WOOD, 3)
        for j in (409, 495):
            dot(d, x, j, 4, INK)
        line(d, [(511+sign*90, 370), (x, 401)], '#d99922', 33)
        dot(d, x, 407, 18, SKIN)
        dot(d, x-sign*12, 396, 8, SKIN)
    glint(d, 372, 246, 17)
    glint(d, 649, 267, 12, TEAL)


def _tree_name(im, d):
    _tree(d, 227, 542, .866, .25)
    # An empty wooden tag is tied to the trunk. No name is visible.
    line(d, [(142, 402), (226, 322), (303, 397)], '#8c5c39', 7)
    dot(d, 226, 322, 10, INK)
    dot(d, 225, 320, 5, '#d1b588')
    tag = Image.new('RGBA', (194, 109))
    p = ImageDraw.Draw(tag)
    box(p, 4, 6, 189, 101, '#815335', 7)
    box(p, 1, 0, 187, 99, '#c88b4e', 7)
    box(p, 7, 7, 174, 85, '#f3c784', 6)
    for x in (17, 167):
        dot(p, x, 18, 5, WOOD)
    for x, y, dx in ((19, 73, 88), (119, 78, 49), (87, 20, 39)):
        line(p, [(x, y), (x+dx, y+1)], '#dea963', 2)
    mount(im, tag, 224, 431, 5)
    kid(im, 537, 1.75, pose='reach', mood='happy', flip=True, gaze=-.96)
    # The grip at x=374, y=303 meets the pail handle.
    can = Image.new('RGBA', (176, 223))
    _pail(ImageDraw.Draw(can), 88, 90, 1.24)
    mount(im, can, 415, 396, 25)
    dot(d, 375, 303, 15, SKIN)
    for j in range(11):
        u = j/10
        x, y = 338-60*u, 405+112*u*u+13*u
        dot(d, x, y, 4 if j%2 else 6, '#43889b', 7)
    for x in (100, 314, 366, 630):
        for s in (-1, 1):
            d.polygon([(x, 546), (x+17*s, 521), (x+15*s, 537)], '#668858')
        dot(d, x, 522, 7, GOLD)


_PAINT = {25: _satchel, 26: _borrow, 27: _boiler, 28: _socks,
          29: _chair, 30: _scarves, 31: _oranges, 32: _tree_name}


def paint(im, n):
    _PAINT[n](im, ImageDraw.Draw(im))
