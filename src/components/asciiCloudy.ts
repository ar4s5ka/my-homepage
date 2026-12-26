// Browser adaptation of references/ascii_cloudy.py.
const shapes = [
  ['   .--.', ' .(    ).', '(________)'],
  ['      .--.', '  .--(    )--.', ' (            )', "  '----------'"],
  ['       .--.   .--.', '   .--(    )-(    )--.', '  (                   )', "   '-----------------'"],
];

export class CloudySky {
  readonly width = 48;
  readonly height = 22;
  private time = 0;
  private clouds = Array.from({ length: 7 }, (_, i) => {
    const depth = (i + 0.5) / 7;
    return { x: (i * 19) % this.width, y: this.height * (0.09 + 0.73 * depth), depth,
      speed: 0.9 * (0.6 + 1.9 * depth), shape: shapes[Math.min(2, Math.floor(depth * 3))] };
  });

  step(dt: number) {
    this.time += dt;
    for (const cloud of this.clouds) {
      cloud.x += cloud.speed * (1 + 0.12 * Math.sin(this.time * 0.5 + cloud.depth * 4)) * dt;
      const margin = Math.max(...cloud.shape.map(line => line.length));
      if (cloud.x > this.width + margin) cloud.x = -margin;
    }
  }

  render() {
    const canvas = Array.from({ length: this.height }, () => Array<string>(this.width).fill(' '));
    for (const cloud of this.clouds) {
      const x0 = Math.round(cloud.x - Math.max(...cloud.shape.map(line => line.length)) / 2);
      const y0 = Math.round(cloud.y + 0.15 * Math.sin(this.time * 0.6 + cloud.depth * 5));
      cloud.shape.forEach((line, row) => {
        const y = y0 + row;
        if (y < 0 || y >= this.height) return;
        for (let col = line.search(/\S/); col >= 0 && col < line.trimEnd().length; col++) {
          const x = x0 + col;
          if (x >= 0 && x < this.width) canvas[y][x] = line[col];
        }
      });
    }
    return canvas.map(row => row.join('')).join('\n');
  }
}
