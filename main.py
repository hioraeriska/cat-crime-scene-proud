#!/usr/bin/env python3
"""Cat Crime Scene: Wordless Comedy.

Pure-stdlib procedural illustration: a proud house cat sits with lifted
chin beside an overturned flowerpot (chalk outline, soil, sprawled
plant) and a toppled coffee mug, paw-print evidence everywhere, not a
single letter in the frame. Deterministic; writes entry.png (1024x1024)
into MAKEFUN_OUTPUT_DIR (fallback /output).
"""
import math
import os
import struct
import zlib

W = 1024
SS = 2
S = W * SS
buf = bytearray(S * S * 3)


def put(x, y, c):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def blend(x, y, c, a):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def span(y, x0, x1, c, a=1.0):
    y = int(round(y * SS))
    if y < 0 or y >= S:
        return
    xa = max(0, int(round(x0 * SS)))
    xb = min(S - 1, int(round(x1 * SS)))
    if xb < xa:
        return
    if a >= 1.0:
        row = bytes(c) * (xb - xa + 1)
        i = (y * S + xa) * 3
        buf[i:i + len(row)] = row
    else:
        for x in range(xa, xb + 1):
            blend(x, y, c, a)


def ellipse(cx, cy, rx, ry, c, a=1.0, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    ext = math.sqrt((rx * ca) ** 2 + (ry * sa) ** 2)
    exty = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2)
    y = cy - exty
    while y <= cy + exty:
        dy = y - cy
        # solve quadratic for x extent on this scanline
        A = (ca / rx) ** 2 + (sa / ry) ** 2
        B = 2 * dy * ca * sa * (1 / rx ** 2 - 1 / ry ** 2)
        C = dy * dy * ((sa / rx) ** 2 + (ca / ry) ** 2) - 1
        disc = B * B - 4 * A * C
        if disc >= 0:
            sq = math.sqrt(disc)
            span(y, cx + (-B - sq) / (2 * A), cx + (-B + sq) / (2 * A), c, a)
        y += 0.5


def polygon(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    y = min(ys)
    n = len(pts)
    while y <= max(ys):
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], c, a)
        y += 0.5


def disc(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)


def line(x1, y1, x2, y2, w, c, a=1.0):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist * 2))
    for i in range(steps + 1):
        t = i / steps
        disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c, a)


def polyline(pts, w, c, a=1.0):
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], w, c, a)


def arc(cx, cy, rx, ry, a0, a1, w, c, alpha=1.0):
    steps = 60
    prev = None
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(t), cy + ry * math.sin(t))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c, alpha)
        prev = p


# palette
INK = (74, 44, 32)
ORANGE = (238, 145, 62)
ORANGE_D = (205, 108, 40)
ORANGE_L = (250, 178, 105)
CREAM = (255, 240, 214)
PINK = (244, 140, 150)
TERRA = (190, 92, 58)
TERRA_D = (150, 64, 40)
SOIL = (86, 58, 40)
SOIL_D = (62, 40, 28)
LEAF = (72, 160, 84)
LEAF_D = (46, 120, 62)
COFFEE = (96, 56, 32)
RED = (205, 62, 58)
YELLOW = (250, 205, 60)

# ---------- room ----------
for row in range(0, 660):
    t = row / 660
    c = (int(252 - 26 * t), int(231 - 30 * t), int(196 - 34 * t))
    span(row, 0, W, c)
    span(row + 0.5, 0, W, c)
# floor planks
for row in range(660, W):
    t = (row - 660) / 364
    c = (int(196 - 40 * t), int(140 - 34 * t), int(92 - 26 * t))
    span(row, 0, W, c)
    span(row + 0.5, 0, W, c)
for i, y in enumerate(range(700, W, 58)):
    line(0, y, W, y, 3, (150, 102, 62), 0.55)
    for x in range((i * 173) % 300, W, 300):
        line(x, y, x - 14, y + 58, 3, (150, 102, 62), 0.4)
