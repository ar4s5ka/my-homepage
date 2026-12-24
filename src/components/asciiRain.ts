// Browser adaptation of references/ascii_rain.py (without lightning).
interface Drop {
  x: number; y: number; depth: number; vx: number; vy: number;
  gravity: number; terminal: number; length: number;
}
interface Splash {
  x: number; y: number; floor: number; vx: number; vy: number;
  age: number; life: number; depth: number;
}
interface Ripple { x: number; y: number; depth: number; age: number; life: number }

export class Rain {
  readonly width = 48;
  readonly height = 22;
  private readonly horizon = Math.floor(this.height * 0.63);
  private time = 0;
  private seed = 17;
  private drops: Drop[] = [];
  private splashes: Splash[] = [];
  private ripples: Ripple[] = [];

  constructor() {
    this.drops = Array.from({ length: 65 }, () => this.newDrop(true));
    for (let i = 0; i < 36; i++) this.step(1 / 24);
  }

  private random(min = 0, max = 1) {
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) >>> 0;
    return min + (this.seed / 4294967296) * (max - min);
  }

  private floor(depth: number) {
    return this.horizon + depth * (this.height - this.horizon - 2);
  }

  private newDrop(initial = false): Drop {
    const depth = this.random();
    return {
      x: this.random(-this.width * 0.25, this.width * 1.25),
      y: initial ? this.random(-this.floor(depth) * 0.23, this.floor(depth)) : this.random(-8, -0.5),
      depth,
      vy: this.random(4, 14) * (0.55 + depth * 0.8),
      vx: this.random(2, 5) * (0.65 + depth),
      gravity: this.random(18, 30) * (0.55 + depth),
      terminal: this.random(20, 43) * (0.55 + depth),
      length: 1 + Math.floor(depth * 5),
    };
  }

  private impact(drop: Drop) {
    const { x, depth } = drop;
    const floor = this.floor(depth);
    if (x < -4 || x >= this.width + 4) return;
    if (depth > 0.24 && this.random() < 0.7) {
      for (let i = 0; i < 2 + Math.floor(depth * 4); i++) {
        this.splashes.push({
          x, y: floor, floor, depth, age: 0,
          vx: this.random(-11, 11) * (0.4 + depth),
          vy: -this.random(5, 12) * (0.5 + depth), life: this.random(0.25, 0.7),
        });
      }
    }
    if (this.random() < 0.26 + 0.1 * depth) {
      this.ripples.push({ x, y: floor, depth, age: 0, life: this.random(0.55, 1.15) });
    }
  }

  step(dt: number) {
    this.time += dt;
    const gust = 1 + 0.38 * Math.sin(this.time * 1.15) + 0.17 * Math.sin(this.time * 2.7);
    this.drops.forEach((drop, i) => {
      drop.vx += (gust * (3.5 + 4 * drop.depth) - drop.vx) * Math.min(1, 1.7 * dt);
      drop.vy = Math.min(drop.terminal, drop.vy + drop.gravity * dt);
      drop.x += drop.vx * dt;
      drop.y += drop.vy * dt;
      if (drop.y >= this.floor(drop.depth)) {
        this.impact(drop);
        this.drops[i] = this.newDrop();
      } else if (drop.x < -this.width * 0.3 || drop.x > this.width * 1.3) {
        this.drops[i] = this.newDrop();
      }
    });
    this.splashes = this.splashes.filter(s => {
      s.age += dt;
      s.vy += 42 * dt;
      s.x += s.vx * dt;
      s.y += s.vy * dt;
      return s.age < s.life && s.y <= s.floor;
    });
    this.ripples = this.ripples.filter(r => {
      r.age += dt;
      return r.age < r.life;
    });
  }

  render() {
    const chars: string[][] = Array.from({ length: this.height }, () => Array(this.width).fill(' '));
    const levels: number[][] = Array.from({ length: this.height }, () => Array(this.width).fill(0));
    const put = (x: number, y: number, ch: string, level: number) => {
      x = Math.round(x); y = Math.round(y);
      if (x >= 0 && x < this.width && y >= 0 && y < this.height && level >= levels[y][x]) {
        chars[y][x] = ch;
        levels[y][x] = level;
      }
    };
    for (let x = 0; x < this.width; x++) put(x, this.horizon, '_', 1);
    for (const step of [0.12, 0.3, 0.58, 0.91]) {
      const y = Math.floor(this.horizon + step * (this.height - this.horizon - 2));
      for (let x = 0; x < this.width; x += 3 + Math.floor(5 * step)) {
        for (let dx = 0; dx < 1 + Math.floor(3 * step); dx++) put(x + dx, y, '-', 1);
      }
    }
    for (const r of this.ripples) {
      const radius = 0.3 + r.age * (3 + 8 * r.depth);
      const fade = 1 - r.age / r.life;
      for (let j = 0; j < 48; j++) {
        const theta = 2 * Math.PI * j / 48;
        const y = r.y + radius * (0.12 + 0.17 * r.depth) * Math.sin(theta);
        if (y >= this.horizon) put(r.x + radius * Math.cos(theta), y, fade > 0.5 ? '~' : '.', 2 + Math.floor(fade * (1 + 2 * r.depth)));
      }
    }
    for (const d of this.drops) {
      const level = 2 + Math.floor(d.depth * 4);
      if (d.depth < 0.18) { put(d.x, d.y, '.', level); continue; }
      const dx = d.vx / Math.max(d.vy, 1) * d.length;
      const n = Math.max(1, Math.ceil(Math.max(Math.abs(dx), d.length)));
      const ch = Math.abs(dx) < d.length * 0.2 ? '|' : '\\';
      for (let i = 0; i <= n; i++) {
        put(d.x - dx + dx * i / n, d.y - d.length + d.length * i / n, ch, level);
      }
    }
    for (const s of this.splashes) {
      put(s.x, s.y, s.age < 0.08 ? '*' : s.depth > 0.68 ? 'o' : '.', s.age < 0.2 ? 5 : 3);
    }
    return chars.map(row => row.join('')).join('\n');
  }
}
