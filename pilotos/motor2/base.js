// Motor v2 de Aquí Dice la Ley — base común: utilidades, cámara, luz, personajes articulados, utilería y capas de marca.
// Todo se dibuja en función del tiempo (determinista): el renderizador llama render(t) por cuadro y captura la imagen.
// Sin dependencias externas ni recursos de terceros: ilustración vectorial propia en Canvas 2D.
'use strict';
let W = 1080, H = 1920;
const cv = document.getElementById('c'); let g = cv.getContext('2d');
let SPEC = null, IMGS = {};
const C = {
  noche: '#0B1626', noche2: '#152942', noche3: '#1E3A5C', cem: '#F2B544', cem2: '#E09A2D', papel: '#F6F1E6', papel2: '#ECE3D0',
  coral: '#E5645A', coralT: '#AA2C24', jade: '#5BC08A', jadeT: '#1E6E46', bruma: '#9FB0C3', tinta: '#525E6E', tinta2: '#1A2433',
  arena: '#EAD9BF', crema: '#FBF4E6', cafe: '#3B2A20', cielo: '#9CC5D9', muro: '#E9DCC6', piso: '#CBB28E', azul: '#2F5D8A',
  verde: '#3E7C6B', vino: '#7A2E3A', gris: '#8A94A3', blanco: '#FFFFFF'
};
// ── utilidades ───────────────────────────────────────────────────────────
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const eo = t => 1 - Math.pow(1 - cl(t), 3);
const ei = t => Math.pow(cl(t), 3);
const eio = t => { t = cl(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const back = t => { t = cl(t); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
const spring = (t, f = 9, d = 6) => { t = Math.max(0, t); return 1 - Math.exp(-d * t) * Math.cos(f * t); };
const ventana = (t, a, b, ent = .35, sal = .3) => cl((t - a) / ent) * (1 - cl((t - (b - sal)) / sal));
const ruido1 = x => { const i = Math.floor(x), f = x - i, h = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }; const u = f * f * (3 - 2 * f); return lerp(h(i), h(i + 1), u) * 2 - 1; };
function rr(x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function circ(x, y, r) { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); }
function fuente(size, w = 700, f = 'Inter', italic = false) { return `${italic ? 'italic ' : ''}${w} ${size}px ${f}`; }
function txt(s, x, y, o = {}) {
  const { f = 'Inter', w = 700, size = 60, color = '#fff', align = 'left', base = 'alphabetic', ls = 0, italic = false, alpha = 1 } = o;
  g.save(); g.globalAlpha *= alpha; g.font = fuente(size, w, f, italic); g.fillStyle = color; g.textAlign = align; g.textBaseline = base;
  g.letterSpacing = (ls || 0) + 'px'; g.fillText(s, x, y); g.restore();
}
function ancho(s, size, w = 700, f = 'Inter', ls = 0) { g.save(); g.font = fuente(size, w, f); g.letterSpacing = ls + 'px'; const a = g.measureText(s).width; g.restore(); return a; }
function envolver(s, maxW, size, w = 700, f = 'Inter') { g.save(); g.font = fuente(size, w, f); const ws = s.split(' '), out = []; let l = ''; for (const p of ws) { const q = l ? l + ' ' + p : p; if (g.measureText(q).width > maxW && l) { out.push(l); l = p; } else l = q; } if (l) out.push(l); g.restore(); return out; }
function sombraSuave(x, y, rx, ry, a = .22) { const gr = g.createRadialGradient(x, y, 0, x, y, rx); gr.addColorStop(0, `rgba(0,0,0,${a})`); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.save(); g.translate(x, y); g.scale(1, ry / rx); g.translate(-x, -y); g.fillStyle = gr; g.fillRect(x - rx, y - rx, rx * 2, rx * 2); g.restore(); }
function conAlfa(a, fn) { g.save(); g.globalAlpha *= cl(a); fn(); g.restore(); }
function mezclar(c1, c2, t) { const p = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)); const a = p(c1), b = p(c2); return 'rgb(' + a.map((v, i) => Math.round(lerp(v, b[i], t))).join(',') + ')'; }

