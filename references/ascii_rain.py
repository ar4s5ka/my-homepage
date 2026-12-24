"""ASCII rain with wind, perspective, splashes, ripples and lightning.
Python 3, standard library only.
"""
import argparse
import math
import random
import shutil
import sys
import time
from dataclasses import dataclass


@dataclass
class Drop:
    x: float
    y: float
    depth: float
    vy: float
    vx: float
    gravity: float
    terminal: float
    length: int


@dataclass
class Splash:
    x: float
    y: float
    floor: float
    vx: float
    vy: float
    age: float
    life: float
    depth: float


@dataclass
class Ripple:
    x: float
    y: float
    depth: float
    age: float
    life: float


class Storm:
    def __init__(self, width, height, density=0.9, wind=1.0, seed=None, lightning=True):
        self.w = width
        self.h = height
        self.horizon = int(height * 0.63)
        self.rng = random.Random(seed)
        self.wind = wind
        self.t = 0.0
        self.lightning = lightning
        self.next_flash = self.rng.uniform(4, 8)
        self.flash_left = 0.0
        self.bolt = []
        self.drops = [
            self.new_drop(initial=True)
            for _ in range(max(12, int(width * height * 0.075 * density)))
        ]
        self.splashes = []
        self.ripples = []
        self.hits = 0
        self.flash_count = 0

    def floor_y(self, depth):
        # Distant drops hit near the horizon; foreground drops hit lower.
        return self.horizon + depth * (self.h - self.horizon - 2)

    def new_drop(self, initial=False):
        r = self.rng
        depth = r.random()
        floor = self.floor_y(depth)
        return Drop(
            x=r.uniform(-self.w * 0.25, self.w * 1.25),
            y=r.uniform(-floor * 0.23, floor) if initial else r.uniform(-8, -0.5),
            depth=depth,
            vy=r.uniform(4, 14) * (0.55 + depth * 0.8),
            vx=self.wind * r.uniform(2.0, 5.0) * (0.65 + depth),
            gravity=r.uniform(18, 30) * (0.55 + depth),
            terminal=r.uniform(20, 43) * (0.55 + depth),
            length=1 + int(depth * 5)
        )

    def impact(self, drop):
        r = self.rng
        depth = drop.depth
        floor = self.floor_y(depth)
        self.hits += 1
        if -4 <= drop.x < self.w + 4:
            if depth > 0.24 and r.random() < 0.70:
                count = 2 + int(depth * 4)
                for _ in range(count):
                    self.splashes.append(Splash(
                        drop.x, floor, floor,
                        r.uniform(-11, 11) * (0.4 + depth),
                        -r.uniform(5, 12) * (0.5 + depth),
                        age=0.0, life=r.uniform(0.25, 0.7), depth=depth
                    ))
            if r.random() < 0.26 + 0.10 * depth:
                self.ripples.append(Ripple(
                    drop.x, floor, depth, 0.0, r.uniform(0.55, 1.15)
                ))

    def start_lightning(self):
        r = self.rng
        self.flash_count += 1
        self.flash_left = 0.14
        self.next_flash = self.t + r.uniform(6, 12)
        x = r.uniform(self.w * 0.15, self.w * 0.85)
        points = [(x, 0)]
        y = 0
        for _ in range(r.randint(5, 9)):
            y += r.uniform(0.7, max(1.2, self.horizon / 8))
            x = max(1, min(self.w - 2, x + r.uniform(-6, 6)))
            points.append((x, min(y, self.horizon * 0.88)))
            if y >= self.horizon * 0.88:
                break
        self.bolt = points

    def step(self, dt):
        self.t += dt
        self.flash_left = max(0, self.flash_left - dt)
        if self.lightning and self.t >= self.next_flash:
            self.start_lightning()

        # A smoothly changing wind gust.
        gust = self.wind * (1 + 0.38 * math.sin(self.t * 1.15)
                            + 0.17 * math.sin(self.t * 2.7))

        for i, drop in enumerate(self.drops):
            drop.vx += (gust * (3.5 + 4.0 * drop.depth) - drop.vx) * min(1, 1.7 * dt)
            drop.vy = min(drop.terminal, drop.vy + drop.gravity * dt)
            drop.x += drop.vx * dt
            drop.y += drop.vy * dt
            if drop.y >= self.floor_y(drop.depth):
                self.impact(drop)
                self.drops[i] = self.new_drop()
            elif drop.x < -self.w * 0.3 or drop.x > self.w * 1.3:
                self.drops[i] = self.new_drop()

        alive_splashes = []
        for s in self.splashes:
            s.age += dt
            s.vy += 42 * dt
            s.x += s.vx * dt
            s.y += s.vy * dt
            if s.age < s.life and s.y <= s.floor:
                alive_splashes.append(s)
        self.splashes = alive_splashes

        for r in self.ripples:
            r.age += dt
        self.ripples = [r for r in self.ripples if r.age < r.life]

    def render(self, color=True):
        w, h = self.w, self.h
        flash = self.flash_left > 0
        # Each cell stores character and visual intensity.
        chars = [[" "] * w for _ in range(h)]
        levels = [[0] * w for _ in range(h)]

        def put(x, y, ch, level):
            x, y = int(round(x)), int(round(y))
            if 0 <= x < w and 0 <= y < h and level >= levels[y][x]:
                chars[y][x] = ch
                levels[y][x] = level

        def line(a, b, level, ch=None):
            x0, y0 = a
            x1, y1 = b
            dx, dy = x1 - x0, y1 - y0
            n = max(1, int(math.ceil(max(abs(dx), abs(dy)))))
            symbol = ch if ch else ("|" if abs(dx) < abs(dy) * 0.20 else ("/" if dx * dy < 0 else "\\"))
            for i in range(n + 1):
                p = i / n
                put(x0 + dx * p, y0 + dy * p, symbol, level)

        # Horizon and perspective surface: rows spread farther apart in front.
        for x in range(w):
            put(x, self.horizon, "_", 1)
        for step in (0.12, 0.30, 0.58, 0.91):
            y = int(self.horizon + step * (h - self.horizon - 2))
            spacing = 3 + int(5 * step)
            length = 1 + int(3 * step)
            for x in range(0, w, spacing):
                for dx in range(length):
                    put(x + dx, y, "-", 1)

        # Expanding, perspective-compressed water rings.
        for r in self.ripples:
            radius = (0.3 + r.age * (3 + 8 * r.depth))
            vertical = radius * (0.12 + 0.17 * r.depth)
            fade = 1 - r.age / r.life
            level = 2 + int(fade * (1 + 2 * r.depth))
            ch = "~" if fade > 0.5 else "."
            for j in range(48):
                theta = 2 * math.pi * j / 48
                y = r.y + vertical * math.sin(theta)
                if y >= self.horizon:
                    put(r.x + radius * math.cos(theta), y, ch, level)

        # Drops are drawn as motion trails; farther drops use fewer, dimmer cells.
        for d in self.drops:
            level = 2 + int(d.depth * 4)
            dx = (d.vx / max(d.vy, 1)) * d.length
            if d.depth < 0.18:
                put(d.x, d.y, ".", level)
            else:
                line((d.x - dx, d.y - d.length), (d.x, d.y), level)

        # Bouncing water droplets.
        for s in self.splashes:
            ch = "*" if s.age < 0.08 else ("o" if s.depth > 0.68 else ".")
            put(s.x, s.y, ch, 5 if s.age < 0.2 else 3)

        if flash:
            for a, b in zip(self.bolt, self.bolt[1:]):
                line(a, b, 7)

        if not color:
            # Keep the plain-text effect visible even in terminals without ANSI colors.
            if flash:
                for y in range(self.horizon):
                    for x in range(w):
                        if chars[y][x] == " " and (x + 2*y) % 4 == 0:
                            chars[y][x] = "."
            return "\n".join("".join(row) for row in chars)

        # ANSI foreground palette: muted blue-gray in the distance,
        # brighter white-blue in the foreground.
        palette = [234, 239, 242, 246, 250, 153, 255, 231]
        flash_palette = [253, 244, 240, 238, 237, 236, 234, 231]
        out = []
        bg = 252 if flash else 234
        for row, intensities in zip(chars, levels):
            parts = [f"\033[48;5;{bg}m"]
            prev = None
            for ch, level in zip(row, intensities):
                fg = (flash_palette if flash else palette)[level]
                if fg != prev:
                    parts.append(f"\033[38;5;{fg}m")
                    prev = fg
                parts.append(ch)
            parts.append("\033[0m")
            out.append("".join(parts))
        return "\n".join(out)


