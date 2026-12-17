// Catálogo de escenas v2. Cada escena: fn(e, p, lt, t) con p = avance 0–1, lt = tiempo local, t = tiempo global.
// e.marcas = inicio (local) de cada oración de la narración: la animación se sincroniza con lo que se está diciendo.
'use strict';
const _norm = w => (w || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9ñ]/g, '');
// T(e, 'frase'): instante local en que la narración dice esa frase (búsqueda por palabras con tiempos).
function T(e, frase, def) {
  e._T = e._T || {}; if (e._T[frase] != null) return e._T[frase];
  const ws = (SPEC.palabras || []).filter(w => w.ini >= e.ini - .01 && w.ini < e.fin); const obj = frase.split(/\s+/).map(_norm).filter(Boolean);
  let r = def == null ? e.dur * .5 : def;
  for (let i = 0; i < ws.length; i++) { let ok = true; for (let j = 0; j < obj.length; j++) if (_norm(ws[i + j]?.t) !== obj[j]) { ok = false; break; } if (ok) { r = ws[i].ini - e.ini; break; } }
  return (e._T[frase] = r);
}
const M = (e, i) => (e.marcas && e.marcas[Math.min(i, e.marcas.length - 1)]) ?? (e.dur * i / 4);
const MARTA = { ropa: '#3E7C6B', saco: '#2E5E52', pantalon: '#3B3F4D', piel: '#B97A57', pelo: '#2A1A12', peinado: 'largo', fase: 1.3 };
const JEFE = { ropa: '#F4F1EA', saco: '#3A4250', ropa2: '#F4F1EA', corbata: '#7A2E3A', pantalon: '#2B2F3A', piel: '#D8A07A', pelo: '#6A6A6A', peinado: 'canoso', lentes: true, fase: .4 };
const VECINO = { ropa: '#7A5C8E', pantalon: '#394150', piel: '#C68B63', pelo: '#1F1712', peinado: 'corto', fase: 2.1 };
const JUEZ = { ropa: '#14171D', ropa2: '#F4F1EA', pantalon: '#14171D', piel: '#A86F4E', pelo: '#2B2B2B', peinado: 'chongo', lentes: true, fase: .9 };
const INSPECTOR = { ropa: '#4A5C6E', pantalon: '#2E3742', piel: '#D19A72', pelo: '#3B2A20', peinado: 'corto', gafete: true, gorra: true, fase: 1.7 };

function tarjeta(x, y, w, h, o = {}) { g.save(); g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowBlur = 40; g.shadowOffsetY = 18; g.fillStyle = o.fondo || 'rgba(11,22,38,.92)'; rr(x, y, w, h, o.r || 30); g.fill(); g.restore(); if (o.borde) { g.strokeStyle = o.borde; g.lineWidth = 4; rr(x, y, w, h, o.r || 30); g.stroke(); } }
function chipFuente(s, x, y, a = 1) { etiqueta(s, x, y, a, { size: 26, fondo: C.papel, color: C.tinta2 }); }
function selloAnim(s, x, y, k, color = C.coralT, rot = -.18) { if (k <= 0) return; const z = lerp(2.2, 1, eo(k * 1.6)); g.save(); g.translate(x, y); g.rotate(rot); g.scale(z, z); g.globalAlpha *= cl(k * 3); g.strokeStyle = color; g.lineWidth = 8; const w = ancho(s, 44, 900, 'InterD', 3) + 60; rr(-w / 2, -42, w, 84, 12); g.stroke(); txt(s, 0, 16, { f: 'InterD', w: 900, size: 44, color, align: 'center', ls: 3 }); g.restore(); }
function textoBloque(s, x, y, maxW, size, o = {}) { const L = envolver(s, maxW, size, o.w || 700, o.f || 'Inter'); L.forEach((l, i) => txt(l, x, y + i * size * (o.lh || 1.22), { size, w: o.w || 700, f: o.f || 'Inter', color: o.color || '#fff', align: o.align || 'left', italic: o.italic, alpha: o.alpha == null ? 1 : o.alpha })); return y + L.length * size * (o.lh || 1.22); }
function kPalabras(e, i0, i1, lt) { const a = M(e, i0), b = i1 == null ? e.dur - .4 : M(e, i1); return cl((lt - a) / Math.max(.4, b - a)); }

