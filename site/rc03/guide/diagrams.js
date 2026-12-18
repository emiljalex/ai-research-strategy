/* ============================================================
   ISO: a small isometric drawing kit in the site's visual language
   (paper platforms, primary colours, rounded slabs, two-tone sides)
   ============================================================ */
const ISO = (() => {
  const C = 0.8660254, S = 0.5, Q = Math.SQRT1_2;
  const P = (x, y, z = 0) => [(x - y) * C, (x + y) * S - z];
  const f = n => Math.round(n * 10) / 10;
  let gid = 0;
  const COL = {
    paper: ['#FFFBF2', '#EDE4D3', '#D2C6B0'],
    cream: ['#F7EEDC', '#E6D9BF', '#CDBD9F'],
    stone: ['#B4AC9F', '#A0988B', '#857D71'],
    ink: ['#2A2825', '#1B1A18', '#0F0E0D'],
    y: ['#FFC20E', '#F0AD00', '#C98F00'],
    b: ['#1F5BE0', '#1A4CC0', '#133A94'],
    r: ['#EE3B2A', '#D52E1E', '#A91F13'],
    sky: ['#9CC3FF', '#7FA9EC', '#5F88CC'],
    white: ['#FFFFFF', '#F1EBDF', '#DCD3C2']
  };
  const pal = c => (typeof c === 'string' ? COL[c] : c);
  /* rounded rectangle in the ground plane at height z, as a screen-space path */
  function rr(x, y, w, d, r, z) {
    r = Math.min(r, w / 2, d / 2);
    const pts = [];
    const arc = (cx, cy, a0) => { for (let i = 0; i <= 5; i++) { const a = (a0 + i * 18) * Math.PI / 180; pts.push(P(cx + r * Math.cos(a), cy + r * Math.sin(a), z)); } };
    arc(x + w - r, y + r, 270); arc(x + w - r, y + d - r, 0); arc(x + r, y + d - r, 90); arc(x + r, y + r, 180);
    return 'M' + pts.map(p => f(p[0]) + ' ' + f(p[1])).join('L') + 'Z';
  }
  /* a slab: rounded box with lit left side and shaded right side */
  function slab(x, y, z, w, d, h, c, r = 6, extra = '') {
    const [top, sl, sr] = pal(c);
    const id = 'iso' + (++gid);
    const L = P(x + r - r * Q, y + d - r + r * Q), Rt = P(x + w - r + r * Q, y + r - r * Q), F = P(x + w - r + r * Q, y + d - r + r * Q);
    const t = Math.max(0.001, Math.min(0.999, (F[0] - L[0]) / (Rt[0] - L[0])));
    const g = `<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${f(L[0])}" y1="0" x2="${f(Rt[0])}" y2="0"><stop offset="0" stop-color="${sl}"/><stop offset="${t.toFixed(3)}" stop-color="${sl}"/><stop offset="${t.toFixed(3)}" stop-color="${sr}"/><stop offset="1" stop-color="${sr}"/></linearGradient>`;
    const band = `M${f(L[0])} ${f(L[1] - z - h)}L${f(Rt[0])} ${f(Rt[1] - z - h)}L${f(Rt[0])} ${f(Rt[1] - z)}L${f(L[0])} ${f(L[1] - z)}Z`;
    return `<g${extra}><defs>${g}</defs><path d="${rr(x, y, w, d, r, z)}" fill="url(#${id})"/><path d="${band}" fill="url(#${id})"/><path d="${rr(x, y, w, d, r, z + h)}" fill="${top}"/></g>`;
  }
  /* a vertical cylinder */
  function cyl(cx, cy, z, rad, h, c, extra = '') {
    const [top, sl, sr] = pal(c);
    const id = 'iso' + (++gid);
    const [sx, sy] = P(cx, cy, z);
    const rx = rad * 1.2247, ry = rad * 0.7071;
    const g = `<linearGradient id="${id}" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="${sl}"/><stop offset=".5" stop-color="${sl}"/><stop offset=".5" stop-color="${sr}"/><stop offset="1" stop-color="${sr}"/></linearGradient>`;
    const body = `M${f(sx - rx)} ${f(sy - h)}L${f(sx - rx)} ${f(sy)}A${f(rx)} ${f(ry)} 0 0 0 ${f(sx + rx)} ${f(sy)}L${f(sx + rx)} ${f(sy - h)}Z`;
    return `<g${extra}><defs>${g}</defs><path d="${body}" fill="url(#${id})"/><ellipse cx="${f(sx)}" cy="${f(sy - h)}" rx="${f(rx)}" ry="${f(ry)}" fill="${top}"/></g>`;
  }
  /* a soft shadow footprint */
  const shadow = (x, y, z, w, d, r = 8, o = 0.1) => `<path d="${rr(x + 4, y + 4, w, d, r, z)}" fill="#141414" opacity="${o}"/>`;
  /* a cube drawn around the origin, for moving things */
  const cube = (s, c) => slab(-s / 2, -s / 2, 0, s, s, s, c, Math.max(1.5, s / 6));
  return { P, f, rr, slab, cyl, shadow, cube, COL, pal };
})();


