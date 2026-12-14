/* ==========================================================================
   RESEARCH DATA MANAGEMENT · plates in the Assemblies language
   Same engine and rules as ars-art.js: strict 30° isometric, no outline,
   rounded parts, build once then loop quietly. The section sits in Systems,
   so its banner is blue and its plates sit on sky, the Systems tint.
   Stations and stages carry data-d / data-s so the page can light one up.
   ========================================================================== */

/* banner · three linked tables and a decision: one objective, one
   requirement, the evidence that supports or challenges it, the choice */
ARS_ART.rdmHero = {
  vb: [320, 240], ground: 'blue',
  desc: 'A paper platform holds three tables of records and a decision. One record lifts in each table, yellow for the objective, the requirement and the evidence that supports it, red for the evidence that challenges it. A dashed trace joins them, and the decision at the front rises when the trace reaches it.',
  svg(c) {
    const I = Iso(160, 56, 1), O = Iso(0, 0, 1), Z = 6, T = Z + 3;
    const table = (x, y, w, dp, cols, rows, tile, gap, d, hi = {}) => [
      slide(0, -26, d, I.slab(x, y, Z, w, dp, 3, 6, c.q)),
      range(cols * rows, k => {
        const i = k % cols, j = Math.floor(k / cols), tx = x + 5 + i * (tile + gap), ty = y + 5 + j * (tile + gap), h = hi[k];
        return h ? G({}, fade(d + 200 + k * 30, I.slab(tx, ty, T, tile, tile, 2, 2.5, c.n)), gy(...I.p(tx + tile / 2, ty + tile / 2, T), h[1], I.slab(tx, ty, T, tile, tile, 9, 2.5, h[0])))
          : fade(d + 200 + k * 30, I.slab(tx, ty, T, tile, tile, 2, 2.5, c.n));
      }),
    ];
    /* tile centres used by the trace (top of a lifted tile) */
    const top = (x, y, tile, gap, i, j) => [x + 5 + i * (tile + gap) + tile / 2, y + 5 + j * (tile + gap) + tile / 2, T + 9];
    const a = top(10, 10, 9, 3.5, 1, 0), r = top(10, 62, 9, 3.5, 1, 1), e1 = top(68, 10, 10, 4, 0, 1), e2 = top(68, 10, 10, 4, 2, 0), ex = top(68, 10, 10, 4, 1, 2);
    const dec = [96, 96, Z + 5 + 30];
    const dash = (p, q, d) => draw(I.ip([p, q]), ROD(1.5, { 'stroke-dasharray': '2 4' }), d, 500);
    return [
      I.shadow(2, 2, 124, 124, 12, 0.16),
      slide(0, 30, 0, I.slab(0, 0, 0, 124, 124, Z, 12, c.n)),
      table(10, 10, 42, 30, 3, 2, 9, 3.5, 300, { 1: [c.p, 1500] }),
      table(68, 10, 48, 46, 3, 3, 10, 4, 450, { 3: [c.p, 2000], 2: [c.p, 2100], 7: [c.w, 2200] }),
      table(10, 62, 42, 42, 3, 3, 9, 3.5, 600, { 4: [c.p, 1700] }),
      slide(0, -26, 800, I.slab(72, 72, Z, 44, 44, 5, 9, c.q)),
      slide(0, -20, 1000, I.slab(78, 78, Z + 5, 14, 14, 6, 4, c.n)),
      G({}, slide(0, -20, 1100, I.slab(90, 90, Z + 5, 14, 14, 6, 4, c.n)), gy(...I.p(97, 97, Z + 5), 3000, I.slab(90, 90, Z + 5, 14, 14, 18, 4, c.p)), gy(...I.p(97, 97, Z + 23), 3250, I.slab(92.5, 92.5, Z + 23, 9, 9, 12, 3, c.p))),
      dash(a, r, 1900), dash(r, e1, 2300), dash(r, e2, 2400), dash(r, ex, 2500), dash(r, dec, 2800),
      travel(line([I.p(...a), I.p(...r), I.p(...dec)]), { T: 6200, d: 3600 }, O.slab(-3, -3, 0, 6, 6, 6, 2, c.n)),
      pop(...I.p(...ex), 2600, live('blink', { T: 4200, d: 4800, lo: 0.45 }, I.cyl(ex[0], ex[1], ex[2], 3, 3, c.w))),
    ];
  },
};

/* the model · five islands in a row, one per kind of information, joined by
   a rail in front (the work moving forward) and a rail behind (outcomes and
   new questions returning to direction) */
