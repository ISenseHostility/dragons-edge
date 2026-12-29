// The Dragon's Edge night scene: sky, moon, dragon, sea stacks, huts and a
// longship, drawn into a Pix from vector outlines in each layout's own design
// space. Shapes are rasterised whole-pixel, so the same outlines serve the
// banner, the icon and the main menu at their own pixel sizes.

const C = {
  ink: '#060e1a', sil: '#081420', sil2: '#0d1d30', sil3: '#132a42', rimc: '#24425f',
  navy: '#0c1b33', navy2: '#112645', blue: '#173457', blue2: '#1e4566', teal: '#2a5470',
  gold: '#f3b867', gold2: '#c98a3e', gold3: '#8a5d2e', cream: '#fff3d6', sand: '#f6dcae',
  moon: '#fff6dc', moon2: '#f7e5b6', moon3: '#ebcf96', crater: '#dcbc82',
  lamp: '#ffcf6b', eye: '#8dffb0', star: '#dfe8f4', starDim: '#7f96b4',
};

const SKY = [
  [0, '#081326'], [0.2, '#0b1a31'], [0.38, '#0f223e'], [0.53, '#132b4b'], [0.65, '#183558'],
  [0.75, '#1f4062'], [0.82, '#2d4a68'], [0.87, '#4e5168'], [0.91, '#8a5c5c'], [0.945, '#c4734c'],
  [0.975, '#e3945a'], [1, '#f3b867'],
];

const SEA = [
  [0, '#f3c27c'], [0.05, '#d98a52'], [0.12, '#2f6078'], [0.35, '#245168'], [0.58, '#1a4057'],
  [0.8, '#122f44'], [1, '#0c2133'],
];

// Fill a vertical run of colour stops between rows y0 and y1, dithering
// `blend` rows across each boundary.
function stops(P, x, y0, w, y1, list, blend = 2) {
  const h = y1 - y0;
  const rows = list.map(([t]) => Math.round(y0 + t * h));
  for (let k = 0; k < list.length; k++) {
    const a = rows[k], b = k + 1 < list.length ? rows[k + 1] : y1;
    if (b > a) P.rect(x, a, w, b - a, list[k][1]);
  }
  for (let k = 1; k < list.length; k++) {
    const b = rows[k];
    if (b - rows[k - 1] < 2) continue;
    for (let r = 0; r < blend; r++)
      P.dither(x, b + r, w, 1, list[k - 1][1], Math.round(12 * (blend - r) / (blend + 0.5)));
  }
}

const DRAGON = {
  far: 'M238 190 L262 112 L332 78 Q316 112 322 134 Q296 136 292 160 Q272 162 262 186 Z',
  body: 'M70 236 Q112 212 150 208 Q196 200 232 186 Q256 176 270 162 L282 146 L290 158 L301 149 L303 164 Q320 169 328 181 L307 187 Q292 198 278 204 Q258 226 226 234 Q186 244 150 234 Q112 230 70 236 Z' +
    'M70 236 L44 222 L56 238 L40 252 Z' +
    'M192 236 Q198 256 214 258 L209 245 Q216 240 218 232 Z M248 224 Q254 242 268 242 L263 231 Q268 224 268 214 Z',
  wing: 'M228 196 L196 96 L104 58 Q132 100 120 128 Q156 126 156 158 Q188 158 196 200 Z',
  eye: [300, 170],
};

// A wing part-way through a beat: `up` is 1 with the wing raised, as the
// outlines above have it, 0 with it level and below 0 under the shoulder, y0.
function beat(d, y0, up) {
  return up === 1 ? d : d.replace(/([\d.]+) ([\d.]+)/g, (_, x, y) => `${x} ${(y0 + (y - y0) * up).toFixed(2)}`);
}

// The dragon of a layout at a moment of a loop, `time` from 0 to 1: it beats
// its wings and climbs a little on each stroke down. At 0 it is as laid out.
// s is the layout's scale, so that it moves by whole pixels.
function flying(d, time, s, beats = 1) {
  const a = 2 * Math.PI * beats * time;
  return { ...d, ty: d.ty - Math.round(1.4 * Math.sin(a)) / s, up: 1 - 0.8 * (1 - Math.cos(a)) };
}

