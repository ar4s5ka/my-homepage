"""A sunny ASCII sky with a sun and drifting, shaded clouds.
Python 3; no external packages required.
"""
import argparse
import math
import random
import shutil
import sys
import time
from dataclasses import dataclass


@dataclass
class Cloud:
    x: float
    y: float
    scale: float
    depth: float
    speed: float
    lobes: list


class SunnySky:
    def __init__(self, width, height, clouds=7, wind=1.0, seed=None):
        self.w = width
        self.h = height
        self.wind = wind
        self.rng = random.Random(seed)
        self.t = 0.0
        self.clouds = []
        for i in range(clouds):
            depth = (i + 0.5) / clouds
            self.clouds.append(self.new_cloud(
                depth, self.rng.uniform(0, width)
            ))

    def new_cloud(self, depth, x):
        r = self.rng
        scale = max(0.8, self.h / 33) * (0.48 + depth * 0.88)
        # Elliptical lobes merge to create the outline of a cumulus cloud.
        count = r.randint(4, 7)
        lobes = []
        for j in range(count):
            fraction = j / max(1, count - 1)
            cx = -10 + fraction * 20 + r.uniform(-1.8, 1.8)
            height = 1.4 + 1.2 * math.sin(math.pi * fraction)
            cy = -height * r.uniform(0.25, 0.70)
            rx = r.uniform(5.0, 7.5)
            ry = height * r.uniform(0.75, 1.20)
            lobes.append((cx, cy, rx, ry))
        # A flatter cloud base.
        lobes.append((0, 0.8, 13.0, 1.35))
        y = self.h * (0.16 + depth * 0.66 + r.uniform(-0.065, 0.065))
        return Cloud(x, y, scale, depth,
                     r.uniform(1.0, 1.6) * (0.55 + 2.1 * depth), lobes)

    def step(self, dt):
        self.t += dt
        for i, c in enumerate(self.clouds):
            breeze = self.wind * (1 + 0.12 * math.sin(self.t * 0.5 + c.depth * 5))
            c.x += c.speed * breeze * dt
            margin = 23 * c.scale
            if c.x > self.w + margin:
                self.clouds[i] = self.new_cloud(c.depth, -margin)
            elif c.x < -margin:
                self.clouds[i] = self.new_cloud(c.depth, self.w + margin)

    def render(self, color=True):
        w, h = self.w, self.h
        chars = [[" "] * w for _ in range(h)]
        colors = [[0] * w for _ in range(h)]

        def put(x, y, ch, fg):
            x, y = int(round(x)), int(round(y))
            if 0 <= x < w and 0 <= y < h:
                chars[y][x] = ch
                colors[y][x] = fg

        # Sun: correct the aspect ratio of terminal character cells.
        sx = w * 0.73
        sy = h * 0.24
        radius = max(2.5, min(h * 0.125, w / 11))
        for y in range(h):
            for x in range(w):
                dx = (x - sx) / 2.0
                dy = y - sy
                distance = math.hypot(dx, dy)
                if distance < radius:
                    q = distance / radius
                    if q < 0.66:
                        put(x, y, "@", 226)
                    elif q < 0.9:
                        put(x, y, "%", 220)
                    else:
                        put(x, y, "+", 214)
                elif radius + 0.5 < distance < radius + 2.1:
                    # Sparse light surrounding the disc.
                    if (x * 19 + y * 7) % 9 == 0:
                        put(x, y, ".", 228)

        # Slowly moving rays, with a little breathing in their length.
        phase = self.t * 0.08
        for k in range(12):
            angle = k * math.tau / 12 + phase
            reach = radius + 2.8 + 0.4 * math.sin(self.t + k)
            for j in range(4):
                d = radius + 1.5 + (reach - radius - 1.5) * j / 3
                x = sx + 2 * math.cos(angle) * d
                y = sy + math.sin(angle) * d
                if abs(math.sin(angle)) < 0.28:
                    ch = "-"
                elif abs(math.cos(angle)) < 0.28:
                    ch = "|"
                else:
                    ch = "\\" if math.sin(angle) * math.cos(angle) > 0 else "/"
                put(x, y, ch, 229)

        # Clouds are ordered back-to-front for convincing overlap.
        for c in sorted(self.clouds, key=lambda c: c.depth):
            cy = c.y + 0.25 * math.sin(self.t * 0.75 + c.depth * 9)
            left = max(0, math.floor(c.x - 24 * c.scale))
            right = min(w - 1, math.ceil(c.x + 24 * c.scale))
            top = max(0, math.floor(cy - 6 * c.scale))
            bottom = min(h - 1, math.ceil(cy + 4 * c.scale))

            # Metaballs: sum smooth Gaussian fields to create soft contours.
            for y in range(top, bottom + 1):
                for x in range(left, right + 1):
                    px = (x - c.x) / c.scale
                    py = (y - cy) / c.scale
                    field = sum(
                        math.exp(-2.4 * (((px - lx) / rx) ** 2 + ((py - ly) / ry) ** 2))
                        for lx, ly, rx, ry in c.lobes
                    )
                    if field < 0.45:
                        continue

                    # Bright cloud tops and shadowed lower sides.
                    if field < 0.63:
                        if (x + 2 * y) % 3 == 0:
                            put(x, y, ".", 153 if c.depth < 0.45 else 195)
                        else:
                            put(x, y, ":", 159 if c.depth < 0.45 else 231)
                    elif py < -1.4:
                        put(x, y, "@", 231)
                    elif py < 0.0:
                        put(x, y, "%", 255)
                    elif py < 0.9:
                        put(x, y, "#", 254 if c.depth > 0.45 else 195)
                    else:
                        put(x, y, "+", 250 if c.depth > 0.45 else 153)

        if not color:
            return "\n".join("".join(row) for row in chars)

        # A vertical blue-sky gradient, fading to pale blue at the horizon.
        sky = [25, 26, 32, 33, 39, 75, 81, 117, 153]
        out = []
        for y, (row, fgs) in enumerate(zip(chars, colors)):
            bg = sky[min(len(sky) - 1, int(y / max(1, h - 1) * len(sky)))]
            parts = [f"\033[48;5;{bg}m"]
            previous = None
            for ch, fg in zip(row, fgs):
                fg = fg or 231
                if fg != previous:
                    parts.append(f"\033[38;5;{fg}m")
                    previous = fg
                parts.append(ch)
            parts.append("\033[0m")
            out.append("".join(parts))
        return "\n".join(out)


