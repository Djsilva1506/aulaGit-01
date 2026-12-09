'use strict';
// Capivinha sem gás — template Animação Premium (9:16, 24 fps)
const W = 1080, H = 1920, FPS = 24;
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');
const INK = '#1E1612';
const TAU = Math.PI * 2;

// ---------- matemática ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, p) => a + (b - a) * p;
const eio = p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
const eout = p => 1 - Math.pow(1 - p, 3);
const eback = p => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };
const prog = (t, a, b) => clamp((t - a) / (b - a));
function track(t, keys, ease = eio) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, v0] = keys[i], [t1, v1] = keys[i + 1];
    if (t <= t1) {
      const p = ease(clamp((t - t0) / (t1 - t0)));
      return Array.isArray(v0) ? v0.map((x, j) => lerp(x, v1[j], p)) : lerp(v0, v1, p);
    }
  }
  return keys[keys.length - 1][1];
}
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const arc = (p, h) => -4 * h * p * (1 - p); // salto parabólico

// ---------- acabamento "polish" ----------
const P = {
  ell: (x, y, rx, ry, r = 0) => () => { ctx.beginPath(); ctx.ellipse(x, y, rx, ry, r, 0, TAU); },
  rr: (x, y, w, h, r) => () => { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); },
  poly: pts => () => { ctx.beginPath(); pts.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); ctx.closePath(); },
};
// cor base → degradê de volume → hachura na sombra → luz de borda quente → brilho especular → contorno
function polish(path, bb, o) {
  const [x, y, w, h] = bb;
  ctx.save();
  path();
  const g = ctx.createLinearGradient(x + w * .1, y, x + w * .9, y + h);
  g.addColorStop(0, o.light); g.addColorStop(.5, o.base); g.addColorStop(1, o.dark);
  ctx.fillStyle = g; ctx.fill();
  ctx.save(); path(); ctx.clip();
  if (o.tex) o.tex();
  if (o.hatch !== false) {
    const cx = x + w * .62, cy = y + h * .62, L = 4 * (w + h);
    ctx.save(); ctx.beginPath();
    ctx.moveTo(cx + L, cy - L); ctx.lineTo(cx + 2 * L, cy); ctx.lineTo(cx, cy + 2 * L); ctx.lineTo(cx - L, cy + L);
    ctx.closePath(); ctx.clip();
    ctx.strokeStyle = o.hatchCol || 'rgba(30,22,18,.14)'; ctx.lineWidth = o.hatchW || 1.6; ctx.beginPath();
    const st = o.hatchStep || 8;
    for (let k = -(w + h); k < w + h; k += st) { ctx.moveTo(x + k, y + h); ctx.lineTo(x + k + h, y); }
    ctx.stroke(); ctx.restore();
  }
  if (o.rim !== false) {
    const r = o.rimOff || 6;
    ctx.save(); ctx.translate(-r, -r); path();
    ctx.strokeStyle = o.rimCol || 'rgba(255,200,140,.55)'; ctx.lineWidth = o.rimW || 7; ctx.stroke(); ctx.restore();
  }
  if (o.spec) {
    const [sx, sy, rx, ry] = o.spec, m = Math.max(rx, ry);
    ctx.save(); ctx.translate(sx, sy); ctx.scale(rx / m, ry / m);
    const rg = ctx.createRadialGradient(0, 0, 0, 0, 0, m);
    rg.addColorStop(0, `rgba(255,255,255,${o.specA || .8})`); rg.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = rg; ctx.beginPath(); ctx.arc(0, 0, m, 0, TAU); ctx.fill(); ctx.restore();
  }
  ctx.restore();
  if (o.lw !== 0) {
    path(); ctx.lineWidth = o.lw || 4; ctx.strokeStyle = o.ink || INK;
    ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.stroke();
  }
  ctx.restore();
}
function contact(x, y, rx, ry, a = .35) {
  ctx.save(); ctx.translate(x, y); ctx.scale(1, ry / rx);
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, rx);
  g.addColorStop(0, `rgba(45,28,16,${a})`); g.addColorStop(.6, `rgba(45,28,16,${a * .45})`); g.addColorStop(1, 'rgba(45,28,16,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, rx, 0, TAU); ctx.fill(); ctx.restore();
}
function glow(x, y, r, col, a) {
  if (a <= 0) return;
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, col.replace('A', a)); g.addColorStop(1, col.replace('A', 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill();
}
function grain(x0, y0, x1, y1, n, seed, col = 'rgba(95,52,22,.22)', lw = 1.6) {
  ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = lw;
  for (let i = 0; i < n; i++) {
    const yy = lerp(y0, y1, (i + .5) / n) + (hash(seed + i) - .5) * 6;
    ctx.beginPath(); ctx.moveTo(x0, yy);
    for (let x = x0; x <= x1; x += 18) ctx.lineTo(x, yy + Math.sin(x * .03 + seed + i) * 2.4 + Math.sin(x * .011 + i) * 3);
    ctx.stroke();
    if (hash(seed + i * 3) > .7) { // nó da madeira
      const kx = lerp(x0, x1, hash(seed + i * 7));
      ctx.beginPath(); ctx.ellipse(kx, yy, 10, 4, 0, 0, TAU); ctx.stroke();
    }
  }
  ctx.restore();
}

// ---------- paletas ----------
const CAPY = { base: '#C98B55', light: '#EDB983', dark: '#8A552C' };
const MOM = { base: '#B87849', light: '#DDA26E', dark: '#7A4925' };
const BELLY = { base: '#E5B98B', light: '#F7D9B4', dark: '#C29060' };
const MUZ = { base: '#DBA670', light: '#F1C796', dark: '#A97443' };
const WOOD = { base: '#C8864D', light: '#E6A86C', dark: '#8E5429' };
const METAL = { base: '#BCC4CC', light: '#F7F9FB', dark: '#6D7680' };
const WHITE = { base: '#EEF1F3', light: '#FFFFFF', dark: '#AAB3BC' };
const EGG = { base: '#F3E2C8', light: '#FFF8EC', dark: '#CBB08A' };

// ---------- ovo ----------
function eggPath(x, y, rx, ry) {
  return () => {
    ctx.beginPath(); ctx.moveTo(x, y - ry);
    ctx.bezierCurveTo(x + rx * .9, y - ry, x + rx * 1.12, y + ry * .55, x, y + ry);
    ctx.bezierCurveTo(x - rx * 1.12, y + ry * .55, x - rx * .9, y - ry, x, y - ry); ctx.closePath();
  };
}
function drawEgg(x, y, k = 1, rot = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k, k);
  polish(eggPath(0, 0, 15, 21), [-16, -21, 32, 42], { ...EGG, spec: [-5, -9, 6, 8], specA: .9, lw: 3, hatchStep: 6, rimW: 4, rimOff: 3 });
  ctx.restore();
}
function drawHalfEgg(x, y, k = 1, bite = 0) {
  ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
  const rx = 22 * (1 - bite * .35), ry = 28 * (1 - bite * .3);
  polish(P.ell(0, 0, rx, ry), [-rx, -ry, rx * 2, ry * 2], { base: '#FBF7EF', light: '#FFFFFF', dark: '#D9D0C0', lw: 3, rimW: 4, rimOff: 3, hatch: false });
  polish(P.ell(1, 3, rx * .55, ry * .5), [-12, -11, 26, 28], { base: '#FFB21E', light: '#FFD866', dark: '#E07B00', lw: 0, rim: false, hatch: false, spec: [-3, -2, 5, 4], specA: .8 });
  ctx.restore();
}

