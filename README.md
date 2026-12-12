# Frostpine

A wandering swordsman crosses a snowy boreal forest under the northern lights.
The 400 × 224 scene runs in Pygame Community Edition. All art is original and
drawn in code. The PNGs are ready to use without running the generator.

![Frostpine under the northern lights](previews/frostpine.png)

## Install and play

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) once.
Choose the command for your system, or follow the linked guide for other
Linux distributions.

| System | Command |
| --- | --- |
| Arch or CachyOS | `sudo pacman -S --needed uv` |
| macOS with Homebrew | `brew install uv` |
| Windows with WinGet | `winget install --id=astral-sh.uv -e` |

Clone the repository or extract the ZIP. Open a terminal in the folder
containing `pyproject.toml` and run the same commands on all three platforms.

```sh
uv sync --locked
uv run --locked main.py
```

uv manages the local `.venv` and installs Pygame Community Edition from
`uv.lock`. The project targets Python 3.11 or newer and selects Python 3.14
by default via `.python-version`. The first run may download Python and
Pygame. You can skip manual environment creation and activation.

For later launches, run `uv run --locked main.py`. The interactive showcase
needs a desktop display. The artwork is included, so you can play without
running the generator or installing FFmpeg.

## Controls

The ten-second demo starts automatically. Move, jump or slash to take control.
The trail scrolls in either direction. Your character stays near the center.
Press J or left-click once on the ground to play the full 1.6-second
combo. A glint at the waist opens the sequence. Three aurora trails fade
into the snowfall before the hero returns to idle. Hold a direction to
resume running when the sequence ends. K plays the original short slash.
In midair either action uses the airborne animation without stopping motion.
These are visual effects only.

| Input | Action |
| --- | --- |
| A / D or left / right | Run |
| Space, W or up | Jump |
| J or left mouse button | Three-part combo on the ground, short slash in midair |
| K | Original single slash |
| P | Pause or resume |
| R | Restart the automatic demo |
| Esc | Exit |

## Use the artwork

All sizes below are in native pixels. Use nearest-neighbor scaling for crisp
edges. Horizontal camera factors are given relative to the ground.

- `assets/forest/backdrop.png` is a flattened 400 × 224 background. Draw the
  path over the bottom 46 pixels. For parallax, use the separate layers instead.
- `assets/forest/sky.png` is fixed. Draw `range`, `lake`, `woods` and `spruce`
  over it at factors 0.11, 0.22, 0.43 and 0.72. Each scrolling layer is 800 × 224.
- `assets/terrain/trail.png` contains eight 32 × 48 tiles in one horizontal
  strip. Their top edge is the walking surface at y = 178. Draw `bank.png`
  behind them at y = 147 and `brush.png` in front at y = 186.
  `lantern.png` is a standalone prop. Center `glow.png` over the flame
  with additive blending.
- The idle, run and jump sheets in `assets/hero/` are 768 × 72 each. Slice each
  into eight 96 × 72 frames, left to right with no padding. The foot anchor
  is (56, 68) facing right and (40, 68) when flipped. Idle loops at 6.4
  frames per second and running at 14. The jump lasts 0.84 seconds.
  See `jump_pose` in `main.py` for the landing and takeoff timing.
- `assets/hero/slash.png` and `assets/hero/air_slash.png` each contain twelve
  160 × 112 frames in a single transparent row. Play at 20 frames per second.
  The foot anchor is (64, 96) facing right and (96, 96) facing left.
  Both strips include the fading arc and sparks.
- `assets/hero/combo.png` contains 32 transparent 192 × 120 frames in a
  horizontal strip. Play them once at 20 frames per second. The foot anchor
  is (80, 104) facing right and (112, 104) facing left. The character moves
  within each frame, so keep the anchor fixed.

[Watch the combo at half speed](previews/combo.gif) or
[see the full demo](previews/frostpine.mp4).

## Test, rebuild or record

Run the offscreen tests without opening a game window.

```sh
uv run --locked python -m unittest -v
```

To regenerate the PNG assets from the fixed random seed, run the following
command. It overwrites the files in `assets/`.

```sh
uv run --locked make_art.py
```

To record a new preview, install [FFmpeg](https://ffmpeg.org/download.html)
with the `libx264` encoder and make sure `ffmpeg` is on your PATH. This command
overwrites the demo and combo exports in `previews/`.

```sh
uv run --locked main.py --capture
```

## License

Copyright © 2026 Petr Solovyev.

Frostpine's source code, original artwork and previews are licensed under
the [GNU General Public License, version 2 only](LICENSE) (`GPL-2.0-only`).
The project comes without warranty.