const ESC = {};
// ═════════════════════════════ ESTILO A · caso cotidiano ilustrado ══════════════════════════════
ESC.a_gancho = (e, p, lt, t) => {
  const cam = camaraEn([{ p: 0, x: 540, y: 820, z: .92 }, { p: .55, x: 520, y: 760, z: 1.08 }, { p: 1, x: 430, y: 700, z: 1.28 }], p, t);
  g.save(); aplicarCamara(cam); capa('oficina', () => oficina(0), 1.2);
  const k1 = cl((lt - T(e, 'le dicen') + .2) / .8);
  persona({ ...JEFE, x: 760, y: 1250, s: 1.05, dir: -1, t, pose: 'habla', pose2: 'entrega', k: eo(lt / 1.2), emo: 'firme', papel: lt < T(e, 'le dicen') + .3 });
  persona({ ...MARTA, x: 360, y: 1262, s: 1.02, dir: 1, t, pose: 'escucha', pose2: k1 < .5 ? 'recibe' : 'lee', k: k1 < .5 ? eo(k1 * 2) : eo((k1 - .5) * 2), emo: 'neutral', emo2: 'preocupada', ke: eo((lt - T(e, 'le dicen') - .5) / 1.2), papel: lt > T(e, 'le dicen') + .3 });
  polvo(t, 30); g.restore();
  g.save(); g.translate(-ruido1(t * .35) * 18, 0); capa('hojas_pp', () => { for (let i = 0; i < 6; i++) { g.save(); g.translate(-30, 1900); g.rotate(-1.1 + i * .22); g.fillStyle = i % 2 ? '#2F6B5A' : '#3E7C6B'; g.beginPath(); g.ellipse(0, -260, 60, 260, 0, 0, Math.PI * 2); g.fill(); g.restore(); } }, 14); g.restore();
  hazDeLuz(-100, 300, .35, 1400, 260, 'rgba(255,200,130,A)', .1); vineta(.5);
  rotulo('CASO HIPOTÉTICO', eo(lt / .5), { y: 150 });
  conAlfa(eo((lt - .2) / .4), () => maquina('VIERNES · 6:00 P. M.', 60, 290, (lt - .2) / 1.1, { f: 'InterD', w: 900, size: 64, color: '#fff' }));
};
ESC.a_pregunta = (e, p, lt, t) => {
  const cam = camaraEn([{ p: 0, x: 400, y: 820, z: 1.5 }, { p: 1, x: 390, y: 800, z: 1.72 }], p, t, 1.4);
  g.save(); aplicarCamara(cam); capa('oficina_dof', () => oficina(0), 5); persona({ ...MARTA, x: 360, y: 1262, s: 1.02, t, pose: 'lee', pose2: 'preocupada', k: eo((lt - .4) / 1), emo: 'preocupada', papel: lt < .6 }); g.restore();
  tinte('#0B1626', .35 + .15 * eo(lt / 1), 'multiply'); vineta(.7, .2);
  const pulso = 1 + .03 * Math.max(0, Math.sin(lt * 7.5)) ** 8;
  g.save(); g.translate(W / 2, 520); g.scale(pulso, pulso); titular(['¿QUÉ PUEDE', '*PEDIR*?'], 0, 0, .15, lt, { size: 128 }); g.restore();
  conAlfa(eo((lt - T(e, 'si la despidieron')) / .5), () => textoBloque('Si la despidieron sin causa justificada', W / 2, 760, 900, 44, { align: 'center', w: 600, color: C.arena }));
};
ESC.a_caminos = (e, p, lt, t) => {
  estudio(t, { c1: '#244A6E', c2: '#0E1B2E' });
  const cam = camaraEn([{ p: 0, x: 540, y: 1080, z: 1.15 }, { p: .3, x: 540, y: 900, z: 1 }, { p: 1, x: 540, y: 880, z: .98 }], p, t);
  g.save(); aplicarCamara(cam);
  // camino que se bifurca
  g.fillStyle = 'rgba(242,181,68,.16)'; g.beginPath(); g.moveTo(470, 1500); g.lineTo(610, 1500); g.lineTo(560, 1180); g.lineTo(900, 820); g.lineTo(820, 790); g.lineTo(540, 1080); g.lineTo(260, 790); g.lineTo(180, 820); g.lineTo(520, 1180); g.closePath(); g.fill();
  const ka = cl((lt - T(e, 'que la reinstalen')) / .8), kb = cl((lt - T(e, 'o que la indemnicen')) / .8);
  // tarjeta izquierda: reinstalación
  g.save(); g.translate(250, 600); g.scale(back(ka), back(ka)); tarjeta(-210, -220, 420, 360, { fondo: C.papel });
  g.save(); g.translate(0, -80); g.fillStyle = '#6E4E37'; rr(-110, 10, 220, 22, 6); g.fill(); g.fillStyle = '#2A3140'; rr(-60, -80, 120, 80, 8); g.fill(); g.fillStyle = '#3E7C9B'; rr(-52, -72, 104, 64, 4); g.fill(); g.restore();
  txt('REINSTALACIÓN', 0, 40, { f: 'InterD', w: 900, size: 44, color: C.tinta2, align: 'center' });
  textoBloque('volver al trabajo que desempeñaba', 0, 90, 360, 28, { align: 'center', w: 600, color: C.tinta });
  g.restore();
  // tarjeta derecha: indemnización
  g.save(); g.translate(830, 600); g.scale(back(kb), back(kb)); tarjeta(-210, -220, 420, 360, { fondo: C.papel });
  for (let i = 0; i < 3; i++) { g.save(); g.translate(-70 + i * 70, -95 + Math.sin(t * 2 + i) * 4); g.rotate((i - 1) * .12); g.fillStyle = i === 1 ? C.cem : '#fff'; rr(-42, -50, 84, 92, 10); g.fill(); g.fillStyle = C.coral; g.fillRect(-42, -50, 84, 20); txt(String(i + 1), 0, 24, { size: 40, w: 900, color: C.tinta2, align: 'center' }); g.restore(); }
  txt('INDEMNIZACIÓN', 0, 40, { f: 'InterD', w: 900, size: 44, color: C.tinta2, align: 'center' });
  textoBloque('el importe de tres meses de salario', 0, 90, 360, 28, { align: 'center', w: 600, color: C.tinta });
  g.restore();
  // Marta en la bifurcación
  persona({ ...MARTA, x: 540, y: 1330, s: .82, t, pose: 'piensa', pose2: kb > .3 ? 'alivio' : 'piensa', k: eo(kb), emo: 'duda', emo2: 'firme', ke: kb });
  g.restore(); vineta(.45);
  titular(['DOS *CAMINOS*'], W / 2, 300, .1, lt, { size: 96 });
  chipFuente('LEY FEDERAL DEL TRABAJO · ART. 48', W / 2 - 300, 1290, eo((lt - .3) / .5));
};
ESC.a_ruta = (e, p, lt, t) => {
  cielo('#F3E8D4', '#E6D4B4');
  const cam = camaraEn([{ p: 0, x: 540, y: 1000, z: 1.05 }, { p: 1, x: 540, y: 920, z: .96 }], p, t);
  g.save(); aplicarCamara(cam); piso(1250, '#D9C29C', '#BFA37D', false);
  const TA = T(e, 'Si no hay arreglo'); const k1 = cl((lt - .3) / 1.2), k2 = cl((lt - TA) / 1.4);
  edificio(130, 1250, 300, 360, 'Autoridad Conciliadora', '#D7E2E6', { colorNombre: C.tinta2 });
  edificio(650, 1250, 320, 430, 'Tribunal', '#E7D7BE', { colorNombre: C.tinta2 });
  g.save(); g.strokeStyle = 'rgba(59,42,32,.5)'; g.lineWidth = 10; g.setLineDash([4, 26]); g.lineCap = 'round'; g.beginPath(); g.moveTo(80, 1330); g.lineTo(280, 1330); g.lineTo(800, 1330); g.stroke(); g.restore();
  // Marta camina hacia la conciliación y luego al tribunal
  const x = lt < TA ? lerp(-60, 260, eio(k1)) : lerp(260, 780, eio(k2));
  const camina = (k1 > 0 && k1 < 1) || (k2 > 0 && k2 < 1);
  persona({ ...MARTA, x, y: 1340, s: .7, t, pose: 'parado', camina, emo: 'firme' });
  if (lt > TA - .3) { g.save(); g.translate(470, 950); const k = back(cl((lt - TA + .3) / .5)); g.scale(k, k); tarjeta(-130, -50, 260, 90, { fondo: C.coral, r: 45 }); txt('¿Sin arreglo?', 0, 12, { size: 34, w: 800, align: 'center' }); g.restore(); flecha(450, 1030, 640, 1100, cl((lt - TA) / .6), C.coralT, 9); }
  g.restore(); vineta(.3);
  titular(['PRIMERO, *CONCILIACIÓN*'], W / 2, 280, .1, lt, { size: 78, color: C.tinta2 });
  rotulo('CASO HIPOTÉTICO', 1, { y: 150, fondo: C.coral });
  conAlfa(eo((lt - T(e, 'Y la indemnización')) / .5), () => { tarjeta(90, 420, 900, 150, { fondo: 'rgba(11,22,38,.9)' }); textoBloque('La indemnización se calcula con el salario de la fecha en que se paga', W / 2, 478, 820, 36, { align: 'center', w: 700 }); });
};
ESC.a_vencidos = (e, p, lt, t) => {
  // sala del tribunal: juez al centro, patrón que no comprueba la causa; luego los 12 meses con tope.
  const F2 = T(e, 'además le deben'); const fase2 = lt > F2 - .2;
  if (!fase2) {
    cielo('#2B2A33', '#1C1B22');
    const cam = camaraEn([{ p: 0, x: 540, y: 900, z: 1.1 }, { p: .5, x: 560, y: 880, z: 1.2 }], p, t);
    g.save(); aplicarCamara(cam); piso(1180, '#4A3A30', '#2A211B', false);
    g.fillStyle = '#5A3F2C'; rr(250, 740, 580, 260, 10); g.fill(); g.fillStyle = '#6E4E37'; rr(230, 720, 620, 40, 10); g.fill();
    g.fillStyle = '#C9A34E'; circ(540, 430, 70); g.fill(); g.fillStyle = '#2B2A33'; circ(540, 430, 56); g.fill(); icono('balanza', 540, 434, .9, '#C9A34E');
    persona({ ...JUEZ, x: 540, y: 1080, s: .78, t, pose: 'firme', emo: 'firme' });
    g.fillStyle = '#5A3F2C'; rr(250, 860, 580, 160, 10); g.fill();
    persona({ ...JEFE, x: 860, y: 1320, s: .9, dir: -1, t, pose: 'encoge', emo: 'duda' });
    g.restore(); vineta(.6);
    titular(['¿Y LA *CAUSA*?'], W / 2, 300, .2, lt, { size: 100 });
    selloAnim('NO SE COMPROBÓ', W / 2, 1180, cl((lt - T(e, 'no comprueba')) / .6));
  } else {
    estudio(t); const k = cl((lt - F2) / Math.max(1, (e.dur - F2) * .7));
    titular(['SALARIOS', '*VENCIDOS*'], W / 2, 330, F2, lt, { size: 100 });
    calendario(120, 560, 840, 12, k * 12.3, { cols: 4 });
    const ky = eo((lt - T(e, 'hasta por un')) / .6); conAlfa(eo((lt - T(e, 'Y si después')) / .5), () => etiqueta('Después: intereses (art. 48)', W / 2, 1270, 1, { align: 'center', size: 28, fondo: 'rgba(255,255,255,.15)', color: '#fff' })); conAlfa(ky, () => { g.strokeStyle = C.coral; g.lineWidth = 8; g.setLineDash([18, 12]); g.beginPath(); g.moveTo(90, 1150); g.lineTo(990, 1150); g.stroke(); g.setLineDash([]); etiqueta('MÁXIMO 12 MESES', W / 2, 1180, 1, { align: 'center', fondo: C.coral, color: '#fff', size: 30 }); });
    txt('desde la fecha del despido', W / 2, 520, { size: 36, w: 600, color: C.bruma, align: 'center', alpha: eo((lt - T(e, 'desde la fecha')) / .5) });
  }
};
ESC.a_ojo = (e, p, lt, t) => {
  estudio(t, { c1: '#4A2A2E', c2: '#140B0D' });
  titular(['*OJO* CON ESTO'], W / 2, 290, .05, lt, { size: 96, acento: C.coral });
  const T1 = T(e, 'En algunos casos', .8), T2 = T(e, 'Y el plazo', 6);
  [[T1, 'alerta', 'No siempre hay reinstalación', 'Con menos de un año de antigüedad (y otros casos), el patrón puede no reinstalar pagando las indemnizaciones del art. 50 (LFT, art. 49).'],
   [T2, 'reloj', 'El plazo es corto', 'Dos meses desde el despido; se suspende al presentar la solicitud de conciliación (LFT, art. 518).']].forEach(([tt, ic, t1, t2], i) => {
    const k = cl((lt - tt) / .5); if (k <= 0) return; const y = 420 + i * 430;
    g.save(); g.translate((1 - eo(k)) * -200, 0); g.globalAlpha *= eo(k); tarjeta(70, y, 940, 380, { fondo: 'rgba(255,255,255,.07)', borde: i ? C.cem : C.coral });
    icono(ic, 160, y + 90, 1.1, i ? C.cem : C.coral); txt(t1, 230, y + 104, { f: 'InterD', w: 900, size: 48, color: i ? C.cem : C.coral });
    textoBloque(t2, 110, y + 190, 860, 36, { w: 600 }); g.restore(); });
};
ESC.a_resumen = (e, p, lt, t) => {
  estudio(t, { c1: '#203E60' });
  titular(['EN *RESUMEN*'], W / 2, 290, .05, lt, { size: 96 });
  const items = e.items || [];
  items.forEach((s, i) => { const k = cl((lt - .4 - i * .9) / .5); if (k <= 0) return; const y = 420 + i * 250;
    g.save(); g.translate((1 - eo(k)) * 200, 0); g.globalAlpha *= eo(k); tarjeta(80, y, 920, 210, { fondo: 'rgba(255,255,255,.08)' }); g.fillStyle = C.cem; circ(170, y + 105, 46); g.fill(); icono('check', 170, y + 105, 1, C.noche);
    textoBloque(s, 250, y + 92, 700, 40, { w: 700 }); g.restore(); });
};
// ═════════════════════════════ ESTILO B · documento vivo ══════════════════════════════════════
ESC.b_puerta = (e, p, lt, t) => {
  const golpes = lt > .25 && lt < 2.1;
  const cam = camaraEn([{ p: 0, x: 520, y: 760, z: 1.25 }, { p: .5, x: 540, y: 820, z: 1.05 }, { p: 1, x: 560, y: 860, z: .98 }], p, t, golpes ? 3 : 1);
  g.save(); aplicarCamara(cam);
  const sac = golpes ? Math.max(0, 1 - ((lt - .25) % .45) / .25) : 0;
  pasillo(t, { sacudida: sac, pies: true });
  const TD = T(e, 'Del otro lado'), TP = T(e, 'Pueden entrar'); const kx = cl((lt - TD + .6) / 1.6);
  persona({ ...VECINO, x: lerp(1180, 880, eio(kx)), y: 1290, s: 1, dir: -1, t, pose: 'escucha', pose2: 'piensa', k: eo((lt - TD - .8) / .8), camina: kx > 0 && kx < 1, emo: 'sorpresa', emo2: 'duda', ke: eo((lt - TD) / 1) });
  g.restore(); vineta(.55);
  for (let i = 0; i < 3; i++) { const k = cl((lt - .3 - i * .45) / .3); if (k > 0 && lt < 2.6) { g.save(); g.translate(300 + i * 160, 330 + (i % 2) * 40); g.rotate(-.1 + i * .1); const z = lerp(1.6, 1, eo(k)); g.scale(z, z); txt('TOC', 0, 0, { f: 'InterD', w: 900, size: 90, color: C.cem, align: 'center', alpha: cl(k * 2) * (1 - cl((lt - 2.2) / .4)) }); g.restore(); } }
  rotulo('RECREACIÓN', eo(lt / .5), { y: 150, fondo: C.coral });
  if (lt > TP - .1) titular(['¿PUEDEN *ENTRAR*?'], W / 2, 330, TP, lt, { size: 100 });
};
function _pagB(e, lt, quien, cita, k, foco0, foco1, z0, z1, kz) {
  const meta = SPEC[quien], img = IMGS[quien === 'doc' ? 'pagina' : 'pagina2']; if (!meta || !img) return;
  const L = lineasDeCita(meta, cita);
  const fx = L.length ? (Math.min(...L.map(l => l.x0)) + Math.max(...L.map(l => l.x1))) / 2 : meta.ancho_pt / 2;
  const fy = L.length ? (L[0].top + L[L.length - 1].bottom) / 2 : meta.alto_pt / 2;
  const kk = eio(kz); const anchoCita = L.length ? Math.max(...L.map(l => l.x1)) - Math.min(...L.map(l => l.x0)) : 300;
  z1 = Math.min(z1, (W - 90) / anchoCita); z0 = Math.min(z0, z1);
  paginaOficial(img, meta, { cx: W / 2, cy: e._cy || 820, escala: lerp(z0, z1, kk), foco: { x: lerp(meta.ancho_pt / 2, fx, kk), y: lerp(meta.alto_pt * .45, fy, kk) }, rot: lerp(-.05, -.01, kk), resaltes: [[L, k]] });
}
ESC.b_doc = (e, p, lt, t) => {
  g.save(); const cam = camaraEn([{ p: 0, x: 540, y: 960, z: 1 }, { p: 1, x: 540, y: 960, z: 1.02 }], p, t); aplicarCamara(cam); escritorio(t); g.restore();
  const kin = eo(lt / 1.0); g.save(); g.translate(0, (1 - kin) * 900); g.rotate((1 - kin) * .3);
  _pagB(e, lt, 'doc', e.cita, 0, 0, 0, 1.5, 2.2, cl((lt - 1.1) / 1.8)); g.restore();
  const meta = SPEC.doc || {}; const ref = (meta.portada || '').match(/Última [Rr]eforma (?:publicada )?DOF \d{2}-\d{2}-\d{4}/);
  tarjeta(60, 190, 960, 170, { fondo: 'rgba(11,22,38,.9)' });
  txt(e.encabezado || 'CONSTITUCIÓN · ARTÍCULO 16', 100, 262, { f: 'InterD', w: 900, size: 50, color: C.cem });
  txt('Texto oficial · ' + (ref ? ref[0] : 'versión vigente') + ' · Cámara de Diputados', 100, 318, { size: 28, w: 600, color: C.bruma });
};
ESC.b_cita = (e, p, lt, t) => {
  g.save(); escritorio(t); g.restore();
  const kz = cl(lt / 1.4); const k = kPalabras(e, e.desdeOracion || 0, null, lt);
  _pagB(e, lt, e.doc || 'doc', e.cita, k, 0, 0, 2.2, e.zoom || 3.1, kz);
  tarjeta(60, 190, 960, 110, { fondo: 'rgba(11,22,38,.9)' }); txt(e.encabezado || 'LO QUE DICE EL TEXTO', 100, 264, { f: 'InterD', w: 900, size: 46, color: C.cem });
};
// Documento vivo v3: la página oficial arriba (contexto y autenticidad) y la cita tipografiada abajo, legible en el
// teléfono, que se «lee» palabra por palabra al ritmo de la narración.
ESC.doc_cita = (e, p, lt, t) => {
  capa('escritorio', () => escritorio(0), 3);
  const quien = e.doc || 'doc', meta = SPEC[quien], img = IMGS[quien === 'doc' ? 'pagina' : 'pagina2']; if (!meta || !img) return;
  const L = lineasDeCita(meta, e.cita); const kIn = eo(lt / .8);
  const fx = L.length ? (Math.min(...L.map(l => l.x0)) + Math.max(...L.map(l => l.x1))) / 2 : meta.ancho_pt / 2, fy = L.length ? (L[0].top + L[L.length - 1].bottom) / 2 : meta.alto_pt / 2;
  // ventana de la página auténtica
  g.save(); g.translate(0, (1 - kIn) * -120); g.globalAlpha *= kIn;
  const cx = W / 2, cy = 560, ww = 960, hh = 470; g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 50; g.shadowOffsetY = 24; g.fillStyle = '#fff'; rr(cx - ww / 2, cy - hh / 2, ww, hh, 18); g.fill(); g.restore();
  g.save(); rr(cx - ww / 2, cy - hh / 2, ww, hh, 18); g.clip();
  const anchoCita = L.length ? Math.max(...L.map(l => l.x1)) - Math.min(...L.map(l => l.x0)) : 360; const esc = Math.min((ww - 60) / anchoCita, 3) * lerp(.92, 1, eio(lt / 6));
  const kq = kPalabras(e, 0, null, lt);
  paginaOficial(img, meta, { cx, cy, escala: esc, foco: { x: fx, y: fy }, rot: 0, resaltes: [[L, cl(kq * 1.15)]] });
  g.restore(); g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 2; rr(cx - ww / 2, cy - hh / 2, ww, hh, 18); g.stroke();
  etiqueta(e.encabezado || 'TEXTO OFICIAL', 60, 270, 1, { size: 26 });
  const ref = (meta.portada || '').match(/Última [Rr]eforma (?:publicada )?DOF \d{2}-\d{2}-\d{4}/); txt((e.fuente || '') + (ref ? ' · ' + ref[0] : ''), W - 60, 815, { size: 24, w: 600, color: 'rgba(255,255,255,.75)', align: 'right' });
  g.restore();
  // cita tipografiada, sincronizada con las palabras de la narración
  const texto = e.citaTexto || e.cita; const ws = texto.split(' ');
  const pal = (SPEC.palabras || []).filter(w => w.ini >= e.ini - .01 && w.ini < e.fin); const n0 = _norm(ws[0]), n1 = _norm(ws[1]);
  let i0 = pal.findIndex((w, i) => _norm(w.t) === n0 && _norm(pal[i + 1]?.t) === n1); if (i0 < 0) i0 = 0;
  const leidas = pal.slice(i0).filter(w => w.ini <= t).length;
  const kc = eo((lt - .4) / .6); g.save(); g.globalAlpha *= kc; g.translate(0, (1 - kc) * 60);
  const size = ws.length > 28 ? 40 : 46, lh = size * 1.32, maxW = 820; /* tarjeta 60–1020, texto desde x=150: margen derecho de 50 px */ const lineas = []; let l = [];
  g.font = fuente(size, 400, 'Lora', true); for (const w of ws) { const q = [...l, w].join(' '); if (g.measureText(q).width > maxW && l.length) { lineas.push(l); l = [w]; } else l.push(w); } if (l.length) lineas.push(l);
  const alto = lineas.length * lh + 80, y0 = Math.max(880, 1340 - alto);
  tarjeta(60, y0 - 30, 960, alto + 30, { fondo: C.papel, r: 22 }); txt('«', 78, y0 + 62, { f: 'Lora', size: 96, color: C.cem, w: 700 });
  let k = 0; lineas.forEach((ln, li) => { let x = 150; ln.forEach(w => { g.font = fuente(size, 400, 'Lora', true); const ww2 = g.measureText(w + ' ').width; const leida = k < leidas;
    if (leida && k >= leidas - 1) { g.fillStyle = 'rgba(242,181,68,.45)'; rr(x - 4, y0 + li * lh + 14, g.measureText(w).width + 8, size + 6, 6); g.fill(); }
    txt(w, x, y0 + 50 + li * lh, { f: 'Lora', italic: true, w: 400, size, color: leida ? C.tinta2 : 'rgba(26,36,51,.32)' }); x += ww2; k++; }); });
  g.restore(); vineta(.35);
};
ESC.b_juez = (e, p, lt, t) => {
  estudio(t, { c1: '#2A3F5C' }); titular(['ORDEN DE *CATEO*'], W / 2, 290, .05, lt, { size: 92 });
  const TO = T(e, 'se necesita una', .8), TJ = T(e, 'solo un juez', 2), TE = T(e, 'puede expedir', 2.6), TS = T(e, 'a solicitud', 3.4);
  const k1 = cl((lt - TS) / .6), k2 = cl((lt - TJ) / .6), k3 = cl((lt - TO) / .6);
  g.save(); g.translate(540, 1110); g.scale(back(k3), back(k3)); documento(-150, -150, 300, 300, { titulo: 'ORDEN DE CATEO', tsize: 28, sello: cl((lt - TE - .3) / .3), selloTexto: 'JUEZ', selloColor: C.jadeT }); g.restore();
  g.save(); g.translate(830, 640); g.scale(back(k2), back(k2)); tarjeta(-170, -150, 340, 300, { fondo: 'rgba(242,181,68,.18)', borde: C.cem }); icono('mazo', 0, -40, 1.5, C.cem); txt('Juez', 0, 100, { size: 40, w: 900, align: 'center', color: C.cem }); g.restore();
  flecha(800, 820, 640, 990, cl((lt - TE) / .6)); txt('expide', 820, 930, { size: 28, w: 600, color: C.bruma, align: 'left', alpha: cl((lt - TE) / .6) });
  g.save(); g.translate(250, 640); g.scale(back(k1), back(k1)); tarjeta(-170, -150, 340, 300, { fondo: 'rgba(255,255,255,.08)' }); icono('persona', 0, -30, 1.8, C.bruma); txt('Ministerio', 0, 80, { size: 34, w: 800, align: 'center' }); txt('Público', 0, 120, { size: 34, w: 800, align: 'center' }); g.restore();
  flecha(440, 640, 640, 640, cl((lt - TS - .3) / .6)); txt('solicita', 540, 610, { size: 28, w: 600, color: C.bruma, align: 'center', alpha: cl((lt - TS - .3) / .6) });
  conAlfa(eo((lt - TS - .8) / .5), () => etiqueta('Solo la autoridad judicial', W / 2, 1300, 1, { align: 'center', size: 30 }));
};
ESC.b_orden = (e, p, lt, t) => {
  g.save(); escritorio(t); g.restore();
  const k = kPalabras(e, 0, null, lt); e._cy = 560;
  _pagB(e, lt, 'doc2', e.cita, k, 0, 0, 2.0, 2.6, cl(lt / 1.4));
  const ky = eo((lt - .3) / .5); g.save(); g.translate(0, (1 - ky) * 300); g.globalAlpha *= ky;
  tarjeta(60, 960, 960, 340, { fondo: 'rgba(11,22,38,.95)' });
  txt('LA ORDEN DEBE DECIR', 100, 1030, { f: 'InterD', w: 900, size: 44, color: C.cem });
  ['El lugar que se inspeccionará', 'Las personas a aprehender', 'Los objetos que se buscan'].forEach((s, i) => { const kk = cl((lt - T(e, ['el lugar', 'las personas', 'los objetos'][i], 1 + i * 1.3)) / .35); g.fillStyle = kk > 0 ? C.cem : 'rgba(255,255,255,.2)'; circ(126, 1094 + i * 64, 22); g.fill(); if (kk > 0) icono('check', 126, 1094 + i * 64, .55 * back(kk), C.noche); txt(s, 168, 1106 + i * 64, { size: 36, w: 700, alpha: .5 + .5 * kk }); });
  g.restore();
  selloAnim('Y NADA MÁS', 800, 1250, cl((lt - T(e, 'la diligencia')) / .5), C.coral, -.08);
  tarjeta(60, 190, 960, 110, { fondo: 'rgba(11,22,38,.9)' }); txt('CONSTITUCIÓN · ARTÍCULO 16', 100, 264, { f: 'InterD', w: 900, size: 46, color: C.cem });
};
ESC.b_visitas = (e, p, lt, t) => {
  estudio(t, { c1: '#2F4A3E', c2: '#0E1B17' });
  titular(['VISITAS *ADMINISTRATIVAS*'], W / 2, 290, .05, lt, { size: 76 });
  g.save(); const cam = camaraEn([{ p: 0, x: 540, y: 980, z: 1 }, { p: 1, x: 540, y: 960, z: 1.04 }], p, t); aplicarCamara(cam);
  persona({ ...INSPECTOR, x: 300, y: 1260, s: .92, t, pose: 'lee', emo: 'neutral', papel: true });
  ['Reglamentos sanitarios', 'Reglamentos de policía', 'Libros y papeles fiscales'].forEach((s, i) => { const k = cl((lt - T(e, ['reglamentos sanitarios', 'de policía', 'libros y papeles'][i], .6 + i * .5)) / .4); g.save(); g.translate(740, 560 + i * 170); g.scale(back(k), back(k)); tarjeta(-230, -60, 460, 120, { fondo: 'rgba(255,255,255,.1)' }); txt(s, 0, 12, { size: 34, w: 800, align: 'center' }); g.restore(); });
  g.restore();
  conAlfa(eo((lt - T(e, 'Y deben sujetarse')) / .5), () => { tarjeta(80, 1150, 920, 140, { fondo: C.papel }); textoBloque('Sujetas a sus leyes y a las formalidades de los cateos', W / 2, 1210, 840, 34, { align: 'center', color: C.tinta2, w: 700 }); });
};
ESC.b_flagrancia = (e, p, lt, t) => {
  estudio(t, { c1: '#4A2A2E', c2: '#140B0D' });
  const k = back(cl(lt / .6)); g.save(); g.translate(W / 2, 760); g.scale(k, k); tarjeta(-440, -330, 880, 660, { fondo: 'rgba(255,255,255,.07)', borde: C.coral });
  icono('alerta', 0, -190, 2, C.coral); txt('CASOS ESPECIALES', 0, -40, { f: 'InterD', w: 900, size: 60, color: C.coral, align: 'center' });
  textoBloque('Como la flagrancia: tienen reglas propias que este video no cubre.', 0, 50, 760, 44, { align: 'center', w: 700 }); g.restore();
  titular(['EN *RESUMEN*'], W / 2, 280, .05, lt, { size: 90 });
  conAlfa(eo((lt - .5) / .5), () => textoBloque('Para catear tu casa se necesita una orden de un juez.', W / 2, 1220, 900, 42, { align: 'center', w: 800, color: C.cem }));
};
// ═════════════════════════════ ESTILO C · explicador cinético ═════════════════════════════════
ESC.c_gancho = (e, p, lt, t) => {
  const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#2C8C99'); gr.addColorStop(.62, '#F1D9A7'); gr.addColorStop(1, '#E7C58B'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  g.fillStyle = 'rgba(255,245,210,.9)'; circ(820, 520, 120 + Math.sin(t) * 4); g.fill();
  g.fillStyle = '#2A7480'; g.beginPath(); g.moveTo(0, 1060); for (let x = 0; x <= W; x += 20) g.lineTo(x, 1060 + Math.sin(x / 70 + t * 1.6) * 12); g.lineTo(W, 1180); g.lineTo(0, 1180); g.fill();
  const k = eo(lt / .9); g.save(); g.translate(lerp(-300, 330, k), 1260); g.rotate(Math.sin(t * 2) * .02); icono('sombrilla', 0, -110, 2.4, C.coral); g.restore();
  g.save(); g.translate(lerp(1300, 760, eo((lt - .3) / .9)), 1280); g.fillStyle = '#5B4632'; rr(-90, -150, 180, 150, 16); g.fill(); g.strokeStyle = '#3B2A20'; g.lineWidth = 10; rr(-36, -190, 72, 50, 14); g.stroke(); g.restore();
  titular(['¿TE PAGAN', 'ALGO *EXTRA*', 'EN VACACIONES?'], W / 2, 300, .2, lt, { size: 104, color: C.noche, acento: C.coralT });
};
ESC.c_si = (e, p, lt, t) => {
  estudio(t, { c1: '#1E4E5C', c2: '#0B1626' });
  const k = spring(lt * 1.4, 9, 6); g.save(); g.translate(W / 2, 760); g.scale(k, k); txt('SÍ', 0, 0, { f: 'InterD', w: 900, size: 420, color: C.cem, align: 'center' }); g.restore();
  const k2 = cl((lt - .7) / .6); txt('PRIMA VACACIONAL', W / 2, 960, { f: 'InterD', w: 900, size: 84, align: 'center', alpha: eo(k2) });
  g.fillStyle = C.cem; g.fillRect(W / 2 - 360 * eo(k2), 995, 720 * eo(k2), 10);
  conAlfa(eo((lt - T(e, 'tienes una prima')) / .5), () => textoBloque('de al menos 25 % sobre tu salario de vacaciones (Ley Federal del Trabajo)', W / 2, 1110, 860, 46, { align: 'center', w: 600, color: C.arena }));
};
ESC.c_calculo = (e, p, lt, t) => {
  estudio(t, { c1: '#203A5A' });
  titular(['HAGAMOS LA *CUENTA*'], W / 2, 280, .05, lt, { size: 84 });
  rotulo('EJEMPLO', eo(lt / .4), { y: 150, fondo: C.coral });
  const x = 110, y = 420, w = 860; tarjeta(x, y, w, 760, { fondo: C.papel, r: 24 });
  g.fillStyle = C.tinta2; g.fillRect(x, y, w, 90); txt('RECIBO DE PAGO · VACACIONES', x + 40, y + 60, { size: 32, w: 800, color: C.papel, ls: 2 });
  const k1 = cl((lt - T(e, 'Si el salario')) / 1.4), k2 = cl((lt - T(e, 'además te deben')) / 1.2), k3 = cl((lt - T(e, 'el veinticinco')) / .8);
  txt('Salario de tus días de vacaciones', x + 40, y + 180, { size: 34, w: 600, color: C.tinta });
  txt('$' + contador(0, 4000, k1), x + w - 40, y + 260, { f: 'InterD', size: 84, w: 900, color: C.tinta2, align: 'right' });
  conAlfa(k2 > 0 ? 1 : 0, () => { txt('Prima vacacional (25 %)', x + 40, y + 360, { size: 34, w: 600, color: C.tinta });
    txt('× 0.25', x + 40, y + 440, { f: 'InterD', size: 64, w: 900, color: C.coralT, alpha: eo(k2 * 2) });
    txt('$' + contador(0, 1000, k2), x + w - 40, y + 440, { f: 'InterD', size: 84, w: 900, color: C.jadeT, align: 'right' }); });
  conAlfa(k3, () => { g.fillStyle = C.tinta2; g.fillRect(x + 40, y + 500, w - 80, 6); txt('Total (mínimo)', x + 40, y + 600, { size: 44, w: 800, color: C.tinta2 });
    txt('$' + contador(4000, 5000, k3), x + w - 40, y + 610, { f: 'InterD', size: 96, w: 900, color: C.tinta2, align: 'right' }); });
  conAlfa(k3, () => textoBloque('La prima va además del salario de esos días', W / 2, 1280, 880, 38, { align: 'center', w: 700, color: C.cem }));
};
ESC.c_minimo = (e, p, lt, t) => {
  estudio(t);
  titular(['*25 %* ES EL MÍNIMO'], W / 2, 300, .05, lt, { size: 88 });
  const x0 = 120, x1 = 960, y = 760, k = eo(cl((lt - .4) / 1)); const xm = lerp(x0, x1, .5);
  g.fillStyle = 'rgba(229,100,90,.85)'; rr(x0, y - 30, (xm - x0) * k, 60, 30); g.fill();
  g.fillStyle = 'rgba(91,192,138,.85)'; if (k > .5) { rr(xm, y - 30, (x1 - xm) * cl((k - .5) * 2), 60, 30); g.fill(); }
  for (let i = 0; i <= 10; i++) { const x = lerp(x0, x1, i / 10); g.fillStyle = 'rgba(255,255,255,.5)'; g.fillRect(x - 2, y + 44, 4, 18); if (i % 2 === 0) txt((i * 5) + ' %', x, y + 100, { size: 28, w: 600, color: C.bruma, align: 'center' }); }
  const km = back(cl((lt - 1) / .5)); g.save(); g.translate(xm, y - 60); g.scale(km, km); g.fillStyle = C.cem; g.beginPath(); g.moveTo(0, 0); g.lineTo(-24, -40); g.lineTo(24, -40); g.closePath(); g.fill(); txt('MÍNIMO', 0, -60, { f: 'InterD', w: 900, size: 44, color: C.cem, align: 'center' }); g.restore();
  conAlfa(eo((lt - T(e, 'Puede ser más')) / .4), () => { txt('puede ser más', lerp(xm, x1, .5), y + 210, { size: 42, w: 800, color: C.jade, align: 'center' }); icono('check', lerp(xm, x1, .5), y + 280, 1.2, C.jade); });
  conAlfa(eo((lt - T(e, 'nunca menos')) / .4), () => { txt('nunca menos', lerp(x0, xm, .5), y + 210, { size: 42, w: 800, color: C.coral, align: 'center' }); icono('x', lerp(x0, xm, .5), y + 280, 1.2, C.coral); });
};
ESC.c_recibo = (e, p, lt, t) => {
  cielo('#F1E4CC', '#E2CDA9'); piso(1250, '#CDB28C', '#B0926C', false);
  const cam = camaraEn([{ p: 0, x: 540, y: 980, z: 1 }, { p: 1, x: 520, y: 940, z: 1.08 }], p, t); g.save(); aplicarCamara(cam);
  persona({ ...MARTA, ropa: '#C8553D', x: 330, y: 1340, s: .95, t, pose: 'lee', pose2: 'alivio', k: eo((lt - T(e, 'además del salario')) / .8), emo: 'duda', emo2: 'contenta', ke: eo((lt - T(e, 'además del salario')) / .8), papel: lt < T(e, 'además del salario') + .2 });
  g.restore();
  g.save(); g.translate(760, 820); const k = back(cl((lt - .3) / .6)); g.scale(k, k); g.rotate(.05);
  g.fillStyle = '#1B1F27'; rr(-170, -330, 340, 640, 44); g.fill(); g.fillStyle = '#F7F3EA'; rr(-150, -300, 300, 580, 30); g.fill();
  txt('Tu pago', -120, -230, { size: 34, w: 800, color: C.tinta2 });
  [['Salario de vacaciones', '✓'], ['Prima vacacional', '✓']].forEach(([s], i) => { const kk = cl((lt - 1 - i * .8) / .4); txt(s, -120, -150 + i * 90, { size: 26, w: 600, color: C.tinta }); g.fillStyle = kk > 0 ? C.jade : '#DDD'; circ(110, -158 + i * 90, 22); g.fill(); if (kk > 0) icono('check', 110, -158 + i * 90, .5 * back(kk), '#fff'); });
  g.restore();
  titular(['REVISA TU *PAGO*'], W / 2, 300, .05, lt, { size: 92, color: C.tinta2, acento: C.coralT });
};
// ═════════════════════════════ CIERRE (todos los estilos verticales) ═══════════════════════════
ESC.cierre = (e, p, lt, t) => {
  estudio(t, { c1: '#16304F' });
  const k = spring(lt * 1.3, 8, 6); g.save(); g.translate(W / 2, 760); g.scale(k, k);
  g.fillStyle = C.cem; rr(-90, -190, 180, 14, 7); g.fill(); txt('AQUÍ DICE', 0, 40, { f: 'InterD', w: 900, size: 110, align: 'center' }); txt('LA LEY', 0, 160, { f: 'InterD', w: 900, size: 110, align: 'center', color: C.cem }); g.restore();
  conAlfa(eo((lt - .8) / .5), () => { textoBloque('Información general, no asesoría legal.', W / 2, 1060, 900, 36, { align: 'center', w: 600, color: C.bruma }); etiqueta('SÍGUENOS PARA CONOCER TUS DERECHOS', W / 2, 1140, 1, { align: 'center', size: 30 }); });
};

