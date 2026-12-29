#!/usr/bin/env node
/*
Render the pack's pixel art from branding/src/ into the files it is used as.

    node tools/build_branding.js              render everything
    node tools/build_branding.js badges menu  only outputs whose path contains a word given
    node tools/build_branding.js --to DIR     write under DIR instead of the repository

The drawing is in branding/src/ (pixel.js, scene.js, icons.js, art.js), opened
in a headless Chromium through Playwright, so it needs Node and Playwright
(npm install playwright gifenc pngjs, then npx playwright install chromium).

Numbers on the art (pack version, mod count, quest count, Minecraft and
NeoForge versions) come from manifest.json and the quest files. They are also
written to branding/badges/values.json, which tools/build_modlist.py --check
compares with the manifest, so stale badges show up there. Run this after a
version bump, or after adding or removing mods or quests.
*/
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const args = process.argv.slice(2);
let outRoot = ROOT;
const filters = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--to') outRoot = path.resolve(args[++i]);
  else filters.push(args[i]);
}

let chromium, GIFEncoder, PNG;
try {
  ({ chromium } = require('playwright'));
  ({ GIFEncoder } = require('gifenc'));
  ({ PNG } = require('pngjs'));
} catch (e) {
  console.error('This needs a few packages: npm install playwright gifenc pngjs && npx playwright install chromium');
  process.exit(1);
}

function countQuests() {
  const dir = path.join(ROOT, 'overrides/config/ftbquests/quests/chapters');
  let n = 0;
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.snbt'))) {
    const s = fs.readFileSync(path.join(dir, f), 'utf8');
    const m = s.match(/\n\tquests: \[([\s\S]*?)\n\t\]/);
    if (m) n += (m[1].match(/\n\t\t\{/g) || []).length;
  }
  return n;
}

const manifest = JSON.parse(fs.readFileSync(path.join(ROOT, 'manifest.json'), 'utf8'));
const V = {
  version: manifest.version,
  minecraft: manifest.minecraft.version,
  neoforge: manifest.minecraft.modLoaders.find(l => l.primary).id.replace('neoforge-', ''),
  mods: manifest.files.length,
  quests: countQuests(),
  java: '21',
  memory: `${Math.round((manifest.minecraft.recommendedRam || 8192) / 1024)} GB`,
};

const MENU_ASSETS = 'overrides/config/fancymenu/assets/dragons_edge';
const LOGO = { x: 20, y: -100 };

// A picture that moves is saved twice: the whole loop as a GIF, and its first
// frame as a PNG. The CurseForge pages that are online load the PNGs.
const moving = (out, kind, params) => [
  [`${out}.png`, kind, params],
  [`${out}.gif`, kind, { ...params, frames: 48, delay: 80 }],
];

const jobs = [
  ...moving('branding/banner', 'banner', {
    t: "Dragon's Edge", s1: 'Befriend dragons. Chart the wild.', s2: 'Build a home.',
    chips: [`MC ${V.minecraft}`, 'NEOFORGE', `${V.mods} MODS`, `${V.quests} QUESTS`],
  }),
  ...moving('branding/banner-mods', 'banner', {
    t: 'The Mod List', s1: 'Every mod in the pack,', s2: 'and what it is there for.',
    chips: [`${V.mods} MODS`, `MC ${V.minecraft}`, 'NEOFORGE'],
  }),
  ...moving('branding/banner-server', 'banner', {
    t: 'Server Guide', s1: 'Bring your friends', s2: 'to the edge of the world.',
    chips: [`JAVA ${V.java}`, `NEOFORGE ${V.neoforge}`, V.memory.toUpperCase()],
  }),
  ...['dragons', 'explore', 'village', 'food', 'quests', 'more', 'start', 'credits']
    .flatMap((k, i) => moving(`branding/header-${i + 1}-${k}`, 'header', { k })),
  ...['dragons', 'world', 'travel', 'village', 'food', 'gear', 'quests', 'together', 'looks', 'packs', 'qol', 'perf', 'libs']
    .flatMap(k => moving(`branding/mods/${k}`, 'header', { k: 'm-' + k })),
  ...['setup', 'dh', 'teams', 'left'].flatMap(k => moving(`branding/server/${k}`, 'header', { k: 's-' + k })),
  ['branding/icon.png', 'packIcon', { scale: 10 }],
  ['branding/icon.gif', 'packIcon', { scale: 10, frames: 24, delay: 80 }],
  ['profileImage/touch_400x400.jpeg', 'packIcon', { scale: 5, type: 'image/jpeg', quality: 0.95 }],
  [`${MENU_ASSETS}/background.jpg`, 'menuBg', {}],
  [`${MENU_ASSETS}/logo.png`, 'logo', {}],
  [`${MENU_ASSETS}/button.png`, 'button', { k: 'normal' }],
  [`${MENU_ASSETS}/button_hover.png`, 'button', { k: 'hover' }],
  [`${MENU_ASSETS}/button_square.png`, 'button', { k: 'square' }],
  [`${MENU_ASSETS}/button_square_hover.png`, 'button', { k: 'square_hover' }],
  ['branding/menu/preview.png', 'preview', {
    version: `Dragon's Edge ${V.version}`, mc: V.minecraft, neoforge: V.neoforge, logoX: LOGO.x, logoY: LOGO.y,
  }],
  ['branding/badges/minecraft.png', 'badge', { icon: 'grass', cap: 'MINECRAFT', val: V.minecraft }],
  ['branding/badges/neoforge.png', 'badge', { icon: 'anvil', cap: 'NEOFORGE', val: V.neoforge }],
  ['branding/badges/version.png', 'badge', { icon: 'dragon', cap: 'VERSION', val: V.version }],
  ['branding/badges/curseforge.png', 'badge', { icon: 'download', cap: 'INSTALL ON', val: 'CurseForge' }],
  ['branding/badges/mods.png', 'badge', { icon: 'gear', cap: 'MODS', val: String(V.mods) }],
  ['branding/badges/quests.png', 'badge', { icon: 'book', cap: 'QUESTS', val: String(V.quests) }],
  ['branding/badges/licence.png', 'badge', { icon: 'scroll', cap: 'LICENCE', val: 'MIT' }],
  ['branding/badges/java.png', 'badge', { icon: 'mug', cap: 'JAVA', val: V.java }],
  ['branding/badges/memory.png', 'badge', { icon: 'ram', cap: 'MEMORY', val: V.memory }],
  ['branding/badges/github.png', 'badge', { icon: 'code', cap: 'SOURCE ON', val: 'GitHub' }],
].filter(([out]) => !filters.length || filters.some(f => out.includes(f)));

