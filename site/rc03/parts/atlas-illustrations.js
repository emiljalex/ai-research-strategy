'use strict';
/* ==========================================================================
   CORE · shared geometry primitives, motion wrappers, isometric projection
   and the motion engine used by all three directions.

   Timeline contract (every illustration follows it):
     Phase A · Construction   0 – ~1800 ms   elements are drawn / assembled
     Phase B · Operation   ~1800 – ~4200 ms   the method performs once
     Phase C · Life            ~4200 ms →     seamless, restrained loops
     Phase D · Interaction     on hover/focus loops accelerate, hidden
                               relationships (.hv / .hvm) are revealed
   Rule: one animated property per element. Positional transforms live in
   SVG attributes on inner groups; CSS animations live on wrapper groups.
   ========================================================================== */


const PHASES = { build: 0, operate: 1800, live: 4200, end: 9000 };

/* ---------- attribute + element builders ---------- */
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const MS = ['d', 't', 'T'], PX = ['x', 'y', 'hx', 'hy', 'o'], DEG = ['r', 'hr'];
const sv = (o = {}) => Object.entries(o).filter(([, v]) => v != null).map(([k, v]) => {
  if (typeof v === 'string') return `--${k}:${v}`;
  if (MS.includes(k)) return `--${k}:${Math.round(v)}ms`;
  if (PX.includes(k)) return `--${k}:${+v.toFixed(2)}px`;
  if (DEG.includes(k)) return `--${k}:${v}deg`;
  return `--${k}:${v}`;
}).join(';');
const at = (o = {}) => Object.entries(o).map(([k, v]) => (v == null || v === false) ? '' : ` ${k}="${v}"`).join('');
const el = (tag, o, inner) => inner == null ? `<${tag}${at(o)}/>` : `<${tag}${at(o)}>${inner}</${tag}>`;
const G = (o, ...kids) => el('g', o || {}, kids.flat().join(''));
const C = (cx, cy, r, o = {}) => el('circle', { cx, cy, r, ...o });
const R = (x, y, w, h, rx = 0, o = {}) => el('rect', { x, y, width: w, height: h, rx, ...o });
const P = (d, o = {}) => el('path', { d, ...o });
const E = (cx, cy, rx, ry, o = {}) => el('ellipse', { cx, cy, rx, ry, ...o });
const TX = (x, y, s, o = {}) => el('text', { x, y, ...o }, esc(s));
const range = (n, fn) => Array.from({ length: n }, (_, i) => fn(i));
const fx = n => +(+n).toFixed(1);

