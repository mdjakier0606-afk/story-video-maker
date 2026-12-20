// storm.js - drawings for ep2 only
// PROPS: storm (tint, rain, wind), windTree, trunk, waterFront, lights (lanterns along a path), farLight, lowLamp, paddy
// ITEMS: leaf (banana leaf over the head, act umbrella), oar, brokenOar, handi
PROPS.storm = (o, t) => {
  if (o.tint !== 0) { c.fillStyle = `rgba(10,14,42,${o.tint ?? .30})`; c.fillRect(-3200, -2600, 6400, 3800); }
  if (o.rain === false) return;
  const n = o.n ?? 170, w = o.wind ?? 22;
  for (let i = 0; i < n; i++) { const p = (t * (1.5 + rnd(i, 2) * .6) + rnd(i, 3)) % 1, x = -2300 + rnd(i, 4) * 4600 - p * w * 8, y = -2000 + p * 2600; stroke([[x, y], [x - w, y + 64]], 'rgba(222,234,255,.55)', 3); }
};
PROPS.windTree = (o, t) => { const a = Math.sin(t * 3.1 + (o.k2 || 0)) * .09 + (o.lean ?? .16); at(0, 0, 1, () => PROPS.tree({ ...o, col: o.col || '#4f7f62' }, t), a); };
PROPS.trunk = (o, t) => { const b = Math.sin(t * 2.2) * 7; at(0, b, 1, () => { box(-200, -34, 400, 64, 32, '#a7b46e', 4); for (let i = 1; i < 6; i++) stroke([[-200 + i * 66, -30], [-206 + i * 66, 26]], '#7f8f4f', 3); oval(-196, -2, 16, 30, '#d8dca0', 3); }); };
PROPS.waterFront = (o, t) => { const w = o.w || 520, top = o.top ?? -240, k = o.col || '42,58,118'; const g = c.createLinearGradient(-w / 2, 0, w / 2, 0); g.addColorStop(0, `rgba(${k},0)`); g.addColorStop(.25, `rgba(${k},1)`); g.addColorStop(.75, `rgba(${k},1)`); g.addColorStop(1, `rgba(${k},0)`); c.fillStyle = g; c.beginPath(); c.moveTo(-w / 2, top); for (let i = 0; i <= 16; i++) c.lineTo(-w / 2 + w * i / 16, top + Math.sin(t * 3 + i * 1.3) * 10); c.lineTo(w / 2, 300); c.lineTo(-w / 2, 300); c.closePath(); c.fill(); for (let r = 0; r < 3; r++) stroke([[-120 + r * 70 + Math.sin(t * 2 + r) * 20, top + 30 + r * 40], [-20 + r * 70 + Math.sin(t * 2 + r) * 20, top + 30 + r * 40]], 'rgba(255,255,255,.35)', 4); };
// lanterns coming along a path; o.k (row progress) brings them in one by one unless o.all
PROPS.lights = (o, t) => {
  const n = o.n || 30, shown = o.all ? n : Math.ceil(n * Math.min(1, (o.k || 0) * 1.25));
  for (let i = 0; i < shown; i++) { const x = (o.x0 ?? -1100) + rnd(i, 1) * (o.span || 2200) + (o.all ? 0 : (o.k || 0) * (o.drift ?? 260)), y = -rnd(i, 2) * (o.depth ?? 120), s = (o.ls || .55) * (1 - rnd(i, 2) * .35);
    at(x, y + Math.sin(t * 3 + i) * 4, s, () => { stroke([[0, -96], [0, -180]], '#4a3c38', 4); PROPS.lantern({}, t + i); }); }
};
PROPS.farLight = (o, t) => { const g = o.grow ? .6 + (o.k || 0) * .9 : 1; at(Math.sin(t * 1.4) * 10, Math.sin(t * 2.3) * 7, g, () => { glow(0, 0, 120, '255,210,120', .75); oval(0, 0, 9, 12, '#fff0b8', 0); }); };
PROPS.lowLamp = (o, t) => { box(-18, -10, 36, 12, 3, '#6a5b7c'); box(-16, -52, 32, 44, 10, '#f3dca0'); oval(0, -22, 3.5, 5 + Math.sin(t * 13) * 2, '#f08a3c', 0); box(-20, -62, 40, 12, 4, '#6a5b7c'); curve(-16, -60, 0, -96, 16, -60, '#6a5b7c', 4); glow(0, -24, 70 + Math.sin(t * 13) * 8, '255,190,100', .32); };
PROPS.paddy = (o, t) => { const w = o.w || 520; oval(0, 0, w / 2, 50, '#e2b84c', 3); for (let i = 0; i < 70; i++) oval(-w / 2 + 40 + rnd(i, 7) * (w - 80), -34 + rnd(i, 8) * 64, 5, 3, '#c79a2e', 0); };
ITEMS.leaf = (o, t) => at(-10, 40, 1.62, () => { stroke([[0, 0], [0, -160]], '#6f8f3f', 6); shape(() => { c.moveTo(-170, -130); c.quadraticCurveTo(-10, -290, 170, -170); c.quadraticCurveTo(20, -170, -170, -130); }, '#5fa64a', 4); curve(-160, -134, 0, -230, 166, -170, '#3f7f35', 3); for (let i = 1; i < 7; i++) stroke([[-150 + i * 45, -170 - i * 6], [-140 + i * 45, -142 - i * 4]], '#3f7f35', 2); });
ITEMS.oar = (o, t) => { stroke([[10, 60], [-70, -250]], '#8a5f48', 9); poly([[-70, -250], [-96, -360], [-60, -372], [-50, -256]], '#a3714f', 3.4); };
ITEMS.brokenOar = (o, t) => { stroke([[6, 50], [-40, -140]], '#8a5f48', 9); poly([[-40, -140], [-30, -160], [-50, -168], [-58, -150]], '#a3714f', 3); };
ITEMS.handi = (o, t) => at(16, 26, .85, () => { oval(0, -6, 50, 42, '#b5643a', 4); box(-30, -56, 60, 16, 6, '#9c5230', 3.4); for (let i = 0; i < 3; i++) oval(-16 + i * 16, -62, 12, 7, '#f0c27a', 2.4); });
