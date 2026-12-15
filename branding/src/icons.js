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

const iconCache = new Map();

function icon(key) {
  if (iconCache.has(key)) return iconCache.get(key);
  const I = new Pix(14, 14);
  ICONS[key](I);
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