// Draw the dragon: k and (tx, ty) place it in design space, s maps design
// space to pixels, o.up is where its wings are (see beat).
function dragon(P, s, k, tx, ty, o = {}) {
  const S = s * k, X = s * tx, Y = s * ty;
  const up = o.up ?? 1;
  const far = P.mask(beat(DRAGON.far, 188, up), S, X, Y);
  P.paint(far, o.farCol || C.sil3);
  const body = P.mask(DRAGON.body + beat(DRAGON.wing, 198, up), S, X, Y);
  P.paint(body, o.col || C.sil);
  if (o.rim) { P.rim(body, o.rim, 0, -1); P.rim(body, o.rim, -1, 0); }
  if (o.rimFar) P.rim(far, o.rimFar, 0, -1);
  const ex = Math.floor(DRAGON.eye[0] * S + X), ey = Math.floor(DRAGON.eye[1] * S + Y);
  P.px(ex, ey, C.eye);
  if (o.bigEye) P.px(ex - 1, ey, C.eye);
  return body;
}

function moon(P, cx, cy, r, craters = [], g = 1) {
  P.glow(cx, cy, r, r * (1 + 0.45 * g), '#203d5c', 5);
  P.glow(cx, cy, r, r * (1 + 0.22 * g), '#2d4c6a', 8);
  P.glow(cx, cy, r, r + Math.max(1, r * 0.06), '#41607a', 16);
  P.disc(cx, cy, r + 0.6, '#c9b083');
  P.disc(cx, cy, r, C.moon2);
  P.disc(cx - r * 0.18, cy - r * 0.2, r * 0.78, C.moon);
  // a crescent of shade on the lower right
  const m = P.mask(`M${cx} ${cy}m${-r} 0a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0z`);
  const inner = P.mask(`M${cx - r * 0.12} ${cy - r * 0.12}m${-r * 0.96} 0a${r * 0.96} ${r * 0.96} 0 1 0 ${r * 1.92} 0a${r * 0.96} ${r * 0.96} 0 1 0 ${-r * 1.92} 0z`);
  for (let i = 0; i < m.m.length; i++) m.m[i] = m.m[i] && !inner.m[i] ? 1 : 0;
  P.paint(m, C.moon3);
  for (const [x, y, cr] of craters) {
    P.disc(x, y, cr, C.crater);
    P.disc(x - cr * 0.25, y - cr * 0.25, cr * 0.7, C.moon3);
  }
}

// `time` runs from 0 to 1 over a loop, in which each star dims once.
function stars(P, seed, n, box, avoid = [], time = 0) {
  const r = rng(seed);
  const [x0, y0, x1, y1] = box;
  let placed = 0, tries = 0;
  while (placed < n && tries++ < n * 40) {
    const x = Math.floor(x0 + r() * (x1 - x0)), y = Math.floor(y0 + r() * (y1 - y0));
    // avoid holds circles [x, y, r] and rectangles [x0, y0, x1, y1]
    if (avoid.some(a => a.length === 3
      ? Math.hypot(x - a[0], y - a[1]) < a[2]
      : x >= a[0] && y >= a[1] && x < a[2] && y < a[3])) continue;
    const kind = r();
    if (time && (time + placed * 0.29) % 1 < 0.15) {
      if (kind < 0.55) P.px(x, y, C.starDim);
    } else if (kind < 0.12) P.sparkle(x, y, 1, C.starDim, '#ffffff');
    else if (kind < 0.55) P.px(x, y, C.star);
    else P.px(x, y, C.starDim);
    placed++;
  }
}

// Moonlight on the water: broken horizontal streaks under the moon, which
// sway with the waves over a loop of `time` from 0 to 1.
function reflection(P, cx, y0, y1, half, seed, time = 0) {
  const r = rng(seed);
  for (let y = y0 + 1, k = 0; y < y1; y += 2, k++) {
    const t = (y - y0) / (y1 - y0);
    const w = Math.max(1, Math.round(half * (1 - t * 0.55) * (0.6 + r() * 0.5)));
    const wave = t => Math.sin(2 * Math.PI * (t + k * 0.23));
    const off = Math.round((r() - 0.5) * half * 0.5) + Math.round(1.3 * (wave(time) - wave(0)));
    const col = k % 3 === 0 ? '#f7dca4' : '#d9b27e';
    P.rect(Math.round(cx - w + off), y, w * 2, 1, col);
    if (w > 3 && r() < 0.6) P.rect(Math.round(cx - w + off + w - 1), y, 2, 1, t > 0.5 ? '#245168' : '#2f6078');
  }
}

