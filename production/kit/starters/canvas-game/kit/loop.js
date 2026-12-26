// The clock. The world always advances in steps of 1/hz (the same game on a 60 Hz phone and a 144 Hz monitor); drawing
// happens once a frame. time.freeze(ms) is hit-stop, time.scale is slow motion; a tab left in the background never fast-forwards.
export function loop({ hz, step, draw }) {
  const dt = 1 / hz, time = { scale: 1, hold: 0, freeze(ms) { this.hold = Math.max(this.hold, ms / 1000); } };
  let last = performance.now(), acc = 0;
  const frame = (now) => {
    const real = Math.max(0, Math.min(0.1, (now - last) / 1000)); last = now;
    if (time.hold > 0) time.hold -= real;
    else for (acc += real * time.scale; acc >= dt && time.hold <= 0; acc -= dt) step(dt);
    draw(real); requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
  return time;
}