const RDM_U = 1.55, RDM_S = 44, RDM_W = 36;
ARS_ART.rdmModel = {
  vb: [600, 144], ground: 'sky',
  desc: 'Five paper islands stand in a row. Direction is a tall column with a blue cap; Definition, four question tiles with one raised; Evidence, three source cylinders of different heights; Interpretation, three tally bars, one red; Influence, two options with one rising as a blue tower. A rail in front taps every island and carries packages forward; a rail behind runs from Influence back to Direction, and a blue package returns along it.',
  svg(c) {
    const u = RDM_U, I = Iso(64, 58, u), O = Iso(0, 0, u), Z = 8, W = RDM_W, S2 = 2 * RDM_S;
    const at = k => [k * RDM_S, -k * RDM_S];
    /* a horizontal line on screen keeps x + y constant: points by (x + y, x - y) */
    const H = (sum, dxy, z = 0) => [(sum + dxy) / 2, (sum - dxy) / 2, z];
    const FR = 2 * W + 12, BK = -12, END = 4 * S2;
    const rod = (pts, d, t) => draw(I.ip(pts), ROD(4, { stroke: c.q.l }), d, t);
    const st = (k, kids) => G({ class: 'st', 'data-d': k }, kids);
    const S = [
      /* 0 · Direction */
      (X, Y) => [
        grow(...I.p(X + 18, Y + 18, Z), 700, I.cyl(X + 18, Y + 18, Z, 7, 30, c.q, { top: c.p.t })),
        rise(900, I.slab(X + 3, Y + 23, Z, 9, 9, 5, 3, c.g)), rise(980, I.slab(X + 23, Y + 3, Z, 9, 9, 9, 3, c.g)),
      ],
      /* 1 · Definition */
      (X, Y) => [
        [[4, 4], [19, 4], [4, 19]].map(([a, b], i) => rise(800 + i * 80, I.slab(X + a, Y + b, Z, 13, 13, 5, 3.5, c.g))),
        G({}, rise(1040, I.slab(X + 19, Y + 19, Z, 13, 13, 5, 3.5, c.g)), gy(...I.p(X + 25.5, Y + 25.5, Z), 2400, I.slab(X + 19, Y + 19, Z, 13, 13, 15, 3.5, c.p))),
      ],
      /* 2 · Evidence */
      (X, Y) => [
        grow(...I.p(X + 10, Y + 10, Z), 900, I.cyl(X + 10, Y + 10, Z, 5, 16, c.n)),
        grow(...I.p(X + 27, Y + 11, Z), 980, I.cyl(X + 27, Y + 11, Z, 5, 25, c.n)),
        grow(...I.p(X + 11, Y + 27, Z), 1060, I.cyl(X + 11, Y + 27, Z, 5, 10, c.n)),
        rise(1300, I.slab(X + 22, Y + 22, Z, 9, 9, 6, 2.5, c.q)),
      ],
      /* 3 · Interpretation */
      (X, Y) => [
        rise(900, I.slab(X + 3, Y + 3, Z, 30, 30, 2, 6, c.g)),
        gy(...I.p(X + 9.5, Y + 18, Z + 2), 2000, I.slab(X + 6, Y + 14.5, Z + 2, 7, 7, 22, 2.5, c.p)),
        gy(...I.p(X + 18.5, Y + 18, Z + 2), 2150, I.slab(X + 15, Y + 14.5, Z + 2, 7, 7, 9, 2.5, c.w)),
        gy(...I.p(X + 27.5, Y + 18, Z + 2), 2300, I.slab(X + 24, Y + 14.5, Z + 2, 7, 7, 14, 2.5, c.q)),
      ],
      /* 4 · Influence */
      (X, Y) => [
        rise(1000, I.slab(X + 3, Y + 3, Z, 30, 30, 4, 7, c.q)),
        rise(1150, I.slab(X + 6, Y + 6, Z + 4, 11, 11, 6, 3, c.n)),
        G({}, rise(1250, I.slab(X + 19, Y + 19, Z + 4, 11, 11, 6, 3, c.n)), gy(...I.p(X + 24.5, Y + 24.5, Z + 4), 2900, I.slab(X + 19, Y + 19, Z + 4, 11, 11, 16, 3, c.p)), gy(...I.p(X + 24.5, Y + 24.5, Z + 20), 3150, I.slab(X + 21, Y + 21, Z + 20, 7, 7, 10, 2.5, c.p))),
      ],
    ];
    const pk = col => O.slab(-3.5, -3.5, 0, 7, 7, 7, 2, col);
    return [
      /* behind: Influence back to Direction */
      rod([H(0, END), H(BK, END), H(BK, 0), H(0, 0)], 1800, 1100),
      travel(line([H(BK, END, 1), H(BK, 0, 1)].map(q => I.p(...q))), { T: 7600, d: 5200 }, pk(c.p)),
      range(5, k => { const [X, Y] = at(k); return I.shadow(X + 2, Y + 2, W, W, 8, 0.14); }),
      range(5, k => { const [X, Y] = at(k); return st(k, [slide(0, 26, k * 110, I.slab(X, Y, 0, W, W, Z, 9, c.n)), S[k](X, Y)]); }),
      /* in front: one rail tapping every island */
      rod([H(FR, 0), H(FR, END)], 1200, 900),
      range(5, k => rod([H(2 * W, k * S2), H(FR, k * S2)], 1000 + k * 80, 300)),
      [0, 1, 2].map(i => travel(line([H(FR, 0, 1), H(FR, END, 1)].map(q => I.p(...q))), { T: 7600, d: 3000 + i * 2533 }, pk(c.n))),
    ];
  },
};

