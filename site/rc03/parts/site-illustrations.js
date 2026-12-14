/* ==========================================================================
   AI RESEARCH STRATEGY · plates in the Assemblies language
   Same engine and rules as the Atlas plates (core.js, dir-c.js): strict 30°
   isometric, no outline, three-tone shading, rounded corners, motion that
   builds once and then loops quietly. Each front of the site owns a primary:
   Methods red, Products blue, Organizations yellow (the current site's rust,
   teal and ochre, at full chroma).
   ========================================================================== */
const ARS_G = { red: '#EE3B2A', blue: '#1F5BE0', yellow: '#FFC20E', lilac: '#C5B6FF', green: '#19A463', cream: '#F2E6CC', sky: '#9CC3FF', paper: '#F7F3EA' };
/* the three lenses, in the logo's order: Craft yellow, Systems blue, Influence red */
const FRONT = { methods: CC.yellow, products: CC.cobalt, orgs: CC.verm };
/* palette for a ground: structure is a deep shade of the ground; the active
   colour and the exception colour are whichever primaries stay visible on it */
const aPal = g => {
  const hex = ARS_G[g], deep = ['red', 'blue', 'green'].includes(g);
  /* pale grounds would shade to a grey; give them a saturated deep of their own hue */
  const DEEP = { yellow: '#D99A00', sky: '#3F6FD9', lilac: '#7B5FE8' };
  const q = DEEP[g] ? tone(DEEP[g]) : g === 'paper' ? CC.stone : tone(shade(hex, deep ? 0.72 : 0.64));
  const p = ['blue', 'green'].includes(g) ? CC.yellow : CC.cobalt;
  const w = g === 'red' ? CC.yellow : CC.verm;
  return { p, q, w, n: CC.paper, g: CC.graph };
};

