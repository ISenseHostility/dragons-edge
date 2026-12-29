// 16 x 16 pixel icons: each draws on a 14 x 14 grid, and icon() adds a dark
// one-pixel outline around whatever was drawn. Letters in the sprites are
// colours from ICON_COLORS in art.js; dots are transparent.

function spr(I, rows, x = 0, y = 0) {
  rows.forEach((row, j) => {
    if (row.length !== 14 && x === 0) console.warn('icon row length', row.length, row);
  });
  I.sprite(rows, ICON_COLORS, x, y);
}

function poly(I, pts, col) {
  I.shape('M' + pts.map(p => p.join(' ')).join('L') + 'Z', col);
}

const ICONS = {


  dragon: I => spr(I, [
    '..h...........',
    '..hh..........',
    '...hH.........',
    '...gggg.......',
    '..gggggggg....',
    '.Ggggmmgggg...',
    'Gggggmkggggg..',
    '.gggggggggggg.',
    'Gggggggggggkgg',
    '.gggggGGGGGGG.',
    'Gggggghh.h....',
    '.ggggGGGGGG...',
    '.ggggg........',
    '..gggg........',
  ]),

  compass: I => {
    I.disc(7, 7, 7, ICON_COLORS.G);
    I.disc(7, 7, 6, ICON_COLORS.g);
    I.disc(7, 7, 4.9, ICON_COLORS.p);
    spr(I, [
      '..............',
      '..............',
      '......Rr......',
      '......Rr......',
      '.....RRrr.....',
      '.....RRrr.....',
      '..P..RGGr..P..',
      '..P..SGGl..P..',
      '.....SSll.....',
      '.....SSll.....',
      '......Sl......',
      '......Sl......',
      '..............',
      '..............',
    ]);
  },

  house: I => spr(I, [
    '.G..........G.',
    '..G...dd...G..',
    '...GddwwddG...',
    '...dwwwwwwd...',
    '..dwwwwwwwwd..',
    '.dwwwwwwwwwwd.',
    'dddddddddddddd',
    '.hhhhhhhhhhhh.',
    '.hyyhhhhhddhh.',
    '.hyyhhhhhddhh.',
    '.hhhhhhhhddhh.',
    '.HHHHHHHHddHH.',
    '..............',
    '..............',
  ]),

  fish: I => spr(I, [
    '..............',
    '..............',
    '......BBB.....',
    '.....BBbbB....',
    'b...BbbbbbbB..',
    'bb.Bbbbbbbbbb.',
    'bbbbbbbbbbbkbb',
    'bbbbllllllbbbb',
    'bb.Blllllllll.',
    'b...BllllllB..',
    '.....BBBBBB...',
    '..............',
    '..............',
    '..............',
  ]),

  book: I => spr(I, [
    '..............',
    '.RRrrrrrrrrr..',
    '.RRrrrrrrrrrr.',
    '.RRrrrrgrrrrp.',
    '.RRrrrgGgrrrp.',
    '.RRrrgGhGgrrp.',
    '.RRrrrgGgrrrp.',
    '.RRrrrrgrrrrp.',
    '.RRrrrrrrrrrp.',
    '.RRrrrrrrrrrp.',
    '.RRppppppppPp.',
    '.RRPPPPePPPPP.',
    '.......e......',
    '.......e......',
  ]),

  chest: I => spr(I, [
    '..............',
    '..............',
    '..dddddddddd..',
    '.dwwwwwwwwwwd.',
    '.dwwwwwwwwwwd.',
    '.GGGGggggGGGG.',
    '.dwwwgyygwwwd.',
    '.dwwwwggwwwwd.',
    '.dwwwwwwwwwwd.',
    '.dwwwwwwwwwwd.',
    '.GGGGGGGGGGGG.',
    '.dddddddddddd.',
    '..............',
    '..............',
  ]),

  ship: I => spr(I, [
    '......D.......',
    '..rrhhrrhhrr..',
    '..rrhhrrhhrr..',
    '..rrhhrrhhrr..',
    '..rrhhrrhhrr..',
    '..RRHHRRHHRR..',
    'd.....D......d',
    'dd....D.....dd',
    '.dwwwwwwwwwwd.',
    '.dgwgwgwgwgwd.',
    '..dddddddddd..',
    '..............',
    '.BB..BBB..BB..',
    '..............',
  ]),

  heart: I => spr(I, [
    '..............',
    '..............',
    '..rrr....rrr..',
    '.rrhrr..rrrrr.',
    '.rhrrrrrrrrrr.',
    '.rrrrrrrrrrrr.',
    '.rrrrrrrrrrRr.',
    '..rrrrrrrrRr..',
    '...rrrrrrRr...',
    '....rrrrRr....',
    '.....rrRr.....',
    '......rR......',
    '..............',
    '..............',
  ]),

  map: I => spr(I, [
    '..............',
    '.ppppPPPPpppp.',
    '.ppppPPPPrppr.',
    '.ppppPPPPprr..',
    '.ppppPPPPprrp.',
    '.ppppPPPPrppr.',
    '.ppppPPkPpppp.',
    '.ppppkPPPpppp.',
    '.ppppPPPPpppp.',
    '.ppkpPPPPpppp.',
    '.ppppPPPPpppp.',
    '.kppPPPPPpppp.',
    '.ppppPPPPpppp.',
    '..............',
  ]),

  shield: I => {
    const c = ICON_COLORS;
    I.disc(7, 7, 7, c.G);
    I.disc(7, 7, 6, c.w);
    for (let j = 0; j < 14; j++)
      for (let i = 0; i < 14; i++) {
        const dx = i + 0.5 - 7, dy = j + 0.5 - 7;
        if (dx * dx + dy * dy > 30) continue;
        if ((dx < 0) !== (dy < 0)) I.px(i, j, c.r);
        else I.px(i, j, c.h);
      }
    I.disc(7, 7, 2.2, c.s);
    I.px(6, 6, c.l);
  },

  people: I => spr(I, [
    '..............',
    '........hhh...',
    '.......hhhhh..',
    '..ggg..hhhhh..',
    '.ggggg..hhh...',
    '.ggggg........',
    '..ggg..hhhhh..',
    '......hhhhhhh.',
    '..ggg.hhhhhhhh',
    '.gggggohhhhhhh',
    'gggggggohhhhhh',
    'ggggggggHhhhhh',
    'ggggggggHhhhhh',
    '..............',
  ]),

  sparkle: I => {
    const c = ICON_COLORS;
    const star = (cx, cy, R, col) => {
      for (let j = 0; j < 14; j++)
        for (let i = 0; i < 14; i++) {
          const dx = Math.abs(i + 0.5 - cx), dy = Math.abs(j + 0.5 - cy);
          if (Math.sqrt(dx) + Math.sqrt(dy) <= Math.sqrt(R)) I.px(i, j, col);
        }
    };
    star(5.5, 8.5, 5.6, c.g);
    star(5.5, 8.5, 2.2, c.h);
    star(11, 3, 2.7, c.h);
  },

  palette: I => {
    const c = ICON_COLORS;
    I.disc(7, 7, 6.8, c.w);
    I.disc(6.5, 6.5, 5.5, '#c58d55');
    I.x.clearRect(9, 9, 3, 3);
    I.x.clearRect(10, 8, 1, 1); I.x.clearRect(8, 10, 1, 1);
    I.rect(3, 4, 2, 2, c.r); I.rect(6, 2, 2, 2, c.y); I.rect(9, 4, 2, 2, c.e);
    I.rect(3, 8, 2, 2, c.b);
  },

  backpack: I => spr(I, [
    '....dddddd....',
    '....d....d....',
    '...dwwwwwwd...',
    '..dwwwwwwwwd..',
    '..dwwwwwwwwd..',
    '..dGGGGGGGGd..',
    '..dwwwgywwwd..',
    '..dwwwwwwwwd..',
    '..dwddddddwd..',
    '..dwdwwwwdwd..',
    '..dwdwwwwdwd..',
    '..dwddddddwd..',
    '..dddddddddd..',
    '..............',
  ]),

  bolt: I => spr(I, [
    '........yyyy..',
    '.......yyyyf..',
    '......yyyyf...',
    '.....yyyyf....',
    '....yyyyyyyy..',
    '...yyyyyyyyf..',
    '.......yyyf...',
    '......yyyf....',
    '.....yyyf.....',
    '....yyyf......',
    '....yyf.......',
    '...yyf........',
    '...yf.........',
    '..............',
  ]),

  books: I => spr(I, [
    '..............',
    '...bbbbbbbbbb.',
    '...BBBBBBBBpb.',
    '...bbbbbbbbbb.',
    '.rrrrrrrrrr...',
    '.rgggrrrrrpr..',
    '.RRRRRRRRRR...',
    '..eeeeeeeeeee.',
    '..eEEEEEEEEpe.',
    '..EEEEEEEEEEE.',
    '.dddddddddddd.',
    '.dGGGddddddpd.',
    '.DDDDDDDDDDDD.',
    '..............',
  ]),

  server: I => {
    const c = ICON_COLORS;
    for (let k = 0; k < 3; k++) {
      const y = 1 + k * 4;
      I.rect(1, y, 12, 3, c.S);
      I.rect(1, y, 12, 1, c.s);
      I.rect(3, y + 1, 5, 1, '#3b4552');
      I.px(10, y + 1, k === 1 ? c.y : c.e);
      I.px(11, y + 1, c.m);
    }
    I.rect(3, 13, 8, 1, c.S);
  },

  mountains: I => {
    const c = ICON_COLORS;
    I.disc(3, 3, 2.4, c.h);
    poly(I, [[1, 14], [7.5, 3.5], [14, 14]], c.S);
    poly(I, [[6, 14], [10.5, 7.5], [14, 11.5], [14, 14]], c.s);
    poly(I, [[7.5, 3.5], [9.3, 6.6], [8, 6.3], [7, 7.3], [5.8, 6.6]], c.h);
    poly(I, [[10.5, 7.5], [11.9, 9.4], [10.5, 10], [9.2, 9.4]], c.l);
  },

  monitor: I => spr(I, [
    '..............',
    'SSSSSSSSSSSSSS',
    'SNNNNNNNNNNNNS',
    'SNNNNNNNNNeNNS',
    'SNNNNNNNNeeNNS',
    'SNNeNNNNeeNNNS',
    'SNNeeNNeeNNNNS',
    'SNNNeeeeNNNNNS',
    'SNNNNeeNNNNNNS',
    'SSSSSSSSSSSSSS',
    '......ss......',
    '.....ssss.....',
    '...ssssssss...',
    '..............',
  ]),

  // badge icons

  grass: I => {
    const c = ICON_COLORS;
    poly(I, [[7, 0.5], [14, 3.8], [7, 7.2], [0, 3.8]], c.e);
    poly(I, [[0, 3.8], [7, 7.2], [7, 14], [0, 10.6]], c.w);
    poly(I, [[7, 7.2], [14, 3.8], [14, 10.6], [7, 14]], c.d);
    for (let i = 0; i < 7; i++) { I.px(i, 4 + Math.floor(i / 2) + (i % 3 === 1 ? 1 : 0), c.E); }
    for (let i = 7; i < 14; i++) { I.px(i, 7 - Math.floor((i - 7) / 2) + (i % 3 === 0 ? 1 : 0), '#2f6e30'); }
    I.px(3, 2, '#a5de7a'); I.px(5, 1, '#a5de7a'); I.px(9, 2, '#a5de7a');
  },

  anvil: I => spr(I, [
    '..............',
    '..............',
    '...llllllllll.',
    'sssssssssssss.',
    '.ssssssssssss.',
    '...SSSSSSSSS..',
    '.....SSSSs....',
    '.....SSSSs....',
    '.....SSSSs....',
    '....SSSSSSs...',
    '..sssssssssss.',
    '..SSSSSSSSSSS.',
    '..............',
    '..............',
  ]),

  download: I => spr(I, [
    '.....gggg.....',
    '.....gggg.....',
    '.....gggg.....',
    '.....gggg.....',
    '..ggggggggGG..',
    '...gggggggG...',
    '....gggggG....',
    '.....gggG.....',
    '......gG......',
    '..............',
    'ss..........ss',
    'ss..........ss',
    'ssssssssssssss',
    'SSSSSSSSSSSSSS',
  ]),

  gear: I => spr(I, [
    '.....gggg.....',
    '.gg..gggg..gg.',
    '.ggghggggggGG.',
    '..ghgggggggG..',
    '..gggGGGGggG..',
    'ggggG....GgGGG',
    'ggggG....GgGGG',
    'ggggG....GgGGG',
    'ggggG....GgGGG',
    '..gggGGGGggG..',
    '..gggggggggG..',
    '.ggggggggGGGG.',
    '.GG..GGGG..GG.',
    '.....GGGG.....',
  ]),

  scroll: I => spr(I, [
    '..............',
    '.PPpppppppppp.',
    '..pkkkkkkkkp..',
    '..pppppppppp..',
    '..pkkkkkkkpp..',
    '..pppppppppp..',
    '..pkkkkkkkkp..',
    '..pppppppppp..',
    '..pkkkkkpppp..',
    '..ppppppprrp..',
    '..pppppprRRr..',
    '.PPppppppRrP..',
    '........R.R...',
    '..............',
  ]),

  mug: I => spr(I, [
    '...h...h......',
    '....h...h.....',
    '...h...h......',
    '....h...h.....',
    '..............',
    '.hhhhhhhhhh...',
    '.hdddddddDhhh.',
    '.hhhhhhhhhh.h.',
    '.hhhhhhhhhh.h.',
    '.hhhhhhhhhhhh.',
    '.HhhhhhhhhH...',
    '..HHHHHHHH....',
    'ssssssssssss..',
    '..............',
  ]),

  // </> : two chevrons, the right one mirrored from the left, and a slash
  code: I => {
    const L = ['...g..', '..gg..', '.gg...', 'gg....', 'gg....', '.gg...', '..gg..', '...g..'];
    I.sprite(L, ICON_COLORS, 0, 3);
    I.sprite(L.map(r => [...r].reverse().join('')), ICON_COLORS, 8, 3);
    I.sprite(['....hh', '....hh', '...hh.', '...hh.', '..hh..', '..hh..', '.hh...', '.hh...', 'hh....', 'hh....', 'h.....'], ICON_COLORS, 3, 1);
  },

  ram: I => {
    const c = ICON_COLORS;
    I.rect(0, 3, 14, 8, '#2f7a3e');
    I.rect(0, 3, 14, 1, '#4fa05a');
    for (let k = 0; k < 3; k++) { I.rect(1 + k * 4, 5, 3, 4, '#1d2430'); I.px(1 + k * 4, 5, '#3b4552'); }
    for (let i = 0; i < 14; i += 2) I.rect(i, 11, 1, 2, c.g);
    I.x.clearRect(6, 11, 2, 2);
  },

};