polygon([(0, 640), (W, 640), (W, 668), (0, 668)], (255, 246, 226))
line(0, 640, W, 640, 4, (214, 186, 150))

# window with morning light (top right)
polygon([(716, 66), (958, 66), (958, 330), (716, 330)], (255, 252, 240))
polygon([(736, 86), (938, 86), (938, 310), (736, 310)], (186, 226, 240))
disc(878, 140, 34, (255, 224, 110))
ellipse(790, 150, 52, 20, (255, 255, 255), 0.9)
ellipse(828, 138, 38, 17, (255, 255, 255), 0.9)
ellipse(800, 292, 74, 24, (140, 198, 130))
ellipse(898, 300, 52, 18, (118, 182, 112))
line(837, 86, 837, 310, 10, (255, 252, 240))
line(736, 198, 938, 198, 10, (255, 252, 240))
polygon([(700, 330), (974, 330), (974, 350), (700, 350)], (240, 226, 200))
# sun patch on floor
polygon([(690, 700), (960, 668), (1010, 900), (760, 950)], (255, 236, 180), 0.35)

# crooked picture frame (more evidence) top left
fcx, fcy, ang = 168, 196, -0.16
ca, sa = math.cos(ang), math.sin(ang)


def rot_pt(x, y, cx, cy, a):
    return (cx + x * math.cos(a) - y * math.sin(a),
            cy + x * math.sin(a) + y * math.cos(a))


frame = [rot_pt(x, y, fcx, fcy, ang) for x, y in
         [(-108, -84), (108, -84), (108, 84), (-108, 84)]]
polygon(frame, (146, 96, 58))
inner = [rot_pt(x, y, fcx, fcy, ang) for x, y in
         [(-90, -66), (90, -66), (90, 66), (-90, 66)]]
polygon(inner, (206, 232, 238))
sun = rot_pt(48, -34, fcx, fcy, ang)
disc(sun[0], sun[1], 20, (255, 214, 92))
hill = [rot_pt(x, y, fcx, fcy, ang) for x, y in
        [(-90, 66), (-30, 6), (18, 40), (52, 10), (90, 66)]]
polygon(hill, (128, 190, 118))
# a second tiny frame fallen flat on the floor, face up, cracked corner
polygon([(96, 856), (268, 830), (300, 902), (128, 930)], (146, 96, 58))
polygon([(116, 858), (254, 838), (278, 894), (140, 916)], (206, 232, 238))
line(150, 862, 220, 900, 3, (255, 255, 255), 0.8)
line(220, 900, 196, 876, 3, (255, 255, 255), 0.8)

# rug
ellipse(512, 856, 452, 128, (176, 70, 66))
ellipse(512, 856, 420, 112, (196, 92, 80))
ellipse(512, 856, 368, 94, (222, 158, 110))
ellipse(512, 856, 316, 76, (196, 92, 80))
for k in range(28):
    t = k / 28 * 2 * math.pi
    disc(512 + 392 * math.cos(t), 856 + 102 * math.sin(t), 7, (250, 220, 170))

# soft shadows
ellipse(408, 896, 230, 42, (90, 50, 30), 0.28)
ellipse(788, 872, 210, 40, (90, 50, 30), 0.25)
ellipse(196, 884, 130, 30, (90, 50, 30), 0.22)

# ---------- chalk outline around the fallen plant ----------
for k in range(90):
    t0 = k / 90 * 2 * math.pi
    if k % 9 == 8:
        continue
    x = 796 + 216 * math.cos(t0)
    y = 838 + 84 * math.sin(t0)
    disc(x, y, 7.5, (255, 255, 250), 0.95)

# ---------- overturned flowerpot + soil + plant ----------
# soil spill mound
ellipse(742, 842, 168, 52, SOIL)
ellipse(700, 828, 110, 38, (102, 70, 48))
ellipse(820, 852, 120, 34, SOIL_D, 0.8)
import random
rng = random.Random(7)
for _ in range(130):
    x = rng.gauss(742, 105)
    y = rng.gauss(842, 26)
    disc(x, y, rng.uniform(2, 6), rng.choice([SOIL_D, (124, 90, 60), (70, 48, 34)]))