// ── grano y luz ──────────────────────────────────────────────────────────
const GRANOS = [];
function prepararGrano() {
  for (let k = 0; k < 4; k++) {
    const c = document.createElement('canvas'); c.width = 270; c.height = 480; const x = c.getContext('2d'); const im = x.createImageData(270, 480);
    let s = 1234 + k * 999; const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
    for (let i = 0; i < im.data.length; i += 4) { const v = 128 + (rnd() - .5) * 120; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
    x.putImageData(im, 0, 0); GRANOS.push(c);
  }
}
function grano(t, a = .06) { if (!GRANOS.length) return; g.save(); g.globalAlpha = a; g.globalCompositeOperation = 'overlay'; g.imageSmoothingEnabled = false; g.drawImage(GRANOS[Math.floor(t * 24) % 4], 0, 0, W, H); g.restore(); }
function vineta(a = .45, r0 = .3) { const gr = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * r0, W / 2, H / 2, Math.max(W, H) * .72); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, `rgba(5,10,20,${a})`); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
function hazDeLuz(x, y, ang, largo, abre, color, a) { g.save(); g.globalCompositeOperation = 'screen'; g.translate(x, y); g.rotate(ang); const gr = g.createLinearGradient(0, 0, largo, 0); gr.addColorStop(0, color.replace('A', a)); gr.addColorStop(1, color.replace('A', 0)); g.fillStyle = gr; g.beginPath(); g.moveTo(0, -abre * .15); g.lineTo(largo, -abre); g.lineTo(largo, abre); g.lineTo(0, abre * .15); g.closePath(); g.fill(); g.restore(); }
function tinte(color, a, modo = 'soft-light') { g.save(); g.globalCompositeOperation = modo; g.globalAlpha = a; g.fillStyle = color; g.fillRect(0, 0, W, H); g.restore(); }
function polvo(t, n = 40, color = 'rgba(255,240,210,A)') { g.save(); for (let i = 0; i < n; i++) { const x = ((i * 197.3 + t * (8 + i % 5 * 3)) % W + W) % W; const y = ((i * 311.7 + Math.sin(t * .5 + i) * 30 - t * (5 + i % 3 * 4)) % H + H) % H; const a = .15 + .25 * (.5 + .5 * Math.sin(t * 1.3 + i)); g.fillStyle = color.replace('A', a.toFixed(2)); circ(x, y, 1.5 + (i % 3)); g.fill(); } g.restore(); }

// ── capas en caché: fondos estáticos dibujados una vez (opcionalmente desenfocados = profundidad de campo)
const _CACHE = {};
function capa(clave, fn, blur = 0, pad = 700) {
  if (!_CACHE[clave]) {
    const a = document.createElement('canvas'); a.width = W + pad * 2; a.height = H + pad * 2; const prev = g; g = a.getContext('2d'); g.translate(pad, pad); fn(); g = prev;
    let img = a; if (blur) { const b = document.createElement('canvas'); b.width = a.width; b.height = a.height; const bg = b.getContext('2d'); bg.filter = `blur(${blur}px)`; bg.drawImage(a, 0, 0); img = b; }
    _CACHE[clave] = { img, pad };
  }
  const c = _CACHE[clave]; g.drawImage(c.img, -c.pad, -c.pad);
}

// ── cámara virtual ───────────────────────────────────────────────────────
// cam = {x, y, z, r}: punto del mundo al centro de la pantalla, zoom y giro. Se interpola entre llaves con suavizado
// y se añade un temblor de cámara en mano muy leve (deriva lenta) para quitar rigidez.
function camaraEn(llaves, p, t, deriva = 1) {
  let a = llaves[0], b = llaves[llaves.length - 1];
  for (let i = 0; i < llaves.length - 1; i++) if (p >= llaves[i].p && p <= llaves[i + 1].p) { a = llaves[i]; b = llaves[i + 1]; break; }
  const k = b.p > a.p ? eio((p - a.p) / (b.p - a.p)) : 1;
  const c = { x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), z: lerp(a.z, b.z, k), r: lerp(a.r || 0, b.r || 0, k) };
  c.x += ruido1(t * .35) * 6 * deriva; c.y += ruido1(t * .29 + 9) * 5 * deriva; c.r += ruido1(t * .21 + 3) * .0025 * deriva;
  return c;
}
function aplicarCamara(c) { g.translate(W / 2, H / 2); g.rotate(c.r); g.scale(c.z, c.z); g.translate(-c.x, -c.y); }