// ---- icons that move --------------------------------------------------------

// How each icon moves in the section headers: a function from the still icon,
// as rows of 14 colours (null where it is see-through), and the moment of the
// loop, from 0 to 1, to the rows to draw. At 0 nothing has moved yet.

const each = (g, f) => g.map((row, j) => row.map((c, i) => f(c, i, j)));
const turnTo = (g, from, to) => each(g, c => (c === ICON_COLORS[from] ? ICON_COLORS[to] : c));
const swing = (t, times = 1) => Math.round(Math.sin(2 * Math.PI * times * t));
const between = (t, a, b) => t >= a && t < b;

// Move the pixels that `what` picks by (dx, dy), over the ones that stay.
function nudge(g, dx, dy, what = () => true) {
  const out = each(g, (c, i, j) => (c && what(c, i, j) ? null : c));
  g.forEach((row, j) => row.forEach((c, i) => {
    if (c && what(c, i, j) && out[j + dy] && i + dx >= 0 && i + dx < 14) out[j + dy][i + dx] = c;
  }));
  return out;
}

// A shine that runs over the icon from the top left.
function shine(g, t) {
  const at = Math.round(t * 60) - 3;
  return each(g, (c, i, j) => (c && t && i + j >= at && i + j < at + 3 ? mixed(c, '#ffffff', i + j === at + 1 ? 0.6 : 0.3) : c));
}

