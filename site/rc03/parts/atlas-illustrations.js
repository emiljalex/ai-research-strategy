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
  function observe(root) { root.querySelectorAll('.fig:not(.skill-fig)').forEach(f => { if (!f._obs) { f._obs = true; io.observe(f); bindHover(f); } }); }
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