// ── personajes articulados ───────────────────────────────────────────────
// Origen en los pies; mira a la derecha (+x) salvo dir = -1. Brazos y piernas por cinemática inversa de dos huesos a
// partir de la posición de manos y pies de cada pose; mezcla suave entre poses; respiración y parpadeo.
const POSES = {
  parado: { mA: [22, -248], mB: [-14, -250], lean: 0, cab: 0 },
  habla: { mA: [100, -365], mB: [-8, -252], lean: .02, cab: -.03, osc: [10, 14] },
  explica: { mA: [118, -382], mB: [78, -338], lean: .03, cab: -.04, osc: [8, 10] },
  senala: { mA: [212, -432], mB: [-10, -252], lean: .04, cab: -.02 },
  entrega: { mA: [190, -372], mB: [-8, -254], lean: .06, cab: .02 },
  recibe: { mA: [150, -360], mB: [120, -350], lean: .03, cab: .06 },
  lee: { mA: [88, -352], mB: [70, -346], lean: .02, cab: .16 },
  preocupada: { mA: [74, -438], mB: [-34, -548], lean: -.03, cab: .12 },
  encoge: { mA: [82, -330], mB: [-66, -330], lean: 0, cab: -.08, hombros: -14 },
  cruzados: { mA: [-26, -352], mB: [36, -348], lean: -.02, cab: -.05 },
  piensa: { mA: [44, -478], mB: [22, -332], lean: 0, cab: .08 },
  toca: { mA: [165, -430], mB: [-10, -254], lean: .05, cab: 0, toc: 1 },
  alivio: { mA: [96, -320], mB: [-72, -322], lean: -.03, cab: -.12 },
  firme: { mA: [30, -300], mB: [-24, -300], lean: 0, cab: -.05 },
  telefono: { mA: [36, -506], mB: [-12, -254], lean: 0, cab: .05 },
  escucha: { mA: [26, -250], mB: [-14, -250], lean: -.02, cab: .1 },
};
const EMOS = { // cejas: [altura, ángulo interior], boca: curvatura (−1 triste … 1 sonrisa), abierta
  neutral: { ceja: [0, 0], boca: .1, ab: 0 }, preocupada: { ceja: [-4, .35], boca: -.6, ab: 0 }, sorpresa: { ceja: [-10, .05], boca: 0, ab: .7 },
  alivio: { ceja: [-3, .12], boca: .8, ab: 0 }, firme: { ceja: [3, -.18], boca: -.1, ab: 0 }, enojo: { ceja: [5, -.45], boca: -.5, ab: 0 },
  duda: { ceja: [-2, .2], boca: -.2, ab: 0 }, contenta: { ceja: [-4, .1], boca: 1, ab: .15 }
};
function ik(ox, oy, tx, ty, l1, l2, flip) {
  let dx = tx - ox, dy = ty - oy; let d = Math.hypot(dx, dy); const m = l1 + l2 - .5; if (d > m) { dx *= m / d; dy *= m / d; d = m; }
  const a = Math.atan2(dy, dx); const c = cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1); const b = Math.acos(c) * (flip ? -1 : 1);
  const ex = ox + Math.cos(a + b) * l1, ey = oy + Math.sin(a + b) * l1; return [ex, ey, ox + dx, oy + dy];
}
function mezclaPose(p1, p2, k) {
  const A = POSES[p1] || POSES.parado, B = POSES[p2] || A, r = {};
  for (const key of ['mA', 'mB']) r[key] = [lerp(A[key][0], B[key][0], k), lerp(A[key][1], B[key][1], k)];
  r.lean = lerp(A.lean || 0, B.lean || 0, k); r.cab = lerp(A.cab || 0, B.cab || 0, k); r.hombros = lerp(A.hombros || 0, B.hombros || 0, k);
  r.osc = k < .5 ? A.osc : B.osc; r.toc = k < .5 ? A.toc : B.toc; return r;
}
function miembro(x1, y1, x2, y2, x3, y3, grosor, color, mano, colorMano, ang) {
  // contorno editorial sutil + relleno + brillo lateral (volumen)
  g.lineCap = 'round'; g.lineJoin = 'round';
  g.strokeStyle = 'rgba(20,16,24,.30)'; g.lineWidth = grosor + 5; g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.lineTo(x3, y3); g.stroke();
  g.strokeStyle = color; g.lineWidth = grosor; g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.lineTo(x3, y3); g.stroke();
  g.strokeStyle = 'rgba(255,255,255,.10)'; g.lineWidth = grosor * .3; g.beginPath(); g.moveTo(x1 + grosor * .18, y1); g.lineTo(x2 + grosor * .18, y2); g.lineTo(x3 + grosor * .18, y3); g.stroke();
  if (mano) { // mano: palma orientada con el antebrazo y pulgar
    const a = Math.atan2(y3 - y2, x3 - x2); g.save(); g.translate(x3, y3); g.rotate(a);
    g.fillStyle = 'rgba(20,16,24,.30)'; g.beginPath(); g.ellipse(mano * .5, 0, mano * 1.15 + 2.5, mano * .9 + 2.5, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = colorMano; g.beginPath(); g.ellipse(mano * .5, 0, mano * 1.15, mano * .9, 0, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.ellipse(mano * .2, -mano * .85, mano * .55, mano * .32, -.6, 0, Math.PI * 2); g.fill();
    g.fillStyle = 'rgba(0,0,0,.10)'; g.beginPath(); g.ellipse(mano * .6, mano * .35, mano * .8, mano * .3, 0, 0, Math.PI * 2); g.fill();
    g.restore();
  }
}
// p = {x, y, s, dir, pose, pose2, k (mezcla), emo, ropa, ropa2, pantalon, piel, pelo, peinado, accesorio, t, mira, camina, papel, falda, saco}
function persona(p) {
  const t = p.t || 0, s = p.s || 1, dir = p.dir || 1;
  const P = mezclaPose(p.pose || 'parado', p.pose2 || p.pose || 'parado', p.k == null ? 1 : p.k);
  const E1 = EMOS[p.emo || 'neutral'], E2 = EMOS[p.emo2 || p.emo || 'neutral'], ke = p.ke == null ? 1 : p.ke;
  const emo = { ceja: [lerp(E1.ceja[0], E2.ceja[0], ke), lerp(E1.ceja[1], E2.ceja[1], ke)], boca: lerp(E1.boca, E2.boca, ke), ab: lerp(E1.ab, E2.ab, ke) };
  const resp = Math.sin(t * 2.1 + (p.fase || 0)) * 3.5;
  const piel = p.piel || '#C98E6B', ropa = p.ropa || C.azul, pant = p.pantalon || '#2B2F3A', OUT = 'rgba(20,16,24,.30)';
  g.save(); g.translate(p.x, p.y); g.scale(s * dir, s);
  sombraSuave(0, 4, 110, 18, .32); sombraSuave(0, 2, 60, 9, .35);
  let fA = [16, 0], fB = [-16, 0], bob = 0;
  if (p.camina) { const f = t * (p.cadencia || 2.2) * Math.PI; fA = [Math.sin(f) * 48, -Math.max(0, Math.cos(f)) * 26]; fB = [Math.sin(f + Math.PI) * 48, -Math.max(0, Math.cos(f + Math.PI)) * 26]; bob = Math.abs(Math.cos(f)) * 7; }
  const cad = -262 - bob;
  const lA = ik(7, cad, fA[0], fA[1], 132, 128, true), lB = ik(-7, cad, fB[0], fB[1], 132, 128, true);
  const zapato = (x, y, c) => { g.fillStyle = OUT; g.beginPath(); g.ellipse(x + 10, y - 6, 31, 14, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = c; g.beginPath(); g.ellipse(x + 10, y - 7, 28, 12, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = 'rgba(255,255,255,.12)'; g.beginPath(); g.ellipse(x + 16, y - 12, 12, 4, 0, 0, Math.PI * 2); g.fill(); };
  miembro(-7, cad, lB[0], lB[1], lB[2], lB[3], 40, mezclar(pant, '#000000', .2), 0); zapato(lB[2], lB[3], '#191C23');
  miembro(7, cad, lA[0], lA[1], lA[2], lA[3], 42, pant, 0); zapato(lA[2], lA[3], '#20242D');
  if (p.falda) { g.fillStyle = OUT; g.beginPath(); g.moveTo(-58, cad - 6); g.lineTo(62, cad - 6); g.lineTo(78, cad + 112); g.lineTo(-72, cad + 112); g.closePath(); g.fill(); g.fillStyle = p.falda; g.beginPath(); g.moveTo(-55, cad - 4); g.lineTo(59, cad - 4); g.lineTo(74, cad + 108); g.lineTo(-68, cad + 108); g.closePath(); g.fill(); }
  g.save(); g.translate(0, cad); g.rotate(P.lean); g.translate(0, -cad);
  const hom = -432 - bob + (P.hombros || 0) + resp * .4;
  const oscx = P.osc ? Math.sin(t * 3.1) * P.osc[0] : 0, oscy = P.osc ? Math.cos(t * 2.3) * P.osc[1] : 0;
  const tocx = P.toc ? -Math.abs(Math.sin(t * 9)) * 26 : 0;
  const aB = ik(-6, hom + 12, P.mB[0], P.mB[1] - bob, 108, 104, false);
  miembro(-6, hom + 12, aB[0], aB[1], aB[2], aB[3], 32, mezclar(p.saco || ropa, '#000000', .28), 14, mezclar(piel, '#000000', .15));
  // torso con volumen (degradado) y contorno
  const torso = () => { g.beginPath(); g.moveTo(-56, hom + 6); g.quadraticCurveTo(0, hom - 16, 58, hom + 6); g.quadraticCurveTo(62, cad - 60, 52, cad + 18); g.quadraticCurveTo(0, cad + 32, -50, cad + 18); g.quadraticCurveTo(-60, cad - 60, -56, hom + 6); g.closePath(); };
  g.save(); g.strokeStyle = OUT; g.lineWidth = 5; torso(); g.stroke();
  const gt = g.createLinearGradient(-60, hom, 60, cad); gt.addColorStop(0, mezclar(ropa, '#FFFFFF', .10)); gt.addColorStop(1, mezclar(ropa, '#000000', .18)); g.fillStyle = gt; torso(); g.fill();
  g.clip(); g.fillStyle = 'rgba(0,0,0,.13)'; g.fillRect(-62, hom - 20, 30, 300);
  g.strokeStyle = 'rgba(0,0,0,.10)'; g.lineWidth = 3; g.beginPath(); g.moveTo(-20, cad - 40); g.quadraticCurveTo(-8, cad - 70, 6, cad - 40); g.stroke(); // pliegue
  if (p.saco) { g.fillStyle = p.saco; g.beginPath(); g.moveTo(-60, hom); g.lineTo(-8, hom + 8); g.lineTo(-2, cad + 40); g.lineTo(-60, cad + 40); g.closePath(); g.fill(); g.beginPath(); g.moveTo(60, hom); g.lineTo(14, hom + 8); g.lineTo(10, cad + 40); g.lineTo(60, cad + 40); g.closePath(); g.fill(); g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(4, hom + 10, 4, cad - hom + 30); }
  g.restore();
  if (p.ropa2) { g.fillStyle = p.ropa2; g.beginPath(); g.moveTo(-20, hom - 6); g.lineTo(0, hom + 48); g.lineTo(20, hom - 6); g.closePath(); g.fill(); g.strokeStyle = 'rgba(0,0,0,.15)'; g.lineWidth = 2; g.stroke(); }
  if (p.corbata) { g.fillStyle = p.corbata; g.beginPath(); g.moveTo(-6, hom + 4); g.lineTo(6, hom + 4); g.lineTo(10, hom + 96); g.lineTo(0, hom + 110); g.lineTo(-10, hom + 96); g.closePath(); g.fill(); }
  if (p.gafete) { g.fillStyle = C.papel; rr(18, hom + 60, 26, 34, 4); g.fill(); g.fillStyle = C.cem; g.fillRect(18, hom + 60, 26, 8); }
  if (!p.ropa2 && !p.saco) { g.fillStyle = mezclar(ropa, '#000000', .22); g.beginPath(); g.ellipse(4, hom - 2, 26, 9, 0, 0, Math.PI); g.fill(); } // cuello de la prenda
  // cabeza
  g.save(); g.translate(4, hom - 22); g.rotate(P.cab + (p.mira || 0) * .05 + Math.sin(t * .9 + (p.fase || 0)) * .015);
  g.fillStyle = mezclar(piel, '#000000', .16); rr(-14, -18, 28, 34, 10); g.fill();
  g.fillStyle = OUT; g.beginPath(); g.ellipse(6, -62, 50, 58, 0, 0, Math.PI * 2); g.fill();
  const gc = g.createRadialGradient(20, -80, 10, 6, -62, 60); gc.addColorStop(0, mezclar(piel, '#FFFFFF', .12)); gc.addColorStop(1, mezclar(piel, '#000000', .1));
  g.fillStyle = gc; g.beginPath(); g.ellipse(6, -62, 47, 55, 0, 0, Math.PI * 2); g.fill();
  g.fillStyle = piel; g.beginPath(); g.ellipse(49, -60, 6, 9, 0, 0, Math.PI * 2); g.fill();
  g.fillStyle = mezclar(piel, '#000000', .12); g.beginPath(); g.ellipse(-31, -58, 9, 13, 0, 0, Math.PI * 2); g.fill();
  g.fillStyle = 'rgba(214,96,86,.16)'; g.beginPath(); g.ellipse(24, -46, 10, 6, 0, 0, Math.PI * 2); g.fill(); // mejilla
  const parp = ((t + (p.fase || 0)) % 3.7) < .12 ? .15 : 1;
  for (const [ex, er] of [[18, 6.4], [38, 5.4]]) { g.fillStyle = '#FFFFFF'; g.beginPath(); g.ellipse(ex, -68, er * 1.05, er * 1.15 * parp, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = '#1B1F27'; g.beginPath(); g.ellipse(ex + 1.5 + (p.mira || 0) * 2, -68, er * .62, er * .75 * parp, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = 'rgba(255,255,255,.85)'; if (parp > .5) { g.beginPath(); g.arc(ex + 3, -70.5, 1.4, 0, Math.PI * 2); g.fill(); } }
  g.strokeStyle = mezclar(p.pelo || C.cafe, '#000000', .2); g.lineWidth = 5; g.lineCap = 'round';
  for (const [ex, sg] of [[18, -1], [38, 1]]) { g.save(); g.translate(ex, -82 + emo.ceja[0]); g.rotate(emo.ceja[1] * sg); g.beginPath(); g.moveTo(-8, 1); g.quadraticCurveTo(0, -2, 8, 1); g.stroke(); g.restore(); }
  g.strokeStyle = 'rgba(0,0,0,.18)'; g.lineWidth = 3; g.beginPath(); g.moveTo(46, -62); g.quadraticCurveTo(50, -52, 44, -50); g.stroke(); // nariz
  g.strokeStyle = '#7A3E33'; g.lineWidth = 4.5;
  if (emo.ab > .05) { g.fillStyle = '#5A2A25'; g.beginPath(); g.ellipse(30, -38, 7, 3 + 7 * emo.ab, 0, 0, Math.PI * 2); g.fill(); }
  else { g.beginPath(); g.moveTo(20, -38 - emo.boca * 2); g.quadraticCurveTo(30, -38 + emo.boca * 7, 40, -38 - emo.boca * 2); g.stroke(); }
  g.fillStyle = p.pelo || C.cafe; const pz = p.peinado || 'corto'; const sway = Math.sin(t * 1.7 + (p.fase || 0)) * 2.5;
  if (pz !== 'calvo') { g.beginPath(); g.ellipse(2, -98, 52, 31, -.08, Math.PI * .9, Math.PI * 2.1); g.fill(); g.beginPath(); g.ellipse(-20, -80, 27, 33, 0, 0, Math.PI * 2); g.fill(); }
  if (pz === 'largo') { g.beginPath(); g.moveTo(-50, -100); g.quadraticCurveTo(-62 + sway, -20, -40 + sway, 30); g.lineTo(-14 + sway, 26); g.quadraticCurveTo(-26, -40, -18, -100); g.closePath(); g.fill(); }
  if (pz === 'chongo') { circ(-34, -114, 22); g.fill(); }
  if (pz === 'canoso') { g.fillStyle = '#B9BDC4'; g.beginPath(); g.ellipse(2, -98, 52, 31, -.08, Math.PI * .9, Math.PI * 2.1); g.fill(); g.beginPath(); g.ellipse(-20, -80, 27, 33, 0, 0, Math.PI * 2); g.fill(); }
  if (pz !== 'calvo') { g.strokeStyle = 'rgba(255,255,255,.18)'; g.lineWidth = 4; g.beginPath(); g.arc(4, -92, 34, Math.PI * 1.15, Math.PI * 1.45); g.stroke(); }
  if (p.lentes) { g.strokeStyle = '#1B1F27'; g.lineWidth = 3.5; circ(18, -68, 11); g.stroke(); circ(40, -68, 10); g.stroke(); g.beginPath(); g.moveTo(29, -68); g.lineTo(30, -68); g.stroke(); }
  if (p.gorra) { g.fillStyle = '#14202F'; g.beginPath(); g.ellipse(4, -104, 52, 26, 0, Math.PI, 0); g.fill(); rr(-8, -110, 78, 12, 6); g.fill(); g.fillStyle = C.cem; circ(0, -116, 7); g.fill(); }
  g.restore();
  const aA = ik(10, hom + 10, P.mA[0] + oscx + tocx, P.mA[1] + oscy - bob, 108, 104, false);
  if (p.papel) { g.save(); g.translate(aA[2], aA[3]); g.rotate(-.12); sombraSuave(6, 40, 50, 10, .12); g.fillStyle = OUT; rr(-10, -60, 88, 112, 6); g.fill(); g.fillStyle = C.papel; rr(-8, -58, 84, 108, 5); g.fill(); g.fillStyle = 'rgba(0,0,0,.18)'; for (let i = 0; i < 6; i++) g.fillRect(4, -42 + i * 14, i === 0 ? 40 : 60, 4); g.restore(); }
  if (p.telefono) { g.save(); g.translate(aA[2], aA[3]); g.fillStyle = '#1B1F27'; rr(-8, -34, 22, 40, 5); g.fill(); g.restore(); }
  miembro(10, hom + 10, aA[0], aA[1], aA[2], aA[3], 34, p.saco || ropa, 15, piel);
  g.restore(); g.restore();
}

// ── utilería ─────────────────────────────────────────────────────────────
function documento(x, y, w, h, o = {}) {
  g.save(); g.translate(x, y); g.rotate(o.rot || 0);
  sombraSuave(w / 2, h + 10, w * .6, 26, .18);
  g.fillStyle = o.color || C.papel; rr(0, 0, w, h, 8); g.fill();
  if (o.titulo) txt(o.titulo, w / 2, 58, { size: o.tsize || 30, w: 800, color: C.tinta2, align: 'center' });
  g.fillStyle = 'rgba(26,36,51,.16)'; const n = o.lineas || 8; for (let i = 0; i < n; i++) g.fillRect(36, (o.titulo ? 96 : 40) + i * (h - 130) / n, (w - 72) * (i % 3 === 2 ? .7 : 1), 8);
  if (o.sello) { g.save(); g.translate(w * .7, h * .78); g.rotate(-.25); g.globalAlpha = o.sello; g.strokeStyle = o.selloColor || C.coralT; g.lineWidth = 7; rr(-110, -36, 220, 72, 10); g.stroke(); txt(o.selloTexto || 'SELLO', 0, 12, { size: 32, w: 900, color: o.selloColor || C.coralT, align: 'center', ls: 2 }); g.restore(); }
  g.restore();
}
function edificio(x, y, w, h, nombre, color = '#D9CDB8', o = {}) {
  g.save(); g.translate(x, y);
  sombraSuave(w / 2, 8, w * .7, 24, .2);
  g.fillStyle = mezclar(color, '#000000', .1); g.fillRect(0, -h, w, h);
  g.fillStyle = color; g.beginPath(); g.moveTo(-20, -h); g.lineTo(w / 2, -h - 90); g.lineTo(w + 20, -h); g.closePath(); g.fill();
  g.fillStyle = mezclar(color, '#FFFFFF', .25); for (let i = 0; i < 5; i++) g.fillRect(24 + i * (w - 48) / 4.3, -h + 30, 22, h - 60);
  g.fillStyle = C.tinta2; rr(w / 2 - 40, -110, 80, 110, 6); g.fill();
  if (nombre) { const l = envolver(nombre, w + 60, 30, 800); l.forEach((s, i) => txt(s, w / 2, -h - 120 - (l.length - 1 - i) * 36, { size: 30, w: 800, color: o.colorNombre || C.tinta2, align: 'center' })); }
  g.restore();
}
function calendario(x, y, w, meses, llenos, o = {}) {
  const cols = o.cols || 4, filas = Math.ceil(meses / cols), cw = w / cols, ch = cw * .82;
  for (let i = 0; i < meses; i++) {
    const cx = x + (i % cols) * cw, cy = y + Math.floor(i / cols) * ch, k = cl(llenos - i);
    g.fillStyle = 'rgba(255,255,255,.08)'; rr(cx + 8, cy + 8, cw - 16, ch - 16, 14); g.fill();
    if (k > 0) { g.save(); g.globalAlpha = k; g.fillStyle = o.color || C.cem; rr(cx + 8, cy + 8, cw - 16, (ch - 16), 14); g.fill(); g.restore(); }
    txt(String(i + 1), cx + cw / 2, cy + ch / 2 + 16, { size: 44, w: 800, color: k > .5 ? C.noche : 'rgba(255,255,255,.55)', align: 'center' });
  }
  return y + filas * ch;
}
function icono(nombre, x, y, s = 1, color = C.cem) {
  g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = color; g.strokeStyle = color; g.lineWidth = 8; g.lineCap = 'round'; g.lineJoin = 'round';
  if (nombre === 'check') { g.beginPath(); g.moveTo(-26, 0); g.lineTo(-8, 18); g.lineTo(28, -20); g.stroke(); }
  else if (nombre === 'x') { g.beginPath(); g.moveTo(-20, -20); g.lineTo(20, 20); g.moveTo(20, -20); g.lineTo(-20, 20); g.stroke(); }
  else if (nombre === 'balanza') { g.beginPath(); g.moveTo(0, -40); g.lineTo(0, 36); g.moveTo(-40, -26); g.lineTo(40, -26); g.moveTo(-22, 36); g.lineTo(22, 36); g.stroke(); for (const sx of [-40, 40]) { g.beginPath(); g.moveTo(sx - 18, 0); g.quadraticCurveTo(sx, 20, sx + 18, 0); g.closePath(); g.fill(); g.beginPath(); g.moveTo(sx, -26); g.lineTo(sx - 16, 0); g.moveTo(sx, -26); g.lineTo(sx + 16, 0); g.lineWidth = 3; g.stroke(); g.lineWidth = 8; } }
  else if (nombre === 'mazo') { g.save(); g.rotate(-.6); rr(-36, -16, 72, 32, 8); g.fill(); g.fillRect(-6, 12, 12, 52); g.restore(); rr(-40, 40, 80, 14, 6); g.fill(); }
  else if (nombre === 'dinero') { rr(-44, -26, 88, 52, 8); g.fill(); g.fillStyle = C.noche; circ(0, 0, 14); g.fill(); txt('$', 0, 10, { size: 26, w: 900, color: color, align: 'center' }); }
  else if (nombre === 'reloj') { circ(0, 0, 40); g.stroke(); g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -24); g.moveTo(0, 0); g.lineTo(16, 8); g.stroke(); }
  else if (nombre === 'alerta') { g.beginPath(); g.moveTo(0, -42); g.lineTo(44, 36); g.lineTo(-44, 36); g.closePath(); g.stroke(); g.fillRect(-4, -14, 8, 28); circ(0, 24, 5); g.fill(); }
  else if (nombre === 'casa') { g.beginPath(); g.moveTo(-40, 0); g.lineTo(0, -36); g.lineTo(40, 0); g.stroke(); g.strokeRect(-28, 0, 56, 38); }
  else if (nombre === 'persona') { circ(0, -22, 14); g.fill(); g.beginPath(); g.ellipse(0, 22, 26, 22, 0, Math.PI, 0); g.fill(); }
  else if (nombre === 'caja') { g.strokeRect(-30, -24, 60, 48); g.beginPath(); g.moveTo(-30, -8); g.lineTo(30, -8); g.stroke(); }
  else if (nombre === 'lupa') { circ(-6, -6, 26); g.stroke(); g.beginPath(); g.moveTo(14, 14); g.lineTo(36, 36); g.stroke(); }
  else if (nombre === 'sombrilla') { g.beginPath(); g.arc(0, 0, 50, Math.PI, 0); g.closePath(); g.fill(); g.fillRect(-3, 0, 6, 70); }
  g.restore();
}
function flecha(x1, y1, x2, y2, k, color = C.cem, grosor = 8, punteada = false) {
  const x = lerp(x1, x2, k), y = lerp(y1, y2, k); g.save(); g.strokeStyle = color; g.fillStyle = color; g.lineWidth = grosor; g.lineCap = 'round';
  if (punteada) g.setLineDash([2, 22]); g.beginPath(); g.moveTo(x1, y1); g.lineTo(x, y); g.stroke(); g.setLineDash([]);
  if (k > .05) { const a = Math.atan2(y2 - y1, x2 - x1); g.translate(x, y); g.rotate(a); g.beginPath(); g.moveTo(8, 0); g.lineTo(-20, -16); g.lineTo(-20, 16); g.closePath(); g.fill(); }
  g.restore();
}

// ── tipografía cinética ─────────────────────────────────────────────────
// Palabras que entran con resorte, una tras otra; las marcadas con * van en color de acento.
function titular(lineas, x, y, t0, t, o = {}) {
  const size = o.size || 104, lh = o.lh || size * 1.02, al = o.align || 'center', paso = o.paso || .07; let n = 0;
  lineas.forEach((ln, li) => {
    const ws = ln.split(' '); const tw = ws.reduce((a, w) => a + ancho(w.replace(/\*/g, ''), size, 900, 'InterD') + size * .26, -size * .26);
    let cx = al === 'center' ? x - tw / 2 : x;
    ws.forEach(w => {
      const acento = w.includes('*'), s = w.replace(/\*/g, ''); const k = spring((t - t0 - n * paso) * 1.6, 10, 7); n++;
      const ww = ancho(s, size, 900, 'InterD');
      if (k > 0.001) { g.save(); g.translate(cx + ww / 2, y + li * lh); g.globalAlpha *= cl(k * 1.5);
        g.translate(0, (1 - k) * 40);
        if (acento && o.caja !== false) { const kb = eo(cl((t - t0 - (n - 1) * paso - .15) / .35)); g.fillStyle = o.acento || C.cem; g.beginPath(); g.roundRect(-ww / 2 - size * .12, -size * .86, (ww + size * .24) * kb, size * 1.02, size * .12); g.fill();
          txt(s, 0, 0, { f: 'InterD', w: 900, size, color: kb > .55 ? (o.colorCaja || C.noche) : (o.acento || C.cem), align: 'center' }); }
        else txt(s, 0, 0, { f: 'InterD', w: 900, size, color: acento ? (o.acento || C.cem) : (o.color || '#fff'), align: 'center' }); g.restore(); }
      cx += ww + size * .26;
    });
  });
  return n;
}
function maquina(s, x, y, k, o = {}) { const n = Math.floor(s.length * cl(k)); txt(s.slice(0, n) + (k < 1 && Math.floor(k * 30) % 2 ? '▍' : ''), x, y, o); }
function etiqueta(s, x, y, a, o = {}) { if (a <= 0) return; const size = o.size || 30; const w = ancho(s, size, 800, 'Inter', 3) + 44; g.save(); g.globalAlpha *= a; g.fillStyle = o.fondo || C.cem; rr(x - (o.align === 'center' ? w / 2 : 0), y, w, size + 26, (size + 26) / 2); g.fill(); txt(s, x + (o.align === 'center' ? 0 : 22), y + size + 6, { size, w: 800, color: o.color || C.noche, ls: 3, align: o.align === 'center' ? 'center' : 'left' }); g.restore(); }
function contador(v0, v1, k, fmt = v => Math.round(v).toLocaleString('es-MX')) { return fmt(lerp(v0, v1, eo(k))); }

// ── subtítulos (palabra activa resaltada, zona segura de redes) ──────────
function subtitulos(t, o = {}) {
  const P = SPEC.palabras || []; const act = P.findIndex(p => t >= p.ini && t < p.fin + .05); if (act < 0) return;
  const frase = P[act].frase; const grupo = P.filter(p => p.frase === frase); const i0 = grupo.indexOf(P[act]);
  const bloque = 4, ini = Math.floor(i0 / bloque) * bloque, ws = grupo.slice(ini, ini + bloque);
  const size = o.size || 56, y = o.y || 1440;
  const anchos = ws.map(p => ancho(p.t, size, 800)); const esp = size * .28; const tot = anchos.reduce((a, b) => a + b, 0) + esp * (ws.length - 1);
  let x = W / 2 - tot / 2;
  g.save(); g.font = fuente(size, 800); g.lineJoin = 'round';
  ws.forEach((p, i) => { const activa = p === P[act]; const kin = eo(cl((t - p.ini + .06) / .12)); const z = activa ? 1 + .08 * (1 - cl((t - p.ini) / .25)) : 1;
    g.save(); g.translate(x + anchos[i] / 2, y); g.scale(z, z); g.textAlign = 'center';
    g.strokeStyle = 'rgba(6,10,18,.9)'; g.lineWidth = size * .2; g.globalAlpha = .35 + .65 * Math.max(kin, .6); g.strokeText(p.t, 0, 0);
    g.fillStyle = activa ? C.cem : '#FFFFFF'; g.fillText(p.t, 0, 0); g.restore(); x += anchos[i] + esp; });
  g.restore();
}
// ── capas de marca ──────────────────────────────────────────────────────
function marca(t, o = {}) {
  const a = o.alfa == null ? 1 : o.alfa; if (a <= 0) return;
  g.save(); g.globalAlpha *= a;
  const y = o.y || 96; g.fillStyle = C.cem; rr(60, y - 38, 12, 52, 6); g.fill();
  txt('AQUÍ DICE LA LEY', 88, y, { size: 30, w: 800, color: o.color || '#fff', ls: 4 });
  if (o.serie) etiqueta(o.serie, W - 60 - ancho(o.serie, 24, 800, 'Inter', 3) - 44, y - 34, 1, { size: 24, fondo: 'rgba(255,255,255,.14)', color: '#fff' });
  g.restore();
}
function progreso(t) { const k = cl(t / SPEC.duracion); g.fillStyle = 'rgba(255,255,255,.14)'; g.fillRect(0, H - 10, W, 10); g.fillStyle = C.cem; g.fillRect(0, H - 10, W * k, 10); }
function avisoIA(t, a = 1, y) { conAlfa(a * .85, () => txt('Voz generada con IA · Información general, no asesoría legal', W / 2, y || H - 34, { size: 22, w: 600, color: 'rgba(255,255,255,.75)', align: 'center' })); }
function rotulo(s, a, o = {}) { if (a <= 0) return; etiqueta(s, o.x || 60, o.y || 150, a, { size: 26, fondo: o.fondo || C.coral, color: '#fff' }); }
