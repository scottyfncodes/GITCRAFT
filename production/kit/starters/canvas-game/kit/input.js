// One input for mouse, touch and keyboard, read once per step. A mouse gives a position; a finger gives a drag (dx, dy), so the
// thumb never has to cover the thing it steers. A press is kept for 120 ms until something reads it: input is never dropped.
const LEFT = ['ArrowLeft', 'KeyA'], RIGHT = ['ArrowRight', 'KeyD'], UP = ['ArrowUp', 'KeyW'], DOWN = ['ArrowDown', 'KeyS'];
export function input(el, toWorld) {
  const keys = new Set(); let x = null, y = null, dx = 0, dy = 0, down = false, press = -1e9, id = null, from = null;
  const any = (l) => (l.some((k) => keys.has(k)) ? 1 : 0);
  addEventListener('keydown', (e) => { if ([...LEFT, ...RIGHT, ...UP, ...DOWN, 'Space'].includes(e.code) && !e.target.closest?.('button, a, input')) e.preventDefault(); if (!e.repeat) { keys.add(e.code); if (e.code === 'Space') press = performance.now(); if (any(LEFT) || any(RIGHT)) x = y = null; } });
  addEventListener('keyup', (e) => keys.delete(e.code)); addEventListener('blur', () => { keys.clear(); down = false; id = null; });
  el.addEventListener('pointerdown', (e) => { if (id !== null) return; id = e.pointerId; try { el.setPointerCapture(id); } catch { /* a synthetic pointer */ } down = true; press = performance.now(); from = toWorld(e.clientX, e.clientY); if (e.pointerType === 'mouse') ({ x, y } = from); else x = y = null; });
  el.addEventListener('pointermove', (e) => { const p = toWorld(e.clientX, e.clientY); if (e.pointerType === 'mouse') ({ x, y } = p); else if (e.pointerId === id && from) { dx += p.x - from.x; dy += p.y - from.y; from = p; } });
  for (const t of ['pointerup', 'pointercancel']) el.addEventListener(t, (e) => { if (e.pointerId === id) { id = null; down = false; from = null; } });
  return { read() { const r = { x, y, dx, dy, down: down || keys.has('Space'), axis: any(RIGHT) - any(LEFT), axisY: any(DOWN) - any(UP), pressed: performance.now() - press < 120 }; dx = dy = 0; if (r.pressed) press = -1e9; return r; } };
}
