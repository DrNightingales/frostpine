# SPDX-FileCopyrightText: 2026 Petr Solovyev
# SPDX-License-Identifier: GPL-2.0-only
"""Rebuild the original pixel assets. No display, fonts or external artwork needed."""

import os
import random
from math import cos, hypot, pi, sin, tau
from pathlib import Path

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import itertools

import pygame as pg

ROOT = Path(__file__).resolve().parent / "assets"
W, H = 400, 224
rng = random.Random(211)
ri, pick, rnd = rng.randint, rng.choice, rng.random


def col(c):
    return pg.Color("#" + c) if isinstance(c, str) else c


def mix(a, b, t):
    a, b = col(a), col(b)
    t = max(0, min(t, 1))
    return tuple(round(x + (y - x) * t) for x, y in zip(a[:3], b[:3]))


def surf(w, h):
    return pg.Surface((w, h), pg.SRCALPHA)


def pt(s, c, x, y):
    s.set_at((round(x), round(y)), col(c))


def line(s, c, x, y, X, Y):
    pg.draw.line(s, col(c), (round(x), round(y)), (round(X), round(Y)))


def box(s, c, x, y, w, h):
    pg.draw.rect(s, col(c), (round(x), round(y), round(w), round(h)))


def poly(s, c, points):
    pg.draw.polygon(s, col(c), [(round(x), round(y)) for x, y in points])


def disc(s, c, x, y, r):
    pg.draw.circle(s, col(c), (round(x), round(y)), round(r))


def oval(s, c, x, y, w, h):
    pg.draw.ellipse(s, col(c), (round(x), round(y), round(w), round(h)))


def save(s, name):
    f = ROOT / (name + ".png")
    f.parent.mkdir(exist_ok=True, parents=True)
    pg.image.save(s, str(f))


def sparkle(s, x, y, tint):
    line(s, tint, x - 1, y, x + 1, y)
    line(s, tint, x, y - 2, x, y + 2)
    pt(s, "ffffec", x, y)


def sky():
    s = surf(W, H)
    stops = [
        (0, "12173d"),
        (32, "1b3261"),
        (67, "416196"),
        (94, "9e8bb7"),
        (114, "f7ada2"),
        (126, "ffccac"),
        (150, "9ca6c8"),
        (224, "223755"),
    ]
    for (a, c), (b, d) in itertools.pairwise(stops):
        for y in range(a, b):
            line(s, mix(c, d, (y - a) / (b - a)), 0, y, W, y)
    # Two folds of light. Thin vertical streaks on each folded curtain.
    for i in range(2):
        for x in range(W):
            base = (
                (22 + 18 * sin(x / 86 + 1) + 7 * sin(x / 24))
                if i == 0
                else (
                    39 + 27 * sin(x / 76 + 1) + 10 * sin(x / 38 + 0.5) + 5 * cos(x / 19)
                )
            )
            strength = (0.25 if i == 0 else 0.7) * (
                0.78 + 0.18 * sin(x / 8) + 0.12 * sin(x / 2) + 0.18 * rnd()
            )
            height = 42 + 20 * sin(x / 17) + ri(0, 6)
            for y in range(max(0, int(base - height)), int(base) + 9):
                f = base - y
                a = max(0, 1 - f / height) ** 1.85 if f >= 0 else max(0, 1 + f / 9) ** 3
                c = mix("69ffd7", "3184bf", max(0, f / height) * 1.6)
                pt(s, mix(s.get_at((x, y)), c, a * strength), x, y)
    mx, my = 272, 47
    for y in range(111):
        for x in range(mx - 66, mx + 67):
            r = hypot(mx - x, my - y)
            if r < 65:
                a = (1 - r / 65) ** 2 * 0.52 + (
                    0.06 if r < 28 else 0.025 if r < 36 else 0
                )
                pt(s, mix(s.get_at((x, y)), "ffeabd", a), x, y)
    for _ in range(177):
        x, y = ri(0, 399), ri(0, 91)
        if hypot(x - mx, y - my) < 24:
            continue
        pt(s, pick(["92bddf", "fff6d8", "76a9cd", "8fd7ea"]), x, y)
    for x, y in [
        (81, 30),
        (164, 55),
        (212, 17),
        (312, 71),
        (369, 15),
        (36, 59),
        (121, 14),
    ]:
        sparkle(s, x, y, "97e9f4")
    disc(s, "ffdc99", mx, my, 19)
    disc(s, "fff2bd", mx, my - 1, 18)
    disc(s, "fff9d8", mx - 2, my - 3, 15)
    for _ in range(24):
        x, y = ri(-14, 14), ri(-13, 15)
        if hypot(x, y) < 15 and x + y > 7:
            oval(s, "ffe9af", mx + x - 1, my + y - 1, ri(2, 5), ri(1, 3))
    # Long broken streaks of high cloud.
    for _ in range(44):
        x, y = ri(0, W), ri(62, 115)
        for j in range(ri(2, 6)):
            u, v = x + ri(-27, 20), y + ri(-3, 3)
            if not (0 <= u < W):
                continue
            tint = mix(s.get_at((u, v)), "ffc9bc", ri(1, 5) / 12)
            line(s, tint, u, v, u + ri(6, 54), v)
    save(s, "forest/sky")
    return s


def mountain(s, x, y, w, b, dark, mid, light, cap):
    # Split the shaded face into jagged facets and taper the snow fingers.
    h = b - y
    left, right = [], []
    for k in range(w + 1):
        a = k / w
        for sign, edge in ((-1, left), (1, right)):
            v = y + h * (a**0.87) + sin(k * 0.28) * 2 + sin(k * 0.7) * 1.2 + ri(-1, 1)
            edge.append((x + sign * k, round(v)))
    poly(s, mid, list(reversed(left)) + right + [(x + w, b + 6), (x - w, b + 6)])
    ridge = [
        (x, y),
        (x - w * 0.09, y + h * 0.21),
        (x + w * 0.05, y + h * 0.34),
        (x - w * 0.18, y + h * 0.58),
        (x - w * 0.09, y + h * 0.53),
        (x - w * 0.37, b),
    ]
    poly(s, dark, ridge + [(x - w, b + 6)] + list(reversed(left)))
    for k in range(0, int(w * 0.81), ri(3, 5)):
        u, v = right[k]
        r = ri(6, 23)
        poly(
            s,
            light if k < w * 0.47 else mid,
            [(u, v), (u + r, v + r * 0.95), (u + 3, v + 5), (u - 2, v + r * 0.53)],
        )
    for k in range(0, int(w * 0.52), 3):
        u, v = left[k]
        r = ri(2, 10)
        poly(s, mid, [(u, v), (u + 5, v - 1), (u - r, v + r * 1.35), (u - 2, v + 2)])
    for k in range(int(w * 0.52)):
        u, v = right[k]
        z = ri(1, 4) + max(0, int((0.32 - k / w) * 17))
        line(s, cap if k < w * 0.26 else light, u, v, u + z, v + z)
        if k % 4 == 0:
            line(s, light, u - 1, v + 2, u - 5, v + 10)
    poly(
        s,
        cap,
        [
            (x, y - 1),
            (x + 6, y + 5),
            (x + 1, y + 4),
            (x - 3, y + 8),
            (x - 2, y + 4),
            (x - 8, y + 7),
        ],
    )


