// Layouts for every image in branding/. Each returns { pix, scale } where pix
// is drawn at its pixel-art size and scale is the whole-number factor it is
// saved at. tools/build_branding.js calls render() for each file.

// ---- shared pieces -------------------------------------------------------

const BANNER = {
  horizon: 212,
  moon: { x: 610, y: 106, r: 82, craters: [[572, 84, 8], [640, 138, 11], [626, 62, 5], [566, 132, 6], [672, 96, 4]] },
  dragon: { k: 0.82, tx: 466, ty: -10, rim: '#2c4d6e', rimFar: '#2a4a68', farCol: '#11263d' },
  far: [['M0 260v-58l46-12 40 9 52-15 40 10 58-6 44 14 50 14 40 44z', '#0e2136'], ['M376 260l20-30 24 4 30-14 40 18 30 22z', '#0e2136']],
  near: [
    ['M0 260v-38l30-8 26 5 40-10 34 8 50-6 44 10 60-4 46 12 40 31z', '#081420'],
    ['M440 260l8-34 8-7 8 7 9 34z', '#081420', '#1a3450'],
    ['M800 260V134l-6-4-8 10h-34l-6 10-5 26-12 5-8 30-17 8-12 22-16 19z', '#081420', '#1a3450'],
    ['M752 142v-12l12-15 12 15v12z', '#081420', '#1a3450'],
  ],
  windows: [[761, 130, 5, 8]],
  lights: [[724, 196], [700, 230]],
  ship: {
    x: 160, y: 0, k: 1,
    hull: 'M330 236q30 12 74 0l10-16-6 2q-40 12-74 0l-8-4z', mast: [365, 186, 232], mastW: 4,
    flag: 'M369 190l22 11-22 11z',
  },
  stars: 46, seed: 11,
};

const ICON_COLORS = {
  o: '#081420', g: '#f3b867', G: '#c98a3e', h: '#fff3d6', H: '#e6c48c',
  w: '#b07a45', d: '#7a4a2a', D: '#4e2f1c', s: '#a9b4c0', S: '#6b7785', l: '#dde5ee',
  b: '#3f7ca8', B: '#7fb5d8', t: '#2a5d75', r: '#d0524a', R: '#8e2f33',
  e: '#79c35a', E: '#3e8a3e', y: '#ffd76b', f: '#f08a3a', F: '#b8582a',
  p: '#f4e4c1', P: '#d4bb8a', k: '#3a2c2a', m: '#8dffb0', n: '#1d3557', N: '#0c1b33',
  v: '#a58be0', V: '#6a52a8', c: '#e89aa8', K: '#1b2433',
};

// Chip: a small boxed label in Silkscreen, as under a banner title.
function chip(P, str, x, y, o = {}) {
  const w = textWidth(str, 'silk') + 8;
  P.rect(x + 1, y + 1, w - 2, 9, o.fill || '#0c1b33');
  P.frame(x, y, w, 11, o.border || '#c98a3e');
  P.rect(x + 1, y + 11, w - 2, 1, '#060e1a');
  text(P, str, x + 4, y + 3, { font: 'silk', fill: o.color || '#fff3d6' });
  return w;
}

// ---- banners -------------------------------------------------------------

function banner(p) {
  const time = (p.frame || 0) / (p.frames || 1), s = p.fine ? 0.5 : 0.25;
  const L = { ...BANNER, s, time, dragon: flying(BANNER.dragon, time, s, 2) };
  const P = new Pix(400, 130);
  if (p.fine) scene(P, { ...L, stars: 70 });
  else {
    const Q = new Pix(200, 65);
    scene(Q, L);
    P.stamp(Q, 0, 0, 2);
  }
  const x0 = 22;
  text(P, p.t, x0, 24, {
    font: 'jersey', scale: 2, fill: '#fff3d6', fill2: '#f7d89e', split: 12,
    outline: '#060e1a', outlineSize: 2, shadow: '#060e1a', shadowY: 3,
  });
  text(P, p.s1, x0, 60, { font: 'jersey', fill: '#fff3d6', outline: '#060e1a', outlineSize: 1, shadow: '#060e1a', shadowY: 1 });
  text(P, p.s2, x0, 74, { font: 'jersey', fill: '#f3b867', outline: '#060e1a', outlineSize: 1, shadow: '#060e1a', shadowY: 1 });
  let x = x0;
  for (const c of p.chips) x += chip(P, c, x, 94) + 4;
  P.frame(0, 0, 400, 130, '#060e1a', ['#c98a3e', '#060e1a']);
  return { pix: P, scale: 4 };
}

