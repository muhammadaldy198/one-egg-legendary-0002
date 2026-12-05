#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast.

A fully procedural PIL illustration of chilaquiles rojos: salsa-soaked
tortilla triangles, black beans, avocado, radish, red onion, crema,
queso, cilantro and exactly one lace-edged fried egg with a glossy yolk,
served steaming on a speckled ceramic plate. No image assets are used;
every pixel is drawn from code with a fixed seed, so runs are identical.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

# Rendered at twice final size, then downscaled for clean edges.
SIZE = 1024
SS = 2  # supersampling factor, downscaled at the end for smooth edges
W = SIZE * SS
RNG = random.Random(20261206)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def box(b):
    return tuple(v * SS for v in b)


def ell(d, b, **kw):
    if "width" in kw:
        kw["width"] = max(1, int(kw["width"] * SS))
    d.ellipse(box(b), **kw)


def poly(d, pts, **kw):
    if "width" in kw:
        kw["width"] = max(1, int(kw["width"] * SS))
    d.polygon([(x * SS, y * SS) for x, y in pts], **kw)


def line(d, pts, width=1, **kw):
    d.line([(x * SS, y * SS) for x, y in pts], width=max(1, int(width * SS)),
           joint="curve", **kw)


def arc(d, b, start, end, width=1, **kw):
    d.arc(box(b), start, end, width=max(1, int(width * SS)), **kw)


def circle(d, cx, cy, r, **kw):
    ell(d, (cx - r, cy - r, cx + r, cy + r), **kw)


def paste_rotated(base, tile, cx, cy, angle):
    """Paste an RGBA tile (drawn at SS scale) centred at cx, cy, rotated."""
    rot = tile.rotate(angle, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(rot, (int(cx * SS - rot.width / 2),
                                int(cy * SS - rot.height / 2)))


def blob_points(cx, cy, rx, ry, wobble, seed, n=90):
    """Smooth irregular closed outline, like a fried egg white."""
    r = random.Random(seed)
    harmonics = [(r.uniform(0.4, 1.0), r.randint(3, 7), r.uniform(0, 6.28))
                 for _ in range(4)]
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        f = 1.0 + wobble * sum(amp * math.sin(k * a + ph)
                               for amp, k, ph in harmonics) / 2.2
        pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    return pts


def draw_table(img):
    d = ImageDraw.Draw(img, "RGBA")
    top, bottom = (26, 74, 68), (11, 38, 36)
    for y in range(SIZE):
        c = lerp(top, bottom, y / SIZE)
        d.line([(0, y * SS), (W, y * SS)], fill=c + (255,), width=SS)
    # faint wood grain, wavy and barely there
    for i in range(20):
        y = RNG.uniform(0, SIZE)
        pts = [(x, y + 9 * math.sin(x / 170 + i) + 4 * math.sin(x / 61 + i * 2))
               for x in range(0, SIZE + 1, 64)]
        line(d, [(x, yy + 3) for x, yy in pts], width=1.4, fill=(0, 0, 0, 14))
    # warm window light, upper left
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    ell(gd, (-260, -320, 760, 620), fill=(255, 214, 150, 74))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90 * SS)))
    # linen napkin under the fork, left side
    nap = [(34, 238), (158, 214), (178, 826), (52, 856)]
    poly(d, [(x + 8, y + 12) for x, y in nap], fill=(0, 0, 0, 70))
    poly(d, nap, fill=(238, 228, 205, 255))
    for t in (0.18, 0.30, 0.78, 0.88):
        x0 = nap[0][0] + (nap[1][0] - nap[0][0]) * t
        x1 = nap[3][0] + (nap[2][0] - nap[3][0]) * t
        line(d, [(x0, 226), (x1, 842)], width=5, fill=(178, 62, 48, 200))
    for i in range(18):
        y = 262 + i * 33
        line(d, [(44, y), (168, y - 14)], width=1, fill=(120, 100, 70, 17))


