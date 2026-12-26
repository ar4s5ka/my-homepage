"""Monochrome clear night sky with twinkling stars, a moon and shooting stars."""
import argparse
import math
import random
import shutil
import sys
import time


class NightSky:
    def __init__(self, width, height, stars=1, moon="crescent", seed=None):
        self.w, self.h = width, height
        self.rng = random.Random(seed)
        self.t = 0.0
        self.moon = moon
        self.stars = [(self.rng.randrange(width), self.rng.randrange(height - 1),
                       self.rng.uniform(.18, .8), self.rng.uniform(.5, 2.8),
                       self.rng.uniform(0, math.tau))
                      for _ in range(int(width * height * .04 * stars))]
        self.meteor = None
        self.next_meteor = self.rng.uniform(4, 9)
        self.meteors = 0

    def step(self, dt):
        self.t += dt
        if self.meteor is not None:
            x, y, age = self.meteor
            age += dt
            self.meteor = (x - 20 * dt, y + 8 * dt, age) if age < 1.5 else None
        if self.t >= self.next_meteor:
            self.meteor = (self.rng.uniform(self.w * .4, self.w * .95),
                           self.rng.uniform(1, self.h * .35), 0.0)
            self.next_meteor = self.t + self.rng.uniform(7, 15)
            self.meteors += 1

    def render(self):
        canvas = [[" "] * self.w for _ in range(self.h)]
        def put(x, y, ch):
            x, y = int(round(x)), int(round(y))
            if 0 <= x < self.w and 0 <= y < self.h:
                canvas[y][x] = ch

        for x, y, base, speed, phase in self.stars:
            value = base + .22 * math.sin(self.t * speed + phase)
            if value > .08:
                put(x, y, "*" if value > .78 else "+" if value > .57 else ".")

        # Moon projected with corrected terminal-cell aspect ratio.
        cx, cy = self.w * .75, self.h * .27
        r = max(2.1, min(self.h * .16, self.w / 12))
        for y in range(max(0, int(cy - r - 1)), min(self.h, int(cy + r + 2))):
            for x in range(max(0, int(cx - 2*r - 1)), min(self.w, int(cx + 2*r + 2))):
                dx, dy = (x - cx) / 2, y - cy
                d = math.hypot(dx, dy)
                if d > r:
                    continue
                # The unlit surface masks stars behind it.
                if self.moon == "crescent" and math.hypot(dx + r * .46, dy - r * .07) < r * .91:
                    put(x, y, " ")
                    continue
                if self.moon == "full":
                    # Fixed crater markings over the illuminated face.
                    crater = min(math.hypot(dx + r*.32, dy + r*.27),
                                 math.hypot(dx - r*.25, dy - r*.25))
                    if crater < r * .20:
                        ch = "#"
                    else:
                        ch = "@" if d < r*.82 else "%"
                else:
                    ch = "@" if d < r*.9 else "%"
                put(x, y, ch)

        if self.meteor:
            x, y, age = self.meteor
            for i in range(1, 10):
                put(x + i * .8, y - i * .32, "." if i > 4 else "/")
            put(x, y, "*")

        # A subtle mountain silhouette grounds the night sky.
        for x in range(self.w):
            height = 1.8 + .9 * math.sin(x * .09) + .7 * math.sin(x * .16 + 2)
            top = max(0, self.h - 1 - int(height))
            put(x, top, "_" if x % 3 else ".")
            for y in range(top + 1, self.h):
                put(x, y, " ")
        return "\n".join("".join(row) for row in canvas)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--width", type=int)
    p.add_argument("--height", type=int)
    p.add_argument("--stars", type=float, default=1)
    p.add_argument("--moon", choices=["crescent", "full"], default="crescent")
    p.add_argument("--fps", type=float, default=24)
    p.add_argument("--seed", type=int)
    p.add_argument("--once", action="store_true")
    a = p.parse_args()
    size = shutil.get_terminal_size((100, 40))
    w = a.width if a.width is not None else max(20, size.columns - 1)
    h = a.height if a.height is not None else max(12, size.lines - 2)
    if w < 20 or h < 12 or a.stars < 0 or a.fps <= 0:
        p.error("width >= 20, height >= 12, stars >= 0, fps > 0")
    scene = NightSky(w, h, a.stars, a.moon, a.seed)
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