/* methods · mixed raw material passes a gate and comes out as uniform records */
ARS_ART.rdmMethods = {
  vb: [320, 240], ground: 'sky',
  desc: 'On the left of a paper platform lies raw material of mixed shapes and sizes. A rail runs through a gate in the middle. On the right, the same material stands as rows of identical record tiles, a few of them blue where they have been linked.',
  svg(c) {
    const I = Iso(150, 42, 1), O = Iso(0, 0, 1), Z = 6;
    const raw = [[10, 14, 'c', 6, 14], [26, 8, 's', 12, 7], [12, 34, 's', 9, 12], [30, 28, 'c', 5, 20], [16, 56, 'c', 7, 9], [34, 50, 's', 14, 5], [10, 76, 's', 10, 10], [32, 74, 'c', 6, 13]];
    const blue = new Set([1, 6, 8]);
    return [
      I.shadow(2, 2, 150, 104, 12, 0.14),
      slide(0, 30, 0, I.slab(0, 0, 0, 150, 104, Z, 12, c.n)),
      draw(I.ip([[4, 92, Z + 0.5], [146, 92, Z + 0.5]]), ROD(4, { stroke: c.q.l }), 500, 700),
      raw.map(([x, y, k, s, h], i) => rise(300 + i * 70, k === 'c' ? I.cyl(x + s, y + s, Z, s, h, i % 3 ? c.g : c.q) : I.slab(x, y, Z, s, s, h, 3, i % 2 ? c.g : c.q))),
      slide(0, -30, 900, I.slab(64, 6, Z, 7, 7, 34, 3, c.q)),
      slide(0, -30, 1000, I.slab(64, 84, Z, 7, 7, 34, 3, c.q)),
      slide(0, -30, 1150, I.slab(64, 6, Z + 34, 7, 85, 6, 3, c.q)),
      range(12, k => { const i = k % 3, j = Math.floor(k / 3), x = 86 + i * 20, y = 8 + j * 19; return blue.has(k) ? G({}, fade(1400 + k * 60, I.slab(x, y, Z, 13, 13, 5, 3.5, c.n)), gy(...I.p(x + 6.5, y + 6.5, Z), 2600 + k * 40, I.slab(x, y, Z, 13, 13, 9, 3.5, c.p))) : fade(1400 + k * 60, I.slab(x, y, Z, 13, 13, 5, 3.5, c.n)); }),
      [0, 1].map(i => travel(line([I.p(6, 92, Z + 1), I.p(144, 92, Z + 1)]), { T: 6800, d: 3200 + i * 3400 }, O.slab(-3.5, -3.5, 0, 7, 7, 7, 2, c.p))),
    ];
  },
};

/* the kit · a workbook as fanned sheets: linked rows across them */
ARS_ART.rdmKit = {
  vb: [320, 240], ground: 'sky',
  desc: 'Three sheets of a workbook stand side by side on a paper platform, each a little higher than the last, with rows of record tiles. One tile lifts in blue on each sheet and one in red, and a dashed line links them from sheet to sheet.',
  svg(c) {
    const I = Iso(150, 44, 1), Z = 6;
    const tile = (x, k) => [x + 4 + (k % 2) * 14, 12 + Math.floor(k / 2) * 14];
    const sheet = (x, z, d, hi) => [
      slide(0, -26, d, I.slab(x, 8, z, 32, 92, 3, 6, c.q)),
      range(12, k => {
        const [tx, ty] = tile(x, k), h = hi[k];
        return h ? G({}, fade(d + 200 + k * 25, I.slab(tx, ty, z + 3, 10, 10, 2, 2.5, c.n)), gy(...I.p(tx + 5, ty + 5, z + 3), h[1], I.slab(tx, ty, z + 3, 10, 10, 9, 2.5, h[0])))
          : fade(d + 200 + k * 25, I.slab(tx, ty, z + 3, 10, 10, 2, 2.5, c.n));
      }),
    ];
    const tp = (x, z, k) => { const [tx, ty] = tile(x, k); return [tx + 5, ty + 5, z + 12]; };
    const A = [8, Z], B = [48, Z + 7], C = [88, Z + 14];
    const a = tp(...A, 5), b = tp(...B, 4), bx = tp(...B, 9), cc = tp(...C, 6);
    return [
      I.shadow(2, 2, 128, 108, 12, 0.14),
      slide(0, 30, 0, I.slab(0, 0, 0, 128, 108, Z, 12, c.n)),
      slide(0, -20, 250, I.slab(48, 8, Z, 32, 92, 7, 6, c.g)),
      slide(0, -20, 300, I.slab(88, 8, Z, 32, 92, 14, 6, c.g)),
      sheet(...A, 300, { 5: [c.p, 1800] }),
      sheet(...B, 500, { 4: [c.p, 2000], 9: [c.w, 2100] }),
      sheet(...C, 700, { 6: [c.p, 2300] }),
      draw(I.ip([a, b, cc]), ROD(1.5, { 'stroke-dasharray': '2 4' }), 2600, 900),
      draw(I.ip([b, bx]), ROD(1.5, { 'stroke-dasharray': '2 4' }), 2900, 400),
      pop(...I.p(...bx), 3100, live('blink', { T: 4200, d: 4800, lo: 0.45 }, I.cyl(bx[0], bx[1], bx[2], 2.6, 3, c.w))),
    ];
  },
};