def draw_fork(img):
    d = ImageDraw.Draw(img, "RGBA")
    cx = 104
    # soft shadow
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    poly(sd, [(cx - 13, 470), (cx + 13, 470), (cx + 9, 800), (cx - 9, 800)],
         fill=(0, 0, 0, 90))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7 * SS)))
    d = ImageDraw.Draw(img, "RGBA")
    steel, steel_hi, steel_lo = (196, 202, 206), (238, 242, 244), (128, 136, 142)
    # handle with a gentle taper and rounded end
    poly(d, [(cx - 12, 452), (cx + 12, 452), (cx + 15, 764), (cx - 15, 764)],
         fill=steel + (255,))
    ell(d, (cx - 15, 742, cx + 15, 792), fill=steel + (255,))
    line(d, [(cx - 6, 470), (cx - 8, 760)], width=5, fill=steel_hi + (255,))
    line(d, [(cx + 8, 470), (cx + 10, 752)], width=4, fill=steel_lo + (255,))
    # neck and head
    poly(d, [(cx - 12, 452), (cx + 12, 452), (cx + 24, 372), (cx - 24, 372)],
         fill=steel + (255,))
    poly(d, [(cx - 24, 372), (cx + 24, 372), (cx + 24, 330), (cx - 24, 330)],
         fill=steel + (255,))
    # four tines
    for i in range(4):
        tx = cx - 24 + i * 13.5
        poly(d, [(tx, 336), (tx + 8, 336), (tx + 7, 262), (tx + 1, 262)],
             fill=steel + (255,))
        ell(d, (tx, 252, tx + 8, 272), fill=steel + (255,))
        line(d, [(tx + 2.5, 330), (tx + 3, 268)], width=2.4,
             fill=steel_hi + (255,))


def draw_placemat_and_plate(img):
    # drop shadow of the whole setting
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    ell(sd, (150, 196, 946, 918), fill=(0, 0, 0, 130))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26 * SS)))

    d = ImageDraw.Draw(img, "RGBA")
    # woven round placemat, rust and straw rings
    ell(d, (128, 150, 948, 896), fill=(122, 66, 38, 255))
    for i, r in enumerate(range(392, 318, -13)):
        col = (150, 88, 50) if i % 2 else (104, 54, 30)
        ell(d, (538 - r, 523 - r * 0.91, 538 + r, 523 + r * 0.91),
            outline=col + (255,), width=9)
    for a_deg in range(0, 360, 4):  # woven dashes on the outer ring
        a = math.radians(a_deg)
        x0, y0 = 538 + 382 * math.cos(a), 523 + 348 * math.sin(a)
        x1, y1 = 538 + 402 * math.cos(a), 523 + 366 * math.sin(a)
        line(d, [(x0, y0), (x1, y1)], width=4, fill=(196, 140, 88, 150))

    # ceramic plate: foot shadow, rim, well
    ell(d, (176, 196, 916, 892), fill=(146, 128, 104, 255))
    ell(d, (168, 182, 908, 878), fill=(246, 238, 222, 255))
    ell(d, (196, 206, 880, 854), fill=(238, 228, 206, 255))
    ell(d, (228, 234, 848, 826), fill=(250, 244, 230, 255))
    ell(d, (228, 234, 848, 826), outline=(206, 190, 160, 255), width=3)
    # rim glaze highlight and lower shade
    arc(d, (186, 196, 890, 864), 150, 265, width=10, fill=(255, 255, 255, 190))
    arc(d, (196, 206, 880, 854), 18, 120, width=8, fill=(196, 176, 146, 130))
    # hand-thrown speckles on the rim
    for _ in range(240):
        a = RNG.uniform(0, 2 * math.pi)
        rr = RNG.uniform(0.86, 0.985)
        x = 538 + 368 * rr * math.cos(a)
        y = 530 + 346 * rr * math.sin(a)
        r = RNG.uniform(0.8, 2.2)
        circle(d, x, y, r, fill=(150, 124, 96, RNG.randint(60, 150)))