def peaks():
    s = surf(W * 2, H)
    for x in range(0, 860, 48):
        mountain(
            s, x, ri(88, 111), ri(54, 85), 139, "706f9b", "9889ae", "c6a9bf", "ffcfb3"
        )
    for x, y, w in [
        (0, 69, 137),
        (96, 87, 104),
        (133, 71, 103),
        (303, 90, 88),
        (357, 72, 115),
        (434, 83, 115),
        (542, 91, 92),
        (605, 62, 107),
        (744, 86, 120),
        (800, 69, 137),
    ]:
        mountain(s, x, y, w, 144, "414d7c", "646897", "a9aed0", "f6dacc")
    for x in range(W * 2):
        top = 123 + int(
            5 * sin(x * tau / 200) + 4 * sin(x * tau / 100) + 2 * sin(x * tau / 50)
        )
        line(s, "475982", x, top + ri(-2, 1), x, 166)
        if rnd() < 0.5:
            line(s, "475982", x, top - ri(2, 6), x, top)
    save(s, "forest/range")
    return s


def little_tree(s, x, y, h, c):
    line(s, c, x, y - h, x, y)
    for i in range(3, h):
        a = i / h
        w = max(1, int((0.8 + 0.35 * sin(i * 0.94) + rnd() * 0.45) * a * h * 0.16))
        line(s, c, x - w, y - h + i, x + w, y - h + i)
        if rnd() < 0.36:
            line(s, c, x, y - h + i - 2, x + w + 1, y - h + i + 1)


def lake():
    s = surf(800, H)
    for layer in range(2):
        for x in range(800):
            y = (
                int(138 + 3 * sin(tau * x / 200 + layer) + 2 * sin(tau * x / 100))
                + layer * 5
            )
            c = ["375378", "263f62"][layer]
            line(s, c, x, y, x, 146)
            if rnd() < 0.43:
                little_tree(s, x, y, ri(5, 19) + int(6 * cos(x / 42)), c)
    for y in range(146, H):
        line(s, mix("7da4be", "294567", (y - 146) / 36), 0, y, 800, y)
    for y in range(146, 177):
        for x in range(800):
            q = s.get_at((x, 145 - (y - 146)))
            if q.a:
                pt(s, mix(s.get_at((x, y)), q, 0.66 - 0.013 * (y - 146)), x, y)
    for _ in range(510):
        x, y = ri(0, 799), ri(146, 179)
        c = mix(s.get_at((x, y)), pick(["bde1da", "263e61", "8fa8cb"]), rnd() * 0.56)
        line(s, c, x, y, x + ri(1, 13), y)
    for x in range(0, 800, 4):
        line(s, pick(["a6cbdc", "87adca"]), x, 145, x + ri(2, 6), 145)
    save(s, "forest/lake")
    return s


