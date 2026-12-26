// What makes an action land: shake, flash, squash, particles and rising numbers. With reduced motion on, nothing shakes or flashes;
// particles and numbers stay, because they carry information.
const still = matchMedia('(prefers-reduced-motion: reduce)');
export function feel() {
  let trauma = 0, clock = 0, sq = 0, sv = 0, fl = null; const bits = [], pops = [];
  return {
    shake(amount) { trauma = Math.min(1, trauma + amount); },                    // 0.2 a knock, 0.5 a hit, 0.9 the end
    offset() { const m = still.matches ? 0 : trauma * trauma * 14; return { x: Math.sin(clock * 71) * m, y: Math.cos(clock * 83) * m }; },
    flash(color, a = 0.35) { if (!still.matches) fl = { color, a }; }, flashing: () => fl,
    kick(v) { sv += v * 9; }, squash: () => sq,                                  // a damped spring: + is wide, - is tall
    burst(x, y, { n = 14, color, speed = 190, life = 0.5, size = 4, up = 0 } = {}) {
      for (let i = 0; i < n && bits.length < 400; i++) { const a = Math.random() * 6.283, v = speed * (0.35 + Math.random() * 0.65); bits.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - up, life, left: life * (0.6 + Math.random() * 0.4), size, color }); }
    },
    pop(x, y, text, color, size = 20) { pops.push({ x, y, text, color, size, t: 0 }); },
    update(dt) {
      clock += dt; trauma = Math.max(0, trauma - dt * 1.9); sv += (-sq * 260 - sv * 15) * dt; sq = Math.max(-0.45, Math.min(0.45, sq + sv * dt));
      if (fl && (fl.a -= dt * 2.6) <= 0) fl = null;
      for (let i = bits.length - 1; i >= 0; i--) { const b = bits[i]; if ((b.left -= dt) <= 0) { bits.splice(i, 1); continue; } b.vy += 420 * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.vx *= 1 - 1.6 * dt; }
      for (let i = pops.length - 1; i >= 0; i--) if ((pops[i].t += dt) > 0.8) pops.splice(i, 1);
    },
    draw(cx) {
      for (const b of bits) { const k = b.left / b.life; cx.globalAlpha = Math.min(1, k * 1.6); cx.fillStyle = b.color; const r = b.size * (0.4 + k * 0.6); cx.fillRect(b.x - r / 2, b.y - r / 2, r, r); }
      cx.textAlign = 'center';
      for (const p of pops) { const k = p.t / 0.8, grow = Math.min(1, p.t * 14) * (1 + 0.25 * Math.max(0, 1 - p.t * 7)); cx.globalAlpha = k < 0.6 ? 1 : (1 - k) / 0.4; cx.fillStyle = p.color; cx.font = `800 ${p.size * grow}px ${getComputedStyle(document.body).fontFamily}`; cx.fillText(p.text, p.x, p.y - 34 * (1 - (1 - k) ** 3)); }
      cx.globalAlpha = 1;
    },
  };
}
