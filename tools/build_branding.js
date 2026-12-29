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

const jobs = [
  ['branding/banner.png', 'banner', {
    t: "Dragon's Edge", s1: 'Befriend dragons. Chart the wild.', s2: 'Build a home.',
    chips: [`MC ${V.minecraft}`, 'NEOFORGE', `${V.mods} MODS`, `${V.quests} QUESTS`],
  }],
  ['branding/banner-mods.png', 'banner', {
    t: 'The Mod List', s1: 'Every mod in the pack,', s2: 'and what it is there for.',
    chips: [`${V.mods} MODS`, `MC ${V.minecraft}`, 'NEOFORGE'],
  }],
  ['branding/banner-server.png', 'banner', {
    t: 'Server Guide', s1: 'Bring your friends', s2: 'to the edge of the world.',
    chips: [`JAVA ${V.java}`, `NEOFORGE ${V.neoforge}`, V.memory.toUpperCase()],
  }],
  ...['dragons', 'explore', 'village', 'food', 'quests', 'more', 'start', 'credits']
    .map((k, i) => [`branding/header-${i + 1}-${k}.png`, 'header', { k }]),
  ...['dragons', 'world', 'travel', 'village', 'food', 'gear', 'quests', 'together', 'looks', 'packs', 'qol', 'perf', 'libs']
    .map(k => [`branding/mods/${k}.png`, 'header', { k: 'm-' + k }]),
  ...['setup', 'dh', 'teams', 'left'].map(k => [`branding/server/${k}.png`, 'header', { k: 's-' + k }]),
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

// PNG frames as one looping GIF, with the exact colours of the art. Pixels
// that stay the same are left out, which keeps the file small.
function gif(shots, delay) {
  const frames = shots.map(shot => PNG.sync.read(shot));
  const { width, height } = frames[0];
  const colors = new Map(); // entry 0 of the palette is see-through
  const indexed = frames.map(({ data }) => Array.from({ length: width * height }, (_, p) => {
    if (data[p * 4 + 3] < 128) return 0;
    const rgb = data.readUIntBE(p * 4, 3);
    if (!colors.has(rgb)) colors.set(rgb, colors.size + 1);
    return colors.get(rgb);
  }));
  if (colors.size > 255) throw new Error(`a GIF holds 255 colours, not ${colors.size}`);
  const palette = [[0, 0, 0], ...[...colors.keys()].map(rgb => [rgb >> 16, (rgb >> 8) & 255, rgb & 255])];
  const encoder = GIFEncoder();
  indexed.forEach((frame, number) => {
    const changed = Uint8Array.from(frame, (color, p) => (number && color === indexed[number - 1][p] ? 0 : color));
    encoder.writeFrame(changed, width, height, { palette: number ? undefined : palette, delay, transparent: true, transparentIndex: 0, dispose: 1, repeat: 0 });
  });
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