def fir(s, x, b, h, kind):
    # Fan out downward-pointing whorls, keeping an uneven silhouette.
    palettes = [
        ("243952", "253f60", "355777", "577c9b", "94bbd2", "b9dbe5"),
        ("112039", "152b47", "1e4260", "355c79", "6999b5", "a7d4e4"),
        ("0c162b", "0d1f36", "17324a", "21445c", "416986", "79a7bf"),
    ]
    ink, base, needle, ice, snow, lit = palettes[kind]
    y = b - h
    thickness = max(1, h // 33)
    box(s, ink, x - thickness // 2, y, thickness, h)
    line(s, needle, x + thickness // 2, y + 2, x + thickness // 2, b)
    for offset in range(4, h - h // 7, max(4, h // 18)):
        t = offset / h
        for sign in (-1, 1):
            yy = y + offset + ri(-2, 2)
            w = max(3, int((0.018 + t**0.79 * 0.224) * h * (0.7 + rnd() * 0.44)))
            z = int(w * 0.37) + ri(2, 5)

            def branch(c, pts, sign=sign, yy=yy):
                poly(s, c, [(x + sign * i, yy + j) for i, j in pts])

            branch(
                ink,
                [
                    (0, -4),
                    (w * 0.6, z * 0.59),
                    (w, z),
                    (w - 2, z + 2),
                    (w * 0.82, z + 1),
                    (w * 0.89, z + 4),
                    (w * 0.45, z),
                    (w * 0.55, z + 4),
                    (0, z * 0.8),
                ],
            )
            branch(base, [(0, -5), (w, z), (w * 0.48, z - 1), (w * 0.21, z), (0, 3)])
            for j in range(2, w, 2):
                v = int(j * z / w)
                n = ri(1, max(2, int(w / 6)))
                branch(
                    pick([needle, base, ink]),
                    [(j - 3, v - 1), (j, v - 2), (j + n, v + n), (j, v + 1)],
                )
            if rnd() > 0.13:
                a = ri(0, w // 2)
                for j in range(a, w):
                    k = int(j * z / w) - 2 + round(sin(j * 0.73) * 0.7)
                    height = ri(1, 2) + int(w * 0.05)
                    line(s, ice, x + sign * j, yy + k, x + sign * j, yy + k + height)
                    if j > a + 1 and j < w - 1 and rnd() > 0.13:
                        line(s, snow, x + sign * j, yy + k - 1, x + sign * j, yy + k)
                        if j % 5 < 3:
                            pt(s, lit, x + sign * j, yy + k - 1)
            if w > 8:
                for j in range(4, w, 4):
                    v = int(j * z / w) + ri(0, 2)
                    line(
                        s, needle, x + sign * j, yy + v, x + sign * (j + 2), yy + v + 2
                    )
    line(s, snow, x, y, x, y + 5)
    pt(s, lit, x, y - 1)


def woods():
    s = surf(800, H)
    for center, span in [(30, 115), (360, 95), (550, 70), (730, 70)]:
        for i in range(24):
            x = center + ri(-span, span)
            h = ri(22, 57) + int(25 * (1 - abs(x - center) / span))
            little_tree(s, x, ri(160, 172), h, "213e5c")
    for x, h in [
        (4, 128),
        (40, 102),
        (59, 155),
        (87, 91),
        (111, 64),
        (127, 47),
        (313, 53),
        (341, 115),
        (367, 134),
        (394, 98),
        (442, 77),
        (471, 130),
        (526, 118),
        (558, 53),
        (647, 58),
        (691, 130),
        (739, 68),
        (785, 125),
    ]:
        fir(s, x, ri(165, 174), h, 0)
    save(s, "forest/woods")
    front = surf(800, H)
    for x, h in [
        (3, 223),
        (38, 178),
        (69, 115),
        (101, 65),
        (289, 34),
        (325, 88),
        (363, 162),
        (391, 221),
        (448, 150),
        (473, 87),
        (566, 42),
        (603, 92),
        (637, 159),
        (674, 211),
        (731, 107),
        (778, 64),
    ]:
        fir(front, x, ri(175, 186), h, 1 if h < 195 else 2)
    save(front, "forest/spruce")
    return s, front


def rock(s, x, b, w, h):
    a = x + w // 3
    poly(
        s,
        "0d192d",
        [
            (x, b),
            (x + 1, b - h // 2),
            (a, b - h),
            (x + w - 5, b - h + 1),
            (x + w, b - 3),
            (x + w, b),
        ],
    )
    poly(
        s,
        "1c334e",
        [
            (x + 1, b - 2),
            (x + 2, b - h // 2),
            (a, b - h + 1),
            (x + w - 6, b - h + 2),
            (a + 3, b - 3),
        ],
    )
    poly(
        s,
        "30506a",
        [
            (x + 2, b - 4),
            (x + 3, b - h // 2),
            (a, b - h + 1),
            (a + 5, b - h + 2),
            (a, b - 5),
        ],
    )
    poly(
        s,
        "6289aa",
        [
            (x + 1, b - h // 2),
            (a, b - h - 1),
            (x + w - 5, b - h - 1),
            (x + w - 2, b - h + 5),
            (a, b - h + 3),
        ],
    )
    poly(
        s,
        "a4cfe4",
        [
            (x + 1, b - h // 2),
            (a, b - h - 2),
            (x + w - 6, b - h - 2),
            (x + w - 4, b - h + 2),
            (a + 1, b - h + 1),
        ],
    )
    line(s, "eafaff", a, b - h - 2, x + w - 7, b - h - 2)


def trail():
    # 32 x 48 material tiles. Equal heights at both ends allow reordering.
    sheet = surf(32 * 8, 48)
    for n in range(8):
        s = surf(32, 48)
        s.fill("#101c32")
        for y in range(10, 48, 9):
            x = ri(-14, -3)
            while x < 32:
                w = ri(8, 21)
                h = ri(5, 9)
                z = y + ri(-2, 1)
                c = pick(["182943", "243653", "21314e", "192b43", "162338"])
                poly(
                    s,
                    c,
                    [
                        (x, z + 2),
                        (x + 3, z),
                        (x + w - 2, z),
                        (x + w, z + 3),
                        (x + w - 3, z + h),
                        (x + 1, z + h),
                    ],
                )
                line(s, mix(c, "466184", 0.4), x + 2, z + 1, x + w - 4, z + 1)
                line(s, "15223a", x + 3, z + h, x + w - 3, z + h)
                x += w
        for i in range(33):
            x, y = ri(0, 31), ri(10, 47)
            box(s, pick(["354664", "14223b", "101c32"]), x, y, ri(1, 3), ri(1, 2))
        for x in range(32):
            a = sin(x * pi / 31)
            depth = 10 + round(a * (sin(x * 0.35 + n) * 2 + ri(-1, 1)))
            line(s, "3e567d", x, 0, x, depth + ri(1, 4))
            line(s, "608db6", x, 0, x, depth + 1)
            line(s, "92bfdf", x, 0, x, depth - 1)
            line(s, "c0e1f3", x, 0, x, depth - 3 + ri(0, 1))
            line(s, "e6f7fa", x, 0, x, ri(1, 3))
        for i in range(9):
            x, y = ri(0, 31), ri(1, 6)
            line(s, pick(["95c1de", "fafbea", "a6d2e7"]), x, y, x + ri(1, 5), y)
        if n % 3 != 1:
            for i in range(ri(1, 4)):
                x = ri(2, 29)
                h = ri(13, 25)
                poly(s, "5789b2", [(x - 2, 10), (x, h), (x + 2, 9)])
                line(s, "a7dfe9", x - 1, 10, x, h - 1)
        sheet.blit(s, (n * 32, 0))
    save(sheet, "terrain/trail")
    # Snowbank and brush behind the path.
    s = surf(800, 32)
    for x in range(800):
        y = round(
            13 + 3 * sin(x * tau / 80) + 2 * cos(x * tau / 40) + sin(x * tau / 25)
        )
        line(s, "577ba2", x, y, x, 31)
        line(s, "78a3c6", x, y, x, 22)
        line(s, "abcee3", x, y, x, y + ri(1, 3))
        if x % 4 == 0:
            line(s, "345271", x, ri(18, 25), x + ri(1, 4), ri(22, 25))
    for x in (
        4,
        38,
        72,
        97,
        286,
        328,
        366,
        390,
        438,
        469,
        559,
        595,
        638,
        677,
        728,
        772,
    ):
        for i in range(4):
            rock(s, x + ri(-14, 7), ri(19, 25), ri(10, 24), ri(7, 15))
    for _ in range(155):
        x = ri(0, 799)
        if 137 < x < 248:
            continue
        y = ri(20, 29)
        for i in range(ri(3, 8)):
            u, v = x + ri(-7, 7), y - ri(4, 12)
            line(s, pick(["253a52", "21435e", "396573"]), x, y, u, v)
            line(s, "a4c7d9", u, v, u + 1, v)
            if rnd() < 0.11:
                box(s, "932c40", u, v - 1, 2, 2)
                pt(s, "ff7951", u, v - 1)
    for x in range(800):
        y = round(24 + 2 * sin(x * tau / 50) + 1.5 * cos(x * tau / 20))
        line(s, "add3ec", x, y, x, 31)
        line(s, "d7eef6", x, y, x, y + ri(1, 2))
    save(s, "terrain/bank")
    bank = s
    # Deep foreground, cut into isolated patches to leave the ledge visible.
    s = surf(800, 38)
    for i in range(110):
        x = ri(0, 799)
        y = int(30 + 7 * sin(x * tau / 160))
        for _ in range(7):
            u, v = ri(-9, 9), ri(2, 13)
            poly(
                s,
                "0a1729",
                [(x - 5, 38), (x + u, y - v), (x + u * 0.44, y), (x + 3, 38)],
            )
            line(s, "1d3950", x + u, y - v, x + u * 0.58, y - v * 0.5)
    for x in range(800):
        line(s, "0a1729", x, round(29 + 6 * sin(x * tau / 160) + ri(-2, 2)), x, 38)
    save(s, "terrain/brush")
    s = surf(48, 64)
    # A trail lantern with carved wood, copper bands and a little snow cap.
    box(s, "12172b", 16, 18, 6, 45)
    box(s, "553449", 17, 19, 3, 44)
    line(s, "be6652", 21, 24, 21, 55)
    box(s, "1d2132", 13, 17, 26, 4)
    line(s, "c06846", 22, 20, 37, 20)
    poly(s, "201f33", [(21, 30), (21, 26), (28, 20), (31, 20)])
    line(s, "74444a", 21, 27, 28, 21)
    box(s, "c4deed", 12, 15, 27, 2)
    box(s, "fff4d8", 14, 14, 20, 2)
    box(s, "c4deed", 17, 12, 6, 3)
    line(s, "482b38", 34, 20, 34, 25)
    box(s, "311f32", 28, 26, 13, 16)
    box(s, "f27835", 29, 27, 11, 14)
    box(s, "ffb745", 30, 28, 9, 12)
    box(s, "fff6b8", 32, 28, 5, 11)
    for y in (28, 34, 39):
        line(s, "ffce68", 30, y, 38, y)
    for x in (30, 38):
        line(s, "ab4b30", x, 27, x, 40)
    box(s, "472635", 27, 25, 15, 3)
    box(s, "854445", 29, 24, 11, 2)
    box(s, "edac70", 30, 23, 9, 2)
    box(s, "472635", 27, 40, 15, 2)
    box(s, "b34e33", 32, 42, 5, 2)
    line(s, "f3432a", 34, 44, 34, 49)
    for y in (32, 35, 51):
        box(s, "c06e49", 15, y, 8, 2)
    rock(s, 6, 64, 24, 9)
    save(s, "terrain/lantern")
    halo = surf(84, 84)
    for x in range(84):
        for y in range(84):
            a = max(0, 1 - hypot(x - 42, y - 42) / 42) ** 2.7
            pt(halo, (round(155 * a), round(71 * a), round(18 * a), 255), x, y)
    save(halo, "terrain/glow")
    return bank


# The slash uses a wider canvas so the VFX can move past the normal sprite.
# Keyed offsets are in sprite pixels, relative to the foot anchor.
SLASH_POSES = [
    # height, lean, back foot, front foot, cuff, tip
    (1, 1, -9, 8, (3, -26), None),
    (3, -1, -11, 9, (8, -27), None),
    (5, -2, -13, 10, (11, -29), None),
    (1, 0, -14, 12, (10, -48), (-9, -84)),
    (0, 4, -15, 15, (20, -44), (50, -70)),
    (3, 8, -16, 18, (26, -33), (69, -34)),
    (5, 9, -16, 18, (25, -25), (65, -9)),
    (5, 8, -16, 18, (24, -23), (62, -5)),
    (4, 6, -15, 17, (21, -25), (59, -11)),
    (2, 4, -13, 14, (16, -29), (54, -32)),
    (1, 2, -11, 11, (10, -27), None),
    (0, 0, -9, 8, (-2, -24), None),
]


# Pixel offsets for the three beats of the aurora animation. x is the
# character's drift within the cel. The last two columns key the sleeve
# and the luminous edge. None shows the closed costume instead.
COMBO_POSES = [
    (0, 0, 0, -9, 8, (-5, -24), None),
    (0, 1, 1, -9, 8, (2, -25), None),
    (-1, 2, 1, -9, 9, (8, -25), None),
    (-2, 4, 2, -9, 10, (11, -24), None),
    (-2, 4, 2, -9, 10, (11, -24), None),
    (0, 4, 3, -11, 12, (15, -24), (28, -27)),
    (5, 4, 6, -16, 14, (23, -26), (57, -30)),
    (9, 3, 7, -20, 13, (26, -31), (69, -38)),
    (9, 3, 7, -20, 13, (26, -31), (69, -38)),
    (9, 2, 6, -20, 13, (24, -34), (64, -50)),
    (8, 1, 4, -18, 14, (18, -36), (49, -65)),
    (7, 0, 2, -15, 15, (15, -38), (37, -74)),
    (7, -1, 2, -14, 15, (16, -41), (32, -80)),
    (9, 0, 4, -16, 15, (21, -39), (56, -65)),
    (12, 3, 7, -19, 16, (26, -28), (68, -23)),
    (13, 5, 8, -20, 15, (23, -22), (60, -4)),
    (13, 5, 8, -20, 15, (23, -22), (60, -4)),
    (13, 4, 7, -20, 15, (21, -22), (59, -5)),
    (12, 4, 5, -19, 16, (17, -21), (55, -4)),
    (10, 5, 3, -17, 18, (14, -21), (52, -5)),
    (10, 5, 3, -17, 18, (14, -21), (52, -5)),
    (12, 4, 6, -19, 16, (23, -23), (65, -14)),
    (17, 1, 8, -23, 16, (27, -36), (66, -50)),
    (20, -2, 5, -21, 13, (19, -46), (34, -86)),
    (20, -2, 4, -21, 13, (18, -46), (31, -86)),
    (18, -1, 3, -19, 14, (17, -42), (35, -80)),
    (16, 0, 2, -17, 14, (18, -37), (46, -68)),
    (13, 1, 2, -14, 13, (19, -32), (57, -45)),
    (9, 2, 1, -11, 12, (16, -28), (41, -34)),
    (6, 2, 1, -11, 11, (11, -26), None),
    (3, 1, 0, -10, 10, (8, -27), None),
    (1, 0, 0, -9, 8, (0, -25), None),
]


def aurora(s, i, foreground):
    """Paint the three magic trails and their drifting flecks in sprite space."""
    ox, oy = 80, 104
    dx, dy, *_ = COMBO_POSES[i]
    if foreground and i in (3, 4, 5, 29, 30):
        x, y = ox + dx + 8, oy + dy - 27
        size = {3: 3, 4: 9, 5: 4, 29: 5, 30: 2}[i]
        line(s, "8efffa", x - size * 2, y, x + size * 2, y)
        line(s, "d4ffff", x, y - size, x, y + size)
        sparkle(s, x, y, "fffada")

    def streak(curve, head, tail, width, opacity, colors):
        # Nested, tapered polygons keep a hard white core on the pixel grid.
        def band(offset, thickness, color, alpha):
            outer, inner = [], []
            for n in range(49):
                u = n / 48
                t = tail + (head - tail) * u
                x, y = curve(t)
                a, b = curve(t + 0.002)
                length = hypot(a - x, b - y)
                nx, ny = (b - y) / length, (x - a) / length
                w = thickness * sin(pi * u) ** 0.7 * (0.42 + 0.9 * u)
                outer.append((ox + x + nx * offset, oy + y + ny * offset))
                inner.append((ox + x + nx * (offset + w), oy + y + ny * (offset + w)))
            poly(s, (*col(color)[:3], round(opacity * alpha)), outer + inner[::-1])

        band(-4, width + 10, colors[0], 0.25)
        band(-1, width + 3, colors[0], 0.72)
        band(0, width, colors[1], 1)
        band(0, width * 0.5, "f6ffff", 1)
        band(-4, 1.3, colors[1], 0.9)
        band(width + 3, 1.4, "ddfffe", 0.8)

    if not foreground:
        # The first ribbon grows out of the costume's waist glint.
        if 5 <= i <= 11:

            def flash(t):
                return 6 + 84 * t, -23 + 7 * sin(pi * t) - 21 * t * t

            head, tail, w, a = [
                (0.26, 0, 3, 200),
                (0.67, 0, 7, 248),
                (0.92, 0, 12, 255),
                (0.98, 0.06, 10, 242),
                (1, 0.22, 7, 210),
                (1, 0.45, 4, 158),
                (1, 0.72, 2, 85),
            ][i - 5]
            streak(flash, head, tail, w, a, ("139bdc", "67fff2"))
        if 12 <= i <= 18:

            def violet(t):
                a = -1.52 + 1.98 * t
                return 17 + 66 * cos(a), -27 + 57 * sin(a)

            head, tail, w, a = [
                (0.19, 0, 2, 140),
                (0.47, 0, 7, 240),
                (0.82, 0, 13, 255),
                (1, 0.05, 12, 255),
                (1, 0.14, 9, 214),
                (1, 0.37, 4, 142),
                (1, 0.62, 2, 75),
            ][i - 12]
            streak(violet, head, tail, w, a, ("645cef", "d7baff"))
        if 21 <= i <= 28:

            def crescent(t):
                a = 0.39 - 2.46 * t
                return 19 + 73 * cos(a), -29 + 62 * sin(a)

            head, tail, w, a = [
                (0.11, 0, 4, 180),
                (0.38, 0, 12, 251),
                (0.82, 0, 18, 255),
                (0.97, 0.04, 17, 255),
                (1, 0.14, 12, 223),
                (1, 0.31, 8, 180),
                (1, 0.47, 4, 130),
                (1, 0.68, 2, 68),
            ][i - 21]
            streak(crescent, head, tail, w, a, ("1bb6de", "92fff4"))
        return

    for start, color in ((6, "88ffff"), (14, "dfbeff"), (22, "ffdf89")):
        age = i - start
        if not 0 <= age <= 6:
            continue
        rng_fx = random.Random(310 + start)
        for k in range(30):
            x0 = rng_fx.randint(20, 70)
            y0 = rng_fx.randint(-42, -22) if start == 6 else rng_fx.randint(-68, -16)
            x = ox + x0 + age * rng_fx.uniform(1, 4.7)
            y = oy + y0 - age * rng_fx.uniform(-1, 4) + age * age * 0.37
            if age > rng_fx.randint(2, 6):
                continue
            if k % 6 == 0 and age in (1, 2):
                sparkle(s, round(x), round(y), color)
            else:
                line(s, color, x, y, x + max(0, 3 - age), y - 1)
        for k in range(15):
            x = (
                ox
                + dx
                + rng_fx.choice([-1, 1])
                * (rng_fx.randint(10, 21) + age * rng_fx.randint(2, 6))
            )
            y = oy - 2 - round(sin(age * pi / 7) * rng_fx.randint(1, 10))
            line(s, "edffff", x, y, x + max(0, 4 - age), y)


def frost_arc(s, i):
    # A succession of tapered crescents, held for one cel each.
    if not 3 <= i <= 8:
        return
    start, end, width, opacity = [
        (-137, -98, 4, 185),
        (-143, -43, 10, 244),
        (-130, -9, 15, 255),
        (-102, 15, 14, 244),
        (-61, 19, 9, 180),
        (-28, 22, 4, 105),
    ][i - 3]

    def point(a, inset=0):
        a *= pi / 180
        return (64 + (70 - inset) * cos(a), 72 + (60 - inset) * sin(a))

    def ribbon(begin, finish, inset, thickness, color, alpha):
        path = []
        inner = []
        for j in range(65):
            t = j / 64
            a = begin + (finish - begin) * t
            v = sin(pi * t) ** 0.7 * (0.4 + t)
            path.append(point(a, inset))
            inner.append(point(a, inset + v * thickness))
        poly(s, (*col(color)[:3], round(opacity * alpha)), path + inner[::-1])

    ribbon(start, end, -4, width + 12, "14a6e9", 0.22)
    ribbon(start, end, -1, width + 5, "16cbdc", 0.62)
    ribbon(start, end, 0, width, "55fff2", 0.9)
    ribbon(start + 2, end, 0, width * 0.56, "f2ffff", 1)
    ribbon(start + 12, end - 3, -4, 1.3, "affff6", 0.95)
    ribbon(start + 6, end - 9, width + 4, 2.1, "62f9ff", 0.85)
    if i in (4, 5, 6):
        ribbon(start + 26, end - 4, width + 8, 1.3, "e5ffff", 1)


def slash_arm(s, i, lean, dy, grounded, combo=False):
    """Draw the moving sleeve and luminous cel on top of the costume."""
    if combo:
        dx, _, _, _, _, (hx, hy), tip = COMBO_POSES[i]
        ox, oy = 80 + dx, 104
    else:
        _, _, _, _, (hx, hy), tip = SLASH_POSES[i]
        ox, oy = 64, 96
    hx += ox
    hy += oy
    shoulder = (ox - 5 + lean, oy - 35 + dy)
    elbow = (round((shoulder[0] + hx) * 0.5) - 2, round((shoulder[1] + hy) * 0.5) + 5)
    ink = "0a1024"
    if tip:
        tx, ty = tip[0] + ox, tip[1] + oy
        u, v = pg.Vector2(tx - hx, ty - hy).normalize()

        def local(a, b):
            return hx + a * u - b * v, hy + a * v + b * u

        m = ((hx + tx) / 2 - v * 2, (hy + ty) / 2 + u * 2)
        poly(
            s,
            ink,
            [
                local(3, -2),
                (m[0] + v * 2, m[1] - u * 2),
                (tx, ty),
                (m[0] - v * 2, m[1] + u * 2),
                local(3, 3),
            ],
        )
        poly(
            s,
            "65d8f8",
            [local(4, -1), m, (tx, ty), (m[0] - v * 1.6, m[1] + u * 1.6), local(4, 2)],
        )
        line(s, "ffffff", *local(4, 0), *m)
        line(s, "ffffff", *m, tx, ty)
        line(s, ink, *local(-9, 0), *local(5, 0))
        line(s, "fa9a47", *local(-9, 1), *local(5, 1))
        line(s, ink, *local(3, -5), *local(3, 5))
        line(s, "ffe48c", *local(4, -4), *local(4, 4))
    for c, w in ((ink, 10), ("176075", 8), ("2c8990", 5)):
        pg.draw.line(s, col(c), shoulder, elbow, w)
        disc(s, c, *elbow, w // 2)
    for c, w in ((ink, 7), ("204967", 5)):
        pg.draw.line(s, col(c), elbow, (hx, hy), w)
    line(s, "80dacd", shoulder[0] - 3, shoulder[1], elbow[0] - 2, elbow[1])
    x, y = shoulder
    poly(s, "ffe39b", [(x, y - 2), (x + 2, y), (x, y + 2), (x - 2, y)])
    pt(s, "295e73", x, y)
    dx, dy = pg.Vector2(hx - elbow[0], hy - elbow[1]).normalize()
    x, y = hx - 4 * dx, hy - 4 * dy
    line(s, "ffce65", x + dy * 3, y - dx * 3, x - dy * 3, y + dx * 3)
    box(s, ink, hx - 2, hy - 2, 6, 6)
    box(s, "ec9667", hx - 1, hy - 1, 4, 3)
    line(s, "ffe3a2", hx - 1, hy - 1, hx + 2, hy - 1)
    if combo:
        return
    if i in (1, 2, 10):
        x, y = 81, 65 + SLASH_POSES[i][0]
        if i == 2:
            line(s, "fff1a4", x - 7, y, x + 7, y)
            line(s, "fff1a4", x, y - 6, x, y + 6)
        sparkle(s, x, y, "ffffff")
    if 4 <= i <= 10:
        # Fixed fleck seeds keep each particle coherent between cels.
        sparks = random.Random(827)
        for k in range(26):
            age = i - 4 - sparks.randrange(3)
            start_x = sparks.randint(14, 62)
            y = sparks.randint(-66, -20)
            speed = sparks.randint(2, 5)
            if not 0 <= age <= 4:
                continue
            x = 64 + start_x + age * speed
            y = 96 + y + age * (age - 1)
            tint = "baffff" if k % 3 else "ffcf6d"
            line(s, tint, x, y, x + max(0, 3 - age), y - 1)
            if age == 1 and k % 4 == 0:
                sparkle(s, x, y, tint)
        if not grounded:
            return
        for k in range(18):
            age = i - 4
            x = 64 + sparks.choice([-1, 1]) * (
                sparks.randint(10, 21) + age * sparks.randint(2, 6)
            )
            y = 94 - round(sin(age * pi / 7) * sparks.randint(1, 10))
            if y >= 94 and age > 3:
                continue
            line(s, "edffff", x, y, x + max(0, 4 - age), y)


def hero(state, i):
    combo = state == "combo"
    slashing = combo or state in ("slash", "air_slash")
    running = state == "run"
    airborne = state == "jump"
    ink = "0a1024"
    shade = "15203c"
    cloth = "24375a"
    rim = "4983a0"
    teal = "379fa9"
    silver = "9fe9df"
    gold = "ffbf50"
    flame = "e62d37"

    def p(c, *ps):
        poly(s, c, [(bx + x, by + y) for x, y in ps])

    def l(c, x, y, u, v):
        line(s, c, bx + x, by + y, bx + u, by + v)

    def r(c, x, y, w, h):
        box(s, c, bx + x, by + y, w, h)

    def dot(c, x, y):
        pt(s, c, bx + x, by + y)

    if combo:
        s = surf(192, 120)
        bx, by = 80 + COMBO_POSES[i][0], 104
        phase = tau * i / 16
    elif slashing:
        s = surf(160, 112)
        bx, by = 64, 96
        phase = tau * i / len(SLASH_POSES)
    else:
        s = surf(96, 72)
        bx, by = 56, 68
        phase = tau * i / 8

    # Foot and knee keys around an eight-pose running cycle.
    runfeet = [
        (9, -13, 15, -3),
        (6, -10, 7, 0),
        (1, -12, -3, 0),
        (-6, -13, -13, -4),
        (-10, -15, -19, -10),
        (-5, -14, -14, -16),
        (4, -15, -7, -13),
        (10, -17, 4, -10),
    ]
    leaps = [
        ((6, -10, 10, 0), (-6, -10, -10, 0)),
        ((9, -15, 6, -5), (-6, -11, -13, -2)),
        ((11, -17, 9, -7), (-6, -12, -14, -5)),
        ((11, -18, 8, -9), (-7, -12, -16, -7)),
        ((10, -17, 9, -6), (-6, -11, -14, -5)),
        ((8, -15, 9, -3), (-7, -11, -12, -2)),
        ((7, -10, 11, 0), (-6, -10, -10, 0)),
        ((6, -11, 10, 0), (-6, -12, -10, 0)),
    ]
    if slashing:
        pose = COMBO_POSES[i][1:] if combo else SLASH_POSES[i]
        dy, lean, back, front, _, _ = pose
        if state == "air_slash":
            near, far = leaps[3]
        else:
            near = (back + 4, -12 + dy // 2, back, 0)
            far = (front + 1, -13 + dy // 2, front, 0)
        if combo:
            aurora(s, i, False)
        else:
            frost_arc(s, i)
    elif running:
        lift = [-1, 2, 1, -1] * 2
        dy = lift[i]
        near, far = runfeet[i], runfeet[(i + 4) % 8]
    elif airborne:
        dy = [4, 0, -1, -1, 0, 1, 5, 2][i]
        near, far = leaps[i]
    else:
        dy = [0, 0, -1, -1, -1, 0, 1, 1][i]
        near = (-6, -12, -9, 0)
        far = (6, -12, 8, 0)

    def leg(key, side, light):
        k, v, x, y = key
        hip = side * 3
        base = cloth if light else shade
        p(
            ink,
            (hip - 6, -24 + dy),
            (hip + 5, -24 + dy),
            (k + 5, v - 1),
            (x + 2, y - 2),
            (x - 3, y - 2),
            (k - 5, v + 1),
        )
        p(
            base,
            (hip - 4, -23 + dy),
            (hip + 4, -23 + dy),
            (k + 4, v - 1),
            (k + 1, v + 2),
            (k - 4, v),
        )
        p(shade, (hip - 4, -22 + dy), (k + 1, v - 1), (k - 4, v + 1))
        l(rim if light else cloth, hip + 3, -21 + dy, k + 3, v - 2)
        p(
            ink,
            (x - 3, y - 5),
            (x + 1, y - 5),
            (x + 3, y - 3),
            (x + 6, y - 2),
            (x + 6, y - 1),
            (x - 3, y - 1),
        )
        l("865356", x - 2, y - 2, x + 4, y - 2)
        l("ffb971" if light else "946457", x + 2, y - 3, x + 4, y - 3)
        for t in (0, 0.28, 0.56):
            a = round((x - k) * t + k)
            b = round((y - 4 - v) * t + v + 1)
            l("9fb5cb" if light else "556986", a - 2, b, a + 1, b - 1)
        if light:
            l("88b9cc", k - 4, v - 1, k - 3, v - 3)

    leg(far, 1, False)
    leg(near, -1, True)
    by += dy
    if not slashing:
        lean = 5 if running else 3 if airborne else 0
    swing = round(-8 * cos(phase)) if running else -3 if airborne else 0
    # Far sleeve and glove.
    hand = 3 if slashing else 12 - swing
    p(
        ink,
        (3, -39),
        (9 + lean, -38),
        (13 + lean, -31),
        (hand + 3, -25),
        (hand, -21),
        (5, -24),
        (1, -31),
    )
    p(
        "1f465d",
        (6, -37),
        (9 + lean, -35),
        (11 + lean, -31),
        (hand + 2, -26),
        (hand - 2, -25),
        (4, -30),
    )
    l(rim, 9 + lean, -35, 12 + lean, -31)
    r(ink, hand - 1, -26, 5, 5)
    r("e59a71", hand, -25, 3, 2)
    # Long split coat behind the waist.
    tail = -18 - (6 if running else 0) + round(sin(phase) * 2)
    p(
        ink,
        (-6, -28),
        (-10, -23),
        (tail, -15),
        (tail + 5, -15),
        (tail + 2, -12),
        (-5, -12),
        (4, -18),
        (9, -14),
        (13, -15),
        (8, -25),
    )
    p(
        "11445a",
        (-6, -26),
        (tail + 2, -16),
        (-11, -17),
        (tail + 6, -13),
        (-6, -14),
        (0, -23),
    )
    p(teal, (-8, -24), (tail + 2, -16), (-9, -19), (-13, -16), (-8, -17))
    l("5ad6cf", tail + 5, -14, -6, -15)
    p(
        ink,
        (-7 + lean, -39),
        (6 + lean, -41),
        (10 + lean, -34),
        (7, -23),
        (-8, -23),
        (-10 + lean, -32),
    )
    p(cloth, (-6 + lean, -38), (6 + lean, -39), (9 + lean, -33), (6, -25), (-7, -25))
    p("316678", (-7 + lean, -37), (2 + lean, -36), (-3, -25), (-7, -25))
    p("162842", (2 + lean, -37), (6, -27), (-1, -30))
    l("91cbd0", 5 + lean, -38, 0, -29)
    l(teal, 5 + lean, -37, 1, -29)
    l("acdbdc", 8 + lean, -34, 6, -28)
    r(ink, -8, -28, 16, 5)
    r("914337", -7, -27, 14, 2)
    l(gold, -6, -25, 7, -26)
    r("ffe386", 4, -27, 3, 3)
    # Scabbard stays attached to the costume.
    tip = -35 if running else -33
    ty = -12 + round(sin(phase) * 1.6) if running else -9
    p(
        ink,
        (tip - 1, ty - 1),
        (tip + 1, ty + 2),
        (0, -21),
        (9, -25),
        (8, -29),
        (-3, -24),
    )
    l("50344a", tip + 1, ty, -1, -22)
    l("a14742", tip + 2, ty - 1, 3, -25)
    l("d29158", tip + 1, ty - 1, tip + 2, ty + 1)
    l("efa74e", -4, -22, -3, -20)
    if not slashing or pose[-1] is None:
        p(ink, (6, -26), (21, -33), (22, -30), (8, -23))
        l("bc663b", 8, -26, 21, -32)
        l("693342", 8, -25, 21, -31)
        for k in range(5):
            l("ffcf74", 11 + k * 2, -27 - k, 11 + k * 2, -26 - k)
        l(ink, 5, -30, 10, -22)
        l(gold, 6, -30, 10, -23)
        l("fff9ae", 6, -30, 7, -28)
    if not slashing:
        # Near sleeve, cuff and crest.
        xx = -6 + swing
        p(
            ink,
            (-7 + lean, -39),
            (-2 + lean, -38),
            (xx + 4, -29),
            (xx + 4, -23),
            (xx, -20),
            (xx - 6, -25),
            (-11 + lean, -33),
        )
        p(
            "226578",
            (-7 + lean, -37),
            (-3 + lean, -37),
            (xx + 2, -29),
            (xx - 4, -25),
            (-10 + lean, -33),
        )
        p(
            "2d99a0",
            (-6 + lean, -37),
            (-4 + lean, -36),
            (-9 + lean, -31),
            (xx - 4, -27),
            (-10 + lean, -33),
        )
        l(silver, -8 + lean, -35, -6 + lean, -37)
        l("77decc", xx - 4, -26, xx + 2, -29)
        l(gold, xx - 3, -25, xx + 2, -27)
        r(shade, xx - 2, -24, 5, 3)
        r("e88462", xx, -23, 3, 2)
        r("ffcf8e", xx + 1, -23, 2, 1)
        u = round((-6 + lean + xx) / 2)
        p("ffe398", (u, -35), (u + 2, -33), (u, -31), (u - 2, -33))
        dot("295e73", u, -33)
    bx += lean
    # Wind drives the two scarf ends with a phase lag at the tips.
    for band in range(2):
        length = (49 if running else 42) - band * 8 + round(2 * cos(phase))
        if slashing:
            length += round(12 * abs(sin(phase / 2)))
        for j in range(length, 0, -1):
            t = j / length
            f = phase
            wave = t * (sin(t * 8 - f) * 3.1 + sin(t * 4 - f) * 2)
            v = -40 + round(wave + t * (band * 8 + (2 if running else 5)))
            if slashing:
                v -= round(9 * t * sin(phase / 2) ** 2)
            thick = max(1, round((5 - 2 * band) * (1 - 0.55 * t))) + int(t > 0.85)
            c = "a11939" if band else flame
            r("661b36", -6 - j, v - 1, 1, thick + 2)
            r(c, -6 - j, v, 1, thick)
            if not band:
                dot("ff7650", -6 - j, v)
                if sin(t * 10 - f) > 0.4:
                    dot("ff4c34", -6 - j, v + 1)
    # Tied hair and a spiky, blue-black silhouette.
    flick = round(2 * sin(phase))
    p(
        ink,
        (-7, -53),
        (-15, -58),
        (-21, -56 + flick),
        (-17, -55),
        (-25, -49 + flick),
        (-20, -49 + flick),
        (-24, -46 + flick),
        (-16, -47 + flick),
        (-12, -52),
    )
    p(
        "254465",
        (-11, -53),
        (-16, -57),
        (-20, -56 + flick),
        (-16, -55),
        (-22, -50 + flick),
        (-17, -51),
        (-15, -49),
    )
    l("89bdd3", -20, -56 + flick, -16, -57)
    r("db3632", -13, -54, 4, 4)
    l(gold, -12, -54, -12, -52)
    # Face in profile.
    p(
        ink,
        (-8, -54),
        (8, -55),
        (10, -50),
        (10, -48),
        (12, -46),
        (10, -45),
        (9, -41),
        (5, -39),
        (-5, -40),
        (-10, -47),
    )
    p(
        "dd805e",
        (-6, -51),
        (8, -53),
        (9, -47),
        (10, -46),
        (8, -45),
        (8, -42),
        (6, -40),
        (-1, -41),
        (-7, -47),
    )
    p(
        "ffc48b",
        (3, -51),
        (8, -51),
        (9, -47),
        (10, -46),
        (8, -45),
        (8, -42),
        (6, -41),
        (2, -42),
        (-1, -46),
    )
    r("fff1bd", 5, -47, 4, 3)
    r(ink, 6, -47, 2, 3)
    l(ink, 4, -48, 8, -48)
    if state == "idle" and i == 6:
        r("f6ae7d", 4, -48, 5, 5)
        l(ink, 5, -45, 8, -46)
    else:
        dot("61d9de", 7, -45)
        dot("ffffff", 6, -47)
    l("a85149", 7, -43, 8, -43)
    dot("ffe2ac", 9, -46)
    p(
        ink,
        (-9, -41),
        (-13, -44),
        (-10, -45),
        (-15, -50),
        (-11, -50),
        (-13, -56),
        (-9, -55),
        (-11, -61),
        (-5, -58),
        (-4, -64),
        (0, -61),
        (5, -64),
        (4, -60),
        (10, -60),
        (8, -57),
        (14, -55),
        (10, -54),
        (13, -50),
        (9, -51),
        (9, -48),
        (6, -52),
        (2, -46),
        (1, -50),
        (-2, -44),
        (-5, -43),
        (-4, -40),
    )
    p(
        "1c3154",
        (-9, -45),
        (-11, -49),
        (-8, -49),
        (-11, -54),
        (-7, -53),
        (-9, -58),
        (-4, -56),
        (-3, -61),
        (0, -59),
        (3, -62),
        (2, -58),
        (8, -59),
        (6, -56),
        (11, -55),
        (5, -55),
        (3, -51),
        (2, -55),
        (-4, -49),
        (-4, -52),
        (-8, -47),
    )
    p(
        "37577c",
        (-9, -54),
        (-6, -54),
        (-8, -57),
        (-3, -55),
        (-2, -59),
        (0, -56),
        (5, -57),
        (0, -54),
        (-5, -53),
        (-8, -51),
    )
    l("8fc8d7", 5, -59, 8, -59)
    l("6299b9", 7, -57, 11, -55)
    l("699ac1", -3, -61, -2, -59)
    l("9dc6d6", -11, -54, -8, -53)
    l(rim, -11, -48, -8, -46)
    r("ee9464", -4, -47, 3, 3)
    dot("ffd298", -3, -46)
    l(gold, -3, -44, -3, -42)
    # Scarf collar.
    p(
        "741a33",
        (-9, -44),
        (-2, -42),
        (7, -41),
        (9, -39),
        (4, -35),
        (-5, -36),
        (-10, -39),
    )
    p(flame, (-9, -43), (-2, -41), (8, -40), (4, -37), (-3, -38), (-8, -40))
    l("ff794a", -7, -42, 5, -40)
    l("ffae5d", 5, -40, 8, -40)
    l("ff5640", -4, -37, 3, -36)
    if slashing:
        slash_arm(s, i, lean, dy, state == "slash", combo)
        if combo:
            aurora(s, i, True)
    return s


def build():
    rng.seed(211)
    backdrop = sky()
    for layer in (peaks(), lake(), *woods()):
        backdrop.blit(layer, (0, 0))
    bank = trail()
    backdrop.blit(bank, (0, 147))
    box(backdrop, "d7eef6", 0, 178, W, H - 178)
    save(backdrop, "forest/backdrop")
    for name in ("idle", "run", "jump", "slash", "air_slash", "combo"):
        if name == "combo":
            w, h, n = 192, 120, len(COMBO_POSES)
        elif name.endswith("slash"):
            w, h, n = 160, 112, len(SLASH_POSES)
        else:
            w, h, n = 96, 72, 8
        sheet = surf(w * n, h)
        for i in range(n):
            frame = hero(name, i)
            assert frame.get_bounding_rect().top > 0
            sheet.blit(frame, (w * i, 0))
        save(sheet, "hero/" + name)


if __name__ == "__main__":
    build()