// ---------- capivara ----------
function blinkK(t, seed) {
  const per = 2.9 + seed * .7, ph = ((t + seed * 1.3) % per);
  return ph < .11 ? Math.abs(ph - .055) / .055 : 1;
}
function handLocal(side, ang) {
  const th = side < 0 ? ang : -ang;
  return [side * 90 - Math.sin(th) * 68, -172 + Math.cos(th) * 68];
}
function drawArm(side, ang, C) {
  const th = side < 0 ? ang : -ang;
  ctx.save(); ctx.translate(side * 90, -172); ctx.rotate(th);
  polish(P.ell(0, 32, 24, 42), [-24, -10, 48, 84], { ...C, lw: 4, hatchStep: 7 });
  polish(P.ell(0, 62, 18, 12), [-18, 50, 36, 24], { base: '#6E4022', light: '#94603A', dark: '#4A2A14', lw: 3, hatch: false, rim: false });
  ctx.restore();
}
function drawEye(sx, o, t) {
  const kind = o.eyes || 'normal';
  const lx = (o.look ? o.look[0] : 0), ly = (o.look ? o.look[1] : 0);
  const x = sx * 52 + lx, y = -38 + ly;
  ctx.save();
  if (kind === 'happy') {
    ctx.strokeStyle = INK; ctx.lineWidth = 6; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(x - 13, y + 4); ctx.quadraticCurveTo(x, y - 14, x + 13, y + 4); ctx.stroke();
    ctx.restore(); return;
  }
  const b = blinkK(t, o.seed || 0);
  const big = kind === 'wide' ? 1.25 : 1;
  const rx = 12 * big, ry = 14.5 * big * b;
  if (b < .25) {
    ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(x - 12, y + 2); ctx.quadraticCurveTo(x, y + 7, x + 12, y + 2); ctx.stroke();
  } else {
    const g = ctx.createLinearGradient(x, y - ry, x, y + ry);
    g.addColorStop(0, '#3A2A22'); g.addColorStop(1, '#120B08');
    ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, TAU); ctx.fill();
    if (kind === 'watery') {
      ctx.fillStyle = 'rgba(140,200,255,.55)'; ctx.beginPath(); ctx.ellipse(x, y + ry * .45, rx * .9, ry * .45, 0, 0, Math.PI); ctx.fill();
    }
    ctx.fillStyle = '#fff';
    ctx.beginPath(); ctx.arc(x - 4 * big, y - 6 * big * b, 5 * big, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.arc(x + 5 * big, y + 5 * big * b, 2.3 * big, 0, TAU); ctx.fill();
    if (kind === 'wide') { ctx.beginPath(); ctx.arc(x + 2, y - 10 * b, 2, 0, TAU); ctx.fill(); }
  }
  if (o.lashes) {
    ctx.strokeStyle = INK; ctx.lineWidth = 3.5; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(x + sx * 10, y - 12); ctx.lineTo(x + sx * 19, y - 19); ctx.stroke();
  }
  ctx.restore();
}
function drawMouth(o, t) {
  const m = o.mouth || 'neutral';
  ctx.save(); ctx.strokeStyle = INK; ctx.lineWidth = 4.5; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const y = 58;
  if (m === 'neutral') {
    ctx.beginPath(); ctx.moveTo(-15, y); ctx.quadraticCurveTo(-7, y + 9, 0, y + 1); ctx.quadraticCurveTo(7, y + 9, 15, y); ctx.stroke();
  } else if (m === 'smile') {
    ctx.beginPath(); ctx.moveTo(-24, y - 3); ctx.quadraticCurveTo(0, y + 22, 24, y - 3); ctx.stroke();
  } else if (m === 'sad') {
    ctx.beginPath(); ctx.moveTo(-18, y + 12); ctx.quadraticCurveTo(0, y - 4, 18, y + 12); ctx.stroke();
  } else if (m === 'open' || m === 'big') {
    ctx.beginPath();
    if (m === 'open') ctx.ellipse(0, y + 6, 12, 11, 0, 0, TAU);
    else { ctx.moveTo(-26, y - 3); ctx.quadraticCurveTo(0, y + 40, 26, y - 3); ctx.closePath(); }
    ctx.fillStyle = '#5B2620'; ctx.fill(); ctx.stroke();
    ctx.save(); ctx.clip(); ctx.fillStyle = '#F07A86'; ctx.beginPath(); ctx.ellipse(0, y + (m === 'open' ? 15 : 22), 14, 9, 0, 0, TAU); ctx.fill(); ctx.restore();
  } else if (m === 'chew') {
    const c = Math.sin(t * 22) * .5 + .5;
    ctx.beginPath(); ctx.moveTo(-17, y + 2); ctx.quadraticCurveTo(-8, y + 6 + c * 6, 0, y + 2); ctx.quadraticCurveTo(8, y + 6 + c * 6, 17, y + 2); ctx.stroke();
  }
  ctx.restore();
}
function drawOrange(t) {
  ctx.save(); ctx.translate(10, -126); ctx.rotate(Math.sin(t * 2.2) * .06);
  polish(P.ell(0, 0, 36, 32), [-36, -32, 72, 64], {
    base: '#F49A2A', light: '#FFCB6E', dark: '#C0600C', spec: [-12, -12, 11, 7], specA: .85, lw: 4,
    tex: () => { ctx.fillStyle = 'rgba(160,70,0,.25)'; for (let i = 0; i < 26; i++) { ctx.beginPath(); ctx.arc((hash(i) - .5) * 64, (hash(i + 9) - .5) * 56, 1.6, 0, TAU); ctx.fill(); } }
  });
  ctx.strokeStyle = INK; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, -31); ctx.lineTo(2, -40); ctx.stroke();
  ctx.save(); ctx.translate(4, -40); ctx.rotate(-.5 + Math.sin(t * 3) * .08);
  polish(() => { ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(14, -16, 34, -6); ctx.quadraticCurveTo(16, 8, 0, 0); ctx.closePath(); }, [0, -14, 34, 16], { base: '#5DAA3E', light: '#8FD46A', dark: '#2F7024', lw: 3, hatch: false, rimW: 3, rimOff: 2 });
  ctx.strokeStyle = 'rgba(220,255,190,.8)'; ctx.lineWidth = 1.8; ctx.beginPath(); ctx.moveTo(3, -1); ctx.quadraticCurveTo(16, -6, 30, -6); ctx.stroke();
  ctx.restore(); ctx.restore();
}
function drawFlower(t) {
  ctx.save(); ctx.translate(-86, -96); ctx.rotate(Math.sin(t * 2) * .08);
  for (let i = 0; i < 5; i++) {
    const a = i / 5 * TAU;
    polish(P.ell(Math.cos(a) * 15, Math.sin(a) * 15, 13, 10, a), [-28, -28, 56, 56], { base: '#F58BA8', light: '#FFC4D4', dark: '#CC5478', lw: 3, hatch: false, rimW: 3, rimOff: 2 });
  }
  polish(P.ell(0, 0, 9, 9), [-9, -9, 18, 18], { base: '#FFC93C', light: '#FFE79A', dark: '#D99A00', lw: 3, hatch: false, rim: false });
  ctx.restore();
}
function drawApron() {
  const path = () => { ctx.beginPath(); ctx.moveTo(-58, -200); ctx.lineTo(58, -200); ctx.quadraticCurveTo(66, -120, 92, -70); ctx.quadraticCurveTo(0, -18, -92, -70); ctx.quadraticCurveTo(-66, -120, -58, -200); ctx.closePath(); };
  polish(path, [-92, -200, 184, 182], {
    base: '#E35C4C', light: '#FF8E7C', dark: '#A8352A', lw: 4,
    tex: () => { ctx.fillStyle = 'rgba(255,255,255,.55)'; for (let x = -100; x < 100; x += 30) ctx.fillRect(x, -210, 12, 200); }
  });
  ctx.strokeStyle = 'rgba(255,255,255,.8)'; ctx.setLineDash([7, 7]); ctx.lineWidth = 2.5;
  ctx.beginPath(); ctx.moveTo(-48, -190); ctx.lineTo(48, -190); ctx.stroke(); ctx.setLineDash([]);
  polish(P.rr(-34, -130, 68, 42, 10), [-34, -130, 68, 42], { base: '#F2EADF', light: '#FFFFFF', dark: '#C8BBAA', lw: 3.5, hatch: false });
  ctx.strokeStyle = INK; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-52, -198); ctx.lineTo(-70, -232); ctx.moveTo(52, -198); ctx.lineTo(70, -232); ctx.stroke();
}
// o: t, pal, s, squash, tilt, ears(0..1 caída), eyes, mouth, look, armL, armR, armsFront, holdL, holdR, front, apron, acc, tear, brows, seed, lashes
function drawCapy(x, y, s, o) {
  const t = o.t, C = o.pal || CAPY;
  ctx.save(); ctx.translate(x, y);
  contact(0, 0, 135 * s, 22 * s, .4);
  ctx.scale(s, s);
  const sq = o.squash || 1; ctx.scale(1 + (1 - sq) * .7, sq);
  ctx.rotate(o.tilt || 0);
  const br = 1 + Math.sin(t * 3.1 + (o.seed || 0)) * .014;
  for (const sx of [-1, 1]) polish(P.ell(sx * 54, -11, 42, 19), [sx * 54 - 42, -30, 84, 38], { ...C, hatch: false, rim: false, lw: 4 });
  // corpo
  ctx.save(); ctx.translate(0, -112); ctx.scale(1, br);
  polish(P.rr(-128, -104, 256, 212, [110, 110, 96, 96]), [-128, -104, 256, 212], { ...C, spec: [-62, -58, 42, 24], specA: .4, hatchStep: 9 });
  ctx.strokeStyle = 'rgba(110,62,28,.45)'; ctx.lineWidth = 3; ctx.lineCap = 'round';
  for (const [fx, fy, fa] of [[-96, -10, .5], [-104, 22, .4], [96, -6, -.5], [102, 28, -.4], [-30, 60, .2], [34, 66, -.2]]) { ctx.beginPath(); ctx.moveTo(fx, fy); ctx.lineTo(fx + Math.sin(fa) * 14, fy + 14); ctx.stroke(); }
  ctx.restore();
  if (o.apron) drawApron();
  const arms = () => { drawArm(-1, o.armL || 0, C); drawArm(1, o.armR || 0, C); };
  if (!o.armsFront && !o.front) arms();
  if (o.front) { o.front(); arms(); }
  // cabeça
  const hy = -265 + Math.sin(t * 3.1 + (o.seed || 0)) * 2;
  ctx.save(); ctx.translate(0, hy); ctx.rotate(o.headTilt || 0);
  const ed = o.ears || 0;
  for (const sx of [-1, 1]) {
    ctx.save(); ctx.translate(sx * 96, -84); ctx.rotate(sx * (.35 + ed * 1.1));
    polish(P.ell(0, -4, 17, 13), [-17, -17, 34, 26], { ...C, hatch: false, rim: false, lw: 4 });
    ctx.fillStyle = '#8A5230'; ctx.beginPath(); ctx.ellipse(0, -3, 8, 6, 0, 0, TAU); ctx.fill();
    ctx.restore();
  }
  polish(P.rr(-118, -96, 236, 200, [58, 58, 88, 88]), [-118, -96, 236, 200], { ...C, spec: [-56, -62, 40, 18], specA: .55, hatchStep: 9 });
  if (o.sick > 0) { ctx.save(); P.rr(-118, -96, 236, 200, [58, 58, 88, 88])(); ctx.clip(); const g = ctx.createRadialGradient(0, -10, 10, 0, -10, 120); g.addColorStop(0, `rgba(140,205,90,${.5 * o.sick})`); g.addColorStop(1, 'rgba(140,205,90,0)'); ctx.fillStyle = g; ctx.fillRect(-120, -100, 240, 210); ctx.restore(); }
  // fios de pelo no topo
  ctx.strokeStyle = INK; ctx.lineWidth = 3.5; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-14, -95); ctx.quadraticCurveTo(-8, -110, 2, -100); ctx.moveTo(2, -96); ctx.quadraticCurveTo(10, -112, 16, -97); ctx.stroke();
  polish(P.rr(-80, -8, 160, 112, [62, 62, 56, 56]), [-80, -8, 160, 112], { ...MUZ, hatch: true, hatchStep: 8, lw: 3.5, spec: [-34, 14, 24, 10], specA: .35 });
  // bochechas
  for (const sx of [-1, 1]) glow(sx * 92, 16, 24, 'rgba(255,110,120,A)', .5);
  // nariz
  polish(P.rr(-44, 6, 88, 30, 14), [-44, 6, 88, 30], { base: '#6B4129', light: '#9A6A4C', dark: '#3A2214', lw: 3.5, hatch: false, rim: false, spec: [-18, 13, 12, 4], specA: .6 });
  ctx.fillStyle = '#1A0D06';
  for (const sx of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sx * 20, 22, 7, 4, sx * .5, 0, TAU); ctx.fill(); }
  ctx.strokeStyle = INK; ctx.lineWidth = 3.5; ctx.beginPath(); ctx.moveTo(0, 36); ctx.lineTo(0, 52); ctx.stroke();
  drawMouth(o, t);
  drawEye(-1, o, t); drawEye(1, o, t);
  if (o.brows) {
    ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(-68, -62); ctx.lineTo(-40, -72); ctx.moveTo(68, -62); ctx.lineTo(40, -72); ctx.stroke();
  }
  if (o.tear > 0 && o.tear < 1) {
    const ty = -24 + eout(o.tear) * 90, a = o.tear > .8 ? (1 - o.tear) * 5 : 1;
    ctx.save(); ctx.globalAlpha = a;
    polish(eggPath(62, ty, 8, 11), [54, ty - 11, 16, 22], { base: '#8FD0FF', light: '#E4F6FF', dark: '#3F94D6', lw: 2.5, hatch: false, rim: false, spec: [59, ty - 3, 3, 4], specA: .95 });
    ctx.restore();
  }
  if (o.acc === 'orange') drawOrange(t);
  if (o.acc === 'flower') drawFlower(t);
  ctx.restore();
  if (o.armsFront && !o.front) arms();
  if (o.holdL) { const [hx, hy2] = handLocal(-1, o.armL || 0); o.holdL(hx, hy2); }
  if (o.holdR) { const [hx, hy2] = handLocal(1, o.armR || 0); o.holdR(hx, hy2); }
  ctx.restore();
}

// ---------- efeitos ----------
function star(x, y, r, rot, a, col = '#FFF6D0') {
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.rotate(rot);
  ctx.beginPath();
  for (let i = 0; i < 8; i++) { const rr = i % 2 ? r * .28 : r; const an = i / 8 * TAU; ctx.lineTo(Math.cos(an) * rr, Math.sin(an) * rr); }
  ctx.closePath(); ctx.fillStyle = col; ctx.fill();
  ctx.restore();
}
function heart(x, y, s, a) {
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.scale(s, s);
  const p = () => { ctx.beginPath(); ctx.moveTo(0, 14); ctx.bezierCurveTo(-30, -6, -16, -30, 0, -14); ctx.bezierCurveTo(16, -30, 30, -6, 0, 14); ctx.closePath(); };
  polish(p, [-24, -26, 48, 40], { base: '#FF6F8E', light: '#FFB0C2', dark: '#C83A5C', lw: 3, hatch: false, rimW: 3, rimOff: 2, spec: [-9, -12, 6, 4], specA: .9 });
  ctx.restore();
}
function smoke(x, y, t, t0, n = 7, big = 1) {
  for (let i = 0; i < n; i++) {
    const age = (t - t0 - i * .07) / 1.1;
    if (age <= 0 || age >= 1) continue;
    const r = (14 + age * 46) * big, dx = (hash(i * 3 + t0) - .5) * 60 * age + Math.sin(age * 5 + i) * 8;
    const a = (1 - age) * .55;
    const g = ctx.createRadialGradient(x + dx, y - age * 120 * big, 0, x + dx, y - age * 120 * big, r);
    g.addColorStop(0, `rgba(150,150,155,${a})`); g.addColorStop(1, 'rgba(150,150,155,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x + dx, y - age * 120 * big, r, 0, TAU); ctx.fill();
  }
}
function steam(x, y, t, t0, t1, k = 1) {
  for (let i = 0; i < 14; i++) {
    const per = .9, ph = ((t - t0) + i * per / 14);
    if (ph < 0) continue;
    const born = t - (ph % per);
    if (born < t0 || born > t1) continue;
    const age = (ph % per) / per;
    const yy = y - age * 170 * k, xx = x + Math.sin(age * 6 + i * 1.7) * 14 * k + (hash(i) - .5) * 20 * k;
    const r = (8 + age * 34) * k, a = Math.sin(age * Math.PI) * .6;
    const g = ctx.createRadialGradient(xx, yy, 0, xx, yy, r);
    g.addColorStop(0, `rgba(255,255,255,${a})`); g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(xx, yy, r, 0, TAU); ctx.fill();
  }
}
function splash(x, y, t, t0) {
  const age = t - t0; if (age < 0 || age > .55) return;
  for (let i = 0; i < 9; i++) {
    const an = -Math.PI * (.15 + .7 * hash(i + 4)), v = 260 + hash(i) * 160;
    const xx = x + Math.cos(an) * v * age, yy = y + Math.sin(an) * v * age + 900 * age * age;
    ctx.fillStyle = `rgba(150,210,255,${1 - age / .55})`; ctx.strokeStyle = `rgba(40,90,140,${.8 - age})`; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.ellipse(xx, yy, 6, 8, 0, 0, TAU); ctx.fill(); ctx.stroke();
  }
}
function rays(x, y, t, a, r = 420) {
  if (a <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(t * .35);
  const g = ctx.createRadialGradient(0, 0, 20, 0, 0, r);
  g.addColorStop(0, `rgba(255,224,130,${.55 * a})`); g.addColorStop(1, 'rgba(255,224,130,0)');
  ctx.fillStyle = g;
  for (let i = 0; i < 14; i++) { ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, r, i / 14 * TAU, i / 14 * TAU + .12); ctx.closePath(); ctx.fill(); }
  ctx.restore();
  glow(x, y, r * .55, 'rgba(255,240,190,A)', .5 * a);
}
function popMark(x, y, t, t0, ch) {
  const p = prog(t, t0, t0 + .3); if (p <= 0) return;
  const fade = 1 - prog(t, t0 + 1.1, t0 + 1.35); if (fade <= 0) return;
  ctx.save(); ctx.translate(x, y + Math.sin(t * 8) * 3); ctx.scale(eback(p), eback(p)); ctx.globalAlpha = fade;
  polish(P.ell(0, 0, 38, 38), [-38, -38, 76, 76], { base: '#FFD23F', light: '#FFF0A6', dark: '#E09A00', lw: 4, hatch: false, spec: [-12, -14, 10, 7] });
  ctx.fillStyle = INK; ctx.font = '900 52px IT'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(ch, 0, 3);
  ctx.restore();
}
function thoughtBubble(x, y, t, t0, t1) {
  const p = prog(t, t0, t0 + .35), f = 1 - prog(t, t1 - .2, t1);
  if (p <= 0 || f <= 0) return;
  ctx.save(); ctx.globalAlpha = f;
  const bub = [[-70, 70, 10, 0], [-45, 38, 15, .08]];
  for (const [dx, dy, r, d] of bub) { const q = eback(prog(t, t0 + d, t0 + d + .2)); if (q > 0) polish(P.ell(x + dx, y + dy, r * q, r * q), [x + dx - r, y + dy - r, 2 * r, 2 * r], { ...WHITE, lw: 3.5, hatch: false, rim: false }); }
  const q = eback(prog(t, t0 + .15, t0 + .45)); if (q <= 0) { ctx.restore(); return; }
  ctx.save(); ctx.translate(x + 40, y - 40 + Math.sin(t * 3) * 4); ctx.scale(q, q);
  const cloud = () => { ctx.beginPath(); const pts = [[-60, 10, 42], [-20, -30, 50], [35, -25, 48], [66, 15, 40], [20, 40, 44], [-30, 40, 40]]; for (const [cx, cy, r] of pts) { ctx.moveTo(cx + r, cy); ctx.arc(cx, cy, r, 0, TAU); } };
  ctx.save(); cloud(); ctx.lineWidth = 8; ctx.strokeStyle = INK; ctx.stroke(); ctx.fillStyle = '#fff'; ctx.fill(); ctx.restore();
  glow(-20, -20, 70, 'rgba(225,235,245,A)', .6);
  drawEgg(-18, 4, 1.25, -.2); drawHalfEgg(30, 10, 1.05);
  ctx.restore(); ctx.restore();
}

// ---------- panela de ovos elétrica ----------
// st: lid (0..1 levantada), eggs (array 7 de progresso 0..1), light ('off','red','green'), ring (0..1), fog, steam [t0,t1], sparkle
function drawCooker(x, y, s, st, t) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  contact(0, 2, 110, 16, .45);
  // base
  const base = () => { ctx.beginPath(); ctx.moveTo(-86, -62); ctx.lineTo(-86, -10); ctx.quadraticCurveTo(-84, 8, 0, 10); ctx.quadraticCurveTo(84, 8, 86, -10); ctx.lineTo(86, -62); ctx.ellipse(0, -62, 86, 20, 0, 0, Math.PI, true); ctx.closePath(); };
  polish(base, [-86, -82, 172, 92], { ...WHITE, spec: [-48, -40, 22, 10], specA: .9, lw: 4 });
  ctx.strokeStyle = 'rgba(30,22,18,.35)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(0, -16, 84, 14, 0, .1, Math.PI - .1); ctx.stroke();
  // botão + luz
  const L = st.light || 'off';
  if (L !== 'off') glow(0, -34, 46, L === 'red' ? 'rgba(255,80,60,A)' : 'rgba(80,230,110,A)', .7);
  polish(P.ell(0, -34, 15, 13), [-15, -47, 30, 26], { base: '#3D434A', light: '#79828B', dark: '#1D2126', lw: 3, hatch: false, rim: false });
  ctx.fillStyle = L === 'red' ? '#FF4B3E' : L === 'green' ? '#45E07A' : '#6B6F73';
  ctx.beginPath(); ctx.arc(0, -34, 6, 0, TAU); ctx.fill();
  if (st.ring > 0) { ctx.strokeStyle = '#FFB21E'; ctx.lineWidth = 4; ctx.lineCap = 'round'; ctx.beginPath(); ctx.arc(0, -34, 21, -Math.PI / 2, -Math.PI / 2 + st.ring * TAU); ctx.stroke(); }
  // placa + bandeja
  polish(P.ell(0, -62, 82, 19), [-82, -81, 164, 38], { ...METAL, lw: 3, hatch: false, rim: false, spec: [-30, -68, 26, 6] });
  polish(P.ell(0, -68, 74, 16), [-74, -84, 148, 32], { base: '#F6F7F8', light: '#FFFFFF', dark: '#C3CBD2', lw: 3, hatch: false, rim: false });
  const slots = [[-25, -8], [25, -8], [-52, 0], [0, 0], [52, 0], [-25, 8], [25, 8]];
  ctx.fillStyle = 'rgba(80,90,100,.35)'; for (const [sx, sy] of slots) { ctx.beginPath(); ctx.ellipse(sx, -68 + sy, 13, 4, 0, 0, TAU); ctx.fill(); }
  // ovos
  const eg = st.eggs || [];
  slots.forEach(([sx, sy], i) => {
    const p = eg[i] || 0; if (p <= 0) return;
    const fall = 1 - eback(p);
    drawEgg(sx, -68 + sy - 17 - fall * 420, 1, (1 - p) * .6 * (i % 2 ? 1 : -1));
  });
  if (st.sparkle > 0) slots.forEach(([sx, sy], i) => star(sx + 8, -68 + sy - 30, 9 + 5 * Math.sin(t * 9 + i), t * 2 + i, st.sparkle * (.5 + .5 * Math.sin(t * 7 + i * 2))));
  // tampa de vidro
  const lid = st.lid || 0;
  ctx.save(); ctx.translate(lid * 40, -lid * 230); ctx.rotate(-lid * .22);
  const dome = () => { ctx.beginPath(); ctx.moveTo(-82, -64); ctx.bezierCurveTo(-84, -150, -50, -196, 0, -198); ctx.bezierCurveTo(50, -196, 84, -150, 82, -64); ctx.ellipse(0, -64, 82, 18, 0, 0, Math.PI); ctx.closePath(); };
  dome(); const dg = ctx.createLinearGradient(-80, -200, 80, -60);
  dg.addColorStop(0, 'rgba(235,248,255,.32)'); dg.addColorStop(.5, 'rgba(200,228,245,.16)'); dg.addColorStop(1, 'rgba(160,200,230,.3)');
  ctx.fillStyle = dg; ctx.fill();
  if (st.fog > 0) { ctx.fillStyle = `rgba(255,255,255,${st.fog * .55})`; ctx.fill(); }
  ctx.save(); dome(); ctx.clip();
  ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = 9; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-56, -90); ctx.bezierCurveTo(-62, -140, -42, -172, -16, -182); ctx.stroke();
  ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-36, -100); ctx.bezierCurveTo(-40, -130, -30, -150, -14, -158); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,255,255,.45)'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(60, -80); ctx.bezierCurveTo(66, -120, 52, -160, 30, -178); ctx.stroke();
  ctx.restore();
  dome(); ctx.strokeStyle = 'rgba(30,22,18,.85)'; ctx.lineWidth = 3; ctx.stroke();
  polish(P.rr(-17, -222, 34, 26, 10), [-17, -222, 34, 26], { ...WHITE, lw: 3, hatch: false, rim: false, spec: [-6, -214, 8, 4] });
  ctx.fillStyle = '#3A3F45'; ctx.beginPath(); ctx.ellipse(0, -224, 5, 2.5, 0, 0, TAU); ctx.fill();
  if (st.steam) steam(0, -228, t, st.steam[0], st.steam[1], 1);
  ctx.restore();
  ctx.restore();
}
function drawBox(x, y, s, flap, rot = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  const K = { base: '#C99B63', light: '#E8C28E', dark: '#946A38' };
  for (const sx of [-1, 1]) {
    ctx.save(); ctx.translate(sx * 75, -55); ctx.rotate(-sx * flap * 2.1);
    polish(P.rr(sx < 0 ? 0 : -75, -12, 75, 14, 3), [-75, -12, 150, 14], { ...K, lw: 3.5, hatch: false });
    ctx.restore();
  }
  polish(P.rr(-75, -55, 150, 110, 8), [-75, -55, 150, 110], { ...K, lw: 4, spec: [-40, -35, 22, 10], specA: .35 });
  ctx.fillStyle = 'rgba(240,225,190,.75)'; ctx.fillRect(-14, -55, 28, 110);
  ctx.strokeStyle = 'rgba(30,22,18,.5)'; ctx.lineWidth = 2; ctx.strokeRect(-14, -55, 28, 110);
  // ícone de ovo carimbado
  ctx.strokeStyle = 'rgba(110,60,20,.7)'; ctx.lineWidth = 3; eggPath(-45, 5, 12, 17)(); ctx.stroke(); eggPath(45, 5, 12, 17)(); ctx.stroke();
  ctx.restore();
}