def salsa_blob(d, cx, cy, rw, rh, alpha):
    """An irregular glossy puddle of salsa, never a neat disc."""
    seed = RNG.randrange(1 << 30)
    poly(d, blob_points(cx, cy, rw, rh, 0.34, seed, n=42),
         fill=(172, 40, 24, alpha))
    poly(d, blob_points(cx - rw * 0.18, cy - rh * 0.22, rw * 0.55, rh * 0.5,
                        0.3, seed + 1, n=36), fill=(196, 58, 30, alpha))
    poly(d, blob_points(cx - rw * 0.34, cy - rh * 0.42, rw * 0.26, rh * 0.2,
                        0.25, seed + 2, n=28), fill=(255, 158, 116, 95))


def chip(img, cx, cy, size, angle, base):
    """One salsa-coated tortilla triangle with a toasted edge."""
    d = ImageDraw.Draw(img, "RGBA")
    pts = []
    for k in range(3):
        a = math.radians(angle + k * 120 + RNG.uniform(-9, 9))
        rad = size * RNG.uniform(0.52, 0.62)
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a) * 0.92))
    # contact shadow
    poly(d, [(x + 4, y + 7) for x, y in pts], fill=(60, 16, 6, 110))
    poly(d, pts, fill=base + (255,))
    poly(d, pts, outline=(146, 84, 30, 255), width=5)
    # lighter toasted centre
    gx = sum(p[0] for p in pts) / 3
    gy = sum(p[1] for p in pts) / 3
    inner = [(gx + (x - gx) * 0.72, gy + (y - gy) * 0.72) for x, y in pts]
    poly(d, inner, fill=lerp(base, (252, 214, 138), 0.45) + (255,))
    # red salsa coating, glossy, kept inside the triangle
    for _ in range(3):
        t = RNG.uniform(0.15, 0.6)
        sx = gx + (pts[RNG.randrange(3)][0] - gx) * t
        sy = gy + (pts[RNG.randrange(3)][1] - gy) * t
        rw, rh = size * RNG.uniform(0.15, 0.24), size * RNG.uniform(0.09, 0.15)
        salsa_blob(d, sx, sy, rw, rh, RNG.randint(185, 235))
    # toasted speckles and salt
    for _ in range(14):
        t1, t2 = RNG.random(), RNG.random()
        if t1 + t2 > 1:
            t1, t2 = 1 - t1, 1 - t2
        x = pts[0][0] + t1 * (pts[1][0] - pts[0][0]) + t2 * (pts[2][0] - pts[0][0])
        y = pts[0][1] + t1 * (pts[1][1] - pts[0][1]) + t2 * (pts[2][1] - pts[0][1])
        col = (120, 66, 24, 150) if RNG.random() < 0.7 else (255, 246, 220, 170)
        circle(d, x, y, RNG.uniform(0.9, 2.4), fill=col)


