// Pixel-art drawing on a small canvas, scaled up at the end with no smoothing.
// Every function draws whole pixels in flat colours: shapes are rasterised and
// thresholded, gradients are colour bands with ordered dithering between them,
// and text comes from pixel fonts drawn at their native size.

const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

// Pixel fonts: size is the CSS size at which one font pixel is one canvas pixel,
// cap the height of a capital letter, desc the depth of descenders.
const FONTS = {
  jersey: { family: 'Jersey10', size: 1400 / 75, cap: 10, desc: 3, spacing: 0 },
  tiny: { family: 'Tiny5', size: 8, cap: 5, desc: 2, spacing: 0 },
  silk: { family: 'Silkscreen', size: 8, cap: 5, desc: 1, spacing: 0 },
  silkb: { family: 'SilkscreenBold', size: 8, cap: 5, desc: 1, spacing: 0 },
  mono: { family: 'Monocraft', size: 9, cap: 7, desc: 2, spacing: 0 },
};

function rng(seed) {
  let s = seed >>> 0 || 1;
  return () => {
    s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0;
    return s / 4294967296;
  };
}

function hex(c) {
  const n = parseInt(c.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

class Pix {
  constructor(w, h) {
    this.w = w; this.h = h;
    this.c = document.createElement('canvas');
    this.c.width = w; this.c.height = h;
    this.x = this.c.getContext('2d', { willReadFrequently: true });
    this.x.imageSmoothingEnabled = false;
  }

  px(x, y, col) {
    if (x < 0 || y < 0 || x >= this.w || y >= this.h) return;
    this.x.fillStyle = col; this.x.fillRect(x | 0, y | 0, 1, 1);
  }

  rect(x, y, w, h, col) { this.x.fillStyle = col; this.x.fillRect(x, y, w, h); }

  clear(x = 0, y = 0, w = this.w, h = this.h) { this.x.clearRect(x, y, w, h); }

  // Fill a share (0..16 of 16) of a rectangle's pixels in an ordered pattern.
  dither(x, y, w, h, col, level) {
    if (level <= 0) return;
    this.x.fillStyle = col;
    for (let j = y; j < y + h; j++)
      for (let i = x; i < x + w; i++)
        if (BAYER[(j & 3) * 4 + (i & 3)] < level) this.x.fillRect(i, j, 1, 1);
  }

  // Vertical bands of colour from top to bottom of a rectangle, each band
  // fading into the next over `blend` rows of dithering.
  bands(x, y, w, h, cols, blend = 3) {
    const n = cols.length, bh = h / n;
    for (let k = 0; k < n; k++) {
      const y0 = Math.round(y + k * bh), y1 = Math.round(y + (k + 1) * bh);
      this.rect(x, y0, w, y1 - y0, cols[k]);
    }
    for (let k = 1; k < n; k++) {
      const yb = Math.round(y + k * bh);
      for (let r = 0; r < blend; r++) {
        const lvl = Math.round(16 * (blend - r) / (blend + 1));
        this.dither(x, yb + r, w, 1, cols[k - 1], lvl);
      }
    }
  }

  // The same from left to right.
  hbands(x, y, w, h, cols, blend = 3) {
    const n = cols.length, bw = w / n;
    for (let k = 0; k < n; k++) {
      const x0 = Math.round(x + k * bw), x1 = Math.round(x + (k + 1) * bw);
      this.rect(x0, y, x1 - x0, h, cols[k]);
    }
    for (let k = 1; k < n; k++) {
      const xb = Math.round(x + k * bw);
      for (let r = 0; r < blend; r++) {
        const lvl = Math.round(16 * (blend - r) / (blend + 1));
        this.dither(xb + r, y, 1, h, cols[k - 1], lvl);
      }
    }
  }

  // Solid disc, pixel centres inside the radius.
  disc(cx, cy, r, col) {
    this.x.fillStyle = col;
    for (let j = Math.floor(cy - r); j <= Math.ceil(cy + r); j++)
      for (let i = Math.floor(cx - r); i <= Math.ceil(cx + r); i++) {
        const dx = i + 0.5 - cx, dy = j + 0.5 - cy;
        if (dx * dx + dy * dy <= r * r) this.x.fillRect(i, j, 1, 1);
      }
  }

  // Dithered ring of glow between radius r0 (level l0) and r1 (level 0).
  glow(cx, cy, r0, r1, col, l0) {
    this.x.fillStyle = col;
    for (let j = Math.floor(cy - r1); j <= Math.ceil(cy + r1); j++)
      for (let i = Math.floor(cx - r1); i <= Math.ceil(cx + r1); i++) {
        const d = Math.hypot(i + 0.5 - cx, j + 0.5 - cy);
        if (d < r0 || d > r1) continue;
        const lvl = Math.round(l0 * (1 - (d - r0) / (r1 - r0)));
        if (BAYER[((j & 3) * 4) + (i & 3)] < lvl) this.x.fillRect(i, j, 1, 1);
      }
  }

  // Rasterise an SVG path (in its own units), placed with scale s and offset
  // (tx, ty), keeping pixels more than half covered. Returns the mask.
  shape(d, col, s = 1, tx = 0, ty = 0, flip = false) {
    const m = this.mask(d, s, tx, ty, flip);
    this.paint(m, col);
    return m;
  }

  mask(d, s = 1, tx = 0, ty = 0, flip = false) {
    const o = document.createElement('canvas'); o.width = this.w; o.height = this.h;
    const ox = o.getContext('2d', { willReadFrequently: true });
    ox.setTransform(flip ? -s : s, 0, 0, s, tx, ty);
    ox.fill(new Path2D(d));
    const a = ox.getImageData(0, 0, this.w, this.h).data;
    const m = new Uint8Array(this.w * this.h);
    for (let i = 0; i < m.length; i++) m[i] = a[i * 4 + 3] >= 128 ? 1 : 0;
    return { w: this.w, h: this.h, m };
  }

  paint(mask, col, dx = 0, dy = 0) {
    this.x.fillStyle = col;
    const { w, h, m } = mask;
    for (let j = 0; j < h; j++)
      for (let i = 0; i < w; i++)
        if (m[j * w + i]) this.x.fillRect(i + dx, j + dy, 1, 1);
  }

  // Pixels of a mask whose neighbour in direction (dx, dy) is outside it:
  // used to light one edge of a silhouette.
  rim(mask, col, dx, dy) {
    const { w, h, m } = mask;
    this.x.fillStyle = col;
    for (let j = 0; j < h; j++)
      for (let i = 0; i < w; i++) {
        if (!m[j * w + i]) continue;
        const ni = i + dx, nj = j + dy;
        const out = ni < 0 || nj < 0 || ni >= w || nj >= h || !m[nj * w + ni];
        if (out) this.x.fillRect(i, j, 1, 1);
      }
  }

  // Draw rows of characters; map gives each character's colour, and any
  // character not in it is transparent.
  sprite(rows, map, x, y, s = 1) {
    rows.forEach((row, j) => {
      [...row].forEach((ch, i) => {
        if (map[ch]) this.rect(x + i * s, y + j * s, s, s, map[ch]);
      });
    });
  }

  // Draw another Pix (or canvas) at integer scale.
  stamp(src, x = 0, y = 0, s = 1) {
    const c = src.c || src;
    this.x.imageSmoothingEnabled = false;
    this.x.drawImage(c, x, y, c.width * s, c.height * s);
  }

  // A frame with notched corners: one pixel of `outer`, then `inner` rings.
  frame(x, y, w, h, outer, inner = []) {
    const ring = (k, col) => {
      this.rect(x + k + 1, y + k, w - 2 * k - 2, 1, col);
      this.rect(x + k + 1, y + h - k - 1, w - 2 * k - 2, 1, col);
      this.rect(x + k, y + k + 1, 1, h - 2 * k - 2, col);
      this.rect(x + w - k - 1, y + k + 1, 1, h - 2 * k - 2, col);
    };
    ring(0, outer);
    inner.forEach((col, k) => ring(k + 1, col));
    // knock out the very corners so the frame reads as rounded
    for (const [cx, cy] of [[x, y], [x + w - 1, y], [x, y + h - 1], [x + w - 1, y + h - 1]])
      this.x.clearRect(cx, cy, 1, 1);
  }

  // A four-point sparkle: a centre pixel and arms of length n.
  sparkle(x, y, n, col, core = col) {
    for (let k = 1; k <= n; k++) {
      this.px(x + k, y, col); this.px(x - k, y, col);
      this.px(x, y + k, col); this.px(x, y - k, col);
    }
    this.px(x, y, core);
  }

  // Upscaled copy for export.
  scaled(s) {
    const c = document.createElement('canvas');
    c.width = this.w * s; c.height = this.h * s;
    const x = c.getContext('2d'); x.imageSmoothingEnabled = false;
    x.drawImage(this.c, 0, 0, c.width, c.height);
    return c;
  }
}

// ---- text ---------------------------------------------------------------

const glyphCache = new Map();

// Mask of a string at the font's native size: w x h, with the top of capital
// letters at row `top` and the baseline under row top + cap - 1.
function textMask(str, fontKey) {
  const key = fontKey + '\u0000' + str;
  if (glyphCache.has(key)) return glyphCache.get(key);
  const f = FONTS[fontKey];
  const o = document.createElement('canvas');
  const pad = 4, top = pad + 6;
  o.width = Math.max(1, str.length * (f.cap + 6) + 2 * pad);
  o.height = top + f.cap + f.desc + pad + 2;
  const x = o.getContext('2d', { willReadFrequently: true });
  x.font = `${f.size}px ${f.family}`;
  x.textBaseline = 'alphabetic';
  x.fillStyle = '#fff';
  x.letterSpacing = (f.spacing || 0) + 'px';
  x.fillText(str, pad, top + f.cap);
  const adv = Math.round(x.measureText(str).width);
  const a = x.getImageData(0, 0, o.width, o.height).data;
  // crop to the drawn columns (keeping the advance for spacing)
  let minX = o.width, maxX = -1;
  for (let j = 0; j < o.height; j++)
    for (let i = 0; i < o.width; i++)
      if (a[(j * o.width + i) * 4 + 3] >= 128) { minX = Math.min(minX, i); maxX = Math.max(maxX, i); }
  if (maxX < 0) { minX = pad; maxX = pad + adv - 1; }
  const w = maxX - minX + 1, h = o.height;
  const m = new Uint8Array(w * h);
  for (let j = 0; j < h; j++)
    for (let i = 0; i < w; i++)
      m[j * w + i] = a[(j * o.width + i + minX) * 4 + 3] >= 128 ? 1 : 0;
  const res = { w, h, m, top, cap: f.cap };
  glyphCache.set(key, res);
  return res;
}

function scaleMask(mk, s) {
  if (s === 1) return mk;
  const w = mk.w * s, h = mk.h * s, m = new Uint8Array(w * h);
  for (let j = 0; j < h; j++)
    for (let i = 0; i < w; i++) m[j * w + i] = mk.m[((j / s) | 0) * mk.w + ((i / s) | 0)];
  return { w, h, m, top: mk.top * s, cap: mk.cap * s };
}

function grow(mk, r, square = true) {
  const w = mk.w + 2 * r, h = mk.h + 2 * r, m = new Uint8Array(w * h);
  for (let j = 0; j < mk.h; j++)
    for (let i = 0; i < mk.w; i++) {
      if (!mk.m[j * mk.w + i]) continue;
      for (let dj = -r; dj <= r; dj++)
        for (let di = -r; di <= r; di++) {
          if (!square && Math.abs(di) + Math.abs(dj) > r) continue;
          m[(j + r + dj) * w + (i + r + di)] = 1;
        }
    }
  return { w, h, m, top: mk.top + r, cap: mk.cap };
}

// Width in pixels of text drawn with these options (without outline).
function textWidth(str, font, s = 1) { return textMask(str, font).w * s; }

// Draw text with the top of its capitals at (x, y).
// opts: font, scale, fill, fill2 (colour from row `split` of the capitals down),
// split, outline, outlineSize, shadow, shadowX, shadowY, align.
function text(P, str, x, y, opts = {}) {
  const s = opts.scale || 1;
  const mk = scaleMask(textMask(str, opts.font || 'jersey'), s);
  if (opts.align === 'center') x = Math.round(x - mk.w / 2);
  else if (opts.align === 'right') x = x - mk.w;
  const ox = x, oy = y - mk.top;
  const ow = opts.outline ? (opts.outlineSize || s) : 0;
  const body = ow ? grow(mk, ow, opts.square !== false) : mk;
  if (opts.shadow) {
    const sx = opts.shadowX ?? 0, sy = opts.shadowY ?? s;
    P.paint(body, opts.shadow, ox - ow + sx, oy - ow + sy);
  }
  if (ow) P.paint(body, opts.outline, ox - ow, oy - ow);
  const split = opts.fill2 ? (opts.split ?? Math.ceil(mk.cap / 2)) : Infinity;
  P.x.fillStyle = opts.fill || '#fff';
  for (let j = 0; j < mk.h; j++) {
    const row = j - mk.top;
    P.x.fillStyle = row >= split ? opts.fill2 : (opts.fill || '#fff');
    if (opts.hi && row === 0) P.x.fillStyle = opts.hi;
    for (let i = 0; i < mk.w; i++) if (mk.m[j * mk.w + i]) P.x.fillRect(ox + i, oy + j, 1, 1);
  }
  return mk.w;
}

async function loadFonts(base) {
  const files = {
    Jersey10: 'jersey10.woff2', Tiny5: 'tiny5.woff2', Silkscreen: 'silkscreen.woff2',
    SilkscreenBold: 'silkscreen-bold.woff2', Monocraft: 'monocraft.woff2',
  };
  for (const [fam, file] of Object.entries(files)) {
    const ff = new FontFace(fam, `url(${base}${file})`);
    try { document.fonts.add(await ff.load()); } catch (e) { /* optional font */ }
  }
}
