# SPDX-FileCopyrightText: 2026 Petr Solovyev
# SPDX-License-Identifier: GPL-2.0-only
"""Frostpine - a pixel animation study in Pygame. Run with --capture to export."""

import argparse
import os
import random
import subprocess
import time
from math import cos, floor, sin, tau
from pathlib import Path

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame as pg

ROOT = Path(__file__).resolve().parent
W, H = 400, 224
GROUND = 178
SPEED = 104
MOUNTAIN_RATE = 0.11
DURATION = 10
AIR = 0.84
JUMP_HEIGHT = 49
SLASH_FPS = 20
SLASH_FRAMES = 12
SLASH_TIME = SLASH_FRAMES / SLASH_FPS
COMBO_FRAMES = 32
COMBO_TIME = COMBO_FRAMES / SLASH_FPS
# Frame dimensions, number of frames and right-facing foot anchor.
BASE = (96, 72, 8, 56, 68)
SLASH = (160, 112, SLASH_FRAMES, 64, 96)
SHEETS = {
    "idle": BASE,
    "run": BASE,
    "jump": BASE,
    "slash": SLASH,
    "air_slash": SLASH,
    "combo": (192, 120, COMBO_FRAMES, 80, 104),
}


def repeat(s, layer, x, y):
    width = layer.get_width()
    for pos in range(-round(x) % width - width, s.get_width(), width):
        s.blit(layer, (pos, y))


def scroll_mountains(target, layer, offset, scratch):
    """Interpolate neighboring views of the range over the same sky."""
    left = floor(offset)
    alpha = round((offset - left) * 255)
    if alpha in (0, 255):
        repeat(target, layer, round(offset), 0)
        return

    # Composite each view before blending so transparent edges show the sky
    # instead of a dark fringe. Only the distant range needs fractional motion.
    scratch.blit(target, (0, 0))
    repeat(target, layer, left, 0)
    repeat(scratch, layer, left + 1, 0)
    scratch.set_alpha(alpha)
    target.blit(scratch, (0, 0))


def demo(t):
    # Return to the trailhead at ten seconds so the clip can loop.
    t = t % DURATION
    outbound = t < 5.2
    d = max(0, min(t - 2, 3)) - max(0, min(t - 7, 3))
    running = 2 <= t < 5 or 7 <= t < 10
    jump = next((t - start for start in (3.1, 8.05) if 0 <= t - start < AIR), -1)
    elapsed = next(
        (t - start for start in (0.2, 5.3) if 0 <= t - start < COMBO_TIME), -1
    )
    combo = elapsed >= 0
    if 8.15 <= t < 8.15 + SLASH_TIME:
        elapsed = t - 8.15
    return d * SPEED, 1 if outbound else -1, running, jump, elapsed, combo


def jump_pose(elapsed):
    if elapsed < 0 or elapsed >= AIR:
        return 0, None
    u = elapsed / AIR
    if u < 0.055:
        return 0, 0
    if u > 0.92:
        return 0, 6 if u < 0.97 else 7
    f = (u - 0.055) / 0.865
    return round(JUMP_HEIGHT * 4 * f * (1 - f)), min(5, 1 + int(f * 5))