for _ in range(26):  # stray crumbs flung wide
    disc(rng.uniform(520, 990), rng.uniform(760, 940), rng.uniform(2, 5), SOIL_D, 0.85)

# sprawled plant: stems + leaves flat on floor, roots exposed
root_ball = (668, 800)
for ang_deg, ln in [(-160, 150), (-128, 185), (-96, 165), (-64, 195),
                    (-34, 170), (-8, 140), (18, 120)]:
    a = math.radians(ang_deg)
    ex = root_ball[0] + ln * math.cos(a)
    ey = root_ball[1] + ln * 0.42 * math.sin(a) + 26
    mx = (root_ball[0] + ex) / 2
    my = (root_ball[1] + ey) / 2 - 16
    polyline([root_ball, (mx, my), (ex, ey)], 7, LEAF_D)
    for s in (0.45, 0.72, 1.0):
        lx = root_ball[0] + (ex - root_ball[0]) * s
        ly = root_ball[1] + (ey - root_ball[1]) * s - 34 * math.sin(s * math.pi) - 10
        ellipse(lx, ly, 46 - 10 * s, 20 - 4 * s, LEAF, 1.0, a * 0.6 + 0.5)
        ellipse(lx, ly, 46 - 10 * s, 20 - 4 * s, LEAF_D, 0.30, a * 0.6 + 0.5)
        line(lx - 24 * math.cos(a), ly - 10 * math.sin(a),
             lx + 24 * math.cos(a), ly + 10 * math.sin(a), 3, LEAF_D, 0.7)
ellipse(root_ball[0], root_ball[1], 46, 34, SOIL_D)
for _ in range(40):
    disc(rng.gauss(root_ball[0], 30), rng.gauss(root_ball[1], 20),
         rng.uniform(2, 5), (124, 90, 60))
for k in range(9):  # dangling roots
    a = math.radians(150 + k * 22)
    line(root_ball[0], root_ball[1],
         root_ball[0] + 52 * math.cos(a), root_ball[1] + 30 * math.sin(a) + 18,
         3, (196, 164, 120))

# pot on its side, mouth facing left toward the soil
pot_c = (872, 782)
body = [(800, 724), (936, 742), (922, 838), (806, 836)]
polygon([(x, y + 6) for x, y in body], INK)
polygon(body, TERRA)
polygon([(800, 724), (936, 742), (932, 778), (802, 764)], TERRA_D, 0.55)
# rim band at mouth
ellipse(802, 780, 30, 62, TERRA_D)
ellipse(798, 780, 22, 52, (120, 52, 34))
ellipse(796, 780, 14, 40, SOIL_D)
# base ring
ellipse(930, 790, 16, 50, TERRA_D)
ellipse(934, 790, 9, 38, (120, 52, 34))
# crack on the pot
polyline([(862, 736), (850, 772), (868, 800), (856, 832)], 4, (110, 48, 32))
polyline([(850, 772), (826, 786)], 3, (110, 48, 32))
# one shard broken off
polygon([(648, 884), (700, 872), (694, 902), (656, 908)], TERRA)
polygon([(648, 884), (700, 872), (696, 886), (654, 896)], TERRA_D, 0.6)

# ---------- toppled coffee mug + spill (foreground left) ----------
ellipse(212, 892, 148, 40, COFFEE)
ellipse(258, 878, 96, 28, (118, 74, 44))
ellipse(150, 902, 70, 20, (80, 46, 26))
arc(212, 892, 118, 30, math.radians(200), math.radians(320), 6,
    (255, 226, 190), 0.5)
for x, y, r in [(96, 862, 9), (330, 908, 11), (368, 876, 7), (120, 928, 8)]:
    disc(x, y, r, COFFEE)