def draw_chilaquiles(img):
    d = ImageDraw.Draw(img, "RGBA")
    # pool of salsa roja under the chips
    ell(d, (246, 268, 834, 792), fill=(150, 34, 20, 255))
    ell(d, (262, 284, 818, 776), fill=(172, 44, 24, 255))
    for _ in range(26):  # sauce texture: darker and brighter patches
        a, rr = RNG.uniform(0, 6.28), RNG.random() ** 0.6
        x, y = 540 + 272 * rr * math.cos(a), 530 + 238 * rr * math.sin(a)
        rw, rh = RNG.uniform(22, 54), RNG.uniform(11, 27)
        if RNG.random() < 0.5:
            poly(d, blob_points(x, y, rw, rh, 0.32, RNG.randrange(1 << 30), n=40),
                 fill=(128, 26, 16, 115))
        else:
            salsa_blob(d, x, y, rw, rh, 105)
    # tortilla triangles, back row first so they overlap naturally
    palette = [(232, 172, 84), (240, 186, 96), (224, 158, 70),
               (246, 198, 112), (216, 146, 62)]
    spots = []
    row = 0
    y = 322
    while y < 752:
        x = 318 + (34 if row % 2 else 0)
        while x < 786:
            jx, jy = x + RNG.uniform(-20, 20), y + RNG.uniform(-15, 15)
            if ((jx - 540) / 292) ** 2 + ((jy - 530) / 252) ** 2 < 0.94:
                spots.append((jy, jx))
            x += 74
        y += 60
        row += 1
    for jy, jx in sorted(spots):
        chip(img, jx, jy, RNG.uniform(104, 142), RNG.uniform(0, 360),
             RNG.choice(palette))
    # extra salsa gloss drizzled over the chips
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(30):
        a, rr = RNG.uniform(0, 6.28), 0.45 + 0.55 * RNG.random()
        x, y = 540 + 278 * rr * math.cos(a), 530 + 240 * rr * math.sin(a)
        rw, rh = RNG.uniform(13, 30), RNG.uniform(6, 14)
        salsa_blob(d, x, y, rw, rh, 150)