class Scene:
    def __init__(self):
        def load(name):
            return pg.image.load(str(ROOT / "assets" / (name + ".png"))).convert_alpha()

        self.sky = load("forest/sky")
        self.mountains = load("forest/range")
        self.layers = [
            (load("forest/" + name), speed)
            for name, speed in [
                ("lake", 0.22),
                ("woods", 0.43),
                ("spruce", 0.72),
            ]
        ]
        self.bank, self.brush, self.lamp, self.halo = [
            load("terrain/" + name) for name in ("bank", "brush", "lantern", "glow")
        ]
        tiles = load("terrain/trail")
        self.trail = pg.Surface((32 * 16, 48))
        for i, k in enumerate([1, 0, 6, 3, 7, 5, 4, 0, 5, 6, 4, 2, 7, 0, 3, 2]):
            self.trail.blit(tiles, (i * 32, 0), (k * 32, 0, 32, 48))
        self.frames = {}
        self.shadow_offsets = {}
        for state, (w, h, count, _, _) in SHEETS.items():
            sheet = load("hero/" + state)
            for i in range(count):
                surf = sheet.subsurface((w * i, 0, w, h))
                if state == "combo":
                    feet = surf.subsurface(
                        (0, SHEETS[state][4] - 1, w, 1)
                    ).get_bounding_rect()
                    self.shadow_offsets[i] = feet.centerx - SHEETS[state][3]
                self.frames[state, i, 1] = surf
                self.frames[state, i, -1] = pg.transform.flip(surf, True, False)
        rng = random.Random(434)
        self.flakes = [
            (
                rng.randrange(W),
                rng.randrange(H),
                rng.choice([1, 1, 1, 2]),
                rng.random() * tau,
            )
            for _ in range(108)
        ]
        self.actor = pg.Surface((W, H), pg.SRCALPHA)
        self.zoom = 0
        self.set_zoom(1)

    def set_zoom(self, zoom):
        # Scroll at the window's horizontal resolution. We only scale the
        # rows vertically when presenting the frame, since the camera never pans up.
        if self.zoom == zoom:
            return
        self.zoom = zoom
        self.expanded = {}
        self.surface = pg.Surface((W * zoom, H))
        self.mountain_scratch = pg.Surface(self.surface.get_size())
        self.actor_wide = pg.Surface(self.surface.get_size(), pg.SRCALPHA)

    def wide(self, image):
        if self.zoom == 1:
            return image
        if image not in self.expanded:
            self.expanded[image] = pg.transform.scale_by(image, (self.zoom, 1))
        return self.expanded[image]

    def snow(self, t, camera, front):
        s = self.surface
        z = self.zoom
        for i, (x, y, v, phase) in enumerate(self.flakes):
            if (i % 5 == 0) != front:
                continue
            u = t * tau / DURATION
            x = (
                round(
                    z
                    * (x - 40 * t - camera * (0.42 + 0.2 * v) + 6 * sin(u * 3 + phase))
                )
                % s.get_width()
            )
            y = round(y + v * H * t / DURATION + 3 * cos(u * 4 + phase)) % H
            if front:
                s.fill("#e1fbff", (x, y, z * (1 + int(v == 2)), 1))
                if i % 10 == 0:
                    s.fill("#a7d7f0", (x, y + 1, z, 1))
            else:
                s.fill(("#c7e9ef", "#97b9d1", "#ecfdff")[i % 3], (x, y, z, 1))

    def draw(self, t, x, direction, running, jump, slash=-1, combo=False):
        s = self.surface
        z = self.zoom
        camera = x * z
        s.blit(self.wide(self.sky), (0, 0))
        for i, (a, b) in enumerate(
            [(81, 30), (164, 55), (212, 17), (312, 71), (369, 15), (36, 59), (121, 14)]
        ):
            if sin(t * tau / 10 * 6 + i * 5) > 0.62:
                s.fill("#fff9d6", ((a - 2) * z, b, 5 * z, 1))
                s.fill("#fff9d6", (a * z, b - 2, z, 5))
        scroll_mountains(
            s, self.wide(self.mountains), camera * MOUNTAIN_RATE, self.mountain_scratch
        )
        for index, (layer, rate) in enumerate(self.layers):
            repeat(s, self.wide(layer), camera * rate, 0)
            if index == 0:
                for k in range(14):
                    y = 146 + k * 2
                    xx = 272 + int(5 * sin(k * 2 + t * tau / 10 * 5) + k % 3 * 2)
                    w = round(6 + 3 * sin(k + t * tau / 10 * 9))
                    s.fill(
                        "#cfccbd" if k < 5 else "#90b2c5",
                        ((xx - w) * z, y, (2 * w + 1) * z, 1),
                    )
            if index == 1:
                self.snow(t, x, False)
        repeat(s, self.wide(self.bank), camera * 0.9, GROUND - 31)
        repeat(s, self.wide(self.trail), camera, GROUND)
        spacing = 352 * z
        for u in range(
            (78 * z - round(camera)) % spacing - spacing, (W + 44) * z, spacing
        ):
            if u < -44 * z:
                continue
            s.blit(self.wide(self.lamp), (u - 34 * z, GROUND - 64))
            factor = round(
                229 + 20 * sin(t * tau / 10 * 13) + 6 * sin(t * tau / 10 * 21)
            )
            glow = self.wide(self.halo).copy()
            glow.fill((factor, factor, factor), special_flags=pg.BLEND_RGB_MULT)
            s.blit(glow, (u - 42 * z, GROUND - 72), special_flags=pg.BLEND_RGB_ADD)
            for j in range(4):
                age = (t * 0.6 + j * 0.27) % 1
                xx = u + z * round(10 * sin(t * tau / 10 * 3 + j) - 8 * age)
                yy = GROUND - 38 - round(age * 19)
                s.fill("#ffc567" if age < 0.64 else "#de8957", (xx, yy, z, 1))
        self.draw_actor(t, direction, running, jump, slash, combo)
        pg.transform.scale(self.actor, s.get_size(), self.actor_wide)
        s.blit(self.actor_wide, (0, 0))
        repeat(s, self.wide(self.brush), camera * 1.23, H - 38)
        self.snow(t, x, True)
        return s

    def draw_actor(self, t, direction, running, jump, slash, combo):
        s = self.actor
        s.fill((0, 0, 0, 0))
        y, frame = jump_pose(jump)
        if 0 <= slash < (COMBO_TIME if combo else SLASH_TIME):
            state = "combo" if combo else ("air_slash" if y else "slash")
            frame = min(SHEETS[state][2] - 1, int(slash * SLASH_FPS + 1e-8))
        elif frame is None:
            state = "run" if running else "idle"
            frame = int(t * (14 if running else 6.4)) % 8
        else:
            state = "jump"
        px = 196
        shadow_x = (
            px + direction * self.shadow_offsets[frame] if state == "combo" else px
        )
        shadow = (22 if state == "combo" else 18) - y // 6
        pg.draw.ellipse(s, "#89aece", (shadow_x - shadow, GROUND - 1, shadow * 2, 4))
        if not y:
            pg.draw.ellipse(s, "#6082a8", (shadow_x - 12, GROUND - 1, 24, 3))
        if running and (jump < 0.13 or jump > 0.68):
            for j in range(12):
                a = (t * 3 + j / 12) % 1
                xx = px - direction * (6 + round(a * 32))
                yy = GROUND - 1 - int(4 * a * (1 - a) * (2 + (j * 13) % 7))
                s.fill(
                    "#e0fcff" if j % 3 else "#b3d6e8",
                    (xx, yy, 1 + (j % 4 == 0), 1 + (j % 7 == 0)),
                )
        sprite = self.frames[state, frame, direction]
        width, _, _, anchor_x, anchor_y = SHEETS[state]
        if direction < 0:
            anchor_x = width - anchor_x
        s.blit(sprite, (px - anchor_x, GROUND - anchor_y - y))