// PNG frames as one looping GIF. Pixels that stay the same are left out,
// which keeps the file small.
function gif(shots, delay) {
  const frames = shots.map(shot => PNG.sync.read(shot));
  const { width, height } = frames[0], size = width * height;
  const pixels = frames.map(({ data }) => new Uint32Array(data.buffer, data.byteOffset, size)); // each one is 0xAABBGGRR
  const split = color => [color & 255, (color >> 8) & 255, (color >> 16) & 255];
  const seen = new Map();
  for (const frame of pixels) {
    for (let p = 0, from = 0; p < size; from = p) {
      while (++p < size && frame[p] === frame[from]);
      seen.set(frame[from], (seen.get(frame[from]) || 0) + p - from);
    }
  }
  // One palette for the whole loop, or colours would flicker. It holds 255
  // colours, and entry 0 is see-through. With more colours, those that look
  // nearly the same share an entry, the most used ones first.
  const used = [...seen.keys()].filter(color => color >>> 24 > 127).sort((a, b) => seen.get(b) - seen.get(a) || a - b);
  let palette, index;
  for (let apart = 0; !palette || palette.length > 256; apart += 2) {
    palette = [[0, 0, 0]];
    index = new Map();
    for (const color of used) {
      const [r, g, b] = split(color);
      let best = 0, distance = apart * apart;
      for (let i = 1; apart && i < palette.length; i++) {
        const d = (palette[i][0] - r) ** 2 + (palette[i][1] - g) ** 2 + (palette[i][2] - b) ** 2;
        if (d <= distance) { best = i; distance = d; }
      }
      if (!best && palette.push([r, g, b]) > 256) break;
      index.set(color, best || palette.length - 1);
    }
  }
  const encoder = GIFEncoder();
  let shown = null;
  for (const frame of pixels) {
    const full = new Uint8Array(size);
    for (let p = 0, from = 0; p < size; from = p) {
      while (++p < size && frame[p] === frame[from]);
      full.fill(index.get(frame[from]) || 0, from, p);
    }
    const changed = shown ? full.map((color, p) => (color === shown[p] ? 0 : color)) : full;
    encoder.writeFrame(changed, width, height, { palette: shown ? undefined : palette, delay, transparent: true, transparentIndex: 0, dispose: 1, repeat: 0 });
    shown = full;
  }
  encoder.finish();
  return Buffer.from(encoder.bytes());
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'warning' || m.type() === 'error') errors.push(m.text()); });
  await page.goto('file://' + path.join(ROOT, 'branding/src/art.html'));
  await page.evaluate(() => window.ready);
  for (const [out, kind, params] of jobs) {
    // a picture that moves is drawn once for each of its frames
    const shots = [];
    let r;
    for (let frame = 0; frame < (params.frames || 1); frame++) {
      r = await page.evaluate(([k, p]) => render(k, p), [kind, { ...params, frame }]);
      shots.push(Buffer.from(r.url.split(',')[1], 'base64'));
    }
    const file = path.join(outRoot, out);
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, params.frames ? gif(shots, params.delay) : shots[0]);
    console.log(`${out}  ${r.w}x${r.h}`);
  }
  await browser.close();
  if (errors.length) {
    console.error('The art page reported:\n  ' + errors.join('\n  '));
    process.exit(1);
  }
  // only a full run records the numbers, since only then is every image drawn with them
  if (!filters.length) {
    const file = path.join(outRoot, 'branding/badges/values.json');
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, JSON.stringify(V, null, 2) + '\n');
    console.log('branding/badges/values.json');
  }
})();