// ═════════════════════════════ ESTILO D · documental horizontal (1920×1080) ═══════════════════
function letterbox(a = 1) { g.fillStyle = `rgba(0,0,0,${a})`; g.fillRect(0, 0, W, 70); g.fillRect(0, H - 70, W, 70); }
function rotuloInferior(lin1, lin2, a) { if (a <= 0) return; g.save(); g.globalAlpha *= a; const gr = g.createLinearGradient(0, H - 330, 0, H - 70); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,.85)'); g.fillStyle = gr; g.fillRect(0, H - 330, W * .6, 260); g.fillStyle = C.cem; g.fillRect(120, H - 250, 10, 110); txt(lin1, 150, H - 200, { f: 'InterD', w: 900, size: 52 }); if (lin2) txt(lin2, 150, H - 150, { size: 32, w: 600, color: C.bruma }); g.restore(); }
function tituloDoc(s, a, y = 170) { conAlfa(a, () => txt(s, W / 2, y, { f: 'InterD', w: 900, size: 62, align: 'center' })); }
function relojAnalogo(x, y, r, h, m, o = {}) { g.save(); g.translate(x, y); g.fillStyle = o.fondo || '#F6F1E6'; circ(0, 0, r); g.fill(); g.strokeStyle = o.borde || C.cem; g.lineWidth = r * .06; g.stroke();
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.fillStyle = C.tinta2; g.fillRect(Math.cos(a) * r * .8 - 3, Math.sin(a) * r * .8 - 3, 6, 6); }
  const ah = ((h % 12) + m / 60) / 12 * Math.PI * 2 - Math.PI / 2, am = m / 60 * Math.PI * 2 - Math.PI / 2; g.strokeStyle = C.tinta2; g.lineCap = 'round';
  g.lineWidth = r * .07; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(ah) * r * .5, Math.sin(ah) * r * .5); g.stroke(); g.lineWidth = r * .045; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(am) * r * .75, Math.sin(am) * r * .75); g.stroke(); g.fillStyle = C.coralT; circ(0, 0, r * .06); g.fill(); g.restore(); }