def enable_ansi():
    if sys.platform == "win32":
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_uint()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | 4)
        except Exception:
            pass


def main():
    parser = argparse.ArgumentParser(description="ASCII rainstorm simulation")
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--fps", type=float, default=24)
    parser.add_argument("--density", type=float, default=0.9, help="Rain intensity")
    parser.add_argument("--wind", type=float, default=1.0, help="Negative = left, positive = right")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--no-color", action="store_true")
    parser.add_argument("--no-lightning", action="store_true")
    parser.add_argument("--once", action="store_true", help="Print a single frame")
    args = parser.parse_args()

    size = shutil.get_terminal_size((100, 40))
    w = args.width if args.width is not None else max(20, size.columns - 1)
    h = args.height if args.height is not None else max(12, size.lines - 2)
    if w < 20 or h < 12 or args.fps <= 0 or args.density <= 0:
        parser.error("width >= 20, height >= 12, fps > 0, density > 0 required")

    storm = Storm(w, h, args.density, args.wind, args.seed, not args.no_lightning)
    # Warm up to populate the puddles and reveal splashes immediately.
    for _ in range(36):
        storm.step(1 / 24)
    if args.once:
        print(storm.render(color=False))
        return

    enable_ansi()
    try:
        sys.stdout.write("\033[?1049h\033[2J\033[?25l")
        last = time.monotonic()
        while True:
            frame_start = time.monotonic()
            dt = min(0.10, frame_start - last)
            last = frame_start
            storm.step(dt)
            sys.stdout.write("\033[H" + storm.render(color=not args.no_color))
            sys.stdout.flush()
            time.sleep(max(0, 1 / args.fps - (time.monotonic() - frame_start)))
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[0m\033[?25h\033[?1049l")
        sys.stdout.flush()


if __name__ == "__main__":
    main()