// ---------- cenário ----------
function drawWall(t) {
  ctx.fillStyle = '#F5ECDD'; ctx.fillRect(-700, -700, 3100, 2000);
  for (let x = -700; x < 2400; x += 90) {
    ctx.fillStyle = 'rgba(140,195,212,.26)'; ctx.fillRect(x, -700, 40, 2000);
    ctx.fillStyle = 'rgba(255,255,255,.45)'; ctx.fillRect(x + 48, -700, 6, 2000);
  }
  const g = ctx.createLinearGradient(0, 0, 0, 1300);
  g.addColorStop(0, 'rgba(90,60,40,.2)'); g.addColorStop(.55, 'rgba(90,60,40,0)'); g.addColorStop(1, 'rgba(90,60,40,.1)');
  ctx.fillStyle = g; ctx.fillRect(-700, -700, 3100, 2000);
}
function drawWindow(t) {
  const x0 = 620, y0 = 330, w = 280, h = 360;
  polish(P.rr(x0 - 22, y0 - 22, w + 44, h + 44, 14), [x0 - 22, y0 - 22, w + 44, h + 44], { ...WHITE, lw: 4, hatch: false });
  ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, w, h); ctx.clip();
  const sky = ctx.createLinearGradient(0, y0, 0, y0 + h); sky.addColorStop(0, '#7EC4EE'); sky.addColorStop(1, '#D9F0FA');
  ctx.fillStyle = sky; ctx.fillRect(x0, y0, w, h);
  glow(x0 + 220, y0 + 70, 120, 'rgba(255,250,215,A)', .9);
  for (let i = 0; i < 3; i++) {
    const cx = x0 + ((i * 140 + t * 9) % 420) - 60, cy = y0 + 60 + i * 55;
    ctx.fillStyle = 'rgba(255,255,255,.92)';
    for (const [dx, dy, r] of [[0, 0, 22], [24, -10, 26], [50, 0, 20], [24, 8, 22]]) { ctx.beginPath(); ctx.arc(cx + dx, cy + dy, r, 0, TAU); ctx.fill(); }
  }
  ctx.fillStyle = '#9CCB7A'; ctx.beginPath(); ctx.moveTo(x0, y0 + 290); ctx.quadraticCurveTo(x0 + 90, y0 + 230, x0 + 180, y0 + 280); ctx.quadraticCurveTo(x0 + 240, y0 + 250, x0 + w, y0 + 270); ctx.lineTo(x0 + w, y0 + h); ctx.lineTo(x0, y0 + h); ctx.fill();
  ctx.fillStyle = '#6FAF57'; ctx.beginPath(); ctx.moveTo(x0, y0 + 320); ctx.quadraticCurveTo(x0 + 150, y0 + 280, x0 + w, y0 + 325); ctx.lineTo(x0 + w, y0 + h); ctx.lineTo(x0, y0 + h); ctx.fill();
  ctx.restore();
  ctx.fillStyle = '#FBFCFD'; ctx.fillRect(x0 + w / 2 - 7, y0, 14, h); ctx.fillRect(x0, y0 + h / 2 - 7, w, 14);
  ctx.strokeStyle = INK; ctx.lineWidth = 3; ctx.strokeRect(x0, y0, w, h);
  ctx.strokeRect(x0 + w / 2 - 7, y0, 14, h); ctx.strokeRect(x0, y0 + h / 2 - 7, w, 14);
  // reflexo do vidro
  ctx.strokeStyle = 'rgba(255,255,255,.55)'; ctx.lineWidth = 10;
  ctx.beginPath(); ctx.moveTo(x0 + 20, y0 + 120); ctx.lineTo(x0 + 90, y0 + 30); ctx.moveTo(x0 + 160, y0 + 300); ctx.lineTo(x0 + 230, y0 + 210); ctx.stroke();
  // bandô de tecido
  const val = () => { ctx.beginPath(); ctx.moveTo(x0 - 36, y0 - 30); ctx.lineTo(x0 + w + 36, y0 - 30); ctx.lineTo(x0 + w + 36, y0 + 30); for (let i = 6; i >= 0; i--) { const xx = x0 - 36 + i * (w + 72) / 6; ctx.quadraticCurveTo(xx + (w + 72) / 12, y0 + 62, xx, y0 + 30); } ctx.closePath(); };
  polish(val, [x0 - 36, y0 - 30, w + 72, 92], { base: '#FFCE5C', light: '#FFE6A3', dark: '#D99A1C', lw: 4, tex: () => { ctx.fillStyle = 'rgba(255,255,255,.5)'; for (let x = x0 - 40; x < x0 + w + 40; x += 34) ctx.fillRect(x, y0 - 40, 12, 120); } });
  // parapeito + cacto
  polish(P.rr(x0 - 34, y0 + h + 14, w + 68, 18, 6), [x0 - 34, y0 + h + 14, w + 68, 18], { ...WHITE, lw: 3.5, hatch: false });
  const cx = x0 + 230, cy = y0 + h + 14;
  polish(P.ell(cx, cy - 38, 16, 30), [cx - 16, cy - 68, 32, 60], { base: '#5FAE52', light: '#93D57C', dark: '#2F7A2E', lw: 3, hatch: false, rimW: 3 });
  polish(P.poly([[cx - 20, cy - 16], [cx + 20, cy - 16], [cx + 15, cy], [cx - 15, cy]]), [cx - 20, cy - 16, 40, 16], { base: '#D9744A', light: '#F09B70', dark: '#A64A28', lw: 3, hatch: false });
  polish(P.ell(cx, cy - 72, 7, 6), [cx - 7, cy - 78, 14, 12], { base: '#FF7FA0', light: '#FFC0D0', dark: '#D04870', lw: 2.5, hatch: false, rim: false });
}
function drawCork() {
  const x = 1092, y = 600, w = 136, h = 190;
  polish(P.rr(x, y, w, h, 8), [x, y, w, h], { ...WOOD, lw: 4, hatch: false });
  polish(P.rr(x + 12, y + 12, w - 24, h - 24, 4), [x + 12, y + 12, w - 24, h - 24], {
    base: '#C99A61', light: '#E3BB84', dark: '#9E7240', lw: 3, hatch: false, rim: false,
    tex: () => { for (let i = 0; i < 160; i++) { ctx.fillStyle = hash(i) > .5 ? 'rgba(110,70,30,.35)' : 'rgba(255,235,200,.35)'; ctx.fillRect(x + 12 + hash(i + 1) * (w - 24), y + 12 + hash(i + 2) * (h - 24), 2.5, 2.5); } }
  });
  const note = (nx, ny, s, rot, base, light, dark, pin) => {
    ctx.save(); ctx.translate(nx, ny); ctx.rotate(rot);
    const pth = () => { ctx.beginPath(); ctx.moveTo(-s / 2, -s / 2); ctx.lineTo(s / 2, -s / 2); ctx.lineTo(s / 2, s / 2 - 12); ctx.lineTo(s / 2 - 12, s / 2); ctx.lineTo(-s / 2, s / 2); ctx.closePath(); };
    polish(pth, [-s / 2, -s / 2, s, s], { base, light, dark, lw: 3, hatch: false, rimW: 3 });
    ctx.fillStyle = dark; ctx.beginPath(); ctx.moveTo(s / 2, s / 2 - 12); ctx.lineTo(s / 2 - 12, s / 2 - 12); ctx.lineTo(s / 2 - 12, s / 2); ctx.closePath(); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 2; ctx.stroke();
    ctx.strokeStyle = 'rgba(40,40,60,.55)'; ctx.lineWidth = 2.5;
    for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.moveTo(-s / 2 + 8, -s / 2 + 16 + i * 10); ctx.lineTo(s / 2 - 10 - i * 6, -s / 2 + 16 + i * 10); ctx.stroke(); }
    polish(P.ell(0, -s / 2 + 5, 6, 6), [-6, -s / 2 - 1, 12, 12], { base: pin, light: '#fff', dark: '#600', lw: 2.5, hatch: false, rim: false, spec: [-2, -s / 2 + 3, 2.5, 2] });
    ctx.restore();
  };
  note(x + 50, y + 58, 58, .08, '#FFE36B', '#FFF4B8', '#D9B428', '#E5453A');
  note(x + 86, y + 130, 54, -.1, '#FF9DB6', '#FFD0DC', '#D7678A', '#3B7BE0');
}
function drawBacksplash() {
  const x0 = 470, x1 = 1070, y0 = 712, y1 = 932;
  ctx.fillStyle = '#FBFAF7'; ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
  ctx.strokeStyle = 'rgba(150,170,180,.55)'; ctx.lineWidth = 2;
  for (let y = y0; y <= y1; y += 44) { ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke(); }
  for (let r = 0; r < 5; r++) for (let x = x0 + (r % 2) * 30; x <= x1; x += 60) { ctx.beginPath(); ctx.moveTo(x, y0 + r * 44); ctx.lineTo(x, y0 + r * 44 + 44); ctx.stroke(); }
  const g = ctx.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, 'rgba(255,255,255,.4)'); g.addColorStop(1, 'rgba(120,140,150,.12)');
  ctx.fillStyle = g; ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
  ctx.strokeStyle = INK; ctx.lineWidth = 3; ctx.strokeRect(x0, y0, x1 - x0, y1 - y0);
}
function drawDoor(t, open) {
  const fx0 = 1250, fx1 = 1592, fy = 540, ix0 = 1278, ix1 = 1564, iy = 568, fl = 1300;
  polish(P.rr(fx0, fy, fx1 - fx0, fl - fy + 10, [12, 12, 0, 0]), [fx0, fy, fx1 - fx0, fl - fy], { ...WHITE, lw: 4, hatch: false });
  // lado de fora
  ctx.save(); ctx.beginPath(); ctx.rect(ix0, iy, ix1 - ix0, fl - iy); ctx.clip();
  const g = ctx.createLinearGradient(0, iy, 0, fl); g.addColorStop(0, '#FFF7DE'); g.addColorStop(1, '#FFE3A6');
  ctx.fillStyle = g; ctx.fillRect(ix0, iy, ix1 - ix0, fl - iy);
  ctx.fillStyle = '#8CC870'; ctx.beginPath(); ctx.ellipse(ix0 + 60, fl - 60, 110, 90, 0, 0, TAU); ctx.ellipse(ix1 - 40, fl - 80, 100, 110, 0, 0, TAU); ctx.fill();
  ctx.fillStyle = '#E9D3A8'; ctx.beginPath(); ctx.moveTo(ix0 + 100, fl); ctx.lineTo(ix0 + 130, fl - 60); ctx.lineTo(ix1 - 120, fl - 60); ctx.lineTo(ix1 - 80, fl); ctx.fill();
  ctx.restore();
  // folha da porta (dobradiça à direita, abre pra dentro da sala)
  const th = eio(open) * 1.35, c = Math.cos(th), per = Math.sin(th) * 34;
  const xf = ix1 - (ix1 - ix0) * c;
  const leaf = P.poly([[ix1, iy], [ix1, fl], [xf, fl + per], [xf, iy - per]]);
  polish(leaf, [Math.min(xf, ix1), iy - per, Math.abs(ix1 - xf) + 1, fl - iy + 2 * per], {
    base: '#B06E3E', light: '#D69563', dark: '#7A4520', lw: 4, hatch: c > .3,
    tex: () => { if (c > .3) { grain(xf, iy, ix1, fl, 14, 77, 'rgba(80,40,15,.25)'); } }
  });
  if (c > .25) {
    ctx.save(); ctx.strokeStyle = 'rgba(30,22,18,.55)'; ctx.lineWidth = 3;
    const px = (u) => lerp(xf, ix1, u);
    ctx.strokeRect(px(.15), iy + 50, px(.85) - px(.15), 260); ctx.strokeRect(px(.15), iy + 380, px(.85) - px(.15), 300);
    ctx.restore();
    polish(P.ell(px(.1), 940, 13 * c + 2, 13), [px(.1) - 13, 927, 26, 26], { base: '#E6B53A', light: '#FFF0A0', dark: '#A87A10', lw: 3, hatch: false, rim: false, spec: [px(.1) - 4, 935, 5, 4] });
  }
}
function drawFridge(t, open, eggsLeft) {
  const x0 = 60, x1 = 400, y0 = 410, y1 = 1290, split = 662;
  contact(230, 1296, 220, 20, .45);
  polish(P.rr(x0, y0, x1 - x0, y1 - y0, 34), [x0, y0, x1 - x0, y1 - y0], { base: '#D7ECEC', light: '#FFFFFF', dark: '#9ABDC0', lw: 4.5, spec: [130, 470, 50, 26], specA: .7 });
  ctx.strokeStyle = INK; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(x0, split); ctx.lineTo(x1, split); ctx.stroke();
  polish(P.rr(352, 470, 16, 150, 8), [352, 470, 16, 150], { ...METAL, lw: 3, hatch: false, rim: false });
  // post-it no congelador
  ctx.save(); ctx.translate(170, 530); ctx.rotate(-.07);
  polish(P.poly([[-44, -44], [44, -44], [44, 32], [32, 44], [-44, 44]]), [-44, -44, 88, 88], { base: '#FFE36B', light: '#FFF6C0', dark: '#D8B42A', lw: 3, hatch: false, rimW: 3 });
  heart(0, 4, .9, 1);
  polish(P.ell(0, -40, 9, 9), [-9, -49, 18, 18], { base: '#E5453A', light: '#FF9A90', dark: '#9A1F18', lw: 3, hatch: false, rim: false, spec: [-3, -43, 3, 2.5] });
  ctx.restore();
  // interior (fica atrás da porta)
  const ix0 = 74, ix1 = 386, iy0 = split + 10, iy1 = 1276;
  if (open > .01) {
    ctx.save();
    const g = ctx.createLinearGradient(0, iy0, 0, iy1); g.addColorStop(0, '#F6FCFF'); g.addColorStop(1, '#C8E3EC');
    ctx.fillStyle = g; ctx.beginPath(); ctx.roundRect(ix0, iy0, ix1 - ix0, iy1 - iy0, 18); ctx.fill();
    ctx.strokeStyle = INK; ctx.lineWidth = 3.5; ctx.stroke();
    glow(230, iy0 + 30, 200, 'rgba(255,255,255,A)', .9);
    // leite
    polish(P.rr(300, 760, 56, 100, [18, 18, 8, 8]), [300, 760, 56, 100], { base: '#F4F7FA', light: '#FFFFFF', dark: '#B9C6D2', lw: 3, hatch: false, spec: [314, 790, 6, 22] });
    polish(P.rr(312, 744, 32, 20, 5), [312, 744, 32, 20], { base: '#3D8BEA', light: '#8DC0FF', dark: '#1D5AA8', lw: 3, hatch: false, rim: false });
    // caixa de ovos
    polish(P.poly([[96, 832], [288, 832], [280, 862], [104, 862]]), [96, 832, 192, 30], { base: '#B9C2C8', light: '#E4E9EC', dark: '#88939B', lw: 3, hatch: false });
    for (let i = 0; i < 5; i++) if (i >= 5 - eggsLeft) drawEgg(120 + i * 37, 822, .9);
    // prateleiras de vidro
    for (const sy of [862, 1062]) { ctx.fillStyle = 'rgba(170,215,235,.65)'; ctx.fillRect(ix0 + 4, sy, ix1 - ix0 - 8, 9); ctx.strokeStyle = 'rgba(30,22,18,.6)'; ctx.lineWidth = 2.5; ctx.strokeRect(ix0 + 4, sy, ix1 - ix0 - 8, 9); }
    // geleia, maçã, queijo
    polish(P.rr(110, 990, 60, 72, 10), [110, 990, 60, 72], { base: '#E2384A', light: '#FF8A92', dark: '#961C2A', lw: 3, hatch: false, spec: [124, 1010, 6, 14] });
    polish(P.rr(106, 978, 68, 18, 5), [106, 978, 68, 18], { base: '#F2C24E', light: '#FFE69A', dark: '#B88A1A', lw: 3, hatch: false, rim: false });
    polish(P.ell(232, 1036, 26, 25), [206, 1011, 52, 50], { base: '#8BCB45', light: '#C8F08A', dark: '#4E8A1E', lw: 3, spec: [222, 1026, 7, 5] });
    polish(P.poly([[290, 1062], [360, 1062], [360, 1020]]), [290, 1020, 70, 42], { base: '#FFD34E', light: '#FFF0A8', dark: '#D69E12', lw: 3, hatch: false });
    // gaveta de verduras
    polish(P.rr(92, 1130, 276, 130, 14), [92, 1130, 276, 130], { base: 'rgba(200,235,245,.85)', light: 'rgba(240,252,255,.9)', dark: 'rgba(150,190,205,.9)', lw: 3, hatch: false });
    for (let i = 0; i < 4; i++) polish(P.ell(130 + i * 62, 1180, 30, 22, i * .4), [100 + i * 62, 1158, 60, 44], { base: '#58B048', light: '#9AE07E', dark: '#2E7426', lw: 2.5, hatch: false, rim: false });
    ctx.restore();
  }
  // porta principal (dobradiça à esquerda)
  const th = eio(open) * 1.85, c = Math.cos(th), per = Math.sin(th) * 30;
  const xf = x0 + (x1 - x0) * c;
  const door = P.poly([[x0, split + 4], [x0, y1 - 4], [xf, y1 - 4 + per], [xf, split + 4 - per]]);
  if (c > 0) {
    polish(door, [x0, split - per, Math.max(xf - x0, 2), y1 - split + 2 * per], { base: '#D7ECEC', light: '#FFFFFF', dark: '#9ABDC0', lw: 4.5, spec: [x0 + (xf - x0) * .35, 760, 40 * c + 1, 30], specA: .6 });
    polish(P.rr(x0 + (xf - x0) * .86, 700, 16 * c + 2, 190, 8), [x0 + (xf - x0) * .86, 700, 16, 190], { ...METAL, lw: 3, hatch: false, rim: false });
  } else {
    polish(door, [xf, split - per, Math.max(x0 - xf, 2), y1 - split + 2 * per], { base: '#EEF6F8', light: '#FFFFFF', dark: '#B5CDD3', lw: 4.5, hatch: false });
  }
  if (open > .01) { // luz fria saindo
    ctx.save(); ctx.globalCompositeOperation = 'screen';
    glow(240, 980, 430, 'rgba(190,230,255,A)', .45 * open);
    ctx.restore();
  }
}
function drawCounter(t, knobs) {
  contact(770, 1300, 330, 16, .4);
  // armário
  polish(P.rr(460, 1008, 620, 276, 6), [460, 1008, 620, 276], { ...WOOD, lw: 4, hatchStep: 10, tex: () => grain(460, 1060, 1080, 1280, 12, 3) });
  ctx.fillStyle = '#5A3A22'; ctx.fillRect(470, 1276, 600, 22);
  ctx.strokeStyle = INK; ctx.lineWidth = 3.5;
  for (const [dx, w] of [[476, 150], [636, 266], [912, 154]]) {
    ctx.beginPath(); ctx.roundRect(dx, 1074, w, 190, 6); ctx.stroke();
    ctx.strokeStyle = 'rgba(255,220,170,.35)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.roundRect(dx + 8, 1082, w - 16, 174, 4); ctx.stroke();
    ctx.strokeStyle = INK; ctx.lineWidth = 3.5;
  }
  for (const kx of [596, 690, 846, 932]) polish(P.ell(kx, 1100, 8, 8), [kx - 8, 1092, 16, 16], { base: '#E6B53A', light: '#FFF0A0', dark: '#A87A10', lw: 3, hatch: false, rim: false, spec: [kx - 2, 1097, 3, 2] });
  // faixa de comandos do fogão
  polish(P.rr(640, 1012, 262, 52, 6), [640, 1012, 262, 52], { base: '#4A5058', light: '#8A929B', dark: '#22262B', lw: 3.5, hatch: false });
  knobs.forEach((ang, i) => {
    const kx = [710, 850][i];
    polish(P.ell(kx, 1038, 18, 18), [kx - 18, 1020, 36, 36], { ...METAL, lw: 3, hatch: false, rim: false, spec: [kx - 6, 1031, 6, 4] });
    ctx.save(); ctx.translate(kx, 1038); ctx.rotate(ang); ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(0, -13); ctx.lineTo(0, 4); ctx.stroke(); ctx.restore();
  });
  // tampo
  polish(P.poly([[472, 930], [1068, 930], [1086, 976], [454, 976]]), [454, 930, 632, 46], {
    base: '#EFE8DC', light: '#FFFFFF', dark: '#CFC4B2', lw: 3.5, hatch: false,
    tex: () => { for (let i = 0; i < 90; i++) { ctx.fillStyle = 'rgba(120,100,80,.25)'; ctx.fillRect(460 + hash(i) * 620, 932 + hash(i + 40) * 42, 2, 2); } }
  });
  polish(P.rr(454, 974, 632, 36, 4), [454, 974, 632, 36], { base: '#E6DDCE', light: '#F8F3EA', dark: '#BDB09A', lw: 3.5, hatch: false });
  // cooktop de vidro
  polish(P.poly([[640, 935], [902, 935], [908, 971], [634, 971]]), [634, 935, 274, 36], { base: '#2A2B31', light: '#4C4F58', dark: '#15161A', lw: 3, hatch: false, rim: false });
  ctx.strokeStyle = 'rgba(255,255,255,.25)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(660, 940); ctx.lineTo(700, 940); ctx.stroke();
  for (const bx of [710, 850]) {
    ctx.strokeStyle = '#7A7F86'; ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(bx, 954, 50, 11, 0, 0, TAU); ctx.stroke();
    ctx.strokeStyle = '#111'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(bx - 60, 954); ctx.lineTo(bx + 60, 954); ctx.stroke();
  }
}
function drawPot(t, eggsIn) {
  const cx = 710, top = 842, bot = 946;
  const body = () => { ctx.beginPath(); ctx.moveTo(cx - 92, top); ctx.lineTo(cx - 92, bot - 20); ctx.quadraticCurveTo(cx - 92, bot, cx - 70, bot); ctx.lineTo(cx + 70, bot); ctx.quadraticCurveTo(cx + 92, bot, cx + 92, bot - 20); ctx.lineTo(cx + 92, top); ctx.closePath(); };
  for (const sx of [-1, 1]) polish(P.rr(cx + sx * 92 - (sx < 0 ? 34 : 0), 858, 34, 16, 8), [cx - 130, 858, 260, 16], { base: '#3D434A', light: '#79828B', dark: '#1D2126', lw: 3, hatch: false, rim: false });
  polish(body, [cx - 92, top, 184, bot - top], {
    ...METAL, lw: 4, hatch: true,
    tex: () => { ctx.fillStyle = 'rgba(255,255,255,.7)'; ctx.fillRect(cx - 62, top, 14, bot - top); ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.fillRect(cx - 40, top, 6, bot - top); ctx.fillStyle = 'rgba(60,70,80,.25)'; ctx.fillRect(cx + 40, top, 22, bot - top); }
  });
  // água + ovos
  polish(P.ell(cx, top, 92, 17), [cx - 92, top - 17, 184, 34], { base: '#5F6870', light: '#8D96A0', dark: '#383E45', lw: 4, hatch: false, rim: false });
  ctx.save(); ctx.beginPath(); ctx.ellipse(cx, top + 2, 82, 12, 0, 0, TAU); ctx.clip();
  const wg = ctx.createLinearGradient(cx - 80, 0, cx + 80, 0); wg.addColorStop(0, '#9FD3F2'); wg.addColorStop(1, '#5FA6D3');
  ctx.fillStyle = wg; ctx.fillRect(cx - 90, top - 14, 180, 30);
  for (let i = 0; i < eggsIn; i++) drawEgg(cx - 20 + i * 38, top + 6, .85, 1.4);
  ctx.strokeStyle = 'rgba(255,255,255,.7)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(cx - 30, top + 1, 20, 3, 0, 0, TAU); ctx.stroke();
  ctx.restore();
}
function drawFlame(t, k) {
  if (k <= 0.01) return;
  const cx = 710;
  ctx.save(); ctx.globalCompositeOperation = 'screen';
  glow(cx, 950, 150, 'rgba(255,150,60,A)', .45 * k);
  glow(cx, 954, 90, 'rgba(90,150,255,A)', .5 * k);
  ctx.restore();
  for (let i = 0; i < 9; i++) {
    const a = Math.PI * (i / 8), x = cx + Math.cos(a) * 56, y = 952 + Math.sin(a) * 10;
    const fl = (1 + .3 * Math.sin(t * 41 + i * 2.1) + .2 * Math.sin(t * 23 + i)) * k;
    const hh = 34 * fl, w = 8;
    ctx.beginPath(); ctx.moveTo(x - w, y); ctx.quadraticCurveTo(x - w, y - hh * .5, x + Math.sin(t * 17 + i) * 3, y - hh); ctx.quadraticCurveTo(x + w, y - hh * .5, x + w, y); ctx.closePath();
    const g = ctx.createLinearGradient(0, y, 0, y - hh); g.addColorStop(0, '#2E6BFF'); g.addColorStop(.5, '#7FB8FF'); g.addColorStop(1, 'rgba(255,180,70,.9)');
    ctx.fillStyle = g; ctx.fill();
  }
}
function drawPlant(t) {
  const x = 1040, y = 934;
  ctx.save(); ctx.translate(x, y - 50); ctx.rotate(Math.sin(t * 1.3) * .035);
  const leaves = [[-.9, 70], [-.45, 85], [0, 92], [.45, 84], [.9, 72], [-.2, 60], [.25, 64]];
  leaves.forEach(([a, l], i) => {
    ctx.save(); ctx.rotate(a + Math.sin(t * 1.7 + i) * .03);
    polish(() => { ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(22, -l * .5, 0, -l); ctx.quadraticCurveTo(-22, -l * .5, 0, 0); ctx.closePath(); }, [-22, -l, 44, l], { base: '#4FA545', light: '#8ED476', dark: '#2A6E27', lw: 3, hatchStep: 6, rimW: 3, rimOff: 3 });
    ctx.strokeStyle = 'rgba(220,255,200,.75)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(0, -4); ctx.lineTo(0, -l + 8); ctx.stroke();
    ctx.restore();
  });
  ctx.restore();
  polish(P.poly([[x - 38, y - 56], [x + 38, y - 56], [x + 30, y], [x - 30, y]]), [x - 38, y - 56, 76, 56], { base: '#D9744A', light: '#F4A27A', dark: '#9E4525', lw: 3.5, spec: [x - 18, y - 40, 8, 10], specA: .5 });
  polish(P.rr(x - 42, y - 64, 84, 14, 4), [x - 42, y - 64, 84, 14], { base: '#E5845A', light: '#FFB28C', dark: '#A64F2C', lw: 3.5, hatch: false });
}
function drawStool() {
  const x = 900, y = 1150;
  contact(x, 1330, 110, 14, .4);
  for (const [dx, an] of [[-58, -.12], [58, .12], [0, 0]]) {
    ctx.save(); ctx.translate(x + dx, y + 18); ctx.rotate(an);
    polish(P.rr(-9, 0, 18, 164, 6), [-9, 0, 18, 164], { ...WOOD, lw: 3.5, hatch: false });
    ctx.restore();
  }
  polish(P.rr(x - 58, 1262, 116, 10, 4), [x - 58, 1262, 116, 10], { ...WOOD, lw: 3, hatch: false, rim: false });
  polish(P.rr(x - 82, y, 164, 24, 10), [x - 82, y, 164, 24], { ...WOOD, lw: 4, hatch: false });
  polish(P.ell(x, y, 82, 15), [x - 82, y - 15, 164, 30], { ...WOOD, lw: 4, hatch: false, spec: [x - 30, y - 6, 26, 5], tex: () => grain(x - 82, y - 15, x + 82, y + 15, 4, 11) });
}
function drawFloor() {
  const g = ctx.createLinearGradient(0, 1300, 0, 2300); g.addColorStop(0, '#C88E5A'); g.addColorStop(1, '#9E6636');
  ctx.fillStyle = g; ctx.fillRect(-700, 1300, 3100, 1100);
  ctx.strokeStyle = 'rgba(70,35,12,.45)'; ctx.lineWidth = 3;
  for (let r = 0; r < 14; r++) {
    const y = 1300 + r * 76; ctx.beginPath(); ctx.moveTo(-700, y); ctx.lineTo(2400, y); ctx.stroke();
    for (let x = -700 + (r % 3) * 140; x < 2400; x += 420) { ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + 76); ctx.stroke(); }
  }
  grain(-700, 1310, 2400, 2280, 40, 21, 'rgba(90,45,15,.16)', 1.5);
  // rodapé
  polish(P.rr(-700, 1266, 3100, 36, 0), [-700, 1266, 3100, 36], { ...WHITE, lw: 3.5, hatch: false });
  // tapete redondo
  ctx.save(); ctx.translate(760, 1372); ctx.scale(1, .17);
  const cols = ['#F0A07E', '#FFF1DD', '#7FB7C9', '#FFF1DD', '#F0A07E'];
  cols.forEach((c, i) => { const r = 340 - i * 62; polish(P.ell(0, 0, r, r), [-r, -r, 2 * r, 2 * r], { base: c, light: '#FFFFFF', dark: c, lw: 0, hatch: false, rim: false }); });
  ctx.restore();
  ctx.strokeStyle = INK; ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(760, 1372, 340, 58, 0, 0, TAU); ctx.stroke();
}
function drawBeams(t) {
  ctx.save(); ctx.globalCompositeOperation = 'screen';
  const beam = (pts, a) => {
    const g = ctx.createLinearGradient(700, 400, 1150, 1300);
    g.addColorStop(0, `rgba(255,236,190,${a})`); g.addColorStop(1, 'rgba(255,236,190,0)');
    ctx.fillStyle = g; ctx.beginPath(); pts.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); ctx.closePath(); ctx.fill();
  };
  const s = .2 + .03 * Math.sin(t * 1.4);
  beam([[640, 360], [760, 360], [1240, 1300], [1040, 1300]], s);
  beam([[800, 360], [880, 360], [1380, 1300], [1250, 1300]], s * .8);
  // poeira dourada
  for (let i = 0; i < 34; i++) {
    const v = (hash(i + 3) + t * .018) % 1, u = hash(i + 70);
    const x = lerp(660 + u * 180, 1110 + u * 230, v) + Math.sin(t * .8 + i) * 12, y = lerp(380, 1290, v);
    ctx.fillStyle = `rgba(255,245,215,${.7 * Math.sin(v * Math.PI)})`; ctx.beginPath(); ctx.arc(x, y, 2.5 + hash(i) * 2, 0, TAU); ctx.fill();
  }
  ctx.restore();
}