ESC.d_tv = (e, p, lt, t) => {
  // sala a oscuras con un televisor; en pantalla, recreación estilizada (siluetas) de la transmisión.
  g.fillStyle = '#07090D'; g.fillRect(0, 0, W, H);
  const cam = camaraEn([{ p: 0, x: 960, y: 560, z: 1.0 }, { p: .7, x: 960, y: 540, z: 1.28 }, { p: 1, x: 960, y: 540, z: 1.36 }], p, t);
  g.save(); aplicarCamara(cam);
  const gl = g.createRadialGradient(960, 520, 80, 960, 560, 900); gl.addColorStop(0, 'rgba(120,170,220,.25)'); gl.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gl; g.fillRect(0, 0, W, H);
  g.fillStyle = '#2A2622'; rr(560, 250, 800, 600, 40); g.fill(); g.fillStyle = '#1A1714'; rr(600, 860, 720, 40, 10); g.fill();
  g.save(); rr(610, 290, 600, 450, 30); g.clip();
  const gc = g.createLinearGradient(0, 290, 0, 740); gc.addColorStop(0, '#8FA6B8'); gc.addColorStop(1, '#6B7A5A'); g.fillStyle = gc; g.fillRect(610, 290, 600, 450);
  g.fillStyle = '#4E5A40'; g.fillRect(610, 600, 600, 140); g.fillStyle = '#C9B79A'; g.fillRect(760, 470, 260, 140); g.fillStyle = '#7A4E3A'; g.beginPath(); g.moveTo(740, 470); g.lineTo(890, 400); g.lineTo(1040, 470); g.closePath(); g.fill();
  g.fillStyle = '#20252B'; for (let i = 0; i < 5; i++) { const x = 680 + i * 95 + Math.sin(t * 2 + i) * 6; g.beginPath(); g.ellipse(x, 640, 18, 50, 0, 0, Math.PI * 2); g.fill(); circ(x, 580, 16); g.fill(); }
  const fl = Math.floor(t * 6) % 2; g.save(); g.globalCompositeOperation = 'screen'; g.fillStyle = fl ? 'rgba(220,40,40,.22)' : 'rgba(40,90,230,.22)'; g.fillRect(610, 290, 600, 450); g.restore();
  g.fillStyle = '#1D2A44'; g.fillRect(610, 690, 600, 50); g.fillStyle = '#C62828'; g.fillRect(610, 690, 120, 50); txt('ÚLTIMA HORA', 670, 722, { size: 20, w: 900, align: 'center' });
  g.save(); g.beginPath(); g.rect(735, 690, 475, 50); g.clip(); txt('OPERATIVO EN UN RANCHO · PRESENTAN A PRESUNTOS RESPONSABLES · ', 1210 - (t * 90) % 1300, 724, { size: 22, w: 700 }); g.restore();
  g.fillStyle = 'rgba(255,255,255,.06)'; for (let y = 290; y < 740; y += 6) g.fillRect(610, y + (t * 40 % 6), 600, 2);
  g.fillStyle = '#C62828'; rr(630, 310, 150, 44, 8); g.fill(); txt('EN VIVO', 705, 342, { size: 26, w: 900, align: 'center' });
  const min = 47 + Math.floor(lt / 4) % 10; txt(`06:${String(min).padStart(2, '0')}`, 1180, 345, { size: 30, w: 800, align: 'right' });
  g.restore();
  g.fillStyle = '#3A342E'; circ(1280, 420, 22); g.fill(); circ(1280, 500, 22); g.fill();
  g.restore();
  tinte('#4A6A8A', .15, 'soft-light'); vineta(.75); letterbox();
  rotulo('RECREACIÓN', eo(lt / .5), { y: 100, x: 120, fondo: C.coral });
  rotuloInferior('9 de diciembre de 2005', 'Transmisión «en vivo» de un operativo federal', eo((lt - .4) / .6) * (1 - cl((lt - 7) / .6)));
  if (lt > T(e, 'Pero no estaba') - .1) { tinte('#000', .55 * eo((lt - T(e, 'Pero no estaba')) / .4), 'source-over'); titular(['PERO NO ESTABA', '*OCURRIENDO*'], W / 2, 500, T(e, 'Pero no estaba'), lt, { size: 96 }); }
};
ESC.d_reloj = (e, p, lt, t) => {
  estudio(t, { c1: '#1B2A3E', c2: '#06090F' });
  const R1 = T(e, 'Lo que el público'), R2 = T(e, 'Esa transmisión y'); const k1 = cl((lt - .2) / .6), k2 = cl((lt - R1 + .4) / .6);
  g.save(); g.translate(620, 500); g.scale(back(k1), back(k1)); relojAnalogo(0, 0, 170, 4, 30); txt('4:30 a. m.', 0, 250, { f: 'InterD', w: 900, size: 54, align: 'center' }); txt('Detención, según el parte policial', 0, 300, { size: 30, w: 600, color: C.bruma, align: 'center' }); g.restore();
  g.save(); g.translate(1300, 500); g.scale(back(k2), back(k2)); relojAnalogo(0, 0, 170, 6, 47); txt('6:47 a. m.', 0, 250, { f: 'InterD', w: 900, size: 54, align: 'center', color: C.cem }); txt('La transmisión «en vivo»', 0, 300, { size: 30, w: 600, color: C.bruma, align: 'center' }); g.restore();
  flecha(820, 500, 1100, 500, cl((lt - R1) / .8), C.bruma, 6, true);
  selloAnim('ESCENIFICACIÓN', 960, 930, cl((lt - T(e, 'una escenificación')) / .6), C.coral, -.06); conAlfa(eo((lt - T(e, 'una escenificación') - .3) / .5) * (1 - cl((lt - R2 + .4) / .4)), () => txt('Así lo calificó la Corte', 960, 1000, { size: 28, w: 600, color: C.bruma, align: 'center' }));
  conAlfa(eo((lt - T(e, 'la propia autoridad')) / .5) * (1 - cl((lt - R2 + .4) / .4)), () => txt('No era la detención real: lo reconoció la propia autoridad meses después', 960, 160, { size: 30, w: 600, color: C.bruma, align: 'center' }));
  if (lt > R2) { tinte('#000', .6 * eo((lt - R2) / .5), 'source-over'); titular(['SIETE AÑOS DESPUÉS:', 'LA *SUPREMA CORTE*'], W / 2, 470, R2 + .3, lt, { size: 92 }); }
  vineta(.6); letterbox();
};
ESC.d_doc = (e, p, lt, t) => {
  g.fillStyle = '#120D09'; g.fillRect(0, 0, W, H); escritorio(t);
  const meta = SPEC.doc, img = IMGS.pagina; if (!meta || !img) return;
  const objetivos = e.citas || []; const L = objetivos.map(s => lineasDeCita(meta, s));
  const kz = eio(cl(lt / 2.2)); const foco = L[0] && L[0].length ? { x: (L[0][0].x0 + L[0][0].x1) / 2, y: L[0][0].top } : { x: meta.ancho_pt / 2, y: meta.alto_pt / 2 };
  const res = L.map((l, i) => [l, cl((lt - .8 - i * 1.6) / 1.0)]);
  paginaOficial(img, meta, { cx: W / 2, cy: 560, escala: lerp(1.3, 2.4, kz), foco: { x: lerp(meta.ancho_pt / 2, foco.x, kz), y: lerp(meta.alto_pt * .42, foco.y + 40, kz) }, rot: lerp(-.04, -.01, kz), resaltes: res });
  letterbox(); rotuloInferior('Suprema Corte de Justicia de la Nación', 'Resumen oficial del Amparo Directo en Revisión 517/2011', eo((lt - .5) / .6));
};
ESC.d_demora = (e, p, lt, t) => {
  estudio(t, { c1: '#1C2D44', c2: '#070B12' });
  tituloDoc('«SIN DEMORA»', eo(lt / .6), 190);
  conAlfa(eo((lt - .6) / .6), () => txt('Constitución Política de los Estados Unidos Mexicanos', W / 2, 245, { size: 30, w: 600, color: C.bruma, align: 'center' }));
  const x0 = 260, x1 = 1660, y = 600; const hora = h => lerp(x0, x1, (h - 4) / 7);
  g.fillStyle = 'rgba(255,255,255,.12)'; rr(x0, y - 16, x1 - x0, 32, 16); g.fill();
  for (let h = 4; h <= 11; h++) { g.fillStyle = 'rgba(255,255,255,.5)'; g.fillRect(hora(h) - 2, y + 30, 4, 18); txt(`${h}:00`, hora(h), y + 86, { size: 26, w: 600, color: C.bruma, align: 'center' }); }
  const Q = T(e, 'Y qué pasó'); const kd = cl((lt - Q - .4) / 3.2); const hx = lerp(hora(4.5), hora(10.27), eio(kd));
  if (kd > 0) { g.fillStyle = C.coral; rr(hora(4.5), y - 16, hx - hora(4.5), 32, 16); g.fill(); }
  const marca = (h, s, col, k, arriba) => { if (k <= 0) return; g.save(); g.globalAlpha *= eo(k); g.fillStyle = col; circ(hora(h), y, 20); g.fill(); txt(s, hora(h), arriba ? y - 60 : y + 150, { size: 32, w: 800, color: col, align: 'center' }); g.restore(); };
  marca(4.5, '4:30 detención', '#fff', cl((lt - 1) / .5), true);
  marca(6.78, '6:47 transmisión', C.cem, cl((lt - T(e, 'en medio de esas')) / .5), false);
  marca(10.27, '10:16 ante el Ministerio Público', C.coral, cl(kd * 1.2 - .2), true);
  if (lt > T(e, 'Casi seis horas')) { const k = back(cl((lt - T(e, 'Casi seis horas')) / .5)); g.save(); g.translate(W / 2, 860); g.scale(k, k); txt('5 H 45 MIN', 0, 0, { f: 'InterD', w: 900, size: 110, align: 'center', color: C.coral }); txt('según la Corte', 0, 60, { size: 30, w: 600, align: 'center', color: C.bruma }); g.restore(); }
  vineta(.6); letterbox();
};
ESC.d_consulado = (e, p, lt, t) => {
  estudio(t, { c1: '#1A2B3F', c2: '#06090F' });
  const A = [460, 520], B = [1460, 520]; const k = eio(cl((lt - .4) / 2));
  g.fillStyle = C.bruma; circ(...A, 16); g.fill(); txt('Francia', A[0], A[1] - 40, { size: 34, w: 800, align: 'center', color: C.bruma });
  g.fillStyle = C.cem; circ(...B, 16); g.fill(); txt('México', B[0], B[1] - 40, { size: 34, w: 800, align: 'center', color: C.cem });
  g.save(); g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 5; g.setLineDash([3, 16]); g.lineCap = 'round'; g.beginPath(); const n = 60; for (let i = 0; i <= n * k; i++) { const u = i / n; const x = lerp(A[0], B[0], u), y = lerp(A[1], B[1], u) - Math.sin(u * Math.PI) * 220; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); g.restore();
  { const u = cl(k); const x = lerp(A[0], B[0], u), y = lerp(A[1], B[1], u) - Math.sin(u * Math.PI) * 220; const a = Math.atan2(-Math.cos(u * Math.PI) * 220 * Math.PI / 1000, 1); g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(22, 0); g.lineTo(-16, -8); g.lineTo(-10, 0); g.lineTo(-16, 8); g.closePath(); g.fill(); g.fillRect(-6, -18, 6, 36); g.restore(); }
  conAlfa(eo((lt - .3) / .5), () => txt('Convención de Viena sobre Relaciones Consulares, artículo 36', W / 2, 200, { size: 32, w: 600, align: 'center', color: C.bruma }));
  const kc = cl((lt - T(e, 'el primer contacto')) / 2.2); if (kc > 0) { txt('≈ ' + contador(0, 35, kc) + ' h', W / 2, 820, { f: 'InterD', w: 900, size: 190, align: 'center', color: C.coral }); txt('hasta el primer contacto con su consulado, según la Corte', W / 2, 900, { size: 32, w: 600, align: 'center', color: C.bruma, alpha: eo(kc) }); }
  vineta(.6); letterbox();
};
ESC.d_cierre = (e, p, lt, t) => {
  estudio(t, { c1: '#16304F', c2: '#05070B' });
  const k = spring(lt * 1.3, 8, 6); g.save(); g.translate(W / 2, 430); g.scale(k, k); g.fillStyle = C.cem; rr(-90, -150, 180, 12, 6); g.fill();
  txt('AQUÍ DICE LA LEY', 0, 0, { f: 'InterD', w: 900, size: 96, align: 'center' }); g.restore();
  conAlfa(eo((lt - .5) / .5), () => { txt('Información general, no asesoría legal.', W / 2, 560, { size: 34, w: 600, align: 'center', color: C.bruma });
    txt('Fuentes: SCJN, Primera Sala, Amparo Directo en Revisión 517/2011 (sentencia y resumen oficial);', W / 2, 650, { size: 26, w: 600, align: 'center', color: C.bruma });
    txt('Constitución, art. 16; Convención de Viena sobre Relaciones Consulares, art. 36. Recreaciones rotuladas.', W / 2, 690, { size: 26, w: 600, align: 'center', color: C.bruma }); });
  vineta(.6); letterbox();
};
ESC.d_pregunta = (e, p, lt, t) => {
  g.fillStyle = '#05070B'; g.fillRect(0, 0, W, H); polvo(t, 50, 'rgba(242,181,68,A)');
  const QQ = T(e, 'Es un video sobre');
  if (lt < QQ) conAlfa(1 - cl((lt - QQ + .4) / .4), () => titular(['NO ES UN VIDEO SOBRE', '*CULPABLES O INOCENTES*'], W / 2, 420, .2, lt, { size: 80 }));
  if (lt > QQ - .2) { titular(['¿QUÉ PASA CON UN JUICIO CUANDO', 'SE ROMPEN *LAS REGLAS*', 'DESDE EL PRIMER MINUTO?'], W / 2, 400, QQ, lt, { size: 76, paso: .05 }); }
  vineta(.7); letterbox();
};