// ---- section headers -----------------------------------------------------

const HEADERS = {
  dragons: ['Befriend Dragons', 'dragon'],
  explore: ['Explore', 'compass'],
  village: ['Build a Village', 'house'],
  food: ['Farm, Fish & Feast', 'fish'],
  quests: ['Guided by Quests', 'book'],
  more: ['Also in the Pack', 'chest'],
  start: ['Getting Started', 'ship'],
  credits: ['Credits', 'heart'],
  'm-dragons': ['Dragons & Wildlife', 'dragon'],
  'm-world': ['World & Structures', 'compass'],
  'm-travel': ['Maps & Travel', 'map'],
  'm-village': ['Village & Building', 'house'],
  'm-food': ['Farm, Fish & Feast', 'fish'],
  'm-gear': ['Gear & Combat', 'shield'],
  'm-quests': ['Quests & Guidance', 'book'],
  'm-together': ['Playing Together', 'people'],
  'm-looks': ['Looks & Sound', 'sparkle'],
  'm-packs': ['Resource Packs & Shaders', 'palette'],
  'm-qol': ['Quality of Life', 'backpack'],
  'm-perf': ['Performance & Fixes', 'bolt'],
  'm-libs': ['Libraries', 'books'],
  's-setup': ['Setting Up', 'server'],
  's-dh': ['Distant Horizons', 'mountains'],
  's-teams': ['Teams, Claims & Colonies', 'people'],
  's-left': ['Client-only Mods', 'monitor'],
};

function header(p) {
  const time = (p.frame || 0) / (p.frames || 1);
  const [title, iconKey] = HEADERS[p.k];
  const W = 400, H = 34;
  const P = new Pix(W, H);
  stops(P, 0, 0, W, H, [[0, '#0a1730'], [0.3, '#0d1c36'], [0.62, '#10223f'], [0.85, '#132849']], 2);
  stars(P, p.k.length * 31 + 5, 24, [150, 3, W - 20, 21], [[W - 52, 13, 15]], time);
  // a strip of the banner's evening on the right: sunset, sea, a sea stack with a hut
  const R = new Pix(W, H), hz = 25, x0 = 236;
  stops(R, 0, 13, W, hz, [[0, '#132849'], [0.25, '#1f4062'], [0.45, '#3a4a64'], [0.62, '#6e5563'], [0.76, '#b0674f'], [0.9, '#e3945a']], 1);
  stops(R, 0, hz, W, H, [[0, '#f3c27c'], [0.12, '#2f6078'], [0.45, '#1f4b63'], [0.8, '#163a50']], 1);
  reflection(R, W - 52, hz, H - 2, 5, 3, time);
  const rock = Q => {
    Q.shape('M400 34V16l-3-3-4 4h-8l-2 4-2 6-5 3-4 4z', '#081420');
    Q.shape('M384 17v-4l4-5 4 5v4z', '#081420');
    Q.px(387, 13, '#ffcf6b');
  };
  rock(R);
  R.shape('M300 34l2-6 2-2 2 2 2 6z', '#0b1a2c');
  for (let x = 0; x < W; x++) {
    const t = Math.max(0, Math.min(1, (x - x0) / 40));
    if (t <= 0) R.x.clearRect(x, 0, 1, H);
    else if (t < 1) for (let y = 0; y < H; y++) if (BAYER[(y & 3) * 4 + (x & 3)] >= t * 16) R.x.clearRect(x, y, 1, 1);
  }
  R.x.clearRect(0, 0, W, 13);
  P.stamp(R);
  moon(P, W - 52, 12, 7.5, [[W - 55, 10, 1.3], [W - 49, 15, 1.6]]);
  if (time) {
    visitor(P, W, time);
    // the rock once more, in front of it
    const Q = new Pix(W, H);
    rock(Q);
    Q.clear(0, 0, W, 13);
    P.stamp(Q);
  }
  // icon and title
  P.stamp(icon(iconKey, time), 8, 9);
  text(P, title, 31, 12, { font: 'jersey', fill: '#fff3d6', fill2: '#f6dcae', split: 6, outline: '#060e1a', shadow: '#060e1a', shadowY: 1 });
  P.frame(0, 0, W, H, '#060e1a', ['#c98a3e', '#060e1a']);
  return { pix: P, scale: 4 };
}