// ---------- textos (tela) ----------
function pill(words, times, t, cy, size, fadeOut = 1e9, dark = true) {
  const vis = words.filter((w, i) => t >= times[i]);
  if (!vis.length) return;
  const fo = 1 - prog(t, fadeOut, fadeOut + .3); if (fo <= 0) return;
  ctx.save(); ctx.font = `800 ${size}px IT`;
  const sp = size * .28, ws = words.map(w => ctx.measureText(w).width);
  const target = n => ws.slice(0, n).reduce((a, b) => a + b, 0) + sp * (n - 1);
  const n = vis.length, lastT = times[n - 1];
  const wNow = lerp(n > 1 ? target(n - 1) : 0, target(n), eout(prog(t, lastT, lastT + .16)));
  const padX = size * .62, h = size * 1.65, pw = wNow + padX * 2, x0 = W / 2 - pw / 2;
  ctx.globalAlpha = fo;
  ctx.shadowColor = 'rgba(0,0,0,.35)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 8;
  ctx.fillStyle = dark ? 'rgba(14,12,12,.86)' : 'rgba(255,255,255,.94)';
  ctx.beginPath(); ctx.roundRect(x0, cy - h / 2, pw, h, h / 2); ctx.fill();
  ctx.shadowColor = 'transparent';
  ctx.strokeStyle = dark ? 'rgba(255,255,255,.22)' : 'rgba(30,22,18,.9)'; ctx.lineWidth = dark ? 2 : 4; ctx.stroke();
  ctx.textBaseline = 'middle';
  let xx = W / 2 - target(n) / 2;
  for (let i = 0; i < n; i++) {
    const p = eout(prog(t, times[i], times[i] + .18));
    ctx.globalAlpha = fo * p * (i === n - 1 ? 1 : .78);
    ctx.fillStyle = dark ? '#fff' : INK;
    ctx.fillText(words[i], xx, cy + (1 - p) * 22 + size * .04);
    xx += ws[i] + sp;
  }
  ctx.restore();
}
function typedTitle(t, t0, lines, y, size) {
  const all = lines.join('\n'), per = .045, n = Math.floor((t - t0) / per);
  if (n < 0) return;
  ctx.save(); ctx.font = `800 ${size}px IT`; ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
  const lw = lines.map(l => ctx.measureText(l).width), maxW = Math.max(...lw);
  const lh = size * 1.12, cardH = lh * lines.length + size * .9, cardW = maxW + size * 1.2;
  const a = eout(prog(t, t0 - .2, t0 + .1));
  ctx.globalAlpha = a;
  ctx.shadowColor = 'rgba(40,25,10,.3)'; ctx.shadowBlur = 34; ctx.shadowOffsetY = 10;
  ctx.fillStyle = 'rgba(255,253,248,.95)'; ctx.beginPath(); ctx.roundRect(W / 2 - cardW / 2, y, cardW, cardH, 34); ctx.fill();
  ctx.shadowColor = 'transparent'; ctx.strokeStyle = INK; ctx.lineWidth = 4.5; ctx.stroke();
  let shown = 0, cx = 0, cy = 0;
  lines.forEach((l, i) => {
    const take = clamp(n - shown, 0, l.length); shown += l.length;
    const s = l.slice(0, take), lx = W / 2 - lw[i] / 2, ly = y + size * .45 + lh * (i + 1) - size * .2;
    ctx.fillStyle = INK; ctx.fillText(s, lx, ly);
    if (take > 0 || i === 0) { cx = lx + ctx.measureText(s).width; cy = ly; }
  });
  const done = n >= all.replace('\n', '').length;
  if (!done || Math.floor(t * 2.5) % 2 === 0) { ctx.fillStyle = '#E35C4C'; ctx.fillRect(cx + 6, cy - size * .78, 7, size * .9); }
  if (done) {
    const tEnd = t0 + all.length * per, p = eout(prog(t, tEnd, tEnd + .35));
    const lx = W / 2 - lw[lw.length - 1] / 2, ly = y + size * .45 + lh * lines.length - size * .2 + 16;
    ctx.fillStyle = '#FFC83D'; ctx.beginPath(); ctx.roundRect(lx, ly, lw[lw.length - 1] * p, 14, 7); ctx.fill();
  }
  ctx.restore();
}

