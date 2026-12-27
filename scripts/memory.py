"""A younger pupil runs through the older pupil's reflection, episode 08."""
from functools import lru_cache
from math import cos, sin, pi

import cv2
import numpy as np
from PIL import Image, ImageDraw

from puppets import person


W, H = 680, 316
LEFT, TOP = 20, 590


@lru_cache(maxsize=1)
def _pool():
    # The same rough paper edge stays put while the surface moves.
    y, x = np.indices((H, W), dtype=np.float32)
    contour = np.array([
        (110, 55), (171, 41), (250, 32), (284, 15), (324, 8),
        (374, 6), (406, 13), (424, 21), (530, 27), (565, 44),
        (570, 60), (615, 77), (613, 95), (658, 125), (666, 149),
        (647, 164), (573, 187), (579, 202), (616, 225), (610, 241),
        (578, 254), (484, 267), (439, 287), (388, 303), (267, 305),
        (185, 293), (167, 282), (169, 264), (125, 257), (49, 250),
        (27, 231), (67, 202), (103, 184), (87, 168), (18, 146),
        (14, 128), (50, 112), (129, 98), (81, 79), (80, 68)
    ], np.int32)
    mask = np.zeros((H, W), np.uint8)
    cv2.fillPoly(mask, [contour], 255)
    mask = cv2.GaussianBlur(mask, (11, 11), 2.6)
    edge = np.zeros((H, W, 4), np.uint8)
    cv2.polylines(edge, [contour + (0, 2)], True, (63, 70, 70, 110), 6, cv2.LINE_AA)
    cv2.polylines(edge, [contour], True, (235, 232, 205, 150), 3, cv2.LINE_AA)
    # Horizontal and vertical variation in the submerged pavement.
    grade = np.clip(1 - y / H + .08 * np.sin(x * .013), 0., 1.)[..., None]
    shade = (np.array([132, 173, 178], np.float32)
             - grade * np.array([53, 56, 49], np.float32)).astype(np.uint8)
    return x, y, Image.fromarray(mask), Image.fromarray(edge), shade


def _wave(mx, my, x, y, d, cx, cy, v, radius, strength):
    """Project a circular wave onto the ground and displace along its slope."""
    if not 0 < v < 1:
        return
    r = 3 + radius * v
    aspect = .23 + cy / 1440
    sx, sy = cx - x, (cy - y) / aspect
    distance = cv2.magnitude(sx, sy) + .001
    z = distance - r
    falloff = sin(pi * v) ** .65
    width = 8 + .09 * radius
    shift = strength * falloff * np.exp(-((z / width) ** 2)) * np.cos(.235 * z)
    mx += shift * sx / distance
    my += shift * sy / distance * .58
    for rr, alpha, tint in [(r, 186, (239, 248, 233)),
                            (r - 4, 96, (33, 66, 79)),
                            (r - 17, 110, (231, 248, 249))]:
        if rr <= 0:
            continue
        h = rr * aspect
        for start, end in ((16, 151), (187, 283), (299, 348)):
            d.arc((cx - rr, cy - h, cx + rr, cy + h), start, end,
                  tint + (round(alpha * falloff),), width=2)


def rain_memory(im, shot, t, u):
    """Composite after the cast, before rain. The umbrella foot anchor is y=589."""
    if shot["opts"].get("memory") != "rain":
        return
    x, y, mask, rim, shade = _pool()
    # Reflect the actual light on both sides, keeping the umbrella out of
    # the water. Only the shadow below the shoes belongs to the present.
    src = np.asarray(im.crop((LEFT, TOP - H, LEFT + W, TOP)))[:, :, :3]
    street = np.concatenate((src[:, :160], src[:, -160:]), axis=1)
    street = cv2.resize(street[::-1], (W, H), interpolation=cv2.INTER_LINEAR)
    street = cv2.GaussianBlur(street, (23, 15), 6)
    water = cv2.addWeighted(street, .34, shade, .66, 0)

    # Let the shoes touch at first. The younger child then breaks away,
    # protecting the head with both hands, while the older one walks on.
    travel = .46 * u + .54 * u * u * (3 - 2 * u)
    px = round(322 + 126 * travel)
    phase = t * 1.88 + .15
    kid = Image.new("RGBA", (W, H))
    person(kid, px, H - 7, "me", .97, "run", "sad", phase,
           prop="shelter", t=t, gaze=.3)
    water = Image.fromarray(water).convert("RGBA")
    kid = kid.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    kid.putalpha(kid.getchannel("A").point(lambda a: int(a * .89)))
    water.alpha_composite(kid)

    # Short wind ripples, two shoe splashes, then one large raindrop
    # travels through the upturned face near the end of the sentence.
    mx = x + 1.28 * np.sin(.124 * y + t * 4.8) + .65 * np.sin(y * .31 - t * 6)
    my = y + .58 * np.sin(.054 * x + .18 * y - t * 3.9)
    sheen = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(sheen)
    for k, (cx, cy) in enumerate(((166, 81), (523, 165), (140, 223), (498, 72))):
        _wave(mx, my, x, y, d, cx, cy, (t * .87 + .29 * k) % 1, 68, 3.5)
    _wave(mx, my, x, y, d, 318, 29, (u + .06) / .47, 94, 5)
    _wave(mx, my, x, y, d, 387, 57, (u - .23) / .46, 78, 4)
    _wave(mx, my, x, y, d, 415, 205, (u - .64) / .44, 178, 17)
    for k in range(8):
        cx = 83 + 66 * k + 8 * sin(t * 2.3 + k)
        cy = 111 + (k * 71) % 139
        d.line((cx, cy, cx + 16 + 8 * cos(k + t), cy - 1),
               (233, 242, 224, 104), 2)
    bent = cv2.remap(np.asarray(water), mx, my, cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_REFLECT_101)
    pool = Image.fromarray(bent)
    pool.alpha_composite(sheen)
    pool.putalpha(mask)
    im.alpha_composite(rim, (LEFT, TOP))
    im.alpha_composite(pool, (LEFT, TOP))