const ARS_ART = {
  /* hero: the three fronts as one object. Three platforms, each in its
     front's colour, sit on a paper plinth around a central paper column
     (UX research). Rails join them; packages travel from each front into
     the centre. */
  fronts: {
    vb: [600, 400], ground: null,
    desc: 'Three platforms on one paper plinth, one per lens: a yellow interview set for Craft, a blue grid of stored records for Systems, where one record is filed into place, and a red stepped tower for Influence. Rails join each to a central paper column, and packages in each lens\'s colour travel along them into the centre.',
    svg() {
      const u = 1.6, I = Iso(300, 62, u), O = Iso(0, 0, u), Z = 10;
      const rail = (a, b, d) => draw(I.ip([[...a, Z], [...b, Z]]), ROD(8, { stroke: CC.graph.l }), d, 700);
      const pkg = (a, b, col, d) => travel(line([I.p(...a, Z + 1), I.p(...b, Z + 1)]), { T: 5400, d }, O.slab(-5, -5, 0, 10, 10, 9, 3, col));
      const cal = tone('#86A8FF');
      return [
        I.shadow(-4, -4, 192, 192, 16, 0.12),
        slide(0, 40, 0, I.slab(-8, -8, 0, 192, 192, Z, 16, CC.paper)),
        rail([58, 90], [76, 90], 500), rail([90, 58], [90, 76], 620), rail([124, 124], [104, 104], 740),
        /* Methods: an interview, two seats and a question passing between */
        slide(0, -40, 700, I.slab(6, 64, Z, 52, 52, 7, 12, FRONT.methods)),
        grow(...I.p(22, 82, Z + 7), 1100, I.cyl(22, 82, Z + 7, 8, 22, CC.paper)),
        grow(...I.p(42, 98, Z + 7), 1200, I.cyl(42, 98, Z + 7, 8, 15, CC.paper)),
        live('shuttle', { x: I.d(18, 14)[0], y: I.d(18, 14)[1], T: 4200, d: 3000 }, I.slab(25, 85, Z + 7, 8, 8, 8, 2.5, CC.graph)),
        /* Products: a calendar grid with one entry moved by the assistant */
        slide(0, -40, 800, I.slab(64, 6, Z, 52, 52, 7, 12, FRONT.products)),
        range(9, k => { const i = k % 3, j = Math.floor(k / 3); return (i === 2 && j === 0) ? '' : fade(1200 + k * 40, I.slab(70 + i * 14.5, 12 + j * 14.5, Z + 7, 11, 11, 2, 3, cal)); }),
        slide(0, -30, 1500, move(...I.d(-29, 0), 2100, I.slab(99, 12, Z + 7, 11, 11, 7, 3, CC.paper), { t: 900 })),
        /* centre: UX research */
        grow(...I.p(90, 90, Z), 900, I.cyl(90, 90, Z, 22, 6, CC.graph)),
        grow(...I.p(90, 90, Z + 6), 1100, I.cyl(90, 90, Z + 6, 14, 30, CC.paper)),
        pkg([60, 90], [76, 90], FRONT.methods, 3400),
        pkg([90, 60], [90, 76], FRONT.products, 4600),
        pkg([126, 126], [104, 104], FRONT.orgs, 5800),
        /* Organizations: a stepped tower, the decision evidence can change */
        slide(0, -40, 900, I.slab(124, 124, Z, 52, 52, 7, 12, FRONT.orgs)),
        gy(...I.p(150, 150, Z + 7), 1500, I.slab(132, 132, Z + 7, 36, 36, 12, 9, CC.paper)),
        gy(...I.p(150, 150, Z + 19), 1750, I.slab(137, 137, Z + 19, 26, 26, 12, 7, CC.yellow)),
        hvm({ hy: -8 }, gy(...I.p(150, 150, Z + 31), 2000, I.slab(142, 142, Z + 31, 16, 16, 12, 5, CC.paper)), I.p(150, 150, Z + 31)),
      ];
    },
  },

  /* Practice · comparing two interview studies */
  practice: {
    vb: [320, 240], ground: 'red',
    desc: 'Two interview studies run side by side as two lanes of question tiles. On one lane a tile turns off the route, the turn a moderator might miss. Each lane ends in a different blue measure: the studies measured different things.',
    svg(c) {
      const I = Iso(160, 60, 1);
      const lane = (y, d) => fade(d, I.slab(4, y, 6, 116, 18, 2, 9, c.g));
      return [
        I.shadow(2, 2, 124, 118, 10, 0.14),
        slide(0, 30, 0, I.slab(0, 0, 0, 124, 118, 6, 12, c.n)),
        lane(20, 300), lane(78, 380),
        [10, 34, 58, 82].map((x, i) => i === 2 ? '' : rise(600 + i * 120, I.slab(x, 23, 8, 12, 12, 7, 3, c.q))),
        [10, 34, 58, 82].map((x, i) => rise(700 + i * 120, I.slab(x, 81, 8, 12, 12, 7, 3, c.q))),
        rise(840, move(...I.d(0, -26), 2200, I.slab(58, 49, 6, 12, 12, 9, 3, c.w), { t: 1100 })),
        hv(P(I.ip([[64, 29, 8], [64, 55, 8]]), ROD(1.5, { 'stroke-dasharray': '2 4' }))),
        grow(...I.p(109, 29, 8), 1500, I.cyl(109, 29, 8, 7, 38, c.p)),
        gy(...I.p(109, 87, 8), 1650, I.slab(102, 80, 8, 14, 14, 16, 4, c.p)),
        travel(line([I.p(8, 29, 15), I.p(96, 29, 15)]), { T: 7000, d: 3600 }, Iso(0, 0, 1).slab(-3, -3, 0, 6, 6, 6, 2, c.n)),
        travel(line([I.p(8, 87, 15), I.p(96, 87, 15)]), { T: 7000, d: 5200 }, Iso(0, 0, 1).slab(-3, -3, 0, 6, 6, 6, 2, c.n)),
      ];
    },
  },

  /* Products · following a delegated action */
  delegated: {
    vb: [320, 240], ground: 'blue',
    desc: 'A calendar grid on a paper platform. One yellow entry slides to a new day, and invitations land on three attendee seats beside it. On one seat a red marker stays: a change someone already made that an undo cannot reverse.',
    svg(c) {
      const I = Iso(146, 56, 1);
      const seats = [[112, 6], [118, 42], [112, 78]];
      return [
        I.shadow(2, 2, 92, 92, 10, 0.14),
        slide(0, 30, 0, I.slab(0, 0, 0, 92, 92, 8, 12, c.n)),
        range(16, k => { const i = k % 4, j = Math.floor(k / 4); return (i === 3 && j === 1) ? '' : fade(300 + k * 30, I.slab(6 + i * 21, 6 + j * 21, 8, 17, 17, 2, 4, c.g)); }),
        slide(0, -30, 900, move(...I.d(-42, 0), 1900, I.slab(69, 27, 8, 17, 17, 7, 4, c.p), { t: 1000 })),
        seats.map(([x, y], i) => grow(...I.p(x, y, 0), 600 + i * 120, I.cyl(x, y, 0, 10, 12, c.n))),
        seats.map(([x, y], i) => draw(I.ip([[78, 35, 15], [x, y, 12]]), ROD(1.4, { 'stroke-dasharray': '2 4' }), 2900 + i * 120, 400)),
        seats.map(([x, y], i) => slide(0, -24, 3100 + i * 150, I.slab(x - 5, y - 5, 12, 10, 10, 4, 2.5, c.p))),
        pop(...I.p(118, 42, 16), 3900, live('blink', { T: 3600, d: 5200, lo: 0.4 }, I.cyl(118, 42, 16, 4, 8, c.w))),
      ];
    },
  },

  /* Organizations · the service case: a shorter form, the same time */
  service: {
    vb: [320, 240], ground: 'yellow',
    desc: 'A form stands as a stack of five paper pages beside a blue column for the time applicants spend. Two pages lift away and the form is shorter, but the column keeps its height, marked by a red cap.',
    svg(c) {
      const I = Iso(158, 64, 1);
      const page = (k, d) => slide(0, -30, d, I.slab(14, 18, 8 + k * 8, 46, 62, 5, 6, c.n));
      return [
        I.shadow(2, 2, 120, 104, 10, 0.14),
        slide(0, 30, 0, I.slab(0, 0, 0, 120, 104, 8, 12, c.q)),
        [0, 1, 2].map(k => page(k, 300 + k * 140)),
        [3, 4].map(k => hide(2500 + (4 - k) * 160, page(k, 300 + k * 140), { t: 500 })),
        grow(...I.p(94, 50, 8), 700, gy(...I.p(94, 50, 8), 700, I.cyl(94, 50, 8, 13, 42, c.p), { t: 1200 })),
        pop(...I.p(94, 50, 50), 3300, live('blink', { T: 4200, d: 4600, lo: 0.5 }, I.cyl(94, 50, 50, 13, 3, c.w))),
        fade(3500, P(I.ip([[60, 18, 49], [81, 50, 49]]), ROD(1.5, { 'stroke-dasharray': '2 4' }))),
      ];
    },
  },


  /* Craft · the interview lanes, on the Craft lens's yellow */
  get craft() { return { ...ARS_ART.practice, ground: 'yellow' }; },

  /* Systems · stored records, a pipeline and an index, with one claim traced */
  systems: {
    vb: [320, 240], ground: 'blue',
    desc: 'Nine stored records stand in a grid on a paper platform. A rail carries yellow packages from the records into a tall index column. A dashed trace runs from the top of the column back to the one record a claim came from, capped in red.',
    svg(c) {
      const I = Iso(160, 54, 1), O = Iso(0, 0, 1), Z = 6;
      const xs = [12, 33, 54], ys = [60, 81, 102], hs = [12, 16, 9, 10, 20, 14, 16, 9, 12];
      const rail = [[66, 81, Z + 0.5], [98, 81, Z + 0.5], [98, 44, Z + 0.5]];
      return [
        I.shadow(2, 2, 124, 124, 10, 0.14),
        slide(0, 30, 0, I.slab(0, 0, 0, 124, 124, Z, 12, c.n)),
        draw(I.ip(rail), ROD(5, { stroke: CC.graph.l }), 500, 700),
        range(9, k => { const x = xs[k % 3], y = ys[Math.floor(k / 3)]; return grow(...I.p(x, y, Z), 400 + k * 70, I.cyl(x, y, Z, 5.5, hs[k], c.q)); }),
        grow(...I.p(98, 28, Z), 900, I.cyl(98, 28, Z, 14, 42, c.q, { top: CC.yellow.t })),
        [0, 1].map(i => travel(line(rail.map(q => I.p(q[0], q[1], q[2] + 1))), { T: 6400, d: 2600 + i * 3200 }, O.slab(-3.5, -3.5, 0, 7, 7, 7, 2, c.p))),
        fade(2600, P(I.ip([[98, 28, Z + 42], [33, 81, Z + 23]]), ROD(1.5, { 'stroke-dasharray': '2 4' }))),
        pop(...I.p(33, 81, Z + 20), 2400, live('blink', { T: 4200, d: 4600, lo: 0.5 }, I.cyl(33, 81, Z + 20, 5.5, 3, c.w))),
      ];
    },
  },

  /* Influence · evidence reaches an open choice and one option rises */
  influence: {
    vb: [320, 240], ground: 'red',
    desc: 'Blue evidence packages travel along a rail toward a dark red platform holding two options. While the choice is still open, one option rises as a yellow stepped tower; the other stays low.',
    svg(c) {
      const I = Iso(160, 60, 1), O = Iso(0, 0, 1), Z = 6;
      const rail = [[4, 56, Z + 0.5], [72, 56, Z + 0.5]];
      return [
        I.shadow(2, 2, 124, 112, 10, 0.14),
        slide(0, 30, 0, I.slab(0, 0, 0, 124, 112, Z, 12, c.n)),
        draw(I.ip(rail), ROD(5, { stroke: CC.graph.l }), 400, 700),
        slide(0, -30, 600, I.slab(74, 16, Z, 44, 80, 5, 9, c.q)),
        slide(0, -24, 900, I.slab(84, 26, Z + 5, 24, 24, 6, 5, c.n)),
        slide(0, -24, 1000, I.slab(84, 62, Z + 5, 24, 24, 6, 5, c.n)),
        gy(...I.p(96, 74, Z + 11), 2400, I.slab(86, 64, Z + 11, 20, 20, 20, 4, c.w)),
        gy(...I.p(96, 74, Z + 31), 2700, I.slab(89.5, 67.5, Z + 31, 13, 13, 16, 3, c.w)),
        [0, 1].map(i => travel(line(rail.map(q => I.p(q[0], q[1], q[2] + 1))), { T: 5600, d: 1600 + i * 2800 }, O.slab(-4, -4, 0, 8, 8, 8, 2.5, c.p))),
        hv(P(I.ip([[72, 56, Z + 4], [96, 74, Z + 46]]), ROD(1.5, { 'stroke-dasharray': '2 4' }))),
      ];
    },
  },

  /* Worked example · what is holding up onboarding (synthetic records) */
  onboarding: {
    vb: [560, 320], ground: 'sky',
    desc: 'Four record types stand behind a platform of twenty-seven case tiles: an interview, a support case, an operations extract and a policy rule. Eleven tiles rise in yellow, the delayed cases that stopped at verification in the fictional sample.',
    svg(c) {
      const I = Iso(178, 104, 1.6), O = Iso(0, 0, 1.6);
      const R = seeded(11), picks = new Set(); while (picks.size < 11) picks.add(Math.floor(R() * 27));
      const recs = [
        x => I.cyl(x + 11, -41, 0, 10, 18, CC.verm),
        x => I.slab(x, -52, 0, 22, 22, 12, 6, CC.paper),
        x => I.slab(x, -52, 0, 22, 22, 9, 6, CC.yellow),
        x => I.slab(x, -52, 0, 22, 22, 24, 6, c.q),
      ];
      return [
        recs.map((f, i) => slide(0, -30, 200 + i * 120, f(8 + i * 48))),
        recs.map((f, i) => draw(I.ip([[19 + i * 48, -30, 0], [19 + i * 48, 0, 0]]), ROD(3, { stroke: CC.paper.t }), 900 + i * 100, 400)),
        I.shadow(2, 2, 186, 66, 10, 0.16),
        slide(0, 30, 300, I.slab(0, 0, 0, 186, 66, 8, 12, c.n)),
        range(27, k => {
          const i = k % 9, j = Math.floor(k / 9), x = 7 + i * 19.6, y = 7 + j * 19;
          return picks.has(k)
            ? G({}, fade(700 + k * 30, I.slab(x, y, 8, 14, 14, 2, 3.5, c.g)), gy(...I.p(x + 7, y + 7, 8), 2300 + [...picks].indexOf(k) * 90, I.slab(x, y, 8, 14, 14, 14, 3.5, CC.yellow)))
            : fade(700 + k * 30, I.slab(x, y, 8, 14, 14, 2, 3.5, c.g));
        }),
        recs.map((f, i) => chase({ T: 6400, d: 4400 + i * 1600 }, I.disc(19 + i * 48, -41, [18, 12, 9, 24][i] + 0.5, 5, F(CC.paper.t)))),
      ];
    },
  },

  /* Lab · change one interpretation, follow the decision */
  lab: {
    vb: [320, 240], ground: 'lilac',
    desc: 'Three source accounts stand on the left, each topped by its label. The middle label changes from blue to red; the two tally columns trade heights, and the decision block on the right changes colour with them.',
    svg(c) {
      const I = Iso(160, 62, 1), Tm = { T: 9000, d: 3800 };
      const acct = [[18, 20], [18, 56], [18, 92]];
      const cols = (b, r) => [I.slab(60, 28, 6, 14, 14, b, 4, CC.cobalt), I.slab(60, 70, 6, 14, 14, r, 4, CC.verm)];
      const dec = col => I.slab(92, 44, 6, 24, 24, 10, 6, col);
      return [
        I.shadow(2, 2, 124, 116, 10, 0.14),
        slide(0, 30, 0, I.slab(0, 0, 0, 124, 116, 6, 12, c.n)),
        acct.map(([x, y], i) => grow(...I.p(x, y, 6), 400 + i * 120, I.cyl(x, y, 6, 9, 16, c.q))),
        slide(0, -24, 900, I.slab(12, 14, 22, 12, 12, 4, 3, CC.cobalt)),
        slide(0, -24, 1000, G({}, live('swapA', Tm, I.slab(12, 50, 22, 12, 12, 4, 3, CC.cobalt)), live('swapB', Tm, I.slab(12, 50, 22, 12, 12, 4, 3, CC.verm)))),
        slide(0, -24, 1100, I.slab(12, 86, 22, 12, 12, 4, 3, CC.verm)),
        rise(1500, G({}, live('swapA', Tm, cols(26, 13)), live('swapB', Tm, cols(13, 26)))),
        rise(2000, G({}, live('swapA', Tm, dec(CC.cobalt)), live('swapB', Tm, dec(CC.verm)))),
        hv(P(I.ip([[18, 56, 26], [67, 77, 20]]) + I.ip([[67, 77, 20], [104, 56, 16]]), ROD(1.5, { 'stroke-dasharray': '2 4' }))),
      ];
    },
  },

  /* Tools · following a task across products (illustrative, not data) */
  tools: {
    vb: [320, 240], ground: 'green',
    desc: 'A field of identical product blocks with a lane along the front. A task travels the lane, and three blocks rise in yellow where documentation supports it. The arrangement is illustrative and does not represent catalogue data.',
    svg(c) {
      const I = Iso(160, 52, 1), O = Iso(0, 0, 1);
      const up = new Set([5 * 0 + 1, 5 * 2 + 3, 5 * 4 + 2]);
      return [
        I.shadow(2, 2, 124, 134, 10, 0.14),
        slide(0, 30, 0, I.slab(0, 0, 0, 124, 134, 6, 12, c.n)),
        fade(300, I.slab(6, 118, 6, 112, 10, 2, 5, c.g)),
        range(25, k => {
          const i = k % 5, j = Math.floor(k / 5), x = 9 + i * 22, y = 9 + j * 22;
          return up.has(k)
            ? gy(...I.p(x + 7, y + 7, 6), 2200 + [...up].indexOf(k) * 300, I.slab(x, y, 6, 14, 14, 22, 4, c.p))
            : rise(400 + k * 30, I.slab(x, y, 6, 14, 14, 6, 4, c.q));
        }),
        travel(line([I.p(10, 123, 8), I.p(114, 123, 8)]), { T: 8000, d: 3400 }, O.slab(-4, -4, 0, 8, 8, 8, 2, c.p)),
      ];
    },
  },

  /* Perspectives · the Thursday decision: a finding that arrives late */
  thursday: {
    vb: [320, 240], ground: 'cream',
    desc: 'A blue finding travels toward a decision column, but a red gate has already closed in front of it. The finding stops at the gate; the decision behind it is already in place.',
    svg(c) {
      const I = Iso(160, 66, 1);
      return [
        I.shadow(2, 2, 124, 100, 10, 0.14),
        slide(0, 30, 0, I.slab(0, 0, 0, 124, 100, 6, 12, c.n)),
        fade(300, I.slab(4, 44, 6, 116, 14, 2, 6, c.g)),
        grow(...I.p(100, 51, 6), 500, I.cyl(100, 51, 6, 14, 22, c.q, { top: CC.yellow.t })),
        slide(0, -30, 800, I.slab(66, 18, 6, 6, 6, 34, 3, c.q)),
        slide(0, -30, 900, I.slab(66, 78, 6, 6, 6, 34, 3, c.q)),
        slide(0, -30, 1100, I.slab(66, 18, 40, 6, 66, 6, 3, c.q)),
        gy(...I.p(69, 51, 6), 1500, I.slab(67, 26, 6, 4, 52, 26, 2, c.w)),
        move(...I.d(-48, 0), 2200, live('breathe', { s: 1.04, T: 5000, d: 4200 }, I.slab(44, 44, 8, 14, 14, 14, 4, c.p), I.p(51, 51, 8)), { t: 1800 }),
      ];
    },
  },
};