mug = [(96, 792), (216, 804), (206, 884), (104, 876)]
polygon([(x, y + 6) for x, y in mug], INK)
polygon(mug, RED)
polygon([(96, 792), (216, 804), (214, 832), (98, 822)], (226, 96, 88))
ellipse(100, 836, 24, 44, (168, 44, 42))
ellipse(97, 836, 16, 34, COFFEE)
arc(222, 842, 34, 38, math.radians(-80), math.radians(95), 13, RED)
arc(222, 842, 34, 38, math.radians(-80), math.radians(95), 13, INK, 0.0)
# coffee drips from mug mouth
line(88, 858, 64, 890, 8, COFFEE)
line(94, 870, 88, 900, 7, COFFEE)

# ---------- paw-print evidence trail ----------
def paw(x, y, s, c, a=0.9, rot=0.0):
    ellipse(x, y, 13 * s, 10 * s, c, a, rot)
    for dx, dy in [(-15, -11), (-5, -16), (6, -16), (15, -10)]:
        ellipse(x + dx * s, y + dy * s, 5.5 * s, 7 * s, c, a, rot)


paw(322, 946, 1.05, COFFEE, 0.9, 0.4)
paw(412, 962, 1.05, COFFEE, 0.85, -0.3)
paw(502, 946, 1.05, SOIL_D, 0.9, 0.3)
paw(590, 962, 1.05, SOIL_D, 0.9, -0.4)
paw(676, 944, 1.0, SOIL_D, 0.85, 0.35)
paw(300, 852, 0.8, COFFEE, 0.55, 0.9)

# yellow evidence tent markers (blank, no numbers)
for mx, my in [(646, 742), (238, 748)]:
    polygon([(mx - 26, my + 26), (mx, my - 30), (mx + 4, my + 26)], (214, 164, 34))
    polygon([(mx, my - 30), (mx + 30, my + 26), (mx + 4, my + 26)], YELLOW)
    line(mx, my - 30, mx + 4, my + 26, 3, (180, 134, 26))

# ---------- THE CAT: proud, chin lifted, innocent ----------
CX = 408
# tail curled around the base, tip flicking up at the side
tail_pts = []
for k in range(41):
    t = k / 40
    a = math.radians(205 - 235 * t)
    tail_pts.append((CX + 196 * math.cos(a), 838 + 62 * math.sin(a)))
polyline(tail_pts, 46, INK)
polyline(tail_pts, 38, ORANGE)
for k in range(4, 40, 7):
    x, y = tail_pts[k]
    line(x - 4, y - 18, x + 6, y + 18, 11, ORANGE_D, 0.85)
disc(tail_pts[-1][0], tail_pts[-1][1], 21, CREAM)

# haunches + body (pear, chest puffed)
ellipse(CX, 700, 188, 196, INK)
ellipse(CX, 694, 180, 190, ORANGE)
ellipse(CX - 138, 788, 84, 104, ORANGE, 1.0, 0.35)
ellipse(CX + 138, 788, 84, 104, ORANGE, 1.0, -0.35)
ellipse(CX - 138, 788, 84, 104, ORANGE_D, 0.18, 0.35)
ellipse(CX + 138, 788, 84, 104, ORANGE_D, 0.18, -0.35)
# cream chest bib, puffed out
ellipse(CX, 664, 104, 158, CREAM)
ellipse(CX, 600, 84, 96, CREAM)
for k in range(5):  # chest fluff scallops
    disc(CX - 64 + k * 32, 792 - abs(k - 2) * 10, 24, CREAM)
# body tabby stripes on flanks
for sx, sy, ln in [(-168, 640, 44), (-176, 706, 48), (168, 640, 44),
                   (176, 706, 48), (-158, 576, 36), (158, 576, 36)]:
    line(CX + sx, sy, CX + sx * 0.82, sy + 12, 13, ORANGE_D, 0.8)