function mixed(a, b, t) {
  const [p, q] = [hex(a), hex(b)];
  return '#' + p.map((v, k) => Math.round(v + (q[k] - v) * t).toString(16).padStart(2, '0')).join('');
}

const one = (...keys) => c => keys.some(k => c === ICON_COLORS[k]);

const MOVES = {
  // breathes, and blinks once
  dragon: (g, t) => nudge(between(t, 0.6, 0.66) ? turnTo(turnTo(g, 'm', 'G'), 'k', 'G') : g, 0, swing(t, 2) > 0 ? 1 : 0, (c, i, j) => j < 13),
  // the needle looks for north
  compass: (g, t) => {
    const a = 0.9 * Math.sin(4 * Math.PI * t) * (1 - t);
    if (Math.abs(a) < 0.12) return g;
    const P = ICON_COLORS, I = new Pix(14, 14), tip = (r, b) => [7 + r * Math.sin(b), 7 - r * Math.cos(b)];
    I.disc(7, 7, 4.9, P.p);
    [[2, 6], [2, 7], [11, 6], [11, 7]].forEach(([x, y]) => I.px(x, y, P.P));
    const side = b => [tip(2.2, a + Math.PI / 2), tip(2.2, a - Math.PI / 2)];
    poly(I, [tip(5.2, a), ...side()], P.r);
    poly(I, [tip(5.2, a + Math.PI), ...side()], P.s);
    I.rect(6, 6, 2, 2, P.G);
    const now = pixels(I);
    return each(g, (c, i, j) => now[j][i] || c);
  },
  // somebody walks past the window
  house: (g, t) => each(g, (c, i) => (c === ICON_COLORS.y && ((i === 2 && between(t, 0.3, 0.5)) || (i === 3 && between(t, 0.4, 0.6))) ? ICON_COLORS.G : c)),
  // swims, with a beat of its tail
  fish: (g, t) => nudge(nudge(g, 0, swing(t, 4), (c, i) => i < 2), Math.max(0, swing(t)) - 0, 0, (c, i) => i < 13),
  book: shine,
  // the lid opens on something bright
  chest: (g, t) => {
    const up = between(t, 0.35, 0.8) ? 2 : between(t, 0.3, 0.85) ? 1 : 0;
    const open = nudge(g, 0, -up, (c, i, j) => j < 6);
    return each(open, (c, i, j) => (j >= 6 - up && j < 6 && i > 0 && i < 13 ? (i === 1 || i === 12 ? ICON_COLORS.d : j === 5 ? ICON_COLORS.y : ICON_COLORS.f) : c));
  },
  // rides the waves, which roll by
  ship: (g, t) => {
    const waves = g[12], roll = Math.floor(t * 14);
    return nudge(g, 0, swing(t, 2) > 0 ? 1 : 0, (c, i, j) => j < 11).map((row, j) => (j === 12 ? waves.map((_, i) => waves[(i + roll) % 14]) : row));
  },
  // two beats, then a rest
  heart: (g, t) => (between(t, 0.3, 0.38) || between(t, 0.46, 0.54)
    ? each(g, (c, i, j) => c || ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([x, y]) => (g[j + y] || [])[i + x]) ? ICON_COLORS.r : null)) : g),
  // the route is walked again, up to the cross
  map: (g, t) => {
    const gone = Math.max(0, Math.floor((t - 0.2) * 14)), route = [[1, 11], [3, 9], [5, 7], [7, 6]];
    if (t < 0.2 || gone > 6) return g;
    return each(g, (c, i, j) => (route.some(([x, y], k) => x === i && y === j && k >= gone) || (one('r')(c) && gone < 5) ? (i > 4 && i < 9 ? ICON_COLORS.P : ICON_COLORS.p) : c));
  },
  shield: shine,
  // they jump for joy, one after the other
  people: (g, t) => nudge(nudge(g, 0, between(t, 0.55, 0.7) ? -1 : 0, one('h', 'H', 'o')), 0, between(t, 0.25, 0.4) ? -1 : 0, one('g')),
  // the small star goes out when the big one is at its brightest
  sparkle: (g, t) => (between(t, 0.35, 0.65) ? each(g, (c, i, j) => (i > 7 && j < 6 ? null : c === ICON_COLORS.g && Math.abs(i - 5) + Math.abs(j - 8) < 4 ? ICON_COLORS.h : c)) : g),
  // each colour is dipped into once
  palette: (g, t) => each(g, (c, i, j) => {
    const k = ['r', 'y', 'e', 'b'].findIndex(key => c === ICON_COLORS[key]);
    return k >= 0 && between(t, 0.15 + k * 0.2, 0.3 + k * 0.2) ? mixed(c, '#ffffff', 0.55) : c;
  }),
  // a hop with every step
  backpack: (g, t) => nudge(g, 0, swing(t, 3) > 0 ? 1 : 0),
  // flashes twice
  bolt: (g, t) => (between(t, 0.3, 0.38) || between(t, 0.46, 0.5) ? each(g, c => c && (one('y')(c) ? '#ffffff' : ICON_COLORS.y)) : g),
  // the top book is pulled out a little and put back
  books: (g, t) => nudge(g, -Math.round(1.6 * Math.max(0, Math.sin(2 * Math.PI * t))), 0, (c, i, j) => j < 4),
  // its lights blink
  server: (g, t) => each(g, (c, i, j) => {
    const k = Math.floor(j / 4), on = one('e', 'y', 'm')(c);
    return on && Math.floor(t * 12 + k * 5 + i) % 4 === 1 && t > 0 ? '#3b4552' : c;
  }),
  // the sun behind the peaks rises a little and sinks again
  mountains: (g, t) => {
    const up = swing(t);
    if (!up) return g;
    const I = new Pix(14, 14);
    I.disc(3, 3 - up, 2.4, ICON_COLORS.h);
    const sun = pixels(I);
    return each(g, (c, i, j) => (c && !(i < 6 && j < 6 && one('h')(c)) ? c : sun[j][i]));
  },
  // the tick is drawn again
  monitor: (g, t) => each(g, (c, i) => (one('e')(c) && between(t, 0.2, 0.85) && i > 2 + (t - 0.35) * 18 ? ICON_COLORS.N : c)),
  // slides into the tray
  download: (g, t) => nudge(g, 0, swing(t, 2) > 0 ? 1 : 0, (c, i, j) => j < 9),
  // the brackets make room
  code: (g, t) => {
    const out = between(t, 0.25, 0.6) ? 1 : 0;
    return out ? nudge(nudge(g, 0, -1, one('h')), 0, 1, one('g')) : g;
  },
  // the lines are written one by one
  scroll: (g, t) => {
    const written = 2 + (t - 0.2) * 11;
    return each(g, (c, i, j) => (between(t, 0.2, 0.9) && ((one('k')(c) && j > written) || (one('r', 'R')(c) && j > 8 && written < 9.5 && j < 12)) ? ICON_COLORS.p : c));
  },
  // the links are pulled, and hold
  chain: (g, t) => shine(g, t),
};

