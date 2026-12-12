# SPDX-FileCopyrightText: 2026 Petr Solovyev
# SPDX-License-Identifier: GPL-2.0-only
"""Offscreen smoke tests. Run with uv run --locked python -m unittest."""

import os
import unittest
from collections import defaultdict
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
import main

pg = main.pg


class Showcase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.display.init()
        pg.display.set_mode((400, 224))
        cls.scene = main.Scene()

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def test_subpixel_mountains(self):
        # A transparent pixel next to a solid ridge should reveal the sky.
        layer = pg.Surface((4, 1), pg.SRCALPHA)
        layer.set_at((0, 0), "#aaccee")
        scratch = pg.Surface((4, 1))

        def row(offset):
            target = pg.Surface((4, 1))
            target.fill("#224466")
            main.scroll_mountains(target, layer, offset, scratch)
            return [target.get_at((x, 0))[:3] for x in range(4)]

        self.assertEqual(row(0)[0], (170, 204, 238))
        self.assertEqual(row(1)[3], (170, 204, 238))
        self.assertEqual(row(-0.25), row(3.75))
        self.assertEqual(row(0.25), row(-3.75))
        self.assertEqual(row(0.5)[1], (34, 68, 102))
        for x in (0, 3):
            for value, expected in zip(row(0.5)[x], (102, 136, 170)):
                self.assertAlmostEqual(value, expected, delta=1)

    def test_running_moves_mountains_each_frame(self):
        scene = self.scene
        step = main.SPEED * main.MOUNTAIN_RATE / 60
        target = pg.Surface((main.W, main.H))
        previous = None
        for i in range(61):
            target.blit(scene.sky, (0, 0))
            main.scroll_mountains(
                target, scene.mountains, step * i, scene.mountain_scratch
            )
            frame = pg.image.tobytes(target, "RGB")
            self.assertTrue(previous != frame, f"Mountain held at frame {i}")
            previous = frame

    def test_sprites(self):
        for state, (w, h, count, _, _) in main.SHEETS.items():
            frames = set()
            for i in range(count):
                frame = self.scene.frames[state, i, 1]
                box = frame.get_bounding_rect()
                self.assertGreater(box.width, 0)
                self.assertGreater(box.left, 0)
                self.assertGreater(box.top, 0)
                self.assertLess(box.right, w)
                self.assertLess(box.bottom, h)
                frames.add(pg.image.tobytes(frame, "RGBA"))
            self.assertEqual(len(frames), count)

    def test_loop(self):
        def pixels(t):
            return pg.image.tobytes(self.scene.draw(t, *main.demo(t)), "RGB")

        self.assertEqual(pixels(0), pixels(10))
        self.assertNotEqual(pixels(1.0), pixels(2.5))
        self.assertEqual(main.jump_pose(0.41)[0], main.JUMP_HEIGHT)
        self.assertEqual(main.jump_pose(main.AIR), (0, None))
        for x in (-801, -400, -1, 0, 400, 801):
            self.scene.draw(0, x, -1, True, -1)

    def test_controls(self):
        frames = []

        def record(t, x, direction, running, jump, slash, combo):
            frames.append((t, x, direction, running, jump, slash, combo))
            return self.scene.surface

        events = [
            [pg.event.Event(pg.KEYDOWN, key=k)]
            for k in (pg.K_a, pg.K_SPACE, pg.K_p, pg.K_r, pg.K_ESCAPE)
        ]
        held = defaultdict(bool, {pg.K_a: True})
        with (
            patch.object(main.Scene, "draw", side_effect=record),
            patch.object(pg.event, "get", side_effect=events),
            patch.object(pg.key, "get_pressed", return_value=held),
        ):
            main.play()
        self.assertEqual(frames[0][2:], (-1, True, -1, -1, False))
        self.assertGreaterEqual(frames[1][4], 0)
        self.assertEqual(frames[2], frames[1])
        self.assertEqual(frames[3][1:], (0, 1, False, -1, -1, False))

    def test_slash_demo(self):
        for start, direction, airborne in (
            (0.2, 1, False),
            (5.3, -1, False),
            (8.15, -1, True),
        ):
            count = main.SLASH_FRAMES if airborne else main.COMBO_FRAMES
            for i in range(count):
                t = start + (i + 0.5) / main.SLASH_FPS
                x, facing, run, jump, elapsed, combo = main.demo(t)
                self.assertEqual(combo, not airborne)
                self.assertEqual(facing, direction)
                self.assertEqual(int(elapsed * main.SLASH_FPS), i)
                self.assertEqual(main.jump_pose(jump)[0] > 0, airborne)
                shot = self.scene.draw(t, x, facing, run, jump, elapsed, combo).copy()
                plain = self.scene.draw(t, x, facing, run, jump)
                self.assertNotEqual(
                    pg.image.tobytes(shot, "RGB"), pg.image.tobytes(plain, "RGB")
                )

    def test_ground_and_air_input(self):
        def key(k):
            return pg.event.Event(pg.KEYDOWN, key=k)

        click = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1)
        events = [[key(pg.K_k)], [key(pg.K_j)], [key(pg.K_p)], [key(pg.K_p)]] + [
            []
        ] * 11
        events.extend([[key(pg.K_SPACE)], [click], [key(pg.K_ESCAPE)]])
        held = defaultdict(bool, {pg.K_a: True})
        with (
            patch.object(pg.time, "Clock") as clock,
            patch.object(pg.event, "get", side_effect=events),
            patch.object(pg.key, "get_pressed", return_value=held),
            patch.object(main.Scene, "draw", return_value=self.scene.surface) as draw,
        ):
            clock.return_value.tick.return_value = 50
            main.play()
        frames = [call.args for call in draw.call_args_list]
        self.assertEqual(frames[0][2:], (-1, False, -1, 0, False))
        self.assertAlmostEqual(frames[1][5], 0.05)
        self.assertEqual(frames[1], frames[2])
        self.assertEqual(frames[-3][5], -1)
        self.assertTrue(frames[-3][3])
        self.assertGreater(frames[-1][4], 0)
        self.assertEqual(frames[-1][5], 0)

        self.assertFalse(frames[-1][6])

    def test_combo_input(self):
        for trigger in (
            pg.event.Event(pg.KEYDOWN, key=pg.K_j),
            pg.event.Event(pg.MOUSEBUTTONDOWN, button=1),
        ):
            events = [
                [trigger],
                [trigger],
                [pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE)],
            ]
            events += [[] for _ in range(main.COMBO_FRAMES - 2)]
            events.append([pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE)])
            with (
                patch.object(pg.time, "Clock") as clock,
                patch.object(pg.event, "get", side_effect=events),
                patch.object(
                    pg.key,
                    "get_pressed",
                    return_value=defaultdict(bool, {pg.K_d: True}),
                ),
                patch.object(
                    main.Scene, "draw", return_value=self.scene.surface
                ) as draw,
            ):
                clock.return_value.tick.return_value = 50
                main.play()
            frames = [call.args for call in draw.call_args_list]
            self.assertEqual(len(frames), main.COMBO_FRAMES + 1)
            for i, (_, x, direction, running, jump, elapsed, combo) in enumerate(
                frames[:-1]
            ):
                self.assertEqual(
                    (x, direction, running, jump, combo), (0, 1, False, -1, True)
                )
                self.assertAlmostEqual(elapsed, i / main.SLASH_FPS)
            self.assertEqual(frames[-1][3:], (True, -1, -1, False))