def capture():
    folder = ROOT / "previews"
    folder.mkdir(exist_ok=True)
    pg.display.set_mode((1, 1))
    scene = Scene()
    first = scene.draw(0, *demo(0))
    pg.image.save(pg.transform.scale_by(first, 3), str(folder / "frostpine.png"))
    # Sample the three peaks from the same timeline as the playable demo.
    beats = pg.Surface((3 * 172 + 4, 124))
    beats.fill("#0a1024")
    for n, i in enumerate((7, 14, 23)):
        t = 0.2 + (i + 0.5) / SLASH_FPS
        beats.blit(scene.draw(t, *demo(t)), (174 * n, 0), (129, 66, 172, 124))
    pg.image.save(pg.transform.scale_by(beats, 2), str(folder / "combo.png"))
    fps = 60
    scene.set_zoom(4)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W * scene.zoom}x{H}",
        "-r",
        str(fps),
        "-i",
        "-",
        "-vf",
        "scale=1600:896:flags=neighbor",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-threads",
        "4",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(folder / "frostpine.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for i in range(fps * DURATION):
            t = i / fps
            encoder.stdin.write(pg.image.tobytes(scene.draw(t, *demo(t)), "RGB"))
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg export failed")
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(folder / "frostpine.mp4"),
            "-filter_complex",
            "trim=end=2,crop=960:544:344:248,setpts=2*PTS,fps=20,scale=720:408:flags=neighbor,split[a][b];[a]palettegen=reserve_transparent=0[p];[b][p]paletteuse=dither=none",
            "-loop",
            "0",
            str(folder / "combo.gif"),
        ],
        check=True,
    )
    # Use a common palette so the aurora and the scarf don't flicker across frames.
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(folder / "frostpine.mp4"),
            "-filter_complex",
            "fps=20,scale=800:448:flags=neighbor,split[a][b];[a]palettegen=reserve_transparent=0[p];[b][p]paletteuse=dither=none",
            "-loop",
            "0",
            str(folder / "frostpine.gif"),
        ],
        check=True,
    )