/* the build path · four stages stepping up: a workbook, linked tables,
   an index over records, a bounded agent loop with a review gate */
ARS_ART.rdmBuild = {
  vb: [600, 180], ground: 'sky',
  desc: 'Four paper platforms step up from left to right. The first holds one sheet of record tiles; the second, three small tables joined by rods; the third, records feeding a tall index column; the fourth, two agents on a small loop that passes a red review gate.',
  svg(c) {
    const u = 1.64, I = Iso(87, 89, u), O = Iso(0, 0, u), W = 40, S = 50;
    const at = k => [k * S, -k * S, 6 + k * 9];
    const stg = (k, kids) => G({ class: 'stg', 'data-s': k }, kids);
    const C = [
      (X, Y, Z) => [rise(500, I.slab(X + 6, Y + 6, Z, 28, 28, 2, 5, c.q)), range(9, k => fade(700 + k * 40, I.slab(X + 9 + (k % 3) * 8.2, Y + 9 + Math.floor(k / 3) * 8.2, Z + 2, 6, 6, 2, 1.5, c.n)))],
      (X, Y, Z) => [
        [[4, 4], [22, 4], [4, 22]].map(([a, b], i) => rise(900 + i * 100, I.slab(X + a, Y + b, Z, 14, 14, 6, 3.5, i === 0 ? c.p : c.n))),
        draw(I.ip([[X + 29, Y + 11, Z + 6], [X + 11, Y + 11, Z + 6], [X + 11, Y + 29, Z + 6]]), ROD(1.5, { 'stroke-dasharray': '2 4' }), 1500, 600),
      ],
      (X, Y, Z) => [
        [[8, 26], [16, 32], [26, 30]].map(([a, b], i) => grow(...I.p(X + a, Y + b, Z), 1200 + i * 80, I.cyl(X + a, Y + b, Z, 4, 8 + i * 4, c.n))),
        grow(...I.p(X + 24, Y + 12, Z), 1500, I.cyl(X + 24, Y + 12, Z, 8, 30, c.q, { top: c.p.t })),
      ],
      (X, Y, Z) => {
        const ring = [[X + 8, Y + 8], [X + 32, Y + 8], [X + 32, Y + 32], [X + 8, Y + 32], [X + 8, Y + 8]];
        return [
          draw(I.ip(ring.map(q => [...q, Z + 0.5])), ROD(2.5, { stroke: c.q.l }), 1800, 700),
          grow(...I.p(X + 8, Y + 20, Z), 2000, I.cyl(X + 8, Y + 20, Z, 4.5, 12, c.n)),
          grow(...I.p(X + 20, Y + 8, Z), 2080, I.cyl(X + 20, Y + 8, Z, 4.5, 12, c.n)),
          travel(line(ring.map(q => I.p(...q, Z + 1))), { T: 6400, d: 3600 }, O.slab(-2.5, -2.5, 0, 5, 5, 5, 1.5, c.p)),
          slide(0, -24, 2300, I.slab(X + 30, Y + 18, Z, 4, 4, 16, 1.5, c.q)),
          slide(0, -24, 2380, I.slab(X + 30, Y + 18, Z + 16, 4, 6, 3, 1.5, c.w)),
        ];
      },
    ];
    return [
      range(4, k => { const [X, Y] = at(k); return I.shadow(X + 2, Y + 2, W, W, 9, 0.14); }),
      range(4, k => { const [X, Y, Z] = at(k); return stg(k, [slide(0, 28, k * 140, I.slab(X, Y, 0, W, W, Z, 9, c.n)), C[k](X, Y, Z)]); }),
    ];
  },
};