// ---------- novos elementos: celular, ideia, notas ----------
function drawPhone(x, y, t) {
  ctx.save(); ctx.translate(x, y);
  polish(P.rr(-34, -64, 68, 128, 12), [-34, -64, 68, 128], { base: '#2C3036', light: '#5A616B', dark: '#121418', lw: 3, hatch: false, rim: false });
  ctx.save(); ctx.beginPath(); ctx.roundRect(-30, -58, 60, 116, 8); ctx.clip();
  ctx.fillStyle = '#F7F8FA'; ctx.fillRect(-30, -58, 60, 116);
  ctx.fillStyle = '#FF7A1A'; ctx.fillRect(-30, -58, 60, 15);
  ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
  ctx.fillStyle = '#fff'; ctx.font = '800 6.4px IT'; ctx.fillText('Loja', -25, -50.2);
  // carrinho
  ctx.strokeStyle = '#fff'; ctx.lineWidth = .9; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(15, -53.5); ctx.lineTo(17, -53.5); ctx.lineTo(18.5, -48.5); ctx.lineTo(24, -48.5); ctx.lineTo(25, -52); ctx.lineTo(17.8, -52); ctx.stroke();
  ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(19.3, -47, .9, 0, TAU); ctx.arc(23.3, -47, .9, 0, TAU); ctx.fill();
  // busca sendo digitada
  const q = 'cozedor de ovos', n = Math.floor(clamp((t - 9.2) / .035, 0, q.length));
  ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.roundRect(-26, -40, 52, 10, 5); ctx.fill();
  ctx.strokeStyle = '#C9CED6'; ctx.lineWidth = .8; ctx.stroke();
  ctx.fillStyle = n ? '#222' : '#9AA0A8'; ctx.font = '600 4.6px IT';
  ctx.fillText(n ? q.slice(0, n) + (n < q.length && Math.floor(t * 5) % 2 ? '|' : '') : 'Buscar...', -21, -34.8);
  ctx.strokeStyle = '#888'; ctx.lineWidth = .9; ctx.beginPath(); ctx.arc(20, -35.5, 2.2, 0, TAU); ctx.moveTo(21.6, -33.9); ctx.lineTo(23.3, -32.2); ctx.stroke();
  // card do produto
  const pc = eback(prog(t, 9.8, 10.15));
  if (pc > 0) {
    ctx.save(); ctx.translate(0, 13); ctx.scale(pc, pc); ctx.translate(0, -13);
    ctx.shadowColor = 'rgba(0,0,0,.18)'; ctx.shadowBlur = 3; ctx.fillStyle = '#fff';
    ctx.beginPath(); ctx.roundRect(-26, -26, 52, 80, 5); ctx.fill(); ctx.shadowColor = 'transparent';
    ctx.fillStyle = '#EAF3FA'; ctx.beginPath(); ctx.roundRect(-23, -23, 46, 30, 4); ctx.fill();
    drawCooker(0, 4, .118, { lid: 0, eggs: [1, 1, 1, 1, 1, 1, 1], light: 'off' }, t);
    ctx.textAlign = 'center'; ctx.fillStyle = INK; ctx.font = '800 5.3px IT';
    ctx.fillText('Cozedor de ovos', 0, 13); ctx.fillText('elétrico', 0, 19.5);
    ctx.fillStyle = '#FFB400'; ctx.font = '800 4.8px IT, sans-serif'; ctx.fillText('★★★★★', 0, 26);
    ctx.fillStyle = '#6B7280'; ctx.font = '600 3.7px IT'; ctx.fillText('7 ovos · desliga sozinho', 0, 32);
    const press = t > 11.5 && t < 11.65 ? .9 : 1, done = t > 11.65;
    ctx.save(); ctx.translate(0, 43); ctx.scale(press, press);
    ctx.fillStyle = done ? '#22B358' : '#FF7A1A'; ctx.beginPath(); ctx.roundRect(-21, -6.5, 42, 13, 6.5); ctx.fill();
    ctx.fillStyle = '#fff'; ctx.font = '800 5.6px IT'; ctx.fillText(done ? 'Comprado!' : 'Comprar', 0, .4);
    ctx.restore(); ctx.restore();
  }
  const ok = prog(t, 11.75, 12.05);
  if (ok > 0) {
    ctx.fillStyle = `rgba(255,255,255,${.88 * ok})`; ctx.fillRect(-30, -58, 60, 116);
    ctx.save(); ctx.translate(0, -6); const k = eback(ok); ctx.scale(k, k);
    ctx.fillStyle = '#22B358'; ctx.beginPath(); ctx.arc(0, 0, 13, 0, TAU); ctx.fill();
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(-6, 0); ctx.lineTo(-1.5, 5); ctx.lineTo(7, -5); ctx.stroke(); ctx.restore();
    ctx.globalAlpha = ok; ctx.fillStyle = INK; ctx.font = '800 6.4px IT'; ctx.textAlign = 'center'; ctx.fillText('Pedido feito!', 0, 16); ctx.globalAlpha = 1;
  }
  ctx.restore();
  ctx.strokeStyle = 'rgba(255,255,255,.22)'; ctx.lineWidth = 3; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-22, -28); ctx.lineTo(-6, -52); ctx.stroke();
  ctx.restore();
}
function drawBulb(x, y, t, t0, t1) {
  const p = prog(t, t0, t0 + .3), f = 1 - prog(t, t1 - .25, t1);
  if (p <= 0 || f <= 0) return;
  ctx.save(); ctx.translate(x, y + Math.sin(t * 7) * 4); ctx.scale(eback(p), eback(p)); ctx.globalAlpha = f;
  glow(0, -10, 110, 'rgba(255,230,120,A)', .7);
  ctx.strokeStyle = 'rgba(255,200,40,.9)'; ctx.lineWidth = 6; ctx.lineCap = 'round';
  for (let i = 0; i < 7; i++) { const a = -Math.PI + i / 6 * Math.PI; ctx.beginPath(); ctx.moveTo(Math.cos(a) * 62, -10 + Math.sin(a) * 62); ctx.lineTo(Math.cos(a) * 80, -10 + Math.sin(a) * 80); ctx.stroke(); }
  polish(P.rr(-17, 22, 34, 26, 6), [-17, 22, 34, 26], { ...METAL, lw: 3.5, hatch: false, rim: false });
  ctx.strokeStyle = 'rgba(30,22,18,.6)'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(-16, 31); ctx.lineTo(16, 31); ctx.moveTo(-16, 39); ctx.lineTo(16, 39); ctx.stroke();
  polish(() => { ctx.beginPath(); ctx.arc(0, -12, 40, Math.PI * .78, Math.PI * 2.22); ctx.lineTo(16, 22); ctx.lineTo(-16, 22); ctx.closePath(); }, [-40, -52, 80, 74],
    { base: '#FFE066', light: '#FFF8CC', dark: '#F2B800', lw: 4, hatch: false, spec: [-14, -26, 12, 9], specA: .95 });
  ctx.strokeStyle = '#E89A00'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(-8, 20); ctx.lineTo(-8, 0); ctx.quadraticCurveTo(0, -14, 8, 0); ctx.lineTo(8, 20); ctx.stroke();
  ctx.restore();
}
function note(x, y, t, t0) {
  const p = prog(t, t0, t0 + 1.2); if (p <= 0 || p >= 1) return;
  ctx.save(); ctx.translate(x + Math.sin(p * 9) * 10, y - p * 90); ctx.globalAlpha = Math.sin(p * Math.PI); ctx.scale(eback(clamp(p * 4)), eback(clamp(p * 4)));
  ctx.fillStyle = INK; ctx.strokeStyle = INK; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.ellipse(-12, 20, 14, 10, -.4, 0, TAU); ctx.fill();
  ctx.beginPath(); ctx.moveTo(0, 18); ctx.lineTo(0, -28); ctx.quadraticCurveTo(14, -18, 18, -4); ctx.stroke();
  ctx.restore();
}
function paw(x, y) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(-.5);
  polish(P.ell(0, 30, 22, 44), [-22, -14, 44, 88], { ...MOM, lw: 3.5 });
  polish(P.ell(0, 0, 16, 11), [-16, -11, 32, 22], { base: '#6E4022', light: '#94603A', dark: '#4A2A14', lw: 3, hatch: false, rim: false });
  ctx.restore();
}