/* Reuse the same captions and artwork on the homepage and chapter pages. */
const FCOL = { speed: 'y', scale: 'b', reach: 'r', ready: 'k' };
const CAPTIONS = {
  ...Object.fromEntries(FORCE_ORDER.map(k => [k, FORCES[k].cap])),
  ready: 'AI relies on what your records preserve.'
};

function plate(k, opening = false) {
  // Build each layer in its own ground plane. All labels stay in the HTML.
  const flat = (x,y,size,depth,r,top,left,right,outline='none') => {
    const half=size/2, corner=half-(1-Math.SQRT1_2)*r;
    const a=corner*2, b=corner*.92;
    const edge=(s,fill)=>`<path d="M0 0L${s*a} 0v${depth}L0 ${b+depth}Z" fill="${fill}"/>`;
    const plane=(offset,fill,stroke)=>`<rect x="${-half}" y="${-half}" width="${size}" height="${size}" rx="${r}" fill="${fill}" stroke="${stroke}" stroke-width="1" transform="matrix(1 .46 -1 .46 0 ${offset})"/>`;
    return `<g transform="translate(${x} ${y})">${plane(depth,left,'none')}<path d="M0 0L${a} 0v${depth}L0 ${b+depth}Z" fill="${right}"/>${edge(-1,left)}${plane(0,top,outline)}</g>`;
  };
  const white = (x,y,s,h,r=4)=>flat(x,y,s,h,r,'#fffefa','#e8e4dc','#cfcac1');
  const disk=(x,y,rad,h,top,side)=>`<g transform="translate(${x} ${y})"><ellipse cy="${h}" rx="${rad}" ry="${rad*.46}" fill="${side}"/><rect x="${-rad}" width="${2*rad}" height="${h}" fill="${side}"/><ellipse rx="${rad}" ry="${rad*.46}" fill="${top}"/></g>`;
  const colors={
    speed:['#ffc516','#ecaa06','#d48b00'],
    scale:['#2463ee','#194fc9','#143b9d'],
    reach:['#f34936','#d93423','#b9281d']
  };
  let art='';
  if(k==='ready') {
    for(let i=2;i>=0;i--){
      art+=flat(0,1+i*7,142,3.5,12,'#fff','#e1dfd8','#cccac6','#d8d7d2');
    }
    art+='<g transform="matrix(1 .46 -1 .46 0 1)">';
    art+='<rect x="-48" y="-46" width="58" height="9" rx="3" fill="#a4a4a0"/>';
    ['#ffc20e','#1f5be0','#ee3b2a'].forEach((color,i)=>{
      const y=i*24-20;
      art+=`<g class="record" style="--i:${i}"><rect x="-48" y="${y}" width="14" height="14" rx="3.5" fill="${color}"/><rect x="-24" y="${y+3}" width="${i===1?56:73}" height="8" rx="3" fill="#dbdad5"/></g>`;
    });
    art+='</g>';
  } else {
    art+=flat(0,0,142,9,12,...colors[k]);
    if(k==='speed'){
      // Inset the full animated stack in its local plane, before projection.
      const inset=opening?' translate(-11.6 5.4) scale(.93)':'';
      art+='<g transform="matrix(1 -.46 1 .46 0 -5)'+inset+'">';
      for(let i=0;i<3;i++) {
        const x=-51+i*34;
        const arrow='M0 -34 Q-1 -37 3 -37 H17 Q20 -37 22 -34 L44 -3 Q46 0 44 3 L22 34 Q20 37 17 37 H3 Q-1 37 0 34 L22 0Z';
        art+=`<g transform="translate(${x} 0)"><g class="fast" style="--i:${i}">${Array.from({length:10},(_,a)=>`<path d="${arrow}" transform="translate(${(a-9)*.56} ${(9-a)*.56})" fill="${a===9?'#fffdf7':a===0?'#dc9d07':'#eddab0'}"/>`).join('')}</g></g>`;
      }
      art+='</g>';
    }
    if(k==='scale'){
      const items=[];
      for(let i=-1;i<=1;i++) for(let j=-1;j<=1;j++) items.push([i,j]);
      items.sort((a,b)=>(a[0]+a[1])-(b[0]+b[1])).forEach(([i,j])=>{
        const x=(i-j)*37, y=(i+j)*17.02, center=!i&&!j;
        art+=`<g transform="translate(${x} ${y})">${flat(1,2,28,1,5,'#1642ae','#1642ae','#1642ae')}<g class="multiple" style="--i:${i+j+2}">${center?flat(0,-17,26,17,3,'#ffce35','#ffb80d','#e29200'):white(0,-10,26,10)}</g></g>`;
      });
    }
    if(k==='reach'){
      const places=[[-86,0],[-43,-34],[42,-34],[86,0],[43,34],[-43,34]];
      art+='<g fill="none" stroke="#fff" stroke-width="2"><ellipse class="wave" rx="91" ry="42"/><ellipse opacity=".6" stroke-dasharray="3 5" rx="86" ry="39.5"/>';
      places.forEach(([x,y])=>{ art+=`<path d="M0 0L${x} ${y}"/>`; });
      art+='</g>';
      places.forEach(([x,y],i)=>{art+=`<g transform="translate(${x} ${y})"><g class="satellite" style="--i:${i}">${disk(0,-7,11,7,'#fff','#ebd2c7')}</g></g>`;});
      art+=disk(0,-8,26,8,'#fffcf7','#e4d5c7')+disk(0,-15,15,7,'#ffce35','#eda505');
    }
  }
  return `<svg class="plate plate-${k}" viewBox="-155 -75 310 172" aria-hidden="true" focusable="false"><g class="object">${art}</g></svg>`;
}
function rsSlips(){
  const {slab,shadow}=ISO;
  const paper=['#FFFFFC','#EAE8E2','#D5D3CC'];
  const marks=['#FFC728','#2863EB','#F44835'];
  let a=shadow(-52,-44,0,104,88,7,.10);
  for(let i=0;i<3;i++) a+=slab(-52,-44,i*7,104,88,5,paper,7);
  a+='<g transform="matrix(.866 .5 -.866 .5 0 -20)">';
  a+='<rect x="-37" y="-32" width="48" height="7" rx="2" fill="#a3a5a4"/>';
  marks.forEach((color,i)=>{
    a+=`<g class="rs-entry" style="--i:${i}"><rect x="-37" y="${i*18-15}" width="11" height="11" rx="2" fill="${color}"/><rect x="-18" y="${i*18-12}" width="${i===2?36:55}" height="5" rx="2" fill="#d6d7d3"/></g>`;
  });
  return `<svg class="rs-slip" aria-hidden="true" viewBox="-93 -76 186 140">${a}</g></svg>`;
}

function navGlyph(k, light) {
  const c = k === 'ready' ? 'stone' : light ? 'paper' : FCOL[k];
  return `<svg viewBox="-90 -34 180 138" aria-hidden="true">${ISO.slab(0, 0, 0, 100, 100, 30, c, 16)}</svg>`;
}