/* one plate as a figure; `reuse` lets an Atlas plate appear on the site */
function arsFigure(key, cls = '', crop = '', ground = '', desc = '') {
  const a = { ...ARS_ART[key] }, g = ground || a.ground;
  if (desc) a.desc = desc;
  const body = [a.svg(g ? aPal(g) : null)].flat(Infinity).join('');
  return `<figure class="fig art-c ars-fig ${cls}" style="--g:${g ? ARS_G[g] : 'transparent'}" role="img" aria-label="${esc(a.desc)}"><svg viewBox="${crop || `0 0 ${a.vb[0]} ${a.vb[1]}`}" aria-hidden="true" focusable="false">${body}</svg></figure>`;
}
function atlasFigure(id, dom, cls = '') {
  const a = DIR_C.art[id];
  const body = [a.svg(cPal(dom))].flat(Infinity).join('');
  return `<figure class="fig art-c ars-fig ${cls}" style="--g:${GROUNDS[dom]}" role="img" aria-label="${esc(a.desc)}"><svg viewBox="0 0 320 240" aria-hidden="true" focusable="false">${body}</svg></figure>`;
}
/* the mark: a joined triptych. AI · RE · STRA in three rounded boxes: yellow
   with ink text, blue and red with white text, the order the lenses read in. The name
   sits to the right in the header and below it in the footer. */
function arsLogo(stack = false) {
  return `<span class="lg${stack ? ' lg-st' : ''}"><span class="lg-b" aria-hidden="true"><b class="y">AI</b><b class="b">RE</b><b class="r">STRA</b></span><span class="lg-n">AI Research <br>Strategy</span></span>`;
}