def frame_times():
    # Let the display pace flips. Fall back to absolute deadlines so rounding
    # every interval to milliseconds cannot drift against the refresh cycle.
    synced = pg.display.is_vsync()
    interval = 1 / (pg.display.get_current_refresh_rate() or 60)
    previous = deadline = time.perf_counter()
    while True:
        if not synced:
            deadline += interval
            delay = deadline - time.perf_counter()
            if delay > 0:
                time.sleep(delay)
            elif delay < -interval:
                deadline = time.perf_counter()
        now = time.perf_counter()
        yield min(now - previous, 0.05)
        previous = now


def play():
    info = pg.display.Info()
    scale = max(1, min(4, info.current_w // W, (info.current_h - 90) // H))
    size = (W * scale, H * scale)
    try:
        screen = pg.display.set_mode(
            size, pg.RESIZABLE, vsync=int(pg.display.get_driver() != "dummy")
        )
    except pg.error:
        screen = pg.display.set_mode(size, pg.RESIZABLE)
    pg.display.set_caption(
        "Frostpine   •   A / D  move      Space  jump      J  combo      K  slash      R  replay      P  pause      Esc  exit"
    )
    scene = Scene()
    pg.display.set_icon(scene.frames["idle", 0, 1].subsurface((40, 2, 32, 32)))
    t = 0
    auto = True
    paused = False
    x, direction, running, jump, slash, combo = demo(0)
    for dt in frame_times():
        start_slash = False
        short = False
        for e in pg.event.get():
            if e.type == pg.QUIT or e.type == pg.KEYDOWN and e.key == pg.K_ESCAPE:
                return
            if (e.type == pg.KEYDOWN and e.key in (pg.K_j, pg.K_k)) or (
                e.type == pg.MOUSEBUTTONDOWN and e.button == 1
            ):
                if auto or slash < 0:
                    start_slash = True
                    short = e.type == pg.KEYDOWN and e.key == pg.K_k
                auto = paused = False
                continue
            if e.type != pg.KEYDOWN:
                continue
            if e.key == pg.K_p:
                paused = not paused
            if e.key == pg.K_r:
                start_slash = False
                auto = True
                paused = False
                t = 0
            if e.key in (
                pg.K_LEFT,
                pg.K_RIGHT,
                pg.K_a,
                pg.K_d,
                pg.K_SPACE,
                pg.K_UP,
                pg.K_w,
            ):
                if auto:
                    combo = False
                    slash = -1
                auto = False
                paused = False
                if e.key in (pg.K_SPACE, pg.K_UP, pg.K_w) and jump < 0 and not combo:
                    jump = 0
        if not paused:
            t += dt
            if auto:
                x, direction, running, jump, slash, combo = demo(t)
            else:
                keys = pg.key.get_pressed()
                h = int(keys[pg.K_d] or keys[pg.K_RIGHT]) - int(
                    keys[pg.K_a] or keys[pg.K_LEFT]
                )
                if start_slash:
                    combo = not short and jump < 0
                    slash = 0
                    if h:
                        direction = h
                elif slash >= 0:
                    slash += dt
                    if slash >= (COMBO_TIME if combo else SLASH_TIME) - 1e-8:
                        slash = -1
                        combo = False
                if slash < 0 and h:
                    direction = h
                running = bool(h) and (slash < 0 or jump >= 0)
                if running:
                    x += SPEED * h * dt
                if jump >= 0:
                    jump += dt
                    if jump >= AIR:
                        jump = -1
        sw, sh = screen.get_size()
        zoom = min(sw / W, sh / H)
        zoom = int(zoom) if zoom >= 1 else zoom
        w, h = max(1, int(W * zoom)), max(1, int(H * zoom))
        scene.set_zoom(max(1, int(zoom)))
        raw = scene.draw(t, x, direction, running, jump, slash, combo)
        if (sw, sh) != (w, h):
            screen.fill("#0a1024")
        viewport = screen.subsurface(((sw - w) // 2, (sh - h) // 2, w, h))
        pg.transform.scale(raw, (w, h), viewport)
        pg.display.flip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--capture", action="store_true", help="Export a PNG, MP4 and GIF with FFmpeg"
    )
    args = parser.parse_args()
    if args.capture:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
    pg.display.init()
    try:
        if args.capture:
            capture()
        else:
            play()
    finally:
        pg.quit()


if __name__ == "__main__":
    main()
