// fisher.js - drawings shared by every episode of "jeler poribar"
// PROPS: net (torn, mend 0..1), fishBasket, fish, catch, snag, floatNet   ITEMS: net, maku, tasbih, lamp, fishBasket, paan
const NET_COL = '#8c8370', NET_NEW = '#f4efe2';
function meshIn(clipFn, col, step, w = 2.2, ox = 0) {
  c.save(); for (const f of [].concat(clipFn)) { c.beginPath(); f(); c.clip('evenodd'); } c.strokeStyle = col; c.lineWidth = w; c.beginPath();
  for (let x = -900 + ox; x < 900; x += step) { c.moveTo(x, -200); c.lineTo(x + 300, 120); c.moveTo(x, 120); c.lineTo(x + 300, -200); }
  c.stroke(); c.restore();
}
PROPS.net = (o, t) => {
  const w = o.w || 640, top = -70, bot = 46, hx = o.hx ?? 30, hy = -14, hr = o.hr || 70;
  const outline = () => { c.moveTo(-w / 2 + 70, top); c.lineTo(w / 2 - 70, top); c.lineTo(w / 2, bot); c.lineTo(-w / 2, bot); c.closePath(); };
  const hole = () => { c.moveTo(hx + hr, hy); for (let i = 1; i <= 14; i++) { const a = i / 14 * TAU, r = hr * (0.7 + 0.3 * Math.sin(i * 2.7)); c.lineTo(hx + Math.cos(a) * r * 1.5, hy + Math.sin(a) * r * .55); } c.closePath(); };
  shape(outline, 'rgba(90,80,60,.12)', 0);
  meshIn(() => { outline(); if (o.torn) hole(); }, NET_COL, 24);
  if (o.torn && o.mend > 0) meshIn([hole, () => c.rect(hx - hr * 1.6, -200, hr * 3.2 * o.mend, 400)], NET_NEW, 24, 2.6);
  if (o.torn && o.mend < 1) stroke([[hx - hr * 1.3, hy - 6], [hx - hr * 1.5, hy + 8]], NET_COL, 2);
  stroke([[-w / 2 + 70, top], [w / 2 - 70, top]], '#6d5a44', 4.5);
  for (let i = 0; i < 9; i++) oval(-w / 2 + 70 + (w - 140) * i / 8, top, 11, 7, '#e0a43a', 2.6);
  stroke([[-w / 2, bot], [w / 2, bot]], '#5b5248', 4);
  for (let i = 0; i < 12; i++) oval(-w / 2 + w * i / 11, bot, 6, 6, '#6e6f78', 2);
};
ITEMS.net = (o, t) => { shape(() => { c.moveTo(-40, -30); c.quadraticCurveTo(10, -70, 60, -20); c.quadraticCurveTo(70, 60, 10, 110); c.quadraticCurveTo(-50, 70, -40, -30); }, 'rgba(140,131,112,.55)', 3, '#6d5a44'); meshIn(() => { c.moveTo(-40, -30); c.quadraticCurveTo(10, -70, 60, -20); c.quadraticCurveTo(70, 60, 10, 110); c.quadraticCurveTo(-50, 70, -40, -30); }, '#5e5546', 12, 1.6); for (let i = 0; i < 4; i++) oval(-30 + i * 22, -36 + i * 4, 7, 5, '#e0a43a', 2); };
ITEMS.maku = (o, t) => { c.rotate(-.5); poly([[-8, -46], [8, -46], [10, 20], [0, 34], [-10, 20]], '#c89a5e', 3); oval(0, -30, 4, 8, '#7a5a34', 0); stroke([[0, 34], [26, 60], [40, 58]], NET_NEW, 2.4); };
ITEMS.tasbih = (o, t) => { for (let i = 0; i < 16; i++) { const a = i / 16 * TAU + Math.sin(t * 2) * .2; oval(Math.cos(a) * 18, 20 + Math.sin(a) * 26, 4.6, 4.6, '#6a8f7a', 1.6); } oval(0, 52, 5, 9, '#6a8f7a', 1.6); };
ITEMS.lamp = (o, t) => at(0, 92, .95, () => PROPS.lantern({}, t));
ITEMS.paan = (o, t) => poly([[0, -12], [16, 4], [0, 18], [-16, 4]], '#4f9a4a', 2.4);
const basket = (full) => { if (full) for (let i = 0; i < 7; i++) at(-60 + i * 20, -74 - (i % 2) * 10, .55, () => fishShape(i % 2 ? .4 : -.4)); shape(() => { c.moveTo(-80, -80); c.lineTo(80, -80); c.lineTo(62, 0); c.lineTo(-62, 0); c.closePath(); }, '#c39a5b', 3.4); for (let i = 1; i < 4; i++) stroke([[-80 + i * 2.5, -80 + i * 20], [80 - i * 2.5, -80 + i * 20]], '#9a7440', 2.4); for (let i = -3; i <= 3; i++) stroke([[i * 22, -80], [i * 17, 0]], '#9a7440', 2); oval(0, -80, 82, 10, null, 4, '#9a7440'); };
function fishShape(rot = 0, col = '#c9d3dc') { c.save(); c.rotate(rot); shape(() => { c.moveTo(-60, 0); c.quadraticCurveTo(-10, -30, 40, -4); c.lineTo(62, -22); c.lineTo(58, 0); c.lineTo(62, 22); c.lineTo(40, 4); c.quadraticCurveTo(-10, 30, -60, 0); }, col, 3); oval(-42, -4, 4, 4, '#2c2633', 0); curve(-30, -14, -24, 0, -30, 14, dark(col, .25), 2); stroke([[-14, -3], [26, -3]], light(col, .6), 3); c.restore(); }
PROPS.fishBasket = (o, t) => basket(o.full !== false);
ITEMS.fishBasket = (o, t) => at(0, 120, .9, () => basket(true));
PROPS.fish = (o, t) => { const j = o.jump ? Math.abs(Math.sin(t * 5 + (o.k || 0))) * 40 : 0; at(0, -30 - j, o.s2 || 1, () => fishShape((o.rot || 0) + (o.jump ? Math.sin(t * 9 + (o.k || 0)) * .3 : 0))); };
PROPS.catch = (o, t) => { shape(() => { c.moveTo(-150, -40); c.quadraticCurveTo(0, -150, 150, -40); c.quadraticCurveTo(120, 70, 0, 80); c.quadraticCurveTo(-120, 70, -150, -40); }, 'rgba(140,131,112,.35)', 3, '#6d5a44'); for (let i = 0; i < 14; i++) at(-110 + (i % 5) * 55, -50 + Math.floor(i / 5) * 40 + Math.sin(t * 8 + i) * 4, .7, () => fishShape(Math.sin(t * 6 + i * 1.7) * .4)); meshIn(() => { c.moveTo(-150, -40); c.quadraticCurveTo(0, -150, 150, -40); c.quadraticCurveTo(120, 70, 0, 80); c.quadraticCurveTo(-120, 70, -150, -40); }, '#5e5546', 18, 1.8); };
PROPS.snag = (o, t) => { stroke([[0, 20], [-20, -160], [-60, -230]], '#5b4636', 16); stroke([[-18, -150], [40, -210]], '#5b4636', 10); stroke([[-40, -200], [-90, -200]], '#5b4636', 7); };
PROPS.floatNet = (o, t) => { const b = Math.sin(t * 2) * 8; at(0, b, 1, () => { shape(() => { c.moveTo(-160, 0); c.quadraticCurveTo(0, -40, 160, 0); c.quadraticCurveTo(0, 30, -160, 0); }, 'rgba(140,131,112,.5)', 3, '#6d5a44'); for (let i = 0; i < 6; i++) oval(-130 + i * 52, -8, 10, 6, '#e0a43a', 2); }); };
// mid-river: water to the horizon, far bank, the boat is placed as a prop with front: true over the people
SETS.midRiver = (v, q, t) => { sky(v, q, t); c.fillStyle = q.time === 'night' ? '#2c3f66' : '#7a9f6a'; c.fillRect(v.l, -720, v.r - v.l, 30); hills(v, q.time === 'night' ? '#2f4a45' : '#86b48c', -700, 60); const w = q.time === 'night' ? '#34508a' : q.time === 'evening' ? '#e3a37b' : '#6fb9d6'; c.fillStyle = w; c.fillRect(v.l, -690, v.r - v.l, v.b + 690); const sc = q.scroll || 0; for (let r = 0; r < 14; r++) { const y = -660 + r * r * 9, sp = 120 + r * 30; for (let x = v.l - sp + ((t * (30 + sc * .3) + r * 37) % sp); x < v.r + sp; x += sp) stroke([[x, y], [x + 30 + r * 6, y]], 'rgba(255,255,255,.45)', 2 + r * .3); } };