// ---- render entry point ---------------------------------------------------

function render(kind, params) {
  const fn = { banner, header, badge, icon16, packIcon, menuBg, logo, button, preview, sheet }[kind];
  const { pix, scale, type, quality } = fn(params || {});
  const c = pix.scaled(scale);
  return { url: c.toDataURL(type || 'image/png', quality || 0.95), w: c.width, h: c.height };
}

function icon16(p) { return { pix: icon(p.k), scale: p.scale || 8 }; }

// Every icon at 8x, for checking them by eye.
function sheet() {
  const keys = Object.keys(ICONS);
  const cols = 8, P = new Pix(cols * 20 + 4, Math.ceil(keys.length / cols) * 20 + 4);
  P.rect(0, 0, P.w, P.h, '#10223f');
  keys.forEach((k, n) => P.stamp(icon(k), 4 + (n % cols) * 20, 4 + Math.floor(n / cols) * 20));
  return { pix: P, scale: 6 };
}
// ---- badges ---------------------------------------------------------------

// A two-line badge: icon, a small caption, and the value under it.
function badge(p) {
  const tw = Math.max(textWidth(p.cap, 'silk'), textWidth(p.val, 'jersey'));
  const W = 3 + 16 + 4 + tw + 6, H = 25;
  const P = new Pix(W, H);
  P.rect(1, 1, W - 2, H - 3, '#13294a');
  P.rect(2, 1, W - 4, 1, '#1f3d63');
  P.rect(2, H - 4, W - 4, 1, '#0c1b33');
  P.frame(0, 0, W, H - 1, '#060e1a');
  P.rect(1, H - 1, W - 2, 1, '#060e1a');
  // icon well
  P.rect(3, 3, 18, 18, '#0c1b33');
  P.stamp(icon(p.icon), 4, 4);
  const x = 3 + 16 + 5;
  text(P, p.cap, x, 4, { font: 'silk', fill: '#f3b867' });
  text(P, p.val, x, 11, { font: 'jersey', fill: '#fff3d6', fill2: '#f6dcae', split: 6, shadow: '#060e1a', shadowY: 1 });
  return { pix: P, scale: 4 };
}

// ---- pack icon -----------------------------------------------------------

const ICON_SCENE = {
  horizon: 296,
  moon: { x: 200, y: 168, r: 104, glow: 0.5, craters: [[156, 128, 14], [236, 214, 18], [214, 108, 8], [150, 214, 9]] },
  dragon: { k: 1, tx: 0, ty: -4, rim: '#2c4d6e', rimFar: '#2a4a68', farCol: '#11263d', bigEye: false },
  far: [],
  near: [
    ['M118 400l10-58 8-10 10 6 8 62z', '#0b1a2c'],
    ['M268 400l8-44 9-8 8 8 9 44z', '#0b1a2c'],
    ['M0 400V250l14-10 10-34 16-8 12 20 6 40 18 10 10 30 22 8 12 30 20 64z', '#081420', '#1a3450'],
    ['M400 400V232l-12-22-16-6-12 16-8 44-14 6-10 36-20 10-14 30-22 54z', '#081420', '#1a3450'],
    ['M26 208l14-18 14 18v10H26z', '#081420', '#1a3450'],
    ['M350 214l14-18 14 18v12h-28z', '#081420', '#1a3450'],
  ],
  windows: [[37, 204, 7, 8], [361, 210, 7, 8]],
  lights: [[85, 290], [318, 292]],
  stars: 14, seed: 5,
};