// A layout: design-space shapes plus where the sky, sea and moon sit. L.time is
// the moment of the loop in a picture that moves, from 0 to 1.
function scene(P, L) {
  const time = L.time || 0;
  const s = L.s;
  const hz = Math.round(L.horizon * s);
  stops(P, 0, 0, P.w, hz, SKY, L.blend || 2);
  stops(P, 0, hz, P.w, P.h, SEA, 1);
  if (L.stars) stars(P, L.seed || 7, L.stars, [0, 0, P.w, Math.round(hz * 0.72)],
    [[L.moon.x * s, L.moon.y * s, L.moon.r * s * 1.9], ...(L.starAvoid || [])], time);
  if (L.preDraw) L.preDraw(P, s);
  moon(P, L.moon.x * s, L.moon.y * s, L.moon.r * s, (L.moon.craters || []).map(([x, y, r]) => [x * s, y * s, r * s]), L.moon.glow ?? 1);
  reflection(P, L.moon.x * s, hz, P.h, L.moon.r * s * 0.55, (L.seed || 7) + 3, time);
  for (const [d, col] of L.far || []) P.shape(d, col, s);
  if (L.ship) ship(P, s, L.ship, time);
  for (const [d, col, rimCol] of L.near || []) {
    const m = P.shape(d, col, s);
    if (rimCol) P.rim(m, rimCol, 0, -1);
  }
  // lamps flicker, each in its own time
  const lamp = i => (Math.sin(6 * Math.PI * time + i * 2.4) - Math.sin(i * 2.4) > 0.7 ? C.gold2 : C.lamp);
  (L.windows || []).forEach(([x, y, w, h], i) =>
    P.rect(Math.round(x * s), Math.round(y * s), Math.max(1, Math.round(w * s)), Math.max(1, Math.round(h * s)), lamp(i)));
  (L.lights || []).forEach(([x, y], i) => P.px(Math.round(x * s), Math.round(y * s), lamp(i + 2)));
  const d = L.dragon;
  dragon(P, s, d.k, d.tx, d.ty, { rim: d.rim, rimFar: d.rimFar, farCol: d.farCol, bigEye: d.bigEye, up: d.up });
  if (L.postDraw) L.postDraw(P, s);
}

// The longship rides the waves and its flag flaps in a picture that moves.
function ship(P, s, o, time = 0) {
  const k = o.k || 1, X = o.x, Y = o.y + Math.round(0.8 * Math.sin(4 * Math.PI * time)) / s;
  P.shape(o.hull, C.sil, s * k, s * X, s * Y);
  const mx = Math.round((X + o.mast[0] * k) * s), top = Math.round((Y + o.mast[1] * k) * s), bot = Math.round((Y + o.mast[2] * k) * s);
  P.rect(mx, top, Math.max(1, Math.round(o.mastW * k * s)), bot - top, C.sil);
  P.shape(o.flag, C.sil, s * k, s * X, s * Y - Math.round(0.9 * Math.sin(12 * Math.PI * time)));
}

// A dragon far away over the strip of evening in a header: it leaves its rock
// on the right, crosses the moon and is gone over the top of the picture.
// `time` runs from 0 to 1. It is out of sight at both ends, as long as the rock
// is drawn over it.
function visitor(P, W, time) {
  if (!time) return;
  const flip = d => d.replace(/([\d.]+) ([\d.]+)/g, (_, x, y) => `${370 - x} ${y}`); // facing left
  const x = Math.round(W - 14 - 150 * time), y = Math.round(16 - 6 * Math.sin(1.4 * Math.PI * time) - 24 * time ** 3);
  const up = Math.cos(12 * Math.PI * time), s = 0.055;
  const wings = flip(beat(DRAGON.wing, 198, up) + beat(DRAGON.far, 188, up));
  P.paint(P.mask(flip(DRAGON.body) + wings, s, x - 185 * s, y - 200 * s), C.sil);
}