// legenda: a narração inteira, em grupos curtos
const CHUNKS = (() => {
  const out = [];
  for (const f of FALAS) {
    let cur = null;
    f.words.forEach((w, i) => {
      if (!cur) cur = { quem: f.quem, words: [], times: [] };
      const tok = f.tokens[i];
      cur.words.push(tok); cur.times.push(f.start + w[1]);
      if (/[,.!?…]$/.test(tok) || cur.words.length >= 4 || i === f.words.length - 1) { cur.end = f.start + w[1] + w[2]; out.push(cur); cur = null; }
    });
  }
  out.forEach((c, i) => { const nx = out[i + 1]; c.hide = nx && nx.times[0] < c.end + .6 ? nx.times[0] : c.end + .5; });
  return out;
})();
const QUEM = { mae: 'MAMÃE', filha: 'CAPIVINHA' };
function caption(t) {
  const c = CHUNKS.find(c => t >= c.times[0] && t < c.hide);
  if (!c) return;
  pill(c.words, c.times, t, 1340, 56);
  if (QUEM[c.quem]) {
    const a = eout(prog(t, c.times[0], c.times[0] + .15));
    ctx.save(); ctx.globalAlpha = a; ctx.font = '800 28px IT'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    const w = ctx.measureText(QUEM[c.quem]).width + 36;
    ctx.fillStyle = 'rgba(14,12,12,.86)'; ctx.beginPath(); ctx.roundRect(W / 2 - w / 2, 1340 - 92 - 22, w, 44, 22); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,.22)'; ctx.lineWidth = 2; ctx.stroke();
    ctx.fillStyle = 'rgba(255,255,255,.8)'; ctx.fillText(QUEM[c.quem], W / 2, 1340 - 92 + 1);
    ctx.restore();
  }
}
function linkPill(t, t0, y) {
  const p = prog(t, t0, t0 + .3); if (p <= 0) return;
  ctx.save(); ctx.translate(W / 2, y + Math.sin(t * 6) * 6); ctx.scale(eback(p), eback(p));
  ctx.font = '800 50px IT'; ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
  const tw = ctx.measureText('link na bio').width, w = tw + 140, h = 84;
  ctx.shadowColor = 'rgba(0,0,0,.3)'; ctx.shadowBlur = 24; ctx.shadowOffsetY = 8;
  ctx.fillStyle = 'rgba(14,12,12,.9)'; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, h / 2); ctx.fill();
  ctx.shadowColor = 'transparent'; ctx.strokeStyle = 'rgba(255,255,255,.25)'; ctx.lineWidth = 2; ctx.stroke();
  const ax = -w / 2 + 50, ay = Math.sin(t * 9) * 4;
  ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.moveTo(ax, ay - 22); ctx.lineTo(ax + 18, ay); ctx.lineTo(ax + 6, ay); ctx.lineTo(ax + 6, ay + 20); ctx.lineTo(ax - 6, ay + 20); ctx.lineTo(ax - 6, ay); ctx.lineTo(ax - 18, ay); ctx.closePath(); ctx.fill();
  ctx.fillText('link na bio', -w / 2 + 92, 3);
  ctx.restore();
}


