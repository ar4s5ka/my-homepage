"""Monochrome ASCII snowfall with wind, perspective and snow accumulation and a snowman."""
import argparse
import math
import random
import shutil
import sys
import time
from dataclasses import dataclass


@dataclass
class Flake:
    x: float
    y: float
    depth: float
    speed: float
    phase: float


SNOWMAN = r"""
          .------.
          |      |
          |______|
        __|______|__
        /          \
       |  o      o  |
       |     >      |
        \   \__/   /
         '--------'
        /==========\
   \   /            \   /
    \_/      *       \_/
     |       *        |
     |       *        |
      \              /
       '-.________.-'
""".strip("\n").splitlines()

SMALL_SNOWMAN = r"""
     _===_
    / o o \
   |   >   |
    \_____/
  \ /=====\ /
   |   *   |
   |   *   |
    \_____/
""".strip("\n").splitlines()

class Snow:
    def __init__(self, width, height, density=1, wind=1, seed=None, snowman=True):
        self.w, self.h = width, height
        self.rng = random.Random(seed)
        self.wind = wind
        self.snowman = snowman
        self.t = 0.0
        self.ground = height - 3
        self.snow = [0.0] * width
        self.flakes = [self.spawn(True) for _ in range(max(10, int(width * height * .035 * density)))]

    def spawn(self, initial=False):
        depth = self.rng.random()
        return Flake(self.rng.uniform(-4, self.w + 4),
                     self.rng.uniform(-2, self.ground) if initial else self.rng.uniform(-7, -0.5),
                     depth, self.rng.uniform(1.3, 2.8) * (0.5 + depth),
                     self.rng.uniform(0, math.tau))

    def step(self, dt):
        self.t += dt
        for i, flake in enumerate(self.flakes):
            # Slow, irregular movement caused by wind and turbulence.
            gust = self.wind * (0.8 + .45 * math.sin(self.t * .62))
            flutter = math.sin(self.t * (0.9 + flake.depth) + flake.phase)
            flake.x += (gust * (0.7 + flake.depth) + flutter * 1.4) * dt
            flake.y += flake.speed * (1 + .18 * math.cos(self.t * 1.1 + flake.phase)) * dt
            x = int(round(flake.x))
            surface = self.ground + (flake.depth - .5) * 1.5
            if 0 <= x < self.w:
                surface -= self.snow[x]
            if flake.y >= surface:
                if 0 <= x < self.w:
                    # Small increments accumulate into a gently uneven snowbank.
                    for dx, amount in ((-1, .025), (0, .06), (1, .025)):
                        nx = x + dx
                        if 0 <= nx < self.w:
                            self.snow[nx] = min(self.h * .10, self.snow[nx] + amount)
                self.flakes[i] = self.spawn()
            elif flake.x < -8 or flake.x > self.w + 8:
                self.flakes[i] = self.spawn()

    def render(self):
        canvas = [[" "] * self.w for _ in range(self.h)]
        def put(x, y, ch):
            x, y = int(round(x)), int(round(y))
            if 0 <= x < self.w and 0 <= y < self.h:
                canvas[y][x] = ch

        for x in range(self.w):
            # Gentle variations of the snowy ground.
            drift = .4 * math.sin(x * .17) + .35 * math.sin(x * .074 + 2)
            top = round(self.ground - self.snow[x] + drift)
            put(x, top, "_")
            for y in range(top + 1, self.h):
                if (x * 7 + y * 13) % 11 < 3:
                    put(x, y, ".")

        # Draw distant flakes first; larger foreground flakes overlap them.
        for f in sorted(self.flakes, key=lambda f: f.depth):
            ch = "." if f.depth < .35 else "+" if f.depth < .78 else "*"
            if f.depth > .92 and math.sin(self.t + f.phase) > .65:
                ch = "o"
            put(f.x, f.y, ch)

        # A foreground snowman, centred horizontally and resting on the snow.
        if self.snowman:
            sprite = SNOWMAN if self.h >= 23 and self.w >= 28 else SMALL_SNOWMAN
            sprite_width = max(map(len, sprite))
            x0 = (self.w - sprite_width) // 2
            y0 = self.ground - len(sprite) + 1
            for row, line in enumerate(sprite):
                # Mask falling flakes behind the snowman's body.
                left = len(line) - len(line.lstrip())
                right = len(line.rstrip())
                for col in range(left, right):
                    put(x0 + col, y0 + row, line[col])
        return "\n".join("".join(row) for row in canvas)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--width", type=int)
    p.add_argument("--height", type=int)
    p.add_argument("--density", type=float, default=1)
    p.add_argument("--wind", type=float, default=1)
    p.add_argument("--fps", type=float, default=24)
    p.add_argument("--seed", type=int)
    p.add_argument("--no-snowman", action="store_true", help="Hide the snowman")
    p.add_argument("--once", action="store_true")
    a = p.parse_args()
    size = shutil.get_terminal_size((100, 40))
    w = a.width if a.width is not None else max(20, size.columns - 1)
    h = a.height if a.height is not None else max(12, size.lines - 2)
    if w < 20 or h < 12 or a.density <= 0 or a.fps <= 0:
        p.error("width >= 20, height >= 12, density > 0, fps > 0")
    scene = Snow(w, h, a.density, a.wind, a.seed, not a.no_snowman)
    if a.once:
        print(scene.render())
        return
    animate(scene, a.fps)


def animate(scene, fps):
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
    try:
        sys.stdout.write("\033[?1049h\033[2J\033[?25l")
        last = time.monotonic()
        while True:
            now = time.monotonic()
            scene.step(min(.2, now - last))
            last = now
            sys.stdout.write("\033[H" + scene.render())
            sys.stdout.flush()
            time.sleep(max(0, 1 / fps - (time.monotonic() - now)))
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[?25h\033[?1049l")
        sys.stdout.flush()


if __name__ == "__main__":
    main()