// Frame p.frame of p.frames for the GIF; the first one is the still icon.
function packIcon(p) {
  const N = p.n || 80, s = N / 400;
  const time = (p.frame || 0) / (p.frames || 1);
  const P = new Pix(N, N);
  scene(P, { ...ICON_SCENE, s, time, dragon: flying(ICON_SCENE.dragon, time, s) });
  P.frame(0, 0, N, N, '#060e1a', ['#c98a3e']);
  return { pix: P, scale: p.scale || 10, type: p.type, quality: p.quality };
}

// ---- main menu --------------------------------------------------------------

const MENU = {
  horizon: 452,
  moon: { x: 690, y: 220, r: 132, craters: [[650, 180, 20], [735, 262, 26], [700, 138, 9], [630, 272, 12], [760, 170, 7]] },
  dragon: { k: 1.32, tx: 505, ty: 0, rim: '#2c4d6e', rimFar: '#2a4a68', farCol: '#11263d', bigEye: true },
  far: [['M0 452l50-26 40 10 60-34 50 22 70-12 60 30 70 10z', '#0f2238'], ['M380 452l40-16 50 6 60-14 40 24z', '#10253b']],
  near: [
    ['M0 540v-104l40-14 34 8 52-16 44 12 66-10 58 16 78-8 60 20 66 56z', '#081420', '#152c45'],
    ['M500 540l10-62 12-12 12 12 14 62z', '#0b1a2c', '#1a3450'],
    ['M560 540l6-34 8-6 8 8 8 32z', '#0b1a2c'],
    ['M960 540V292l-12-14-16-4-12 10-8 38h-38l-6 18-4 44h-40l-8 20-8 36-20 16-14 34-26 22-28 28z', '#081420', '#1a3450'],
    ['M876 306l16-20 16 20v17h-32z', '#081420', '#1a3450'],
    ['M830 372l13-16 13 16v13h-26z', '#081420', '#1a3450'],
  ],
  windows: [[888, 305, 8, 10], [840, 370, 6, 8]],
  lights: [[934, 420], [790, 470], [764, 500]],
  ship: {
    x: 606, y: 484, k: 1.25,
    hull: 'M0 18q38 16 96 0l14-22-8 3q-52 16-96 0l-10-5z', mast: [46, -40, 12], mastW: 3,
    flag: 'M51-36l26 14-26 14z',
  },
  stars: 120, seed: 21,
};

function menuScene() {
  const P = new Pix(480, 270);
  scene(P, { ...MENU, s: 0.5 });
  // shade the left side, where the logo and buttons sit
  for (let x = 0; x < 230; x++) {
    const t = 1 - x / 230;
    P.dither(x, 0, 1, 270, '#060e1a', Math.round(t * t * 11));
  }
  return P;
}

function menuBg() { return { pix: menuScene(), scale: 16, type: 'image/jpeg', quality: 0.95 }; }

