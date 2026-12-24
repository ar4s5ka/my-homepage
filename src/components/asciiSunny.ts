// Browser adaptation of references/ascii_sunny.py, using the site's monochrome palette.
interface Cloud {
  x: number; y: number; scale: number; depth: number; speed: number;
  lobes: [number, number, number, number][];
}

export class SunnySky {
  readonly width = 48;
  readonly height = 22;
  private time = 0;
  private seed = 31;
  private clouds: Cloud[];

  constructor() {
    this.clouds = Array.from({ length: 6 }, (_, i) => this.newCloud((i + 0.5) / 6, this.random(0, this.width)));
  }

  private random(min = 0, max = 1) {
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) >>> 0;
    return min + this.seed / 4294967296 * (max - min);
  }

  private newCloud(depth: number, x: number): Cloud {
    const scale = Math.max(0.8, this.height / 33) * (0.48 + depth * 0.88);
    const count = Math.floor(this.random(4, 8));
    const lobes: Cloud['lobes'] = [];
    for (let j = 0; j < count; j++) {
      const fraction = j / (count - 1);
      const cx = -10 + fraction * 20 + this.random(-1.8, 1.8);
      const height = 1.4 + 1.2 * Math.sin(Math.PI * fraction);
      lobes.push([cx, -height * this.random(0.25, 0.7), this.random(5, 7.5), height * this.random(0.75, 1.2)]);
    }
    lobes.push([0, 0.8, 13, 1.35]);
    return {
      x, depth, scale, lobes,
      y: this.height * (0.16 + depth * 0.66 + this.random(-0.065, 0.065)),
      speed: this.random(1, 1.6) * (0.55 + 2.1 * depth),
    };
  }

  step(dt: number) {
    this.time += dt;
    this.clouds.forEach((cloud, i) => {
      const breeze = 1 + 0.12 * Math.sin(this.time * 0.5 + cloud.depth * 5);
      cloud.x += cloud.speed * breeze * dt;
      const margin = 23 * cloud.scale;
      if (cloud.x > this.width + margin) this.clouds[i] = this.newCloud(cloud.depth, -margin);
      else if (cloud.x < -margin) this.clouds[i] = this.newCloud(cloud.depth, this.width + margin);
    });
  }

  render() {
    const chars: string[][] = Array.from({ length: this.height }, () => Array(this.width).fill(' '));
    const put = (x: number, y: number, ch: string) => {
      x = Math.round(x); y = Math.round(y);
      if (x >= 0 && x < this.width && y >= 0 && y < this.height) chars[y][x] = ch;
    };
    const sx = this.width * 0.73;
    const sy = this.height * 0.24;
    const radius = Math.max(2.5, Math.min(this.height * 0.125, this.width / 11));
    for (let y = 0; y < this.height; y++) {
      for (let x = 0; x < this.width; x++) {
        const distance = Math.hypot((x - sx) / 2, y - sy);
        if (distance < radius) {
          const q = distance / radius;
          put(x, y, q < 0.66 ? '@' : q < 0.9 ? '%' : '+');
        } else if (distance > radius + 0.5 && distance < radius + 2.1 && (x * 19 + y * 7) % 9 === 0) {
          put(x, y, '.');
        }
      }
    }
    for (let k = 0; k < 12; k++) {
      const angle = k * 2 * Math.PI / 12 + this.time * 0.08;
      const reach = radius + 2.8 + 0.4 * Math.sin(this.time + k);
      const sin = Math.sin(angle), cos = Math.cos(angle);
      const ch = Math.abs(sin) < 0.28 ? '-' : Math.abs(cos) < 0.28 ? '|' : sin * cos > 0 ? '\\' : '/';
      for (let j = 0; j < 4; j++) {
        const d = radius + 1.5 + (reach - radius - 1.5) * j / 3;
        put(sx + 2 * cos * d, sy + sin * d, ch);
      }
    }
    // Depth is assigned in ascending order, so clouds render back-to-front.
    for (const c of this.clouds) {
      const cy = c.y + 0.25 * Math.sin(this.time * 0.75 + c.depth * 9);
      const left = Math.max(0, Math.floor(c.x - 24 * c.scale));
      const right = Math.min(this.width - 1, Math.ceil(c.x + 24 * c.scale));
      const top = Math.max(0, Math.floor(cy - 6 * c.scale));
      const bottom = Math.min(this.height - 1, Math.ceil(cy + 4 * c.scale));
      for (let y = top; y <= bottom; y++) {
        for (let x = left; x <= right; x++) {
          const px = (x - c.x) / c.scale, py = (y - cy) / c.scale;
          const field = c.lobes.reduce((sum, [lx, ly, rx, ry]) => sum + Math.exp(-2.4 * (((px - lx) / rx) ** 2 + ((py - ly) / ry) ** 2)), 0);
          if (field < 0.45) continue;
          const ch = field < 0.63 ? ((x + 2 * y) % 3 === 0 ? '.' : ':') : py < -1.4 ? '@' : py < 0 ? '%' : py < 0.9 ? '#' : '+';
          put(x, y, ch);
        }
      }
    }
    return chars.map(row => row.join('')).join('\n');
  }
}