def enable_ansi():
    if sys.platform == "win32":
        try:
            import ctypes
            k = ctypes.windll.kernel32
            handle = k.GetStdHandle(-11)
            mode = ctypes.c_uint()
            if k.GetConsoleMode(handle, ctypes.byref(mode)):
                k.SetConsoleMode(handle, mode.value | 4)
        except Exception:
            pass


def main():
    parser = argparse.ArgumentParser(description="Animated ASCII sunny sky")
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--clouds", type=int, default=6)
    parser.add_argument("--wind", type=float, default=1.0)
    parser.add_argument("--fps", type=float, default=24)
    parser.add_argument("--seed", type=int)
    colors = parser.add_mutually_exclusive_group()
    colors.add_argument("--color", dest="color", action="store_true", help="Enable ANSI colors")
    colors.add_argument("--no-color", dest="color", action="store_false", help="Monochrome output (default)")
    parser.set_defaults(color=False)
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()

    size = shutil.get_terminal_size((100, 40))
    w = args.width if args.width is not None else max(20, size.columns - 1)
    h = args.height if args.height is not None else max(12, size.lines - 2)
    if w < 20 or h < 12 or args.fps <= 0 or not 0 <= args.clouds <= 50:
        parser.error("width >= 20, height >= 12, 0 <= clouds <= 50, fps > 0")

    sky = SunnySky(w, h, args.clouds, args.wind, args.seed)
    if args.once:
        print(sky.render(color=args.color))
        return

    enable_ansi()
    try:
        sys.stdout.write("\033[?1049h\033[2J\033[?25l")
        last = time.monotonic()
        while True:
            now = time.monotonic()
            sky.step(min(0.15, now - last))
            last = now
            sys.stdout.write("\033[H" + sky.render(color=args.color))
            sys.stdout.flush()
            time.sleep(max(0, 1 / args.fps - (time.monotonic() - now)))
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[0m\033[?25h\033[?1049l")
        sys.stdout.flush()


if __name__ == "__main__":
    main()