function logoPix(p) {
  const sub = p.sub || 'Befriend dragons. Chart the wild. Build a home.';
  const tw = textWidth(p.t || "Dragon's Edge", 'jersey', 2), sw = textWidth(sub, 'tiny');
  // FancyMenu shows the logo at 190 x 46 GUI pixels (see the title screen layout)
  const W = 190, H = 46;
  if (tw + 6 > W || sw + 4 > W) throw new Error(`logo text is wider than ${W} pixels`);
  const P = new Pix(W, H);
  text(P, p.t || "Dragon's Edge", 2, 3, {
    font: 'jersey', scale: 2, fill: '#fff3d6', fill2: '#f7d89e', split: 12,
    outline: '#060e1a', outlineSize: 2, shadow: '#060e1a', shadowY: 3,
  });
  P.rect(3, 33, 70, 1, '#f3b867');
  P.dither(73, 33, 40, 1, '#f3b867', 8);
  P.rect(3, 34, 112, 1, '#060e1a');
  text(P, sub, 2, 38, { font: 'tiny', fill: '#f6dcae', outline: '#060e1a', outlineSize: 1, square: false });
  return P;
}

function logo(p) { return { pix: logoPix(p), scale: 8 }; }

function buttonPix(kind) {
  const hover = kind.endsWith('hover'), square = kind.startsWith('square');
  const W = square ? 20 : 160, H = 20;
  const P = new Pix(W, H);
  if (hover) {
    P.rect(1, 1, W - 2, H - 2, '#2a3f5e');
    if (!square) { for (let x = 1; x < W - 1; x++) P.dither(x, 1, 1, H - 2, '#6a4e3e', Math.round(((x - 1) / (W - 2)) * 12)); }
    P.rect(2, 2, W - 4, 1, '#4d6585');
    P.rect(2, H - 3, W - 4, 1, '#1a2d48');
    P.frame(0, 0, W, H, '#060e1a', ['#f3b867']);
    if (!square) P.rect(2, 2, 2, H - 4, '#f3b867');
  } else {
    P.rect(1, 1, W - 2, H - 2, '#10233f');
    P.rect(2, 2, W - 4, 1, '#1e3a5e');
    P.rect(2, H - 3, W - 4, 1, '#0a1830');
    P.frame(0, 0, W, H, '#060e1a', ['#9a7442']);
  }
  return P;
}

function button(p) { return { pix: buttonPix(p.k), scale: 4 }; }

// The title screen as the game draws it at a GUI scale where one art pixel
// is one GUI pixel. Positions follow the FancyMenu layout.
function preview(p) {
  const P = menuScene();
  const mid = 135;
  const L = logoPix(p);
  P.stamp(L, p.logoX, mid + p.logoY);
  const labels = ['Singleplayer', 'Multiplayer', 'Mods', 'Options...', 'Quit Game'];
  labels.forEach((lab, k) => {
    const y = mid - 40 + k * 24, hover = k === 1;
    P.stamp(buttonPix(hover ? 'hover' : 'normal'), 24, y);
    text(P, lab, 24 + 80, y + 6, { font: 'mono', fill: hover ? '#ffd58f' : '#fff3d6', shadow: hover ? '#3f3524' : '#3f3c35', shadowX: 1, shadowY: 1, align: 'center' });
  });
  P.stamp(buttonPix('square'), 24, mid + 80);
  P.sprite(['..#.#..', '.#####.', '##...##', '.#...#.', '##...##', '.#####.', '..#.#..'], { '#': '#fff3d6' }, 30, mid + 86);
  text(P, p.version, 52, mid + 86, { font: 'mono', fill: '#ffd58f', shadow: '#3f3524', shadowX: 1, shadowY: 1 });
  text(P, 'Minecraft ' + p.mc, 2, 270 - 19, { font: 'mono', fill: '#ffffff', shadow: '#3f3f3f', shadowX: 1, shadowY: 1 });
  text(P, 'NeoForge ' + p.neoforge, 2, 270 - 9, { font: 'mono', fill: '#ffffff', shadow: '#3f3f3f', shadowX: 1, shadowY: 1 });
  text(P, 'Copyright Mojang AB. Do not distribute!', 478, 270 - 9, { font: 'mono', fill: '#ffffff', shadow: '#3f3f3f', shadowX: 1, shadowY: 1, align: 'right' });
  return { pix: P, scale: 3 };
}