// ---------- pia, bucha, escorredor, bactérias ----------
function drawSinkArea(t) {
  polish(P.poly([[634, 933], [908, 933], [912, 973], [630, 973]]), [630, 933, 282, 40], { base: '#EFE8DC', light: '#FFFFFF', dark: '#CFC4B2', lw: 0, hatch: false, rim: false });
  polish(P.rr(640, 1012, 262, 52, 4), [640, 1012, 262, 52], { ...WOOD, lw: 3.5, hatch: false, tex: () => grain(640, 1012, 902, 1064, 3, 5) });
  polish(P.ell(771, 1038, 8, 8), [763, 1030, 16, 16], { base: '#E6B53A', light: '#FFF0A0', dark: '#A87A10', lw: 3, hatch: false, rim: false });
  polish(P.poly([[655, 938], [835, 938], [842, 970], [648, 970]]), [648, 938, 194, 32], { base: '#8E98A2', light: '#D9E0E6', dark: '#55606A', lw: 3.5, hatch: false, rim: false });
  ctx.strokeStyle = 'rgba(255,255,255,.6)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(660, 941); ctx.lineTo(830, 941); ctx.stroke();
  ctx.fillStyle = 'rgba(30,40,50,.5)'; ctx.beginPath(); ctx.ellipse(745, 960, 16, 3.5, 0, 0, TAU); ctx.fill();
  polish(P.rr(727, 924, 36, 14, 6), [727, 924, 36, 14], { ...METAL, lw: 3, hatch: false, rim: false });
  const tap = () => { ctx.beginPath(); ctx.moveTo(745, 928); ctx.lineTo(745, 872); ctx.quadraticCurveTo(745, 846, 772, 846); ctx.lineTo(786, 846); ctx.lineTo(786, 864); };
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  tap(); ctx.strokeStyle = INK; ctx.lineWidth = 19; ctx.stroke();
  tap(); ctx.strokeStyle = '#B9C3CC'; ctx.lineWidth = 12; ctx.stroke();
  ctx.translate(-3, -3); tap(); ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = 3.5; ctx.stroke();
  ctx.restore();
  polish(P.ell(745, 902, 14, 8), [731, 894, 28, 16], { ...METAL, lw: 3, hatch: false, rim: false });
}
function drawSponge(x, y, s, kind, rot = 0, t = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  const old = kind === 'old';
  polish(P.rr(-34, -18, 68, 36, 9), [-34, -18, 68, 36], {
    base: old ? '#B99B3E' : '#FFD54A', light: old ? '#D9C27A' : '#FFF0A0', dark: old ? '#7A6420' : '#D9A514', lw: 3.5, hatch: false,
    tex: () => {
      for (let i = 0; i < 26; i++) { ctx.fillStyle = old ? 'rgba(80,60,20,.45)' : 'rgba(200,140,0,.35)'; ctx.beginPath(); ctx.arc((hash(i) - .5) * 64, -2 + hash(i + 4) * 18, 1.8, 0, TAU); ctx.fill(); }
      if (old) for (let i = 0; i < 4; i++) { ctx.fillStyle = 'rgba(95,70,40,.45)'; ctx.beginPath(); ctx.ellipse((hash(i + 20) - .5) * 50, 4 + hash(i + 30) * 8, 9, 5, i, 0, TAU); ctx.fill(); }
    }
  });
  polish(P.rr(-34, -18, 68, 13, [9, 9, 2, 2]), [-34, -18, 68, 13], { base: old ? '#4F6E3E' : '#2FA14E', light: old ? '#7C9466' : '#7DDA8A', dark: old ? '#2C4220' : '#1B6A30', lw: 3, hatch: false, rim: false });
  if (old) { ctx.fillStyle = 'rgba(150,200,230,.6)'; for (let i = 0; i < 3; i++) { const ph = (t * .8 + i * .33) % 1; ctx.beginPath(); ctx.ellipse(-20 + i * 20, 18 + ph * 10, 3, 4, 0, 0, TAU); ctx.fill(); } }
  else { ctx.strokeStyle = 'rgba(255,255,255,.75)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(-24, -1); ctx.lineTo(-8, -1); ctx.stroke(); }
  ctx.restore();
}
function plate(x, y, rot, old, k = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k, k);
  polish(P.ell(0, 0, 10, 40), [-10, -40, 20, 80], { base: old ? '#E6DCC6' : '#FBFBF8', light: '#FFFFFF', dark: old ? '#A89A7C' : '#C9CED3', lw: 3, hatch: false, rimW: 3, rimOff: 2 });
  ctx.strokeStyle = old ? 'rgba(140,110,60,.6)' : '#2EC4B6'; ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(0, 0, 6, 34, 0, 0, TAU); ctx.stroke();
  if (old) { ctx.fillStyle = 'rgba(120,95,50,.45)'; ctx.beginPath(); ctx.ellipse(2, 10, 4, 7, 0, 0, TAU); ctx.fill(); }
  ctx.restore();
}
function drawRack(x, y, s, kind, t, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const old = kind === 'old';
  if (old) {
    ctx.fillStyle = 'rgba(110,145,165,.5)'; ctx.beginPath(); ctx.ellipse(0, 3, 104, 11, 0, 0, TAU); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,.5)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(-30, 1, 30, 3, 0, 0, TAU); ctx.stroke();
  } else contact(0, 4, 100, 10, .35);
  const plates = o.plates == null ? 4 : o.plates;
  for (let i = 0; i < 4; i++) {
    const p = typeof plates === 'number' ? (i < plates ? 1 : 0) : plates[i];
    if (p > 0) plate(-48 + i * 26, -46 - (1 - eback(p)) * 160, -.12 + i * .04, old);
  }
  if (old) {
    ctx.save(); ctx.lineCap = 'round';
    const wire = (col, w) => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); ctx.rect(-80, -60, 160, 58); for (let xx = -64; xx <= 64; xx += 16) { ctx.moveTo(xx, -60); ctx.lineTo(xx, -2); } ctx.moveTo(-80, -30); ctx.lineTo(80, -30); ctx.stroke(); };
    wire(INK, 6); wire('#8C8478', 3);
    ctx.fillStyle = 'rgba(190,95,30,.85)'; for (let i = 0; i < 8; i++) { ctx.beginPath(); ctx.arc(-76 + hash(i) * 152, -58 + hash(i + 3) * 56, 2.5 + hash(i + 6) * 2.5, 0, TAU); ctx.fill(); }
    for (const sx of [-74, 74]) { ctx.strokeStyle = INK; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(sx, -2); ctx.lineTo(sx + Math.sign(sx) * 6, 2); ctx.stroke(); }
    ctx.restore();
  } else {
    // copo de boca pra baixo
    polish(P.rr(52, -48, 30, 40, [4, 4, 10, 10]), [52, -48, 30, 40], { base: 'rgba(215,240,250,.9)', light: '#FFFFFF', dark: 'rgba(150,190,210,.9)', lw: 3, hatch: false, spec: [60, -36, 4, 10] });
    ctx.save(); ctx.lineCap = 'round';
    const bars = (col, w) => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(-84, -66); ctx.lineTo(-84, -16); ctx.moveTo(84, -66); ctx.lineTo(84, -16); ctx.moveTo(-84, -66); ctx.lineTo(48, -66); for (let xx = -70; xx <= 40; xx += 26) { ctx.moveTo(xx, -30); ctx.lineTo(xx, -16); } ctx.stroke(); };
    bars(INK, 8); bars('#F4F7F8', 4.5);
    ctx.restore();
    polish(P.rr(-90, -22, 180, 22, 9), [-90, -22, 180, 22], { base: '#F1F4F6', light: '#FFFFFF', dark: '#AAB4BE', lw: 3.5, hatch: false, spec: [-50, -16, 30, 4] });
    polish(P.rr(-90, -22, 180, 7, 4), [-90, -22, 180, 7], { base: '#2EC4B6', light: '#86E8DD', dark: '#168078', lw: 0, hatch: false, rim: false });
    polish(P.poly([[88, -14], [110, -6], [110, 0], [88, -2]]), [88, -14, 22, 14], { base: '#2EC4B6', light: '#86E8DD', dark: '#168078', lw: 3, hatch: false, rim: false });
    if (o.drip) for (let i = 0; i < 4; i++) { const ph = (t * 1.6 + i * .25) % 1; ctx.fillStyle = `rgba(110,190,240,${1 - ph})`; ctx.beginPath(); ctx.ellipse(-48 + i * 26, -8 - 40 + ph * 30, 3, 4.5, 0, 0, TAU); ctx.fill(); }
  }
  ctx.restore();
}
function drawHolder(x, y, s, t, sponge, wet = 0) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  contact(0, 3, 50, 7, .35);
  if (sponge) drawSponge(0, -46, .85, sponge, 0, t);
  polish(P.rr(-40, -44, 80, 44, 12), [-40, -44, 80, 44], { base: '#F1F4F6', light: '#FFFFFF', dark: '#AAB4BE', lw: 3.5, spec: [-20, -36, 12, 5] });
  ctx.fillStyle = 'rgba(70,90,100,.45)';
  for (let r = 0; r < 2; r++) for (let c = 0; c < 4; c++) { ctx.beginPath(); ctx.arc(-24 + c * 16, -28 + r * 14, 3.6, 0, TAU); ctx.fill(); }
  polish(P.rr(-40, -44, 80, 8, 4), [-40, -44, 80, 8], { base: '#2EC4B6', light: '#86E8DD', dark: '#168078', lw: 2.5, hatch: false, rim: false });
  if (wet > 0) for (let i = 0; i < 3; i++) { const ph = (t * 1.4 + i * .33) % 1; ctx.fillStyle = `rgba(110,190,240,${wet * (1 - ph)})`; ctx.beginPath(); ctx.ellipse(-16 + i * 16, 2 + ph * 14, 3, 4.5, 0, 0, TAU); ctx.fill(); }
  ctx.restore();
}
function germ(x, y, r, t, i, k = 1, a = 1) {
  if (k <= 0 || a <= 0) return;
  ctx.save(); ctx.translate(x, y + Math.sin(t * 5 + i) * 2.5); ctx.scale(k, k); ctx.globalAlpha = a;
  ctx.strokeStyle = INK; ctx.lineWidth = 2.5;
  for (let j = 0; j < 7; j++) { const an = j / 7 * TAU + i; ctx.beginPath(); ctx.moveTo(Math.cos(an) * r, Math.sin(an) * r); ctx.lineTo(Math.cos(an) * r * 1.45, Math.sin(an) * r * 1.45); ctx.stroke(); ctx.fillStyle = '#4E9E36'; ctx.beginPath(); ctx.arc(Math.cos(an) * r * 1.5, Math.sin(an) * r * 1.5, 2.6, 0, TAU); ctx.fill(); ctx.stroke(); }
  const pth = () => { ctx.beginPath(); for (let j = 0; j <= 28; j++) { const an = j / 28 * TAU, rr = r * (1 + .1 * Math.sin(an * 5 + t * 6 + i)); j ? ctx.lineTo(Math.cos(an) * rr, Math.sin(an) * rr) : ctx.moveTo(rr, 0); } ctx.closePath(); };
  polish(pth, [-r, -r, 2 * r, 2 * r], { base: '#6CC24A', light: '#B9EE92', dark: '#2F7A27', lw: 3, hatch: false, rimW: 3, rimOff: 2, spec: [-r * .4, -r * .45, r * .25, r * .16] });
  for (const sx of [-1, 1]) {
    ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(sx * r * .32, -r * .12, r * .24, 0, TAU); ctx.fill();
    ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(sx * r * .32 + 1, -r * .08, r * .12, 0, TAU); ctx.fill();
    ctx.strokeStyle = INK; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(sx * r * .55, -r * .5); ctx.lineTo(sx * r * .12, -r * .36); ctx.stroke();
  }
  ctx.strokeStyle = INK; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(-r * .35, r * .3); ctx.quadraticCurveTo(0, r * .55, r * .35, r * .3); ctx.stroke();
  ctx.restore();
}
// bactérias: [x, y, raio, nasce, onde]
const GERMS = [
  [838, 925, 13, 1.9, 's'], [872, 918, 15, 2.35, 's'], [900, 934, 12, 2.8, 's'], [822, 944, 11, 3.2, 's'], [858, 940, 12, 3.6, 's'], [888, 952, 10, 4.0, 's'],
  [955, 872, 13, 5.3, 'p'], [982, 860, 12, 5.55, 'p'], [1008, 878, 13, 5.8, 'p'], [968, 905, 11, 6.05, 'p'], [1000, 912, 12, 6.3, 'p'],
].map(([x, y, r, b, w], i) => ({ x, y, r, born: b, where: w, pop: 22.35 + i * .13 }));
function drawGerms(t) {
  GERMS.forEach((g, i) => {
    if (t < g.born || t > g.pop + .5) return;
    let x = g.x, y = g.y;
    if (g.where === 'p') { const p = eio(prog(t, g.born, g.born + .35)); x = lerp(870, g.x, p); y = lerp(930, g.y, p) + arc(p, 70); }
    const k = g.where === 's' ? eback(prog(t, g.born, g.born + .3)) : 1;
    if (t < g.pop) germ(x, y, g.r, t, i, k);
    else {
      const p = prog(t, g.pop, g.pop + .5);
      if (p < .25) germ(x, y, g.r, t, i, 1 + p * 1.4);
      smoke(x, y + 20, t, g.pop + .05, 3, .45);
      star(x, y, 16, t * 4, Math.sin(p * Math.PI));
    }
  });
}
function drawPhoneB(x, y, t) {
  ctx.save(); ctx.translate(x, y);
  polish(P.rr(-34, -64, 68, 128, 12), [-34, -64, 68, 128], { base: '#2C3036', light: '#5A616B', dark: '#121418', lw: 3, hatch: false, rim: false });
  ctx.save(); ctx.beginPath(); ctx.roundRect(-30, -58, 60, 116, 8); ctx.clip();
  ctx.fillStyle = '#F7F8FA'; ctx.fillRect(-30, -58, 60, 116);
  ctx.fillStyle = '#FF7A1A'; ctx.fillRect(-30, -58, 60, 15);
  ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
  ctx.fillStyle = '#fff'; ctx.font = '800 6.4px IT'; ctx.fillText('Loja', -25, -50.2);
  const q = 'escorredor de louça', n = Math.floor(clamp((t - 12.3) / .032, 0, q.length));
  ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.roundRect(-26, -40, 52, 10, 5); ctx.fill();
  ctx.strokeStyle = '#C9CED6'; ctx.lineWidth = .8; ctx.stroke();
  ctx.fillStyle = n ? '#222' : '#9AA0A8'; ctx.font = '600 4.3px IT';
  ctx.fillText(n ? q.slice(0, n) + (n < q.length && Math.floor(t * 5) % 2 ? '|' : '') : 'Buscar...', -22, -34.8);
  ctx.strokeStyle = '#888'; ctx.lineWidth = .9; ctx.beginPath(); ctx.arc(20, -35.5, 2.2, 0, TAU); ctx.moveTo(21.6, -33.9); ctx.lineTo(23.3, -32.2); ctx.stroke();
  const pc = eback(prog(t, 12.9, 13.25));
  if (pc > 0) {
    ctx.save(); ctx.translate(0, 13); ctx.scale(pc, pc); ctx.translate(0, -13);
    ctx.shadowColor = 'rgba(0,0,0,.18)'; ctx.shadowBlur = 3; ctx.fillStyle = '#fff';
    ctx.beginPath(); ctx.roundRect(-26, -26, 52, 80, 5); ctx.fill(); ctx.shadowColor = 'transparent';
    ctx.fillStyle = '#EAF3FA'; ctx.beginPath(); ctx.roundRect(-23, -23, 46, 30, 4); ctx.fill();
    ctx.save(); ctx.translate(-5, 3); ctx.scale(.15, .15); drawRack(0, 0, 1, 'new', t, { plates: 4 }); ctx.restore();
    ctx.save(); ctx.translate(15, 3); ctx.scale(.15, .15); drawHolder(0, 0, 1, t, 'new'); ctx.restore();
    ctx.textAlign = 'center'; ctx.fillStyle = INK; ctx.font = '800 5px IT';
    ctx.fillText('Escorredor de louça', 0, 13); ctx.fillText('+ porta-buchinha', 0, 19.5);
    ctx.fillStyle = '#FFB400'; ctx.font = '800 4.8px IT, sans-serif'; ctx.fillText('★★★★★', 0, 26);
    const press = t > 14.9 && t < 15.05 ? .9 : 1, done = t > 15.05;
    ctx.save(); ctx.translate(0, 43); ctx.scale(press, press);
    ctx.fillStyle = done ? '#22B358' : '#FF7A1A'; ctx.beginPath(); ctx.roundRect(-21, -6.5, 42, 13, 6.5); ctx.fill();
    ctx.fillStyle = '#fff'; ctx.font = '800 5.6px IT'; ctx.fillText(done ? 'Comprado!' : 'Comprar', 0, .4);
    ctx.restore();
    const pp = eback(prog(t, 14.35, 14.6));
    if (pp > 0) {
      ctx.save(); ctx.translate(-13, -19); ctx.rotate(-.18); ctx.scale(pp, pp);
      ctx.fillStyle = '#E8392C'; ctx.beginPath(); ctx.roundRect(-11, -4.5, 22, 9, 3); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.font = '900 4.6px IT'; ctx.fillText('KIT', 0, .3);
      ctx.restore();
    }
    ctx.restore();
  }
  const ok = prog(t, 15.15, 15.45);
  if (ok > 0) {
    ctx.fillStyle = `rgba(255,255,255,${.88 * ok})`; ctx.fillRect(-30, -58, 60, 116);
    ctx.save(); ctx.translate(0, -6); const k = eback(ok); ctx.scale(k, k);
    ctx.fillStyle = '#22B358'; ctx.beginPath(); ctx.arc(0, 0, 13, 0, TAU); ctx.fill();
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(-6, 0); ctx.lineTo(-1.5, 5); ctx.lineTo(7, -5); ctx.stroke(); ctx.restore();
    ctx.globalAlpha = ok; ctx.fillStyle = INK; ctx.font = '800 6.4px IT'; ctx.textAlign = 'center'; ctx.fillText('Pedido feito!', 0, 16); ctx.globalAlpha = 1;
  }
  ctx.restore();
  ctx.strokeStyle = 'rgba(255,255,255,.22)'; ctx.lineWidth = 3; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-22, -28); ctx.lineTo(-6, -52); ctx.stroke();
  ctx.restore();
}

function sweat(x, y, t, a) {
  if (a <= 0) return;
  for (let i = 0; i < 2; i++) {
    const ph = ((t * .9 + i * .5) % 1);
    ctx.save(); ctx.globalAlpha = a * Math.sin(ph * Math.PI);
    polish(eggPath(x + i * 26, y + ph * 50, 8, 11), [x + i * 26 - 8, y + ph * 50 - 11, 16, 22], { base: '#8FD0FF', light: '#E4F6FF', dark: '#3F94D6', lw: 2.5, hatch: false, rim: false });
    ctx.restore();
  }
}