def bean_tile(w, h):
    tile = Image.new("RGBA", (int(w * SS) + 8, int(h * SS) + 8), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.ellipse([4, 4, w * SS + 4, h * SS + 4], fill=(34, 24, 30, 255))
    td.ellipse([4 + w * SS * 0.08, 4 + h * SS * 0.10,
                4 + w * SS * 0.92, 4 + h * SS * 0.78], fill=(56, 40, 48, 255))
    td.ellipse([4 + w * SS * 0.18, 4 + h * SS * 0.14,
                4 + w * SS * 0.52, 4 + h * SS * 0.40],
               fill=(214, 196, 200, 150))  # glossy window light
    td.ellipse([4 + w * SS * 0.44, 4 + h * SS * 0.42,
                4 + w * SS * 0.58, 4 + h * SS * 0.58],
               fill=(226, 210, 190, 200))  # pale hilum
    return tile


def draw_beans(img):
    d = ImageDraw.Draw(img, "RGBA")
    # a generous spoonful bottom-right, a few strays bottom-left
    spots = []
    for _ in range(52):
        a, rr = RNG.uniform(0, 6.28), RNG.random() ** 0.55
        spots.append((700 + 138 * rr * math.cos(a), 678 + 80 * rr * math.sin(a)))
    for _ in range(12):
        a, rr = RNG.uniform(0, 6.28), RNG.random() ** 0.6
        spots.append((356 + 74 * rr * math.cos(a), 700 + 48 * rr * math.sin(a)))
    for x, y in sorted(spots, key=lambda p: p[1]):
        w, h = RNG.uniform(30, 40), RNG.uniform(21, 27)
        ell(d, (x - w / 2 + 3, y - h / 2 + 6, x + w / 2 + 3, y + h / 2 + 6),
            fill=(50, 14, 8, 120))
        paste_rotated(img, bean_tile(w, h), x, y, RNG.uniform(0, 180))


def avocado_slice(img, cx, cy, angle):
    # a crescent wedge: dark skin along one edge, buttery pale flesh
    w, h = 112, 42
    tile = Image.new("RGBA", (int(w * SS) + 8, int(h * SS) + 8), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.ellipse([4, 4, w * SS + 4, h * SS + 4], fill=(40, 86, 40, 255))
    td.ellipse([4 + 4 * SS, 4 + 6 * SS, w * SS, h * SS + 4],
               fill=(110, 170, 78, 255))
    td.ellipse([4 + 11 * SS, 4 + 11 * SS, w * SS - 7 * SS, h * SS + 4],
               fill=(192, 222, 128, 255))
    td.ellipse([4 + 24 * SS, 4 + 16 * SS, w * SS - 22 * SS, h * SS + 4],
               fill=(232, 242, 172, 190))
    paste_rotated(img, tile, cx, cy, angle)


def draw_fresh(img):
    d = ImageDraw.Draw(img, "RGBA")
    # avocado fan, top-left of the plate
    for i in range(5):
        avocado_slice(img, 322 + i * 34, 372 - i * 16, 38 - i * 13)
    d = ImageDraw.Draw(img, "RGBA")
    # radish coins, right side
    for x, y, r in [(766, 404, 33), (794, 454, 29), (752, 464, 26),
                    (784, 356, 25)]:
        circle(d, x + 3, y + 5, r, fill=(60, 16, 10, 90))
        circle(d, x, y, r, fill=(206, 64, 84, 255))
        circle(d, x, y, r * 0.82, fill=(252, 244, 238, 255))
        circle(d, x, y, r * 0.34, fill=(250, 230, 226, 255))
        arc(d, (x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7),
            140, 250, width=3, fill=(255, 255, 255, 200))
    # pickled red onion slivers
    for _ in range(22):
        a, rr = RNG.uniform(0, 6.28), 0.55 + 0.45 * RNG.random()
        x, y = 540 + 268 * rr * math.cos(a), 530 + 232 * rr * math.sin(a)
        rw, rh = RNG.uniform(20, 34), RNG.uniform(12, 20)
        start = RNG.uniform(0, 360)
        arc(d, (x - rw, y - rh, x + rw, y + rh), start, start + RNG.uniform(90, 170),
            width=5, fill=(168, 84, 150, 235))
        arc(d, (x - rw, y - rh, x + rw, y + rh), start, start + RNG.uniform(90, 170),
            width=2, fill=(240, 214, 236, 235))


def draw_crema_and_queso(img):
    d = ImageDraw.Draw(img, "RGBA")
    # crema zigzag across the lower chips, with a soft shadow pass;
    # angular back-and-forth strokes, like a squeeze bottle, not a rope
    for dy, col, wd in [(4, (70, 20, 10, 95), 8), (0, (252, 248, 238, 225), 5.5)]:
        pts = [(x, 650 + dy + (11 if (x // 28) % 2 else -11)
                + 5 * math.sin(x / 90.0)) for x in range(312, 780, 28)]
        line(d, pts, width=wd, fill=col)
    for dy, col, wd in [(4, (70, 20, 10, 85), 7), (0, (252, 248, 238, 210), 4.5)]:
        pts = [(x, 614 + dy + (9 if (x // 26) % 2 else -9))
               for x in range(334, 696, 26)]
        line(d, pts, width=wd, fill=col)
    # crumbled queso fresco
    for _ in range(90):
        a, rr = RNG.uniform(0, 6.28), RNG.random() ** 0.6
        x, y = 540 + 276 * rr * math.cos(a), 530 + 240 * rr * math.sin(a)
        if math.hypot(x - 545, y - 468) < 112:  # keep the yolk clean
            continue
        s = RNG.uniform(3, 7)
        pts = [(x + s * math.cos(t), y + s * 0.75 * math.sin(t))
               for t in (RNG.uniform(0, 2), RNG.uniform(2, 3.4),
                         RNG.uniform(3.4, 4.8), RNG.uniform(4.8, 6.2))]
        poly(d, pts, fill=(255, 250, 238, RNG.randint(200, 255)))


def draw_egg(img):
    """Exactly one fried egg: crisp lace edge, set white, glossy yolk."""
    cx, cy = 538, 478
    # shadow the egg casts on the chips
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    poly(sd, blob_points(cx + 7, cy + 13, 196, 158, 0.16, 7),
         fill=(58, 16, 6, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * SS)))

    d = ImageDraw.Draw(img, "RGBA")
    # golden lace: the frilly crisped rim of the white
    poly(d, blob_points(cx, cy, 200, 162, 0.20, 11), fill=(196, 118, 44, 255))
    poly(d, blob_points(cx, cy, 193, 155, 0.19, 12), fill=(226, 156, 74, 255))
    # the set white, warm ivory with a shaded underside
    poly(d, blob_points(cx, cy + 4, 186, 149, 0.15, 13), fill=(238, 226, 204, 255))
    poly(d, blob_points(cx, cy, 184, 147, 0.15, 13), fill=(255, 252, 244, 255))
    # gentle folds and glossy patches on the white
    for _ in range(16):
        a, rr = RNG.uniform(0, 6.28), RNG.uniform(0.45, 0.92)
        x, y = cx + 172 * rr * math.cos(a), cy + 136 * rr * math.sin(a)
        if math.hypot(x - 548, y - 468) < 96:
            continue
        rw, rh = RNG.uniform(16, 38), RNG.uniform(8, 18)
        col = (244, 234, 214, 120) if RNG.random() < 0.5 else (255, 255, 252, 150)
        ell(d, (x - rw, y - rh, x + rw, y + rh), fill=col)
    # crisp bubbles along the lace
    for _ in range(70):
        a = RNG.uniform(0, 6.28)
        rr = RNG.uniform(0.90, 1.0)
        x, y = cx + 196 * rr * math.cos(a), cy + 158 * rr * math.sin(a)
        circle(d, x, y, RNG.uniform(1.6, 4.2),
               fill=(170, 96, 34, RNG.randint(120, 220)))

    # the yolk: a domed, glossy orb built from concentric shading
    yx, yy, yr = 548, 468, 80
    ell(d, (yx - yr - 4, yy - yr * 0.92 + 8, yx + yr + 4, yy + yr * 0.92 + 8),
        fill=(214, 196, 168, 160))  # contact shade on the white
    steps = 26
    for i in range(steps, 0, -1):
        t = i / steps
        col = lerp((255, 176, 40), (232, 104, 16), t ** 1.4)
        ox, oy = -14 * (1 - t), -12 * (1 - t)  # light from upper left
        ell(d, (yx - yr * t + ox, yy - yr * 0.92 * t + oy,
                yx + yr * t + ox, yy + yr * 0.92 * t + oy), fill=col + (255,))
    ell(d, (yx - yr, yy - yr * 0.92, yx + yr, yy + yr * 0.92),
        outline=(206, 88, 12, 200), width=3)
    # specular highlights
    ell(d, (yx - 44, yy - 52, yx - 6, yy - 26), fill=(255, 244, 214, 235))
    ell(d, (yx - 38, yy - 48, yx - 16, yy - 33), fill=(255, 255, 250, 255))
    arc(d, (yx - yr + 8, yy - yr * 0.92 + 8, yx + yr - 8, yy + yr * 0.92 - 8),
        35, 105, width=5, fill=(255, 206, 110, 160))
    # a pinch of flaky salt and cracked pepper on the white
    for _ in range(46):
        a, rr = RNG.uniform(0, 6.28), RNG.uniform(0.55, 0.95)
        x, y = cx + 178 * rr * math.cos(a), cy + 142 * rr * math.sin(a)
        if math.hypot(x - yx, y - yy) < 90:
            continue
        if RNG.random() < 0.55:
            circle(d, x, y, RNG.uniform(1.2, 2.4), fill=(70, 52, 40, 220))
        else:
            circle(d, x, y, RNG.uniform(1.2, 2.2), fill=(255, 255, 255, 235))


def leaf_tile(w, h):
    tile = Image.new("RGBA", (int(w * SS) + 8, int(h * SS) + 8), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.ellipse([4, 4, w * SS + 4, h * SS + 4], fill=(38, 116, 52, 255))
    td.ellipse([4 + w * SS * 0.12, 4 + h * SS * 0.16,
                4 + w * SS * 0.88, 4 + h * SS * 0.84], fill=(62, 156, 72, 255))
    td.line([(6, h * SS / 2 + 4), (w * SS + 2, h * SS / 2 + 4)],
            fill=(150, 214, 130, 220), width=max(2, int(1.6 * SS)))
    return tile


def draw_herbs_and_chilli(img):
    # cilantro leaves scattered over everything except the yolk
    placed = 0
    while placed < 44:
        a, rr = RNG.uniform(0, 6.28), RNG.random() ** 0.6
        x, y = 540 + 282 * rr * math.cos(a), 530 + 244 * rr * math.sin(a)
        if math.hypot(x - 548, y - 468) < 104:
            continue
        paste_rotated(img, leaf_tile(RNG.uniform(17, 27), RNG.uniform(11, 16)),
                      x, y, RNG.uniform(0, 360))
        placed += 1
    d = ImageDraw.Draw(img, "RGBA")
    # chilli flakes and a gloss of chilli oil
    for _ in range(80):
        a, rr = RNG.uniform(0, 6.28), RNG.random() ** 0.6
        x, y = 540 + 280 * rr * math.cos(a), 530 + 242 * rr * math.sin(a)
        if math.hypot(x - 548, y - 468) < 92:
            continue
        ang = RNG.uniform(0, 6.28)
        s = RNG.uniform(3, 6)
        line(d, [(x, y), (x + s * math.cos(ang), y + s * math.sin(ang))],
             width=2.4, fill=(196, 40, 22, 230))
    for _ in range(18):
        a, rr = RNG.uniform(0, 6.28), 0.5 + 0.5 * RNG.random()
        x, y = 540 + 272 * rr * math.cos(a), 530 + 236 * rr * math.sin(a)
        if ((x - 538) / 205) ** 2 + ((y - 478) / 168) ** 2 < 1:
            continue  # keep chilli oil off the egg white
        rw, rh = RNG.uniform(10, 22), RNG.uniform(5, 10)
        ell(d, (x - rw, y - rh, x + rw, y + rh), fill=(232, 96, 28, 70))


def draw_steam(img):
    steam = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(steam)
    for base_x, phase, alpha, wd in [(448, 0.0, 165, 19), (548, 1.7, 195, 23),
                                     (646, 3.4, 150, 17)]:
        pts = []
        for i in range(41):
            t = i / 40
            y = 348 - 262 * t
            x = base_x + 36 * math.sin(phase + t * 5.2) * (0.3 + t)
            pts.append((x, y))
        # taper the ribbon by drawing it in fading segments
        for j in range(len(pts) - 1):
            fade = 1.0 - 0.55 * (j / len(pts))
            line(sd, pts[j:j + 2], width=wd * fade,
                 fill=(255, 252, 246, int(alpha * fade)))
            line(sd, pts[j:j + 2], width=wd * 0.42 * fade,
                 fill=(255, 255, 255, int(alpha * fade)))
    img.alpha_composite(steam.filter(ImageFilter.GaussianBlur(8 * SS)))


def finish(img):
    # vignette to seat the plate in warm shadow
    vig = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.rectangle([0, 0, W, W], fill=(4, 16, 14, 150))
    vd.ellipse([-W * 0.16, -W * 0.20, W * 1.16, W * 1.14], fill=(0, 0, 0, 0))
    img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(70 * SS)))
    return img.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)


def main():
    img = Image.new("RGBA", (W, W), (16, 52, 48, 255))
    draw_table(img)
    draw_fork(img)
    draw_placemat_and_plate(img)
    draw_chilaquiles(img)
    draw_beans(img)
    draw_fresh(img)
    draw_crema_and_queso(img)
    draw_egg(img)
    draw_herbs_and_chilli(img)
    draw_steam(img)
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    finish(img).save(path, "PNG", optimize=True)
    print(f"wrote {path} ({os.path.getsize(path)} bytes)")


if __name__ == "__main__":
    main()
