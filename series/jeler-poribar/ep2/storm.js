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
// upside-down boat, half under water
PROPS.flipBoat = (o, t) => { const b = Math.sin(t * 1.7) * 6; at(0, b, 1, () => { shape(() => { c.moveTo(-280, 0); c.quadraticCurveTo(-200, -120, 0, -130); c.quadraticCurveTo(200, -120, 300, 0); c.closePath(); }, o.col || '#5b3f30', 4); stroke([[-250, -40], [270, -40]], '#3f2a20', 3); stroke([[-150, -96], [170, -96]], '#3f2a20', 3); stroke([[-20, -132], [40, -132]], '#3f2a20', 6); }); const k = '42,58,118'; c.fillStyle = `rgb(${k})`; c.beginPath(); c.moveTo(-340, -6); for (let i = 0; i <= 12; i++) c.lineTo(-340 + 680 * i / 12, -6 + Math.sin(t * 3 + i * 1.4) * 9); c.lineTo(340, 80); c.lineTo(-340, 80); c.closePath(); c.fill(); stroke([[-200, 20], [-80, 20]], 'rgba(255,255,255,.4)', 4); stroke([[60, 36], [200, 36]], 'rgba(255,255,255,.4)', 4); };
// a shawl (Minu's orna) wrapped round a child standing at the same x
PROPS.shawl = (o, t) => { const k = o.col || '#3f9a6a'; shape(() => { c.moveTo(-46, -236); c.quadraticCurveTo(0, -262, 46, -236); c.lineTo(52, -132); c.quadraticCurveTo(0, -116, -52, -132); c.closePath(); }, k, 3.4); curve(-40, -226, 0, -200, 40, -226, dark(k, .25), 3); for (let i = 0; i < 5; i++) stroke([[-44 + i * 22, -128], [-46 + i * 22, -112]], dark(k, .2), 2.4); };
// people seen from behind, looking at the river: o.who = [{ x, col, low, hair, skin, bun, child, white, lamp, leaf, shawl, point }]
PROPS.backView = (o, t) => { for (const f of o.who || []) at(f.x, 0, (f.s || 1) * (f.child ? .66 : f.teen ? .88 : 1), () => {
  const sk = f.skin || '#a9714a', hairc = f.hair || '#2b2220', low = f.low || f.col;
  box(-46, -170, 38, 170, 10, low, 4); box(8, -170, 38, 170, 10, low, 4);
  if (f.saree) shape(() => { c.moveTo(-70, -390); c.lineTo(70, -390); c.lineTo(86, 0); c.lineTo(-86, 0); c.closePath(); }, f.col, 4);
  shape(() => { c.moveTo(-74, -392); c.quadraticCurveTo(0, -410, 74, -392); c.lineTo(66, -150); c.lineTo(-66, -150); c.closePath(); }, f.col, 4);
  if (f.shawl) shape(() => { c.moveTo(-80, -396); c.quadraticCurveTo(0, -420, 80, -396); c.lineTo(78, -230); c.quadraticCurveTo(0, -210, -78, -230); c.closePath(); }, f.shawl, 4);
  box(-104, -380, 32, 190, 14, f.saree ? f.col : sk, 4);
  if (f.lamp || f.point) { stroke([[86, -380], [120, -470], [140, -560]], sk, 26); if (f.lamp) at(140, -560, 1.05, () => PROPS.lantern({}, t)); } else box(72, -380, 32, 190, 14, f.saree ? f.col : sk, 4);
  box(-18, -420, 36, 36, 8, sk, 3.4); oval(0, -470, 62, 66, f.white ? '#e9e6ee' : hairc, 4); if (f.bun) oval(0, -500, 30, 24, f.white ? '#dcd8e2' : hairc, 3.4);
  if (f.leaf) at(0, -560, 1.1, () => shape(() => { c.moveTo(-170, 20); c.quadraticCurveTo(-10, -140, 170, -20); c.quadraticCurveTo(20, -20, -170, 20); }, '#5fa64a', 4));
}); };