# front legs straight and proud, paws together
for lx in (CX - 52, CX + 52):
    polygon([(lx - 30, 690), (lx + 30, 690), (lx + 26, 856), (lx - 26, 856)], ORANGE)
    line(lx - 29, 700, lx - 25, 850, 5, INK, 0.55)
    line(lx + 29, 700, lx + 25, 850, 5, INK, 0.55)
    ellipse(lx, 862, 40, 22, CREAM)
    line(lx - 14, 848, lx - 14, 868, 4, (196, 150, 120))
    line(lx + 14, 848, lx + 14, 868, 4, (196, 150, 120))
# soil smudge on the right front paw (the smoking gun)
ellipse(CX + 58, 856, 26, 14, SOIL, 0.85, -0.4)
disc(CX + 44, 846, 8, SOIL_D, 0.9)
disc(CX + 72, 866, 7, SOIL_D, 0.9)
# hind paws peeking at sides
ellipse(CX - 172, 868, 52, 24, CREAM)
ellipse(CX + 172, 868, 52, 24, CREAM)
for sx in (-172, 172):
    line(CX + sx - 16, 852, CX + sx - 16, 874, 4, (196, 150, 120))
    line(CX + sx + 14, 852, CX + sx + 14, 874, 4, (196, 150, 120))

# tail wrapped in FRONT of the base so it reads, cream tip up
front_tail = []
for k in range(41):
    tt = k / 40
    aa = math.radians(168 - 150 * tt)
    front_tail.append((CX + 188 * math.cos(aa), 862 + 44 * math.sin(aa)))
polyline(front_tail, 44, INK)
polyline(front_tail, 36, ORANGE)
for k in range(5, 40, 7):
    x, y = front_tail[k]
    line(x - 3, y - 16, x + 5, y + 16, 11, ORANGE_D, 0.85)
disc(front_tail[-1][0], front_tail[-1][1] - 6, 20, CREAM)
ellipse(CX + 196, 820, 24, 40, ORANGE, 1.0, -0.5)
ellipse(CX + 202, 792, 18, 26, CREAM, 1.0, -0.5)

# head, held high
HX, HY = CX, 372
# ears
for sgn in (-1, 1):
    ear = [(HX + sgn * 128, HY - 84), (HX + sgn * 152, HY - 196),
           (HX + sgn * 44, HY - 140)]
    polygon([(x, y + 5) for x, y in ear], INK)
    polygon(ear, ORANGE)
    inner_ear = [(HX + sgn * 116, HY - 96), (HX + sgn * 134, HY - 168),
                 (HX + sgn * 66, HY - 132)]
    polygon(inner_ear, PINK)
    for k in range(3):  # ear tufts
        line(HX + sgn * 148, HY - 190,
             HX + sgn * (160 + k * 8), HY - 214 + k * 10, 5, ORANGE_D)
ellipse(HX, HY, 162, 142, INK)
ellipse(HX, HY - 4, 156, 137, ORANGE)
ellipse(HX, HY - 44, 128, 92, ORANGE_L, 0.55)
# forehead tabby M stripes
for dx, ln in [(-52, 40), (-18, 52), (18, 52), (52, 40)]:
    line(HX + dx, HY - 128, HX + dx * 0.9, HY - 128 + ln, 12, ORANGE_D, 0.85)
# cheek stripes
for sgn in (-1, 1):
    line(HX + sgn * 150, HY + 6, HX + sgn * 104, HY + 16, 11, ORANGE_D, 0.8)
    line(HX + sgn * 146, HY + 44, HX + sgn * 104, HY + 46, 11, ORANGE_D, 0.8)
