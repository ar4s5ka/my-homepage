// Browser adaptation of references/ascii_night.py (crescent moon).
export class NightSky {
  readonly width = 48;
  readonly height = 22;
  private time = 0;
  private nextMeteor = 6;
  private meteor: { x: number; y: number; age: number } | null = null;
  private stars = Array.from({ length: 42 }, () => ({
    x: Math.floor(Math.random() * this.width), y: Math.floor(Math.random() * (this.height - 1)),
    base: 0.18 + Math.random() * 0.62, speed: 0.5 + Math.random() * 2.3, phase: Math.random() * Math.PI * 2,
  }));

  step(dt: number) {
    this.time += dt;
    if (this.meteor) {
      this.meteor.x -= 20 * dt;
      this.meteor.y += 8 * dt;
      this.meteor.age += dt;
      if (this.meteor.age >= 1.5) this.meteor = null;
    }
    if (this.time >= this.nextMeteor) {
      this.meteor = { x: this.width * (0.4 + Math.random() * 0.55), y: 1 + Math.random() * (this.height * 0.35 - 1), age: 0 };
      this.nextMeteor = this.time + 7 + Math.random() * 8;
    }
  }

  render() {
    const canvas = Array.from({ length: this.height }, () => Array<string>(this.width).fill(' '));
    const put = (x: number, y: number, ch: string) => {
      x = Math.round(x); y = Math.round(y);
      if (x >= 0 && x < this.width && y >= 0 && y < this.height) canvas[y][x] = ch;
    };
    for (const star of this.stars) {
      const value = star.base + 0.22 * Math.sin(this.time * star.speed + star.phase);
      if (value > 0.08) put(star.x, star.y, value > 0.78 ? '*' : value > 0.57 ? '+' : '.');
    }
    const cx = this.width * 0.75, cy = this.height * 0.27;
    const radius = Math.max(2.1, Math.min(this.height * 0.16, this.width / 12));
    for (let y = 0; y < this.height; y++) {
      for (let x = 0; x < this.width; x++) {
        const dx = (x - cx) / 2, dy = y - cy, distance = Math.hypot(dx, dy);
        if (distance > radius) continue;
        put(x, y, Math.hypot(dx + radius * 0.46, dy - radius * 0.07) < radius * 0.91 ? ' ' : distance < radius * 0.9 ? '@' : '%');
      }
    }
    if (this.meteor) {
      for (let i = 1; i < 10; i++) put(this.meteor.x + i * 0.8, this.meteor.y - i * 0.32, i > 4 ? '.' : '/');
      put(this.meteor.x, this.meteor.y, '*');
    }
    for (let x = 0; x < this.width; x++) {
      const height = 1.8 + 0.9 * Math.sin(x * 0.09) + 0.7 * Math.sin(x * 0.16 + 2);
      const top = Math.max(0, this.height - 1 - Math.trunc(height));
      put(x, top, x % 3 ? '_' : '.');
      for (let y = top + 1; y < this.height; y++) put(x, y, ' ');
    }
    return canvas.map(row => row.join('')).join('\n');
  }
}
