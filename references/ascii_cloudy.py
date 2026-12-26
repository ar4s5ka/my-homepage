"""Simple monochrome ASCII clouds drifting across the sky."""
import argparse
import math
import random
import shutil
import sys
import time
from dataclasses import dataclass


SHAPES = [
    [
        "   .--.",
        " .(    ).",
        "(________)",
    ],
    [
        "      .--.",
        "  .--(    )--.",
        " (            )",
        "  '----------'",
    ],
    [
        "       .--.   .--.",
        "   .--(    )-(    )--.",
        "  (                   )",
        "   '-----------------'",
    ],
]


@dataclass
class Cloud:
    x: float
    y: float
    depth: float
    speed: float
    shape: list


class CloudySky:
    def __init__(self, width, height, count=7, wind=1, seed=None):
        self.w, self.h = width, height
        self.wind = wind
        self.rng = random.Random(seed)
        self.t = 0.0
        self.clouds = [
            self.spawn((i + .5) / count, self.rng.uniform(0, width))
            for i in range(count)
        ]

    def spawn(self, depth, x):
        shape = SHAPES[min(2, int(depth * 3))]
        y = self.h * (.09 + .73 * depth + self.rng.uniform(-.045, .045))
        speed = self.rng.uniform(.6, 1.15) * (.6 + 1.9 * depth)
        return Cloud(x, y, depth, speed, shape)

    def step(self, dt):
        self.t += dt
        for i, c in enumerate(self.clouds):
            breeze = self.wind * (1 + .12 * math.sin(self.t * .5 + c.depth * 4))
            c.x += c.speed * breeze * dt
            margin = max(map(len, c.shape))
            if c.x < -margin:
                self.clouds[i] = self.spawn(c.depth, self.w + margin)
            elif c.x > self.w + margin:
                self.clouds[i] = self.spawn(c.depth, -margin)

    def render(self):
        canvas = [[" "] * self.w for _ in range(self.h)]
        for cloud in sorted(self.clouds, key=lambda c: c.depth):
            width = max(map(len, cloud.shape))
            x0 = round(cloud.x - width / 2)
            y0 = round(cloud.y + .15 * math.sin(self.t * .6 + cloud.depth * 5))
            for row, line in enumerate(cloud.shape):
                y = y0 + row
                if not 0 <= y < self.h:
                    continue
                # The visible outline remains simple and the nearer cloud
                # hides any ASCII outlines behind its interior.
                left = len(line) - len(line.lstrip())
                right = len(line.rstrip())
                for col in range(left, right):
                    x = x0 + col
                    if 0 <= x < self.w:
                        canvas[y][x] = line[col]
        return "\n".join("".join(row) for row in canvas)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--width", type=int)
    p.add_argument("--height", type=int)
    p.add_argument("--clouds", type=int, default=7)
    p.add_argument("--wind", type=float, default=1)
    p.add_argument("--fps", type=float, default=24)
    p.add_argument("--seed", type=int)
    p.add_argument("--once", action="store_true")
    a = p.parse_args()
    size = shutil.get_terminal_size((100, 40))
    w = a.width if a.width is not None else max(20, size.columns - 1)
    h = a.height if a.height is not None else max(12, size.lines - 2)
    if w < 20 or h < 12 or not 1 <= a.clouds <= 60 or a.fps <= 0:
        p.error("width >= 20, height >= 12, clouds 1-60, fps > 0")
    scene = CloudySky(w, h, a.clouds, a.wind, a.seed)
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