/* ---------- paint presets ---------- */
const F = (c, o = {}) => ({ fill: c, ...o });
const S = (c, w = 10, o = {}) => ({ fill: 'none', stroke: c, 'stroke-width': w, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', ...o });
const FS = (f, s, w = 4, o = {}) => ({ fill: f, stroke: s, 'stroke-width': w, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', ...o });

/* ---------- geometry helpers ---------- */
const polar = (cx, cy, r, deg) => [fx(cx + r * Math.cos(deg * Math.PI / 180)), fx(cy + r * Math.sin(deg * Math.PI / 180))];
const arc = (cx, cy, r, a0, a1) => {
  const [x0, y0] = polar(cx, cy, r, a0), [x1, y1] = polar(cx, cy, r, a1);
  const large = Math.abs(a1 - a0) % 360 > 180 ? 1 : 0, sweep = a1 > a0 ? 1 : 0;
  return `M${x0} ${y0}A${r} ${r} 0 ${large} ${sweep} ${x1} ${y1}`;
};
const ring = (cx, cy, r, a0 = -90) => { const [x0, y0] = polar(cx, cy, r, a0), [x1, y1] = polar(cx, cy, r, a0 + 180); return `M${x0} ${y0}A${r} ${r} 0 1 1 ${x1} ${y1}A${r} ${r} 0 1 1 ${x0} ${y0}`; };
const rrect = (x, y, w, h, r) => `M${x + r} ${y}H${x + w - r}A${r} ${r} 0 0 1 ${x + w} ${y + r}V${y + h - r}A${r} ${r} 0 0 1 ${x + w - r} ${y + h}H${x + r}A${r} ${r} 0 0 1 ${x} ${y + h - r}V${y + r}A${r} ${r} 0 0 1 ${x + r} ${y}Z`;
const halfDisc = (cx, cy, r, a0) => { const [x0, y0] = polar(cx, cy, r, a0), [x1, y1] = polar(cx, cy, r, a0 + 180); return `M${x0} ${y0}A${r} ${r} 0 0 1 ${x1} ${y1}Z`; };
const quarter = (cx, cy, r, a0) => { const [x0, y0] = polar(cx, cy, r, a0), [x1, y1] = polar(cx, cy, r, a0 + 90); return `M${cx} ${cy}L${x0} ${y0}A${r} ${r} 0 0 1 ${x1} ${y1}Z`; };
const poly = pts => 'M' + pts.map(p => p.map(fx).join(' ')).join('L') + 'Z';
const line = pts => 'M' + pts.map(p => p.map(fx).join(' ')).join('L');
const wave = (x, y, w, amp, cycles, n = 48, ph = 0) => line(range(n + 1, i => [x + i * w / n, y + Math.sin(ph + i / n * cycles * Math.PI * 2) * amp * (0.55 + 0.45 * Math.sin(i / n * Math.PI))]));
const seeded = seed => () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;

/* ---------- motion wrappers ----------
   d = delay (ms from the moment the figure starts), t = duration           */
const ORG = (x, y) => (x == null ? '' : `transform-origin:${fx(x)}px ${fx(y)}px;`);
const K = (kind, style, ...kids) => G({ class: `k k-${kind}`, style }, ...kids);
const draw = (d, o, delay = 0, dur = 800, ex = {}) => P(d, { ...o, pathLength: 1, class: 'k k-draw', style: sv({ d: delay, t: dur, ...ex }) });
const pop = (x, y, delay, kids, o = {}) => K('pop', ORG(x, y) + sv({ d: delay, t: o.t ?? 620, s: o.s }), kids);
const grow = (x, y, delay, kids, o = {}) => K('grow', ORG(x, y) + sv({ d: delay, t: o.t ?? 760 }), kids);
const gx = (x, y, delay, kids, o = {}) => K('gx', ORG(x, y) + sv({ d: delay, t: o.t ?? 760 }), kids);
const gy = (x, y, delay, kids, o = {}) => K('gy', ORG(x, y) + sv({ d: delay, t: o.t ?? 760 }), kids);
const slide = (dx, dy, delay, kids, o = {}) => K('slide', sv({ x: dx, y: dy, d: delay, t: o.t ?? 820 }), kids);
const move = (dx, dy, delay, kids, o = {}) => K('move', sv({ x: dx, y: dy, d: delay, t: o.t ?? 900, e: o.e }), kids);
const spin = (x, y, r, delay, kids, o = {}) => K('spin', ORG(x, y) + sv({ r, d: delay, t: o.t ?? 900 }), kids);
const fade = (delay, kids, o = {}) => K('fade', sv({ d: delay, t: o.t ?? 600 }), kids);
const hide = (delay, kids, o = {}) => K('hide', 'opacity:0;' + sv({ d: delay, t: o.t ?? 400 }), kids);
/* rise: a short ease-out lift with fade; the serious register's default entrance */
const rise = (delay, kids, o = {}) => K('rise', sv({ d: delay, t: o.t ?? 700 }), kids);
/* morph: the path's own geometry changes from `from` to `to` (both must share commands).
   Browsers without CSS `d` support show the final geometry. */
const morph = (from, to, delay, dur, paint) => P(to, { ...paint, class: 'k k-morph', style: `--m0:path('${from}');` + sv({ d: delay, t: dur }) });
/* chase: a module lights briefly once per cycle; staggered delays make a travelling light */
const chase = (vars, kids) => G({ class: 'lv lv-chase', style: sv(vars) }, kids);
/* hold: travel along a path, pausing at --h (a checkpoint) */
const hold = (path, vars, kids) => G({ class: 'lv lv-hold', style: `offset-path:path('${path}');` + sv(vars) }, kids);
/* tint: the wrapper owns the final paint; children must not set their own */
const tint = (delay, from, to, kids, o = {}) => G({ class: `k k-${o.stroke ? 'tints' : 'tint'}`, [o.stroke ? 'stroke' : 'fill']: to, style: sv({ d: delay, t: o.t ?? 500, f0: from }) }, kids);
/* life loops */
const live = (name, vars, kids, origin) => G({ class: `lv lv-${name}`, style: (origin ? ORG(...origin) : '') + sv(vars) }, kids);
const travel = (path, vars, kids) => G({ class: 'lv lv-travel', style: `offset-path:path('${path}');` + sv(vars) }, kids);
/* interaction layer */
const hv = (...kids) => G({ class: 'hv' }, ...kids);
const hvm = (vars, kids, origin) => G({ class: 'hvm', style: (origin ? ORG(...origin) : '') + sv(vars) }, kids);

/* ---------- isometric projection (direction C) ---------- */
/* projection and outline are adjustable so iterations can re-render the same
   plates: ISO_C/ISO_S set the axis angle, ISO_STYLE the default outline */
let ISO_C = 0.8660254, ISO_S = 0.5;
const ISO_STYLE = { ink: '#141414', sw: 0 };  /* unlined by default */
function withIso(opt, fn) {
  const keep = [ISO_C, ISO_S, ISO_STYLE.ink, ISO_STYLE.sw];
  if (opt.angle) { ISO_C = Math.cos(opt.angle * Math.PI / 180); ISO_S = Math.sin(opt.angle * Math.PI / 180); }
  if (opt.ink !== undefined) ISO_STYLE.ink = opt.ink;
  if (opt.sw !== undefined) ISO_STYLE.sw = opt.sw;
  try { return fn(); } finally { [ISO_C, ISO_S, ISO_STYLE.ink, ISO_STYLE.sw] = keep; }
}
let GRAD = 0;
function Iso(ox, oy, u = 1, ink = ISO_STYLE.ink, sw = ISO_STYLE.sw) {
  const p = (x, y, z = 0) => [ox + (x - y) * ISO_C * u, oy + (x + y) * ISO_S * u - z * u];
  const pt = (x, y, z) => p(x, y, z).map(fx).join(' ');
  const d = (dx, dy, dz = 0) => [fx((dx - dy) * ISO_C * u), fx((dx + dy) * ISO_S * u - dz * u)];
  const plane = z => `matrix(${ISO_C * u} ${ISO_S * u} ${-ISO_C * u} ${ISO_S * u} ${fx(ox)} ${fx(oy - z * u)})`;
  const ip = pts => 'M' + pts.map(q => pt(...q)).join('L');
  const ipoly = pts => ip(pts) + 'Z';
  const OUT = sw ? { stroke: ink, 'stroke-width': sw, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' } : {};
  const NS = { 'vector-effect': 'non-scaling-stroke' };
  /* side gradient: lit side to shaded side, blended across the rounded
     front corner (bandPx wide) so edges read as rounded, not cut */
  const sideGrad = (lx, fxp, rx, col, bandPx = 0) => {
    const W = (rx - lx) || 1, id = `ig${++GRAD}`, f = Math.max(0.02, Math.min(0.98, (fxp - lx) / W));
    const b = Math.min(0.45, bandPx / W), a0 = Math.max(0, f - b), a1 = Math.min(1, f + b);
    return [id, `<defs><linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${fx(lx)}" y1="0" x2="${fx(rx)}" y2="0"><stop offset="0" stop-color="${col.l}"/><stop offset="${a0.toFixed(3)}" stop-color="${col.l}"/><stop offset="${a1.toFixed(3)}" stop-color="${col.r}"/><stop offset="1" stop-color="${col.r}"/></linearGradient></defs>`];
  };
  /* corner radius: never sharper than a fifth of the part's short side */
  const round = (r, w, dp) => Math.max(0.01, Math.min(Math.max(r, Math.min(w, dp) * 0.22), 12, w / 2, dp / 2));
  /* rounded slab: rounded-rect footprint (x,y,w,dp) at height z, thickness h */
  const slab = (x, y, z, w, dp, h, r, col, o = {}) => {
    const rr = round(r, w, dp), k = 0.70711;
    const Lp = [x + rr - rr * k, y + dp - rr + rr * k], Rp = [x + w - rr + rr * k, y + rr - rr * k], Fp = [x + w - rr + rr * k, y + dp - rr + rr * k];
    const [id, defs] = sideGrad(p(...Lp, z)[0], p(...Fp, z)[0], p(...Rp, z)[0], col, rr * u * 0.75);
    const fillSide = `url(#${id})`;
    const bare = o.noStroke || !sw, out = bare ? {} : OUT;
    return defs +
      G({ transform: plane(z) }, R(x, y, w, dp, rr, { fill: fillSide, ...out, ...NS })) +
      P(ipoly([[...Lp, z], [...Rp, z], [...Rp, z + h], [...Lp, z + h]]), { fill: fillSide }) +
      (bare ? '' : P(`M${pt(...Lp, z)}L${pt(...Lp, z + h)}M${pt(...Rp, z)}L${pt(...Rp, z + h)}`, OUT)) +
      G({ transform: plane(z + h) }, R(x, y, w, dp, rr, { fill: col.t, ...out, ...NS, opacity: o.topOpacity }));
  };
  /* vertical cylinder */
  const cyl = (cx, cy, z, r, h, col, o = {}) => {
    const [X, Y0] = p(cx, cy, z), Y1 = Y0 - h * u, rx = r * ISO_C * Math.SQRT2 * u, ry = r * ISO_S * Math.SQRT2 * u;
    const [id, defs] = sideGrad(X - rx, X - rx * 0.1, X + rx, col, rx * 0.8);
    return defs + P(`M${fx(X - rx)} ${fx(Y1)}L${fx(X - rx)} ${fx(Y0)}A${fx(rx)} ${fx(ry)} 0 0 0 ${fx(X + rx)} ${fx(Y0)}L${fx(X + rx)} ${fx(Y1)}Z`, { fill: `url(#${id})`, ...OUT }) +
      E(fx(X), fx(Y1), fx(rx), fx(ry), { fill: o.top || col.t, ...OUT });
  };
  /* flat ellipse on a plane (shadow, socket, ring) */
  const disc = (cx, cy, z, r, paint) => { const [X, Y] = p(cx, cy, z); return E(fx(X), fx(Y), fx(r * ISO_C * Math.SQRT2 * u), fx(r * ISO_S * Math.SQRT2 * u), paint); };
  const shadow = (x, y, w, dp, r = 6, op = 0.13) => G({ transform: plane(0) }, R(x, y, w, dp, round(r, w, dp), { fill: '#141414', opacity: op }));
  return { p, pt, d, plane, ip, ipoly, slab, cyl, disc, shadow, OUT, NS, ink };
}

/* ==========================================================================
   MOTION ENGINE
   - viewport-gated construction with staggered starts
   - offscreen pausing without rewinding finished one-shots
   - global pause / speed / static representation
   - hover/focus acceleration of loops, scrubbing for observation
   ========================================================================== */
const Motion = (() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const st = { rate: 1, paused: false, static: reduce.matches, hotRate: 2.6 };
  const queue = []; let draining = false;
  const listeners = new Set();
  const anims = f => (f.getAnimations ? f.getAnimations({ subtree: true }) : []);
  const isLoop = a => a.effect && a.effect.getTiming().iterations === Infinity;
  const endOf = a => a.effect ? a.effect.getComputedTiming().endTime : 0;

  const io = new IntersectionObserver(entries => entries.forEach(e => {
    const f = e.target;
    f._vis = e.isIntersecting;
    if (e.isIntersecting) { if (!f._started) enqueue(f); else if (!st.paused && !f._scrubbed) resume(f); }
    else suspend(f);
  }), { threshold: 0.18 });

  function enqueue(f) { if (!queue.includes(f)) queue.push(f); if (!draining) drain(); }
  function drain() {
    const f = queue.shift();
    if (!f) { draining = false; return; }
    draining = true;
    if (f.isConnected && f._vis) start(f);
    setTimeout(drain, f._vis ? 150 : 0);
  }
  function start(f) {
    f._started = true; f._scrubbed = false; f._held = null;
    f.classList.toggle('static', st.static);
    f.classList.remove('on'); void f.getBoundingClientRect(); f.classList.add('on');
    f._t0 = performance.now();
    if (!st.static) requestAnimationFrame(() => applyRate(f));
    emit(f);
  }
  function applyRate(f) {
    const hot = f.classList.contains('hot');
    anims(f).forEach(a => { a.playbackRate = st.rate * (hot && isLoop(a) ? st.hotRate : 1); });
    if (st.paused || !f._vis) suspend(f);
  }
  function suspend(f) {
    const run = anims(f).filter(a => a.playState === 'running');
    run.forEach(a => a.pause());
    f._held = (f._held || []).concat(run);
  }
  function resume(f) {
    (f._held || []).forEach(a => { try { if (a.currentTime < endOf(a)) a.play(); } catch (e) { } });
    f._held = null;
  }
  function observe(root) { root.querySelectorAll('.fig').forEach(f => { if (!f._obs) { f._obs = true; io.observe(f); bindHover(f); } }); }
  function bindHover(f) {
    const host = f.closest('[data-hover-host]') || f;
    const on = () => setHot(f, true), off = () => setHot(f, false);
    host.addEventListener('pointerenter', on); host.addEventListener('pointerleave', off);
    host.addEventListener('focusin', on); host.addEventListener('focusout', off);
  }
  function setHot(f, v) {
    f.classList.toggle('hot', v);
    if (st.static) return;
    anims(f).forEach(a => { if (isLoop(a)) a.playbackRate = st.rate * (v ? st.hotRate : 1); });
  }
  function replay(f) { f._started = false; if (f._vis !== false) start(f); }
  function replayAll(root = document) { root.querySelectorAll('.fig.on').forEach(f => { if (f._vis) start(f); }); }
  function setPaused(v) {
    st.paused = v;
    document.querySelectorAll('.fig.on').forEach(f => v ? suspend(f) : (f._vis && !f._scrubbed && resume(f)));
    emit();
  }
  function setRate(r) { st.rate = r; document.querySelectorAll('.fig.on').forEach(applyRateKeepState); emit(); }
  function applyRateKeepState(f) { const hot = f.classList.contains('hot'); anims(f).forEach(a => { a.playbackRate = r0(a, hot); }); }
  const r0 = (a, hot) => st.rate * (hot && isLoop(a) ? st.hotRate : 1);
  function setStatic(v) {
    st.static = v;
    document.querySelectorAll('.fig').forEach(f => { f.classList.toggle('static', v); if (f._started && !v && f._vis) start(f); });
    emit();
  }
  /* scrub: freeze every animation of a figure at time t (ms since start) */
  function scrub(f, t) {
    if (st.static) return;
    if (!f.classList.contains('on')) start(f);
    f._scrubbed = true;
    anims(f).forEach(a => { a.pause(); a.currentTime = t; });
    emit(f);
  }
  function release(f) {
    f._scrubbed = false;
    if (st.paused) return;
    anims(f).forEach(a => { if (a.currentTime < endOf(a)) a.play(); });
    emit(f);
  }
  /* current time of a figure: any animation shares the same start */
  function now(f) {
    const a = anims(f); if (!a.length) return 0;
    const run = a.find(x => x.playState === 'running' && isLoop(x)) || a.find(x => x.playState === 'running');
    return run ? run.currentTime : Math.max(...a.map(x => x.currentTime || 0));
  }
  function emit(f) { listeners.forEach(fn => fn(st, f)); }
  reduce.addEventListener('change', e => setStatic(e.matches));
  return { st, observe, replay, replayAll, setPaused, setRate, setStatic, scrub, release, now, start, on: fn => listeners.add(fn) };
})();

/* ==========================================================================
   ASSEMBLIES  (spatial assemblies, unlined, full-chroma Bauhaus colour)
   320 × 240 isometric plates on solid domain grounds. Methods are built from
   slabs, cylinders, rails and gate frames in a strict 30° projection with
   three-tone shading, no outline and generously rounded corners. Paper and
   stone objects, blue for what the method acts on, red for exceptions,
   yellow where blue or red would disappear into the ground.
   Motion: parts drop and slide along the projection axes, stacks separate,
   objects pass through frames. Nothing floats or bobs; life is movement
   along rails.
   ========================================================================== */
/* Bauhaus palette, at full chroma: three primaries, their tints, two
   secondaries, warm paper and a light stone for structure. Black is kept for
   thin rods only. Each colour has a top (t), lit side (l) and shaded side (r):
   with no outline, form is carried by these three tones. */
const CC = {
  paper: { t: '#FFFBF2', l: '#EDE4D3', r: '#D2C6B0' },
  stone: { t: '#A9A398', l: '#8C867C', r: '#6F6A61' },
  graph: { t: '#CFC8BC', l: '#B4AC9F', r: '#978F83' },
  ink: { t: '#4A4844', l: '#33312E', r: '#22211F' },
  cobalt: { t: '#4F84FF', l: '#1F5BE0', r: '#1543A9' },
  verm: { t: '#FF6B52', l: '#EE3B2A', r: '#B9281C' },
  yellow: { t: '#FFD94D', l: '#FFC20E', r: '#D89A00' },
  grey: { t: '#C2BCB2', l: '#A7A096', r: '#8A847A' },
};
/* domain grounds: blue, red and yellow at full strength and as tints,
   violet, green and lilac, and one warm paper */
const GROUNDS = ['#1F5BE0', '#FFE27A', '#EE3B2A', '#FFC20E', '#9CC3FF', '#FFA48E', '#6C4CE0', '#F2E6CC', '#C5B6FF', '#19A463'];
const DARK_GROUNDS = [0, 2, 6, 9];
const shade = (hex, f) => '#' + [1, 3, 5].map(i => Math.round(parseInt(hex.slice(i, i + 2), 16) * f).toString(16).padStart(2, '0')).join('');
const tone = hex => ({ t: hex, l: shade(hex, 0.86), r: shade(hex, 0.7) });
/* per-domain role mapping: blue is what the method acts on, red the
   exception, stone the structure; yellow stands in where blue or red would
   disappear into the ground */
const cPal = dom => {
  /* structure takes a deep shade of the ground itself, so every plate is
     one colour family plus its accents: never black, never grey on colour */
  const deep = DARK_GROUNDS.includes(dom) || dom === 3;
  const q = dom === 1 ? tone('#D99A00') : tone(shade(GROUNDS[dom], deep ? 0.72 : 0.64));
  const base = { p: CC.cobalt, q, w: CC.verm, n: CC.paper, g: CC.graph };
  if (dom === 0 || dom === 6 || dom === 9) return { ...base, p: CC.yellow };
  if (dom === 2) return { ...base, w: CC.yellow };
  return base;
};
const INK = '#2B2A28';
/* thin rods and guides: round ends, never an outline */
const ROD = (w, o = {}) => S(INK, w, { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', ...o });
/* flat planes drawn as polygons: a same-colour stroke rounds their corners */
const SOFT = (fill, edge, w = 6) => ({ fill, stroke: edge || fill, 'stroke-width': w, 'stroke-linejoin': 'round' });
const pad2 = n => String(n).padStart(2, '0');

const DIR_C = {
  id: 'c', key: 'C', name: 'Assemblies', family: 'Spatial assemblies', vb: [320, 240],
  art: {
    R001: {
      desc: 'Evidence blocks slide along three rails into a central plinth. The block that could change the choice is yellow, and the decision lands on the plinth as a yellow disc.',
      svg(c) {
        const I = Iso(160, 62);
        const cube = (x, y, col) => I.slab(x, y, 10, 12, 12, 12, 2, col);
        const mv = (dx, dy, delay, kids) => { const [sx, sy] = I.d(dx, dy, 0); return move(sx, sy, delay, kids, { t: 1000 }); };
        return [
          I.shadow(4, 4, 120, 120, 6, 0.12),
          slide(0, 30, 0, I.slab(0, 0, 0, 120, 120, 8, 6, c.n)),
          fade(300, G({}, I.slab(6, 55, 8, 40, 10, 2, 1.5, c.g), I.slab(55, 6, 8, 10, 40, 2, 1.5, c.g), I.slab(74, 55, 8, 40, 10, 2, 1.5, c.g))),
          slide(0, -40, 500, mv(-26, 0, 1900, cube(34, 54, c.q))),
          slide(0, -40, 600, mv(0, -26, 2000, cube(54, 34, c.p))),
          grow(...I.p(60, 60, 8), 800, I.cyl(60, 60, 8, 17, 22, c.n)),
          pop(...I.p(60, 60, 30), 1200, I.cyl(60, 60, 30, 20, 6, c.q)),
          hvm({ hy: -12 }, slide(0, -70, 2600, I.cyl(60, 60, 36, 20, 9, c.p), { t: 700 })),
          slide(0, -40, 700, mv(26, 0, 2100, cube(74, 54, c.q))),
          travel(line([I.p(4, 60, 10), I.p(36, 60, 10)]), { T: 4400, d: 4300 }, Iso(0, 0).slab(-3, -3, 0, 6, 6, 4, 1, c.n)),
        ];
      },
    },
    R003: {
      desc: 'A three-layer stack separates. The proposition slab rises to expose the pegs it rests on; one socket is conspicuously empty, ringed in red.',
      svg(c) {
        const I = Iso(160, 104);
        const pegs = [[35, 35, c.p], [85, 35, c.n], [35, 85, c.n]];
        const [, lift] = I.d(0, 0, 40);
        return [
          I.shadow(14, 14, 100, 100, 6, 0.12),
          slide(0, 40, 0, I.slab(10, 10, 0, 100, 100, 12, 6, c.n)),
          slide(0, -40, 250, I.slab(10, 10, 12, 100, 100, 10, 6, c.q)),
          pegs.map(([x, y, col], i) => pop(...I.p(x, y, 22), 2100 + i * 120, I.cyl(x, y, 22, 8, 12, col))),
          pop(...I.p(85, 85, 22), 2500, G({}, I.disc(85, 85, 22, 8, F(INK, { opacity: 0.55 })), live('blink', { T: 5200, d: 4200, lo: 0.45 }, I.disc(85, 85, 22, 11, S(c.w.l, 3))))),
          hvm({ hy: -14 }, move(0, -lift, 1900, slide(0, -60, 600, I.slab(10, 10, 62, 100, 100, 12, 6, c.p)), { t: 1100 })),
        ];
      },
    },
    R010: {
      desc: 'Five audio columns, three transcript tiles and three video frames ride three parallel tracks. A translucent registration plane slides across them and ejects a single evidence block where the blue parts coincide.',
      svg(c) {
        const I = Iso(150, 52);
        const plane = I.ipoly([[70, -8, 0], [70, 112, 0], [70, 112, 40], [70, -8, 40]]);
        const [mx, my] = I.d(-56, 0, 0);
        return [
          [0, 40, 80].map((y, i) => slide(0, 30, i * 150, I.slab(0, y, 0, 140, 22, 5, 3, c.n))),
          [10, 22, 26, 16, 12].map((h, i) => { const x = 18 + i * 26; return gy(...I.p(x, 11, 5), 400 + i * 70, I.cyl(x, 11, 5, 6, h, i === 2 ? c.p : c.q)); }),
          range(3, i => fade(600 + i * 90, I.slab(14 + i * 44, 44, 5, 26, 14, 3, 1.5, i === 1 ? c.p : c.q))),
          range(3, i => slide(0, -20, 800 + i * 90, I.slab(24 + i * 44, 82, 5, 3, 18, 18, 1, i === 1 ? c.p : c.n))),
          pop(...I.p(64, 128, 0), 3300, I.slab(58, 122, 0, 14, 14, 14, 2, c.p)),
          hv(P(I.ip([[70, 11, 26], [64, 128, 14]]) + I.ip([[70, 51, 8], [64, 128, 14]]), S(INK, 1.5, { 'stroke-dasharray': '2 4' }))),
          live('shuttle', { x: I.d(10, 0, 0)[0], y: I.d(10, 0, 0)[1], T: 5200, d: 4400 }, move(mx, my, 1900, fade(1300, P(plane, { ...SOFT(c.p.l, c.p.l, 6), opacity: 0.4 })), { t: 1300 })),
        ];
      },
    },
    R016: {
      desc: 'Four identical blocks fill their platform. A yellow cylinder arrives that does not fit, and an extension docks beside the platform to give the exception a place.',
      svg(c) {
        const I = Iso(140, 66);
        const cubes = [[0, 0], [1, 0], [0, 1], [1, 1]];
        const [ex, ey] = I.d(40, 0, 0), [hx, hy] = I.d(36, -10, 36);
        return [
          I.shadow(2, 2, 92, 92, 5),
          slide(0, 30, 0, I.slab(0, 0, 0, 90, 90, 10, 5, c.n)),
          cubes.map(([i, j], k) => slide(0, -36, 250 + k * 120, I.slab(10 + i * 40, 10 + j * 40, 10, 30, 30, 26, 2, c.q))),
          slide(ex, ey, 1900, I.slab(94, 18, 0, 50, 56, 10, 5, c.n), { t: 900 }),
          hv(G({ transform: I.plane(10.5) }, R(92, 14, 56, 64, 5, S(INK, 1.5, { 'stroke-dasharray': '3 4', 'vector-effect': 'non-scaling-stroke' })))),
          slide(60, -10, 1100, move(hx, hy, 2600, I.cyl(118, 46, 10, 11, 24, c.w), { t: 900 })),
        ];
      },
    },
    R022: {
      desc: 'Columns of observations rise from a base. An estimate disc settles on a pole above them, held inside a translucent interval slab that slowly widens and narrows.',
      svg(c) {
        const I = Iso(108, 120);
        const hs = [10, 22, 38, 52, 36, 20, 8];
        return [
          I.shadow(2, 2, 140, 40, 4),
          slide(0, 30, 0, I.slab(0, 0, 0, 140, 40, 6, 4, c.n)),
          hs.map((h, i) => gy(...I.p(14 + i * 18, 19, 6), 300 + i * 110, I.slab(8 + i * 18, 12, 6, 12, 14, h, 2, i === 3 ? c.q : c.p), { t: 900 })),
          draw(I.ip([[67, 19, 58], [67, 19, 96]]), ROD(3), 1900, 500),
          hv(P(I.ip([[67, 19, 6], [67, 19, 58]]), S(INK, 1.5, { 'stroke-dasharray': '2 4' }))),
          hvm({ hs: 1.15 }, live('breathe', { s: 1.08, T: 7000, d: 4200 }, gx(...I.p(67, 19, 80), 2500, G({ opacity: 0.6 }, I.slab(36, 12, 78, 62, 14, 4, 3, c.q)), { t: 900 })), I.p(67, 19, 80)),
          slide(0, -60, 2300, I.cyl(67, 19, 88, 11, 7, c.w), { t: 700 }),
        ];
      },
    },
    R028: {
      desc: 'One tile drops onto each tier of a three-tier terrace of role platforms. A puck then walks the reconstructed route, while a red tile slides down a chute as the exception.',
      svg(c) {
        const I = Iso(104, 94, 1.4);
        const tiers = [[0, 0, 40], [46, 0, 22], [92, 0, 4]];
        const tiles = [[[14, 14]], [[60, 14]], [[106, 14]]];
        const cols = [c.q, c.p, c.q];
        const pts = tiles.flatMap((t, i) => t.map(([x, y]) => I.p(x + 8, y + 8, tiers[i][2] + 13)));
        const route = line(pts);
        let k = 0;
        return [
          tiers.map(([x, y, z], i) => G({}, I.shadow(x + 2, y + 2, 44, 44, 4, 0.1), slide(0, 30, i * 150, I.slab(x, y, z, 44, 44, 8, 4, c.n)),
            tiles[i].map(([tx, ty]) => { const j = k++; const r = seeded(j * 7 + 3); return move(fx((r() - 0.5) * 90), fx(-30 - r() * 50), 1900 + j * 120, fade(400 + j * 90, I.slab(tx, ty, z + 8, 16, 16, 5, 1.5, cols[j])), { t: 900 }); }))),
          draw(I.ip([[66, 40, 30], [60, 78, 0]]), S(c.w.l, 3), 3200, 500),
          move(...I.d(-10, -40, 30), 3400, I.slab(54, 72, 0, 12, 12, 4, 1.5, c.w), { t: 700 }),
          draw(route, ROD(2.5), 3000, 900),
          travel(route, { T: 5200, d: 4200 }, Iso(0, 0).cyl(0, 0, 0, 5, 5, c.p)),
        ];
      },
    },
    R042: {
      desc: 'Wireframe, mid-fidelity and finished layers press together, then separate into an exploded device whose top layer carries a single switch that flips.',
      svg(c) {
        const I = Iso(155, 92, 1.3);
        const [, d18] = I.d(0, 0, 18);
        return [
          I.shadow(22, 2, 70, 100, 5),
          hvm({ hy: 0 }, slide(0, -30, 0, I.slab(20, 0, 0, 70, 100, 5, 5, c.n, { topOpacity: 0.55 }))),
          hvm({ hy: -5 }, move(0, d18, 1900, slide(0, -50, 300, I.slab(20, 0, 24, 70, 100, 5, 5, c.n)), { t: 900 })),
          hvm({ hy: -10 }, move(0, d18 * 2, 1900, G({},
            slide(0, -60, 600, I.slab(20, 0, 48, 70, 100, 6, 5, c.q)),
            fade(1200, I.slab(34, 16, 54, 40, 10, 2, 1.5, c.n)),
            pop(...I.p(48, 58, 54), 2700, I.slab(34, 50, 54, 40, 16, 4, 6, c.n)),
            live('step', { x: I.d(-22, 0, 0)[0], y: I.d(-22, 0, 0)[1], T: 5600, d: 4200 }, move(...I.d(-22, 0, 0), 3000, pop(...I.p(64, 58, 58), 2800, I.cyl(64, 58, 58, 6, 6, c.p)), { t: 600 })),
          ), { t: 900 })),
        ];
      },
    },
    R046: {
      desc: 'A human platform and an AI platform are joined by a bridge through an approval gate. A work block crosses only while the red barrier is raised.',
      svg(c) {
        const I = Iso(142, 66, 1.35);
        const [ax, ay] = I.d(82, 0, 0);
        return [
          I.shadow(2, 32, 40, 40, 4), I.shadow(92, 32, 40, 40, 4),
          slide(0, 30, 0, I.slab(0, 30, 0, 40, 40, 10, 4, c.n)),
          grow(...I.p(18, 50, 10), 400, I.cyl(18, 50, 10, 10, 26, c.q)),
          fade(600, I.slab(40, 44, 4, 50, 12, 4, 1.5, c.g)),
          slide(0, -30, 800, I.slab(63, 40, 8, 4, 4, 30, 1, c.n)),
          live('shuttle', { x: ax, y: ay, T: 6400, d: 4300 }, move(ax, ay, 2300, pop(...I.p(14, 46, 10), 1900, I.slab(8, 44, 10, 10, 10, 10, 1.5, c.p)), { t: 1100 })),
          live('gate', { y: I.d(0, 0, 14)[1], T: 6400, d: 4300 }, fade(1000, I.slab(64, 42, 14, 2, 16, 3, 0.5, c.w))),
          slide(0, -30, 900, I.slab(63, 58, 8, 4, 4, 30, 1, c.n)),
          slide(0, -30, 1100, I.slab(61, 38, 38, 8, 26, 4, 1, c.g)),
          slide(0, 30, 200, I.slab(92, 30, 0, 40, 40, 10, 4, c.n)),
          pop(...I.p(110, 50, 10), 600, I.slab(100, 40, 10, 20, 20, 20, 2, c.p)),
          draw(I.ip([[18, 50, 46], [110, 50, 40]]), S(c.w.l, 2), 3300, 500),
        ];
      },
    },
    R047: {
      desc: 'Three agent modules stand on a shared base, linked by conduits to a central state tower. Work blocks travel the conduits and wait at the tower for the red human checkpoint.',
      svg(c) {
        const I = Iso(160, 54);
        const cond = [[[23, 36, 12], [23, 65, 12], [56, 65, 12]], [[107, 36, 12], [107, 65, 12], [74, 65, 12]], [[36, 107, 12], [65, 107, 12], [65, 74, 12]]];
        const cube = Iso(0, 0).slab(-4, -4, 0, 8, 8, 8, 1, c.n);
        return [
          I.shadow(4, 4, 130, 130, 6, 0.1),
          slide(0, 30, 0, I.slab(0, 0, 0, 130, 130, 8, 6, c.n)),
          cond.map((p, i) => G({}, draw(I.ip(p), ROD(9, { stroke: c.g.r }), 800 + i * 150, 600), draw(I.ip(p), ROD(4, { stroke: c.g.t }), 800 + i * 150, 600))),
          slide(0, -40, 300, I.slab(10, 10, 8, 26, 26, 30, 3, c.q)),
          slide(0, -40, 400, I.slab(94, 10, 8, 26, 26, 20, 3, c.q)),
          grow(...I.p(65, 65, 8), 600, I.cyl(65, 65, 8, 13, 40, c.p)),
          cond.map((p, i) => G({ class: 'lv lv-travel', style: `offset-path:path('${I.ip(p)}');` + sv({ T: 4800, d: 2000 + i * 1600, sd: '50%' }) }, cube)),
          slide(0, -40, 500, I.slab(10, 94, 8, 26, 26, 24, 3, c.q)),
          pop(...I.p(105, 105, 8), 900, G({}, I.cyl(105, 105, 8, 14, 4, c.w), I.cyl(105, 105, 12, 7, 18, c.w))),
          hv(P(I.ip([[105, 105, 30], [65, 65, 48]]), S(c.w.l, 2, { 'stroke-dasharray': '2 4' }))),
        ];
      },
    },
    R059: {
      desc: 'Successive versions stack as offset slabs, all pierced by one vertical spine. A ring slides down the spine from the newest version to the original, passing each red decision marker.',
      svg(c) {
        const I = Iso(171, 80, 1.3);
        const vs = [[0, 40, 0, c.n], [10, 30, 18, c.n], [20, 20, 36, c.q], [30, 10, 54, c.p]];
        const top = I.p(50, 60, 84), bot = I.p(50, 60, 2);
        const rod = (z0, z1, d0) => draw(I.ip([[50, 60, z0], [50, 60, z1]]), ROD(4), d0, 300);
        return [
          I.shadow(2, 42, 70, 70, 5),
          vs.map(([x, y, z, col], i) => G({}, slide(0, -50, i * 220, I.slab(x, y, z, 70, 70, 6, 5, col)), rod(z + 6, i < 3 ? vs[i + 1][2] : 84, 1100 + i * 150),
            pop(...I.p(x + 56, y + 14, z + 6), 2000 + i * 120, I.cyl(x + 56, y + 14, z + 6, 4, 6, c.w)))),
          pop(...top, 1800, C(...top.map(fx), 5, F(INK))),
          travel(`M${fx(top[0])} ${fx(top[1])}V${fx(bot[1])}`, { T: 4400, d: 2400, sd: '20%' }, E(0, 0, 10, 5.8, S(c.w.l, 3.5))),
        ];
      },
    },
    R065: {
      desc: 'A floor of source tiles extrudes one row into columns, and their profile is projected onto the wall behind as a flat, readable chart.',
      svg(c) {
        const I = Iso(153, 118, 1.35);
        const hs = [30, 50, 22];
        const wall = I.ipoly([[-4, -12, 0], [86, -12, 0], [86, -12, 72], [-4, -12, 72]]);
        const tiles = [];
        for (let s = 0; s <= 4; s++) for (let i = 0; i < 3; i++) { const j = s - i; if (j >= 0 && j < 3) tiles.push([i, j]); }
        return [
          fade(0, P(wall, SOFT(c.n.l, c.n.l, 8))),
          hs.map((h, i) => gy(...I.p(i * 28 + 12, -12, 0), 2700 + i * 120, P(I.ipoly([[i * 28 + 4, -12, 0], [i * 28 + 20, -12, 0], [i * 28 + 20, -12, h], [i * 28 + 4, -12, h]]), SOFT(i === 1 ? c.w.l : c.p.l, null, 5)))),
          tiles.map(([i, j], k) => j === 2
            ? G({}, pop(...I.p(i * 28 + 12, j * 28 + 12, 0), 200 + k * 60, I.slab(i * 28, j * 28, 0, 24, 24, 4, 2, c.n)), gy(...I.p(i * 28 + 12, j * 28 + 24, 4), 1900 + i * 140, I.slab(i * 28 + 3, j * 28 + 3, 4, 18, 18, hs[i], 2, i === 1 ? c.w : c.p), { t: 900 }))
            : pop(...I.p(i * 28 + 12, j * 28 + 12, 0), 200 + k * 60, I.slab(i * 28, j * 28, 0, 24, 24, 4, 2, j === 1 && i === 1 ? c.q : c.n))),
          fade(2600, P(hs.map((h, i) => I.ip([[i * 28 + 12, 68, h + 4], [i * 28 + 12, -12, h]])).join(''), S(INK, 1.5, { 'stroke-dasharray': '2 4' }))),
          hv(P(I.ip([[-4, 82, 0], [86, 82, 0]]), S(c.w.l, 2))),
        ];
      },
    },
    R072: {
      desc: 'A conveyor carries assorted objects through two gate frames. Uniform blocks emerge at the far end while a rejected piece drops through a chute into the review bin.',
      svg(c) {
        const I = Iso(143, 73, 1.3);
        const O = Iso(0, 0, 1.3);
        const beltPath = line([I.p(-4, 55, 8), I.p(156, 55, 8)]);
        const badPath = line([I.p(-4, 55, 8), I.p(44, 55, 8), I.p(52, 92, 8), I.p(52, 108, 12)]);
        const raw = [O.cyl(0, 0, 0, 6, 10, c.q), O.slab(-4, -4, 0, 8, 8, 16, 1, c.n), O.cyl(0, 0, 0, 8, 3, c.g)];
        const item = (i, d0, sd) => G({ class: 'lv lv-travel', style: `offset-path:path('${beltPath}');` + sv({ T: 6400, d: d0, sd: sd + '%' }) },
          G({ class: 'lv lv-raw', style: sv({ T: 6400, d: d0 }) }, raw[i]), G({ class: 'lv lv-std', style: sv({ T: 6400, d: d0 }) }, O.slab(-6, -6, 0, 12, 12, 12, 1.5, c.p)));
        const gate = (x, d0) => [slide(0, -30, d0, I.slab(x, 38, 8, 4, 4, 30, 1, c.g))];
        const gateF = (x, d0) => [slide(0, -30, d0, I.slab(x, 70, 8, 4, 4, 30, 1, c.g)), slide(0, -30, d0 + 100, I.slab(x - 2, 36, 38, 8, 40, 4, 1, x > 70 ? c.p : c.n))];
        return [
          gate(48, 600), gate(100, 700),
          slide(0, 30, 0, I.slab(0, 40, 0, 156, 30, 8, 4, c.g)),
          draw(I.ip([[46, 70, 8], [52, 96, 2]]), S(c.w.l, 4), 900, 500),
          item(0, 1900, 6), item(1, 4033, 28), item(2, 6166, 50),
          travel(badPath, { T: 6400, d: 3000, sd: '96%' }, O.slab(-5, -5, 0, 10, 10, 8, 1, c.w)),
          gateF(48, 600), gateF(100, 700),
          slide(0, 30, 300, I.slab(36, 96, 0, 32, 26, 14, 3, c.w, { topOpacity: 0.35 })),
          pop(...I.p(146, 30, 0), 3600, I.slab(140, 22, 0, 13, 13, 13, 1.5, c.p)),
          hv(P(line([I.p(146, 28, 16), I.p(0, 55, 24)]), S(INK, 1.5, { 'stroke-dasharray': '2 5' }))),
        ];
      },
    },
  },

  /* hero: the library as one object. A single paper plinth carries ten
     domain towers in the domain colours. Height is the number of skills in
     the domain; the ink base of each tower is the share already prototyped.
     The domain number is printed on each top face. Life: one cobalt package
     travels the front lane of the plinth. */
  hero(domains) {
    const u = 1.5, I = Iso(183, 124, u), O = Iso(0, 0, u);
    const PITCH = 60, FP = 34, BASE = 10, UNIT = 4.5;
    const DARK = DARK_GROUNDS;
    const cells = domains.map(d => ({ d, x: (d.index % 5) * PITCH + 3, y: Math.floor(d.index / 5) * PITCH + 3 }));
    cells.sort((a, b) => (a.x + a.y) - (b.x + b.y));
    const lane = line([I.p(-8, 106, BASE), I.p(292, 106, BASE)]);
    return `<svg viewBox="0 0 600 450" aria-hidden="true">` + [
      I.shadow(-10, -10, 312, 132, 8, 0.12),
      slide(0, 40, 0, I.slab(-14, -14, 0, 308, 128, BASE, 6, CC.paper)),
      cells.map((c, k) => {
        const H = c.d.total * UNIT, Hp = c.d.prototyped * UNIT, col = tone(GROUNDS[c.d.index]);
        const base = tone(shade(GROUNDS[c.d.index], 0.7));
        const ztop = BASE + H;
        return G({},
          gy(...I.p(c.x + FP / 2, c.y + FP / 2, BASE), 500 + k * 110, G({},
            Hp ? I.slab(c.x, c.y, BASE, FP, FP, Hp, 2, base) : '',
            I.slab(c.x, c.y, BASE + Hp, FP, FP, H - Hp, 2, col),
          ), { t: 900 }),
          fade(1700 + k * 80, G({ transform: I.plane(ztop) }, TX(c.x + FP / 2, c.y + FP / 2, pad2(c.d.index + 1), { class: 'hero-lab', 'text-anchor': 'middle', 'dominant-baseline': 'central', fill: DARK.includes(c.d.index) ? '#F7F4EE' : INK }))));
      }),
      travel(lane, { T: 12000, d: 3600 }, O.slab(-5, -5, 0, 10, 10, 7, 1.5, CC.cobalt)),
    ].flat(3).join('') + '</svg>';
  },

  workflow(steps) {
    const n = steps.length, I = Iso(71, 150, 1);
    const pos = steps.map((_, i) => [i * 82 - 18, -i * 82 - 18, 0]);
    const tops = pos.map(([x, y, z]) => I.p(x + 18, y + 18, z + 8));
    let d = `M${tops[0].map(fx).join(' ')}`;
    for (let i = 1; i < n; i++) { const a = tops[i - 1], b = tops[i]; d += `Q${fx((a[0] + b[0]) / 2)} ${fx(Math.min(a[1], b[1]) - 46)} ${fx(b[0])} ${fx(b[1])}`; }
    const T = 15000, hd = 100 / n;
    const kf = steps.map((_, i) => `${fx(i * hd)}%,${fx(i * hd + hd * 0.55)}%{offset-distance:${fx(i / (n - 1) * 100)}%}`).join('') + '100%{offset-distance:100%}';
    const cols = steps.map(() => CC.paper);
    return `<svg viewBox="0 92 1000 126" aria-hidden="true"><style>@keyframes wfC{${kf}}</style>` + [
      pos.map(([x, y, z], i) => G({}, I.shadow(x + 2, y + 2, 36, 36, 4, 0.1), slide(0, -40, i * 140, I.slab(x, y, z, 36, 36, 8, 4, cols[i])))),
      pos.map(([x, y, z], i) => fade(500 + i * 140, TX(fx(I.p(x + 18, y + 18, z)[0]), fx(I.p(x + 18, y + 18, z)[1] + 40), String(i + 1).padStart(2, '0'), { class: 'wf-num', 'text-anchor': 'middle' }))),
      G({ class: 'lv lv-wf', style: `offset-path:path('${d}');animation-name:wfC;` + sv({ T, d: 2000 }) }, Iso(0, 0, 1).slab(-6, -6, 0, 12, 12, 12, 1.5, CC.cobalt)),
    ].flat(3).join('') + '</svg>';
  },

  prims: {
    evidence: c => { const I = Iso(60, 40); return [0, 1, 2].map(i => slide(0, -40, i * 180, I.slab(i * 24, 20 + (i % 2) * 6, 0, 16, 16, 16, 2, i === 1 ? c.p : c.q))); },
    interpretation: c => { const I = Iso(60, 50); return [[0, 0, 0], [20, 0, 0], [0, 20, 0], [10, 10, 16]].map(([x, y, z], i) => move(...I.d((i - 1.5) * 18, 0, 20), 1000 + i * 120, fade(i * 100, I.slab(x, y, z, 18, 18, 14, 2, i === 3 ? c.p : c.n)), { t: 800 })); },
    provenance: c => { const I = Iso(60, 70); return [slide(0, -30, 0, I.slab(0, 0, 0, 40, 40, 5, 4, c.n)), draw(I.ip([[20, 20, 5], [20, 20, 52]]), ROD(3), 500, 400), slide(0, -30, 200, I.slab(0, 0, 40, 40, 40, 5, 4, c.p)), travel(line([I.p(20, 20, 60), I.p(20, 20, 0)]), { T: 3000, d: 1200, sd: '30%' }, E(0, 0, 9, 5, S(c.w.l, 3)))]; },
    uncertainty: c => { const I = Iso(60, 44); return [pop(60, 70, 0, live('breathe', { s: 1.08, T: 4400, d: 900 }, G({ opacity: 0.55 }, I.slab(0, 0, 0, 50, 50, 18, 4, c.p)), [60, 70])), G({ transform: I.plane(18) }, R(-6, -6, 62, 62, 5, S(INK, 1.4, { 'stroke-dasharray': '3 4', 'vector-effect': 'non-scaling-stroke' })))]; },
    judgment: c => { const I = Iso(60, 64); return [pop(...I.p(20, 20, 0), 0, I.cyl(20, 20, 0, 18, 16, c.n)), slide(0, -60, 600, I.cyl(20, 20, 16, 20, 10, c.w), { t: 700 })]; },
    validation: c => { const I = Iso(30, 50); const O = Iso(0, 0); const path = line([I.p(0, 20, 0), I.p(70, 20, 0)]); return [slide(0, -30, 0, I.slab(33, 4, 0, 4, 4, 32, 1, c.g)), G({ class: 'lv lv-travel', style: `offset-path:path('${path}');` + sv({ T: 3200, d: 600, sd: '20%' }) }, G({ class: 'lv lv-raw2', style: sv({ T: 3200, d: 600 }) }, O.slab(-6, -6, 0, 12, 12, 12, 2, c.n)), G({ class: 'lv lv-std2', style: sv({ T: 3200, d: 600 }) }, O.slab(-6, -6, 0, 12, 12, 12, 2, c.p))), slide(0, -30, 100, G({}, I.slab(33, 34, 0, 4, 4, 32, 1, c.g), I.slab(31, 2, 32, 8, 38, 4, 1, c.g)))]; },
    transformation: c => { const I = Iso(60, 66); return [pop(60, 60, 0, G({}, live('swapA', { T: 4400, d: 1200 }, I.cyl(20, 20, 0, 16, 26, c.n)), live('swapB', { T: 4400, d: 1200 }, I.slab(6, 6, 0, 28, 28, 26, 3, c.p))))]; },
  },
};

/* generated by sync-ars-data.mjs from the Atlas registry (hash 8ef1d313763f)
   and the Tools Atlas editorial workflows. Do not edit by hand. */

/* generated by sync-tools-data.mjs from the Tools Atlas web export, release 2026.11.25-r2
   (research snapshot 2026-11-25). Documentation-based; no hands-on tests. Do not edit by hand. */

/* generated by sync-tools-data.mjs: [wordmark, aspect, needs dark tile, icon, icon needs dark tile] per product */

/* generated by sync-library.mjs from the AI Research Skills library (read-only). Do not edit by hand. */