function pixels(I) {
  const a = I.x.getImageData(0, 0, 14, 14).data;
  return Array.from({ length: 14 }, (_, j) => Array.from({ length: 14 }, (_, i) => {
    const k = (j * 14 + i) * 4;
    return a[k + 3] ? '#' + [0, 1, 2].map(n => a[k + n].toString(16).padStart(2, '0')).join('') : null;
  }));
}

const iconCache = new Map();

// `time` is the moment of the loop in a picture that moves, from 0 to 1.
function icon(key, time = 0) {
  if (!time && iconCache.has(key)) return iconCache.get(key);
  const I = new Pix(14, 14);
  ICONS[key](I);
  if (time && MOVES[key]) {
    const g = MOVES[key](pixels(I), time);
    I.clear();
    each(g, (c, i, j) => c && I.px(i, j, c));
  }
  const O = new Pix(16, 16);
  const a = I.x.getImageData(0, 0, 14, 14).data;
  const on = (i, j) => i >= 0 && j >= 0 && i < 14 && j < 14 && a[(j * 14 + i) * 4 + 3] > 0;
  O.x.fillStyle = '#081420';
  for (let j = -1; j <= 14; j++)
    for (let i = -1; i <= 14; i++)
      if (!on(i, j) && (on(i - 1, j) || on(i + 1, j) || on(i, j - 1) || on(i, j + 1)))
        O.x.fillRect(i + 1, j + 1, 1, 1);
  O.stamp(I, 1, 1);
  iconCache.set(key, O);
  return O;
}
