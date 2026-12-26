// Browser adaptation of references/ascii_snow.py, using its small snowman at 48 x 22.
const snowman = String.raw`     _===_
    / o o \
   |   >   |
    \_____/
  \ /=====\ /
   |   *   |
   |   *   |
    \_____/`.split('\n');

export class Snow {
  readonly width = 48;
  readonly height = 22;
  private ground = this.height - 3;
  private time = 0;
  private snow = Array<number>(this.width).fill(0);
  private flakes = Array.from({ length: 36 }, () => this.spawn(true));

  private spawn(initial = false) {
    const depth = Math.random();
    return { x: -4 + Math.random() * (this.width + 8),
      y: initial ? -2 + Math.random() * (this.ground + 2) : -7 + Math.random() * 6.5,
      depth, speed: (1.3 + Math.random() * 1.5) * (0.5 + depth), phase: Math.random() * Math.PI * 2 };
  }

  step(dt: number) {
    this.time += dt;
    this.flakes.forEach((flake, i) => {
      const gust = 0.8 + 0.45 * Math.sin(this.time * 0.62);
      const flutter = Math.sin(this.time * (0.9 + flake.depth) + flake.phase);
      flake.x += (gust * (0.7 + flake.depth) + flutter * 1.4) * dt;
      flake.y += flake.speed * (1 + 0.18 * Math.cos(this.time * 1.1 + flake.phase)) * dt;
      const x = Math.round(flake.x);
      const surface = this.ground + (flake.depth - 0.5) * 1.5 - (this.snow[x] ?? 0);
      if (flake.y >= surface) {
        if (x >= 0 && x < this.width) {
          for (const [dx, amount] of [[-1, 0.025], [0, 0.06], [1, 0.025]]) {
            const nx = x + dx;
            if (nx >= 0 && nx < this.width) this.snow[nx] = Math.min(this.height * 0.1, this.snow[nx] + amount);
          }
        }
        this.flakes[i] = this.spawn();
      } else if (flake.x < -8 || flake.x > this.width + 8) this.flakes[i] = this.spawn();
    });
  }

  render() {
    const canvas = Array.from({ length: this.height }, () => Array<string>(this.width).fill(' '));
    const put = (x: number, y: number, ch: string) => {
      x = Math.round(x); y = Math.round(y);
      if (x >= 0 && x < this.width && y >= 0 && y < this.height) canvas[y][x] = ch;
    };
    for (let x = 0; x < this.width; x++) {
      const drift = 0.4 * Math.sin(x * 0.17) + 0.35 * Math.sin(x * 0.074 + 2);
      const top = Math.round(this.ground - this.snow[x] + drift);
      put(x, top, '_');
      for (let y = top + 1; y < this.height; y++) if ((x * 7 + y * 13) % 11 < 3) put(x, y, '.');
    }
    for (const flake of [...this.flakes].sort((a, b) => a.depth - b.depth)) {
      const ch = flake.depth > 0.92 && Math.sin(this.time + flake.phase) > 0.65 ? 'o' : flake.depth < 0.35 ? '.' : flake.depth < 0.78 ? '+' : '*';
      put(flake.x, flake.y, ch);
    }
    const x0 = Math.floor((this.width - Math.max(...snowman.map(line => line.length))) / 2);
    const y0 = this.ground - snowman.length + 1;
    snowman.forEach((line, row) => {
      for (let col = line.search(/\S/); col >= 0 && col < line.trimEnd().length; col++) put(x0 + col, y0 + row, line[col]);
    });
    return canvas.map(row => row.join('')).join('\n');
  }
}