# cream muzzle, chin lifted high
ellipse(HX, HY + 74, 92, 62, CREAM)
ellipse(HX - 44, HY + 58, 48, 38, CREAM)
ellipse(HX + 44, HY + 58, 48, 38, CREAM)
# nose + smug mouth
polygon([(HX - 17, HY + 44), (HX + 17, HY + 44), (HX, HY + 64)], (232, 110, 124))
line(HX, HY + 64, HX, HY + 78, 5, INK)
arc(HX - 26, HY + 72, 27, 20, math.radians(8), math.radians(120), 6, INK)
arc(HX + 26, HY + 72, 27, 20, math.radians(60), math.radians(172), 6, INK)
# one coffee drop on the chin
disc(HX + 30, HY + 112, 8, COFFEE)
line(HX + 30, HY + 104, HX + 30, HY + 114, 6, COFFEE)
# eyes: half-closed, looking down the nose, supremely unbothered
for sgn in (-1, 1):
    ex = HX + sgn * 66
    ellipse(ex, HY - 6, 34, 30, (255, 255, 255))
    ellipse(ex, HY + 4, 21, 22, (70, 160, 96))
    ellipse(ex, HY + 6, 9, 17, (30, 30, 34))
    disc(ex - 6, HY - 4, 6, (255, 255, 255))
    # heavy smug eyelid covering the top half
    ellipse(ex, HY - 22, 37, 24, ORANGE)
    arc(ex, HY - 8, 35, 26, math.radians(195), math.radians(345), 7, INK)
    # raised innocent brows
    arc(ex, HY - 52, 34, 18, math.radians(205), math.radians(335), 8, ORANGE_D)
# blush
ellipse(HX - 112, HY + 52, 30, 17, PINK, 0.45)
ellipse(HX + 112, HY + 52, 30, 17, PINK, 0.45)
# whiskers, fanned with pride
for sgn in (-1, 1):
    for dy, tilt in [(-14, -26), (2, -4), (18, 20)]:
        line(HX + sgn * 62, HY + 62 + dy,
             HX + sgn * 196, HY + 58 + dy + tilt, 4, (255, 252, 244), 0.95)
# a leaf landed on the head, worn like a hat, unnoticed
ellipse(HX + 74, HY - 138, 58, 24, LEAF, 1.0, -0.55)
ellipse(HX + 74, HY - 138, 58, 24, LEAF_D, 0.3, -0.55)
line(HX + 30, HY - 112, HX + 118, HY - 164, 4, LEAF_D)
line(HX + 30, HY - 112, HX + 6, HY - 92, 5, LEAF_D)
# soil speckles on forehead
disc(HX - 88, HY - 96, 7, SOIL, 0.9)
disc(HX - 104, HY - 74, 5, SOIL_D, 0.9)

# smug sparkles around the head
def sparkle(x, y, r):
    polygon([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y),
             (x + r * 0.28, y + r * 0.28), (x, y + r),
             (x - r * 0.28, y + r * 0.28), (x - r, y),
             (x - r * 0.28, y - r * 0.28)], (255, 214, 92))


sparkle(196, 300, 26)
sparkle(618, 252, 20)
sparkle(648, 420, 15)
sparkle(168, 470, 16)

# vignette
for row in range(W):
    a = 0.16 * (abs(row - 512) / 512) ** 2
    span(row, 0, W, (70, 40, 30), a)

# ---------- downsample + PNG ----------
out = bytearray(W * W * 3)
for y in range(W):
    for x in range(W):
        r = g = b = 0
        for dy in range(SS):
            base = ((y * SS + dy) * S + x * SS) * 3
            for dx in range(SS):
                i = base + dx * 3
                r += buf[i]
                g += buf[i + 1]
                b += buf[i + 2]
        o = (y * W + x) * 3
        out[o] = r // (SS * SS)
        out[o + 1] = g // (SS * SS)
        out[o + 2] = b // (SS * SS)

raw = bytearray()
stride = W * 3
for y in range(W):
    raw.append(0)
    raw += out[y * stride:(y + 1) * stride]


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


png = (b"\x89PNG\r\n\x1a\n" +
       chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)) +
       chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
       chunk(b"IEND", b""))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "entry.png"), "wb") as f:
    f.write(png)
print("entry.png", len(png), "bytes")