// ---------- roteiro: A buchinha cheia de bactérias ----------
function talking(t, quem) {
  for (const f of FALAS) if (f.quem === quem) for (const w of f.words) if (t >= f.start + w[1] && t < f.start + w[1] + w[2]) return true;
  return false;
}
const SICK = t => prog(t, 6.6, 7.0) * (1 - prog(t, 11.1, 11.5));
function capyState(t) {
  const st = { t, s: .9, acc: 'orange', seed: 0, mouth: 'smile', eyes: 'normal', armL: .12, armR: .12, x: 760, y: 1365 };
  if (t < 6.6) st.x = 520;
  else if (t < 19.3) {
    if (t < 11.5) {
      st.sick = SICK(t); st.armL = -.6; st.armR = -.6; st.brows = true; st.mouth = 'sad'; st.eyes = t > 8 ? 'watery' : 'normal';
      st.ears = .7; st.squash = .95; st.x += Math.sin(t * 2.2) * 6; st.headTilt = Math.sin(t * 2.2) * .04; st.tear = prog(t, 8.3, 9.3);
    } else if (t < 16.2) { st.brows = true; st.mouth = 'neutral'; st.ears = .4; st.look = [-6, 0]; }
    else {
      st.eyes = 'wide'; st.mouth = 'open'; st.look = [7, -2];
      if (t > 17.8) { st.mouth = 'big'; st.armL = track(t, [[17.8, .1], [18.0, 2.3]]); st.armR = st.armL; }
      if (t > 18.1 && t < 18.5) st.y += arc(prog(t, 18.1, 18.5), 45);
    }
  } else if (t < 27.1) st.x = 550;
  else {
    st.x = 620; st.eyes = 'happy'; st.mouth = 'big';
    st.armL = track(t, [[27.1, .5], [27.5, 2.3], [30.0, 2.3], [30.5, .8]]); st.armR = st.armL;
    for (const [a, b] of [[27.6, 27.95], [28.6, 28.95]]) if (t > a && t < b) st.y += arc(prog(t, a, b), 55);
  }
  if (talking(t, 'filha')) st.mouth = Math.sin(t * 19) > -.2 ? 'open' : 'sad';
  return st;
}
function momState(t) {
  const st = { t, s: 1.35, pal: MOM, acc: 'flower', apron: true, lashes: true, seed: 2, mouth: 'smile', eyes: 'normal', armL: .1, armR: .1, x: 470, y: 1330 };
  if (t < 15.9) {
    if (t < 11.2) {
      st.sick = SICK(t); st.armL = -.6; st.armR = -.6; st.brows = true; st.mouth = 'sad'; st.ears = .5; st.squash = .96;
      st.headTilt = Math.sin(t * 2 + 1) * .035; st.look = [6, 2];
    } else {
      st.look = [-3, 6]; st.eyes = t < 11.9 ? 'wide' : 'normal';
      st.armL = track(t, [[11.2, -.6], [11.7, -.9]]);
      if (t > 11.5) st.holdL = (hx, hy) => drawPhoneB(hx, hy - 20, t);
    }
  } else if (t < 19.3) {
    const p = prog(t, 16.4, 17.3);
    st.x = lerp(1450, 1250, eio(p)); if (p > 0 && p < 1) st.y += arc((p * 4) % 1, 16);
    st.look = [-7, 0]; st.armL = -.45; st.armR = -.45;
    if (t < 17.75) st.front = () => drawBox(0, -105, 1, eio(prog(t, 17.5, 17.7)));
    else { st.eyes = 'happy'; st.mouth = 'big'; st.armL = .1; st.armR = 1.2; }
  } else if (t < 27.1) st.x = 300;
  else {
    st.x = 1100; st.eyes = t > 27.0 && t < 27.6 ? 'wide' : 'happy'; st.mouth = 'big'; st.look = [-5, 0];
    st.armR = track(t, [[27.1, .1], [27.4, 2.2], [30.0, 2.2], [30.4, .2]]);
  }
  if (talking(t, 'mae')) st.mouth = Math.sin(t * 19) > -.2 ? 'open' : (t < 11.5 ? 'sad' : 'neutral');
  return st;
}
function phoneWorld() { const [hx, hy] = handLocal(-1, -.9); return [470 + hx * 1.35, 1330 + (hy - 20) * 1.35]; }
function camAt(t) {
  const [px, py] = phoneWorld();
  return track(t, [
    [0, [880, 912, 2.8]], [4.8, [885, 908, 2.95]], [6.5, [900, 900, 3.0]],
    [7.0, [760, 1090, 1.9]], [8.9, [762, 1088, 1.95]],
    [9.25, [485, 1060, 1.85]], [11.0, [488, 1055, 1.9]],
    [11.4, [480, 1030, 1.6]], [11.7, [470, 1035, 1.65]],
    [12.2, [px, py + 18, 6.0]], [15.5, [px, py + 18, 6.25]],
    [15.95, [1050, 1080, 1.2]], [18.9, [1060, 1080, 1.28]],
    [19.35, [895, 910, 2.75]], [26.8, [895, 905, 2.9]],
    [27.3, [880, 1060, 1.34]], [30.2, [882, 1055, 1.38]],
    [30.6, [880, 1050, 1.3]], [DUR, [882, 1045, 1.34]],
  ]);
}

function drawWorld(t) {
  drawWall(t); drawFloor(); drawWindow(t); drawCork(); drawBacksplash();
  const dOpen = t < 17.5 ? prog(t, 16.3, 16.8) : 1 - prog(t, 17.5, 18.0);
  drawDoor(t, dOpen);
  drawFridge(t, 0, 5);
  drawCounter(t, [0, 0]);
  drawSinkArea(t);
  // escorredor: velho até 19.5, depois o novo
  const swap = 19.55;
  if (t < swap) drawRack(970, 958, 1, 'old', t);
  else {
    const plates = [0, 1, 2, 3].map(i => prog(t, 20.65 + i * .14, 20.65 + i * .14 + .3));
    drawRack(970, 958, 1, 'new', t, { plates, drip: t > 20.9 && t < 26.5 });
  }
  if (t > swap - .1 && t < swap + .6) { smoke(970, 950, t, swap - .1, 6, 1); for (let i = 0; i < 6; i++) star(900 + i * 28, 880 + hash(i) * 60, 14, t * 3 + i, Math.sin(prog(t, swap, swap + .6) * Math.PI)); }
  // bucha e porta-buchinha
  if (t < swap) drawSponge(862, 958, 1, 'old', .08, t);
  if (t >= swap) {
    const intoT = 19.85, oldOut = 25.1;
    let sp = null;
    if (t >= intoT + .3 && t < oldOut) sp = 'old';
    if (t >= oldOut + .25) sp = 'new';
    drawHolder(862, 962, 1, t, sp, t > 20.15 && t < 24 ? 1 - prog(t, 23, 24) : 0);
    if (t < intoT + .3) { const p = eio(prog(t, intoT, intoT + .3)); drawSponge(862, lerp(958, 962 - 46 * .85, p) + arc(p, 80), lerp(1, .85, p), 'old', lerp(.08, 0, p), t); }
    if (t > oldOut && t < oldOut + .6) { const p = prog(t, oldOut, oldOut + .6); drawSponge(862 - p * 300, 922 + arc(p, 160) + p * 120, .85, 'old', -p * 8, t); }
    if (t > oldOut + .15 && t < oldOut + .7) for (let i = 0; i < 5; i++) star(862 + Math.cos(i * 1.3) * 50, 900 + Math.sin(i * 1.3) * 30, 14, t * 3 + i, Math.sin(prog(t, oldOut + .15, oldOut + .7) * Math.PI));
    if (t > oldOut + .2 && t < oldOut + .45) { const p = eback(prog(t, oldOut + .2, oldOut + .45)); ctx.save(); ctx.translate(862, 923); ctx.scale(p, p); ctx.translate(-862, -923); ctx.restore(); }
  }
  if (t > 23.8 && t < 27.2) for (let i = 0; i < 8; i++) { const ph = (t * .8 + hash(i)) % 1; star(680 + hash(i + 3) * 420, 860 + hash(i + 8) * 100, 12, t + i, Math.sin(ph * Math.PI) * .9); }
  drawGerms(t);
  drawBeams(t);
  if (dOpen > 0) {
    ctx.save(); ctx.globalCompositeOperation = 'screen';
    const a = .38 * eio(dOpen);
    const g = ctx.createLinearGradient(1500, 1300, 1100, 1700); g.addColorStop(0, `rgba(255,232,180,${a})`); g.addColorStop(1, 'rgba(255,232,180,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(1278, 1300); ctx.lineTo(1564, 1300); ctx.lineTo(1450, 1800); ctx.lineTo(900, 1800); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  if (t > 17.75 && t < 19.3) { const p = prog(t, 17.75, 18.05); drawBox(lerp(1250, 1420, eout(p)), lerp(1188, 1270, p * p) + arc(p, 40), 1.1, 1, p * .5); }
  rays(1080, 1130, t, prog(t, 17.8, 18.1) * (1 - prog(t, 18.9, 19.2)));
  const m = momState(t), c = capyState(t);
  drawCapy(m.x, m.y, m.s, m);
  drawCapy(c.x, c.y, c.s, c);
  // kit flutuando na revelação
  if (t > 17.75 && t < 19.3) {
    const p = eback(prog(t, 17.75, 18.1)), bob = Math.sin(t * 3) * 8;
    ctx.save(); ctx.translate(1080, 1130 + bob); ctx.scale(p, p); ctx.translate(-1080, -1130);
    drawRack(1040, 1170, 1.15, 'new', t, { plates: 4 }); drawHolder(1160, 1180, 1.15, t, 'new');
    ctx.restore();
    for (let i = 0; i < 8; i++) { const an = i / 8 * TAU + t; star(1080 + Math.cos(an) * 190, 1120 + Math.sin(an) * 120, 16 + 6 * Math.sin(t * 8 + i), t * 3 + i, .9 * Math.sin(prog(t, 17.8, 19.25) * Math.PI)); }
  }
  if (SICK(t) > 0) { sweat(m.x - 150, m.y - 470, t, SICK(t)); sweat(c.x - 95, c.y - 330, t, SICK(t)); }
  if (t > 14.6 && t < 15.4) {
    const [px, py] = phoneWorld(), bx = px + 4, by = py + 47 * 1.35;
    const p = t < 14.9 ? eio(prog(t, 14.6, 14.9)) : 1 - eio(prog(t, 15.1, 15.38));
    paw(lerp(px + 90, bx + 8, p), lerp(py + 200, by + 6, p));
    if (t > 14.9 && t < 15.25) { const q = prog(t, 14.9, 15.25); ctx.save(); ctx.globalAlpha = 1 - q; ctx.strokeStyle = '#FF7A1A'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(bx - 4, by - 2, 6 + q * 30, 0, TAU); ctx.stroke(); ctx.restore(); }
  }
  drawBulb(470, 760, t, 11.2, 11.85);
  popMark(c.x + 125, c.y - 420, t, 16.3, '!');
  note(1400, 720, t, 16.0); note(1480, 680, t, 16.3);
  if (t > 27.2) for (let i = 0; i < 30; i++) {
    const t0 = 27.2 + i * .5, age = (t - t0) / 1.6; if (age <= 0 || age >= 1) continue;
    const momSide = i % 2 === 0;
    const bx = momSide ? m.x - 60 : c.x + (i % 3 - 1) * 60, by = momSide ? 1330 - 560 : c.y - 390;
    heart(bx + Math.sin(age * 6 + i) * 22, by - age * 230, .85 + .3 * hash(i), Math.sin(age * Math.PI));
  }
}

// ícones de seguir, curtir, comentar, compartilhar
const SOCIAL = [['seguir', 35.98, 300], ['curtir', 38.62, 520], ['comentar', 39.2, 670], ['compartilhar', 39.95, 820]];
function socialRow(t) {
  for (const [k, t0, x] of SOCIAL) {
    const off = t0 + FALAS.find(f => f.nome === 'n5').start - 30.4 - t0; // tempos já absolutos
    const p = prog(t, t0, t0 + .3); if (p <= 0) continue;
    const bump = t < t0 + .5 ? Math.sin(prog(t, t0, t0 + .5) * Math.PI) * .18 : 0;
    ctx.save(); ctx.translate(x, 455 + Math.sin(t * 4 + x) * 4); ctx.scale(eback(p) * (1 + bump), eback(p) * (1 + bump));
    ctx.shadowColor = 'rgba(0,0,0,.3)'; ctx.shadowBlur = 22; ctx.shadowOffsetY = 7;
    if (k === 'seguir') {
      ctx.fillStyle = '#2F80ED'; ctx.beginPath(); ctx.roundRect(-100, -40, 200, 80, 40); ctx.fill(); ctx.shadowColor = 'transparent';
      ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.stroke();
      ctx.fillStyle = '#fff'; ctx.font = '800 40px IT'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('+ Seguir', 0, 2);
    } else {
      ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(0, 0, 54, 0, TAU); ctx.fill(); ctx.shadowColor = 'transparent';
      ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.stroke();
      if (k === 'curtir') heart(0, 2, 1.55, 1);
      else if (k === 'comentar') {
        ctx.fillStyle = '#fff'; ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.lineJoin = 'round';
        ctx.beginPath(); ctx.roundRect(-28, -24, 56, 40, 14); ctx.moveTo(-10, 16); ctx.lineTo(-18, 30); ctx.lineTo(2, 16); ctx.fill(); ctx.stroke();
        ctx.fillStyle = INK; for (const dx of [-13, 0, 13]) { ctx.beginPath(); ctx.arc(dx, -4, 4, 0, TAU); ctx.fill(); }
      } else {
        ctx.fillStyle = '#FFD23F'; ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.lineJoin = 'round';
        ctx.beginPath(); ctx.moveTo(-28, -2); ctx.lineTo(30, -26); ctx.lineTo(10, 28); ctx.lineTo(2, 6); ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(2, 6); ctx.lineTo(30, -26); ctx.stroke();
      }
    }
    ctx.restore();
  }
}

function render(t, cover = false) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.clearRect(0, 0, W, H);
  const [cx, cy, z] = camAt(t);
  ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy);
  drawWorld(t);
  ctx.restore();
  const v = ctx.createRadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250);
  v.addColorStop(0, 'rgba(30,15,5,0)'); v.addColorStop(1, 'rgba(30,15,5,.32)');
  ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  if (cover) {
    pill(['Sua', 'buchinha', 'está', 'assim?'], [0, 0, 0, 0], 99, 330, 74, 1e9, false);
    pill(['Cuidado', 'com', 'as', 'bactérias!'], [0, 0, 0, 0], 99, 1350, 58);
    return;
  }
  pill(['Cuidado', 'com', 'a', 'buchinha…'], [.15, .32, .45, .55], t, 330, 62, 3.6, false);
  caption(t);
  typedTitle(t, 31.0, ['Escorredor + porta-buchinha'], 250, 58);
  socialRow(t);
  linkPill(t, 40.69, 590);
}
window.render = render;
window.DUR = DUR;
window.COVER_T = 3.9;
window.READY = document.fonts.load('800 60px IT').then(() => true);
