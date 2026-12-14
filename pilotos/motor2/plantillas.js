// Plantillas parametrizables de escena (fase 2, 14-12-2026). Cada plantilla recibe la escena del guion (e) con sus
// parámetros y se sincroniza con la narración mediante T(e, 'frase'). Así un Reel se arma con datos, sin escribir código.
// Reglas: todo texto en pantalla sale del guion (verificado); las cifras y citas se cotejan antes de aprobar.
'use strict';
const PERS = () => ({ MARTA, JEFE, VECINO, JUEZ, INSPECTOR, LUIS: { ropa: '#C46A4B', pantalon: '#2F3540', piel: '#8E5B3E', pelo: '#15100C', peinado: 'corto', fase: .7 },
  ANA: { ropa: '#6C5B9E', pantalon: '#2B2F3A', piel: '#E0AE8B', pelo: '#5A3420', peinado: 'largo', fase: 2.4 },
  DONA: { ropa: '#9E4A5A', pantalon: '#3A3340', piel: '#B27B5B', pelo: '#C9CDD3', peinado: 'chongo', lentes: true, fase: 1.1 },
  VENDEDOR: { ropa: '#2F6B5A', saco: '#24534A', pantalon: '#2B2F3A', piel: '#C68B63', pelo: '#1F1712', peinado: 'corto', gafete: true, fase: .2 },
  POLICIA: { ropa: '#24364E', pantalon: '#1B2638', piel: '#D19A72', pelo: '#3B2A20', peinado: 'corto', gorra: true, gafete: true, fase: 1.4 } });
const kEn = (e, lt, frase, dur = .8, def) => frase == null ? cl((lt - (def ?? 0)) / dur) : cl((lt - T(e, frase, def ?? e.dur * .3)) / dur);
const PALETAS = { noche: ['#1E3A5C', '#0B1626'], vino: ['#5A2430', '#1E0A10'], jade: ['#2E5E52', '#0E241E'], tinta: ['#2A3140', '#0D1118'], cafe: ['#4A3426', '#160E09'], azul: ['#2F5D8A', '#0F2238'] };

// ── escenarios adicionales ──
function sala(t) {
  cielo('#E8D6BC', '#D9C2A0', -200, 1120); piso(1120, '#9C7B5B', '#6E5440');
  g.fillStyle = '#7FA0B0'; rr(640, 300, 330, 420, 10); g.fill(); g.strokeStyle = '#F4EBDD'; g.lineWidth = 16; rr(640, 300, 330, 420, 10); g.stroke(); g.fillRect(800, 300, 8, 420);
  g.fillStyle = '#B5663F'; rr(90, 330, 220, 160, 8); g.fill(); g.fillStyle = '#E9DCC6'; rr(104, 344, 192, 132, 6); g.fill();
  sombraSuave(420, 1150, 360, 30, .25); g.fillStyle = '#5B6E7E'; rr(120, 900, 600, 220, 40); g.fill(); g.fillStyle = '#6F8494'; rr(150, 860, 540, 120, 36); g.fill();
  g.fillStyle = '#C98E3B'; rr(220, 920, 120, 70, 20); g.fill();
}
function tienda(t) {
  cielo('#F1E7D6', '#E3D4BA', -200, 1100); piso(1100, '#C9B79A', '#9C8A6E');
  for (let i = 0; i < 3; i++) { g.fillStyle = '#8C6A4F'; g.fillRect(80, 360 + i * 190, 920, 14); for (let j = 0; j < 7; j++) { g.fillStyle = ['#E5645A', '#2F5D8A', '#F2B544', '#5BC08A'][(i + j) % 4]; rr(110 + j * 128, 250 + i * 190, 90, 108, 8); g.fill(); } }
  sombraSuave(540, 1140, 500, 30, .25); g.fillStyle = '#6E4E37'; rr(80, 960, 920, 60, 10); g.fill(); g.fillStyle = '#5A3F2C'; g.fillRect(80, 1020, 920, 160);
  g.fillStyle = '#2A3140'; rr(760, 860, 180, 110, 10); g.fill(); g.fillStyle = '#5BC08A'; rr(776, 876, 148, 50, 6); g.fill();
}
function calle(t) {
  cielo('#9CC5D9', '#D8E7EC', -200, 1000); g.fillStyle = '#8E9AA6'; g.fillRect(-600, 1000, W + 1200, 900); g.fillStyle = '#B9C2CB'; g.fillRect(-600, 1000, W + 1200, 120);
  for (let i = 0; i < 4; i++) { const x = -40 + i * 300, h = 520 + (i * 137) % 260; g.fillStyle = ['#C9A27E', '#A7B6A0', '#D6B98C', '#B48A78'][i]; g.fillRect(x, 1000 - h, 270, h);
    g.fillStyle = 'rgba(255,255,255,.55)'; for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) g.fillRect(x + 30 + c * 80, 1000 - h + 50 + r * 110, 50, 70); }
  g.fillStyle = '#F4F1EA'; for (let i = 0; i < 8; i++) g.fillRect(-100 + i * 180, 1400, 110, 16);
}
function juzgado(t) {
  cielo('#3B2A20', '#22170F', -200, 1100); piso(1100, '#5A3F2C', '#2E2016');
  g.fillStyle = '#6E4E37'; g.fillRect(200, 760, 680, 340); g.fillStyle = '#7E5A41'; g.fillRect(180, 730, 720, 40);
  g.fillStyle = '#B48A5A'; for (let i = 0; i < 6; i++) g.fillRect(120 + i * 170, 220, 40, 500);
  icono('balanza', 540, 420, 2.2, '#E2B45A');
}

// Titular que se ajusta al ancho disponible (evita desbordes con títulos largos).
function titularAj(lineas, x, y, t0, t, o = {}) {
  const base = o.size || 104, maxW = o.maxW || 960;
  const anchoLinea = (ln, sz) => ln.split(' ').reduce((a, w) => a + ancho(w.replace(/\*/g, ''), sz, 900, 'InterD') + sz * .26, -sz * .26);
  const peor = Math.max(...lineas.map(l => anchoLinea(l, base)));
  return titular(lineas, x, y, t0, t, { ...o, size: peor > maxW ? Math.floor(base * maxW / peor) : base });
}
const ESCENARIOS = { oficina: t => oficina(t), pasillo: t => pasillo(t, { pies: true }), sala, tienda, calle, juzgado, estudio: t => estudio(t), escritorio };

function fondoPaleta(nombre = 'noche') { const [a, b] = PALETAS[nombre] || PALETAS.noche; estudio(0, { c1: a, c2: b }); }

// ── PLANTILLAS ──
// p_caso: escena con personajes. e.escenario, e.personajes: [{quien, x, s, dir, pose, pose2, emo, emo2, en, papel, telefono}],
// e.rotulo ('CASO HIPOTÉTICO' | 'RECREACIÓN'), e.titulo: ['LÍNEA', '*ACENTO*'], e.camara: 'acercar' | 'alejar' | 'paneo'
ESC.p_caso = (e, p, lt, t) => {
  const cams = { acercar: [{ p: 0, x: 540, y: 820, z: .95 }, { p: 1, x: 520, y: 760, z: 1.18 }], alejar: [{ p: 0, x: 540, y: 760, z: 1.2 }, { p: 1, x: 540, y: 840, z: .98 }],
    paneo: [{ p: 0, x: 420, y: 800, z: 1.1 }, { p: 1, x: 660, y: 800, z: 1.1 }], fijo: [{ p: 0, x: 540, y: 800, z: 1 }, { p: 1, x: 540, y: 800, z: 1.03 }] };
  const cam = camaraEn(cams[e.camara || 'acercar'], p, t);
  g.save(); aplicarCamara(cam); const esc = e.escenario || 'oficina'; capa('esc_' + esc, () => (ESCENARIOS[esc] || ESCENARIOS.oficina)(0), e.desenfoque ?? 1.2);
  const P = PERS();
  for (const q of e.personajes || []) { const k = q.en ? kEn(e, lt, q.en, .9) : 0;
    persona({ ...(P[q.quien] || P.MARTA), x: q.x ?? 540, y: q.y ?? 1262, s: q.s ?? 1.02, dir: q.dir ?? 1, t, pose: q.pose || 'parado', pose2: q.pose2 || q.pose || 'parado', k: q.pose2 ? eo(k) : 1,
      emo: q.emo || 'neutral', emo2: q.emo2 || q.emo || 'neutral', ke: q.emo2 ? eo(k) : 1, papel: q.papel, telefono: q.telefono, mira: q.mira || 0 }); }
  polvo(t, 24); g.restore(); vineta(.5);
  if (e.rotulo) rotulo(e.rotulo, eo(lt / .5), { y: 150 });
  if (e.titulo) { g.save(); degradado(0, 640, 'rgba(11,22,38,.85)', 'rgba(11,22,38,0)'); g.restore(); titularAj(e.titulo, W / 2, 340, .1, lt, { size: e.tam || 96 }); }
  if (e.texto_pantalla) conAlfa(eo((lt - .3) / .4), () => maquina(e.texto_pantalla, 60, 290, (lt - .3) / 1.1, { f: 'InterD', w: 900, size: 60, color: '#fff' }));
};
function degradado(y0, y1, c0, c1) { const gr = g.createLinearGradient(0, y0, 0, y1); gr.addColorStop(0, c0); gr.addColorStop(1, c1); g.fillStyle = gr; g.fillRect(0, y0, W, y1 - y0); }

// p_pregunta: titular grande con un personaje que reacciona. e.titulo, e.sub, e.paleta, e.personaje {quien, emo, pose}
ESC.p_pregunta = (e, p, lt, t) => {
  fondoPaleta(e.paleta); const z = 1 + p * .05; g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2, -H / 2);
  if (e.personaje) { const P = PERS(); persona({ ...(P[e.personaje.quien] || P.ANA), x: e.personaje.x ?? 540, y: 1500, s: 1.35, t, pose: e.personaje.pose || 'piensa', emo: e.personaje.emo || 'duda' }); }
  g.restore(); titularAj(e.titulo || ['¿?'], W / 2, 440, .05, lt, { size: e.tam || 104 });
  if (e.sub) conAlfa(eo((lt - .5) / .5), () => textoBloque(e.sub, W / 2, 440 + (e.titulo.length) * 108 + 20, 900, 44, { align: 'center', w: 700, color: '#F2E6CF' }));
};
// p_respuesta: palabra gigante (SÍ / NO / DEPENDE) y una línea. e.palabra, e.sub, e.color
ESC.p_respuesta = (e, p, lt, t) => {
  fondoPaleta(e.paleta || 'noche'); rayosFondo(t, e.color || C.cem);
  const k = spring(lt * 1.4, 9, 6); g.save(); g.translate(W / 2, 760); g.scale(k, k); const pal = e.palabra || 'SÍ', szp = Math.min(e.tamCifra || 330, Math.floor(330 * 940 / Math.max(1, ancho(pal, 330, 900, 'InterD')))); txt(pal, 0, 0, { f: 'InterD', w: 900, size: szp, color: e.color || C.cem, align: 'center' }); g.restore();
  if (e.sub) conAlfa(eo((lt - .4) / .5), () => textoBloque(e.sub, W / 2, 960, 900, 50, { align: 'center', w: 800, color: '#fff' }));
};
function rayosFondo(t, color) { g.save(); g.globalAlpha = .07; g.fillStyle = color; g.translate(W / 2, 700); g.rotate(t * .05); for (let i = 0; i < 18; i++) { g.rotate(Math.PI / 9); g.beginPath(); g.moveTo(0, 0); g.lineTo(1800, -150); g.lineTo(1800, 150); g.fill(); } g.restore(); }
// p_cifra: número animado. e.valor, e.prefijo, e.sufijo, e.etiqueta, e.en (frase que dispara), e.icono
ESC.p_cifra = (e, p, lt, t) => {
  fondoPaleta(e.paleta || 'azul'); const k = kEn(e, lt, e.en, 1.2, .2);
  if (e.titulo) titularAj(e.titulo, W / 2, 300, .05, lt, { size: 80 });
  if (e.icono) icono(e.icono, W / 2, 520, 2.4 * eo(k), C.cem);
  const v = e.decimales ? lerp(0, e.valor, eo(k)).toFixed(e.decimales) : contador(0, e.valor, k);
  txt((e.prefijo || '') + v + (e.sufijo || ''), W / 2, 900, { f: 'InterD', w: 900, size: e.tamCifra || 260, color: '#fff', align: 'center' });
  if (e.etiqueta) conAlfa(eo(k * 1.4 - .3), () => textoBloque(e.etiqueta, W / 2, 1040, 900, 48, { align: 'center', w: 800, color: C.cem }));
};
// p_calculo: recibo con filas que aparecen al decirlas. e.encabezado, e.filas: [{etiqueta, valor, en, color, signo}], e.total {etiqueta, valor, en}, e.nota
ESC.p_calculo = (e, p, lt, t) => {
  fondoPaleta(e.paleta || 'noche'); if (e.titulo) titularAj(e.titulo, W / 2, 280, .05, lt, { size: 84 }); if (e.rotulo) rotulo(e.rotulo, eo(lt / .4), { y: 150, fondo: C.coral });
  const x = 110, y = 420, w = 860, n = (e.filas || []).length; tarjeta(x, y, w, 260 + n * 150 + (e.total ? 140 : 0), { fondo: C.papel, r: 24 });
  g.fillStyle = C.tinta2; g.fillRect(x, y, w, 90); txt(e.encabezado || 'EJEMPLO', x + 40, y + 60, { size: 32, w: 800, color: C.papel, ls: 2 });
  (e.filas || []).forEach((f, i) => { const k = kEn(e, lt, f.en, 1, .4 + i); const yy = y + 180 + i * 150;
    conAlfa(k > 0 ? 1 : 0, () => { txt(f.etiqueta, x + 40, yy, { size: 34, w: 600, color: C.tinta }); txt((f.signo || '$') + contador(0, f.valor, k), x + w - 40, yy + 70, { f: 'InterD', size: 76, w: 900, color: f.color || C.tinta2, align: 'right' }); }); });
  if (e.total) { const k = kEn(e, lt, e.total.en, .9, e.dur * .7); const yy = y + 180 + n * 150; conAlfa(k, () => { g.fillStyle = C.tinta2; g.fillRect(x + 40, yy - 30, w - 80, 6); txt(e.total.etiqueta, x + 40, yy + 60, { size: 42, w: 800, color: C.tinta2 }); txt('$' + contador(0, e.total.valor, k), x + w - 40, yy + 70, { f: 'InterD', size: 90, w: 900, color: C.tinta2, align: 'right' }); }); }
  if (e.nota) conAlfa(kEn(e, lt, e.total?.en, .8, e.dur * .7), () => textoBloque(e.nota, W / 2, 1300, 880, 38, { align: 'center', w: 700, color: C.cem }));
};
// p_lista: 2 a 4 tarjetas con ícono. e.titulo, e.items: [{texto, sub, icono, en}]
ESC.p_lista = (e, p, lt, t) => {
  fondoPaleta(e.paleta || 'tinta'); titularAj(e.titulo || [''], W / 2, 300, .05, lt, { size: 84 });
  const its = e.items || [], h = Math.min(220, 820 / Math.max(1, its.length));
  its.forEach((it, i) => { const k = kEn(e, lt, it.en, .6, .5 + i * 1.2), y = 420 + i * (h + 24), dx = (1 - eo(k)) * 300;
    conAlfa(eo(k), () => { tarjeta(90 + dx, y, 900, h, { fondo: 'rgba(255,255,255,.96)', r: 26 }); g.fillStyle = C.cem; circ(190 + dx, y + h / 2, 56); g.fill(); icono(it.icono || 'check', 190 + dx, y + h / 2, .9, C.noche);
      txt(it.texto, 280 + dx, y + h / 2 + (it.sub ? -6 : 16), { size: 46, w: 800, color: C.tinta2 }); if (it.sub) textoBloque(it.sub, 280 + dx, y + h / 2 + 46, 660, 30, { w: 600, color: C.tinta }); }); });
};
// p_comparacion: dos columnas. e.izq {titulo, puntos[]}, e.der {...}, e.en_der
ESC.p_comparacion = (e, p, lt, t) => {
  g.fillStyle = C.papel; g.fillRect(0, 0, W / 2, H); g.fillStyle = C.noche; g.fillRect(W / 2, 0, W / 2, H);
  g.fillStyle = 'rgba(11,22,38,.06)'; for (let y = 0; y < H; y += 44) for (let x = 0; x < W / 2; x += 44) g.fillRect(x, y, 3, 3);
  g.fillStyle = C.noche; g.fillRect(0, 0, W / 2, 140); // franja para que la marca se lea
  const ki = eo(cl(lt / .6)), kd = kEn(e, lt, e.en_der, .6, e.dur * .45);
  const col = (lado, x, k, claro, ico) => conAlfa(k, () => {
    g.save(); g.translate(x, 600); g.scale(.6 + .4 * spring(k, 9, 6), .6 + .4 * spring(k, 9, 6)); g.fillStyle = claro ? C.noche : C.cem; circ(0, 0, 110); g.fill(); icono(lado.icono || ico, 0, 0, 1.8, claro ? C.cem : C.noche); g.restore();
    const tl = lado.titulo || '', sz = Math.min(64, Math.floor(64 * 440 / Math.max(1, ancho(tl, 64, 900, 'InterD'))));
    txt(tl, x, 820, { f: 'InterD', w: 900, size: sz, color: claro ? C.noche : '#fff', align: 'center' });
    (lado.puntos || []).forEach((s, i) => textoBloque(s, x, 910 + i * 170, 420, 40, { align: 'center', w: 700, color: claro ? C.tinta2 : '#E8EEF5' })); });
  col(e.izq || {}, W / 4, ki, true, 'check'); col(e.der || {}, 3 * W / 4, kd, false, 'alerta');
  g.fillStyle = C.coral; circ(W / 2, 600, 64 * spring(lt, 9, 6)); g.fill(); txt('VS', W / 2, 622, { f: 'InterD', w: 900, size: 56, color: '#fff', align: 'center' });
};
// p_pasos: ruta 1-2-3. e.titulo, e.pasos: [{titulo, sub, en}]
ESC.p_pasos = (e, p, lt, t) => {
  fondoPaleta(e.paleta || 'jade'); titularAj(e.titulo || [''], W / 2, 300, .05, lt, { size: 84 });
  const ps = e.pasos || []; ps.forEach((s, i) => { const k = kEn(e, lt, s.en, .7, .4 + i * 1.3), y = 470 + i * 270;
    if (i > 0) { g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 8; g.setLineDash([16, 14]); g.beginPath(); g.moveTo(170, y - 160); g.lineTo(170, lerp(y - 160, y - 40, eo(k))); g.stroke(); g.setLineDash([]); }
    conAlfa(eo(k), () => { g.fillStyle = C.cem; circ(170, y, 70); g.fill(); txt(String(i + 1), 170, y + 30, { f: 'InterD', w: 900, size: 84, color: C.noche, align: 'center' });
      txt(s.titulo, 280, y + (s.sub ? -4 : 18), { size: 50, w: 800, color: '#fff' }); if (s.sub) textoBloque(s.sub, 280, y + 50, 700, 34, { w: 600, color: '#D7E3DE' }); }); });
};
// p_linea: línea de tiempo. e.titulo, e.puntos: [{etiqueta, sub, en}]
ESC.p_linea = (e, p, lt, t) => {
  fondoPaleta(e.paleta || 'cafe'); titularAj(e.titulo || [''], W / 2, 300, .05, lt, { size: 80 });
  const ps = e.puntos || [], x0 = 140, x1 = 940, y = 820, k0 = eo(cl(lt / 1.2)); g.fillStyle = 'rgba(255,255,255,.25)'; rr(x0, y - 6, (x1 - x0) * k0, 12, 6); g.fill();
  ps.forEach((s, i) => { const x = lerp(x0, x1, ps.length > 1 ? i / (ps.length - 1) : .5), k = kEn(e, lt, s.en, .6, .6 + i);
    conAlfa(eo(k), () => { g.fillStyle = C.cem; circ(x, y, 26 * spring(k * 2, 9, 6)); g.fill(); txt(s.etiqueta, x, i % 2 ? y + 110 : y - 70, { f: 'InterD', w: 900, size: 54, color: '#fff', align: 'center' });
      if (s.sub) textoBloque(s.sub, x, i % 2 ? y + 160 : y - 160, 300, 30, { align: 'center', w: 600, color: '#EADBC8' }); }); });
};
// p_alerta: excepción u «ojo». e.titulo, e.tarjeta (texto de la tarjeta)
ESC.p_alerta = (e, p, lt, t) => {
  fondoPaleta(e.paleta || 'vino'); titularAj(e.titulo || ['*OJO*'], W / 2, 330, .05, lt, { size: 96, acento: C.coral, colorCaja: '#fff' });
  const k = eo(cl((lt - .3) / .6)); tarjeta(110, 520 + (1 - k) * 80, 860, 560, { fondo: 'rgba(255,255,255,.06)' }); g.strokeStyle = C.coral; g.lineWidth = 5; rr(110, 520 + (1 - k) * 80, 860, 560, 30); g.stroke();
  conAlfa(k, () => { icono('alerta', W / 2, 660, 2, C.coral); textoBloque(e.tarjeta || '', W / 2, 820, 760, 46, { align: 'center', w: 700, color: '#fff' }); });
};
// p_institucion: ¿a dónde acudir? e.lugares: [{nombre, en}], flecha entre ellos
ESC.p_institucion = (e, p, lt, t) => {
  cielo('#E9DCC6', '#D9C7A6', 0, 1180); piso(1180, '#B99B78', '#8F7458', false); titularAj(e.titulo || [''], W / 2, 300, .05, lt, { size: 80, color: C.noche });
  const ls = e.lugares || [], n = ls.length; ls.forEach((l, i) => { const k = kEn(e, lt, l.en, .7, .4 + i * 1.5), w = n > 1 ? 300 : 420, x = n > 1 ? 110 + i * (860 - w) / (n - 1) : 330;
    conAlfa(eo(k), () => { g.save(); g.translate(0, (1 - eo(k)) * 60); edificio(x, 1180, w, 420, l.nombre, i ? '#D3C4A6' : '#C8D4DA'); g.restore(); });
    if (i > 0) flecha(x - (860 - w) / (n - 1) + w + 10, 980, x - 10, 980, kEn(e, lt, l.en, .6, .4 + i * 1.5), C.coral, 10); });
};
// p_mito: MITO tachado y REALIDAD. e.mito, e.realidad, e.en_realidad
ESC.p_mito = (e, p, lt, t) => {
  fondoPaleta('tinta'); const kr = kEn(e, lt, e.en_realidad, .6, e.dur * .45);
  etiqueta('MITO', W / 2, 330, eo(lt / .4), { align: 'center', fondo: C.coral, color: '#fff', size: 40 });
  textoBloque('«' + (e.mito || '') + '»', W / 2, 520, 860, 60, { align: 'center', f: 'Lora', w: 400, color: '#fff' });
  if (kr > 0) { g.strokeStyle = C.coral; g.lineWidth = 12; g.beginPath(); g.moveTo(120, 560); g.lineTo(120 + 840 * eo(kr * 1.5), 620); g.stroke(); }
  conAlfa(kr, () => { etiqueta('LO QUE DICE LA LEY', W / 2, 820, 1, { align: 'center', size: 36 }); textoBloque(e.realidad || '', W / 2, 980, 860, 54, { align: 'center', w: 800, color: C.cem }); });
};
// p_calendario: cuadrícula de días que se llena. e.valor, e.titulo, e.etiqueta, e.en
ESC.p_calendario = (e, p, lt, t) => {
  fondoPaleta(e.paleta || 'noche'); titularAj(e.titulo || [''], W / 2, 300, .05, lt, { size: 84 });
  const k = kEn(e, lt, e.en, 1.6, .3) * e.valor, cols = 5;
  for (let i = 0; i < e.valor; i++) { const cx = 150 + (i % cols) * 195, cy = 480 + Math.floor(i / cols) * 175, kk = cl(k - i);
    g.fillStyle = 'rgba(255,255,255,.08)'; rr(cx - 80, cy - 70, 160, 140, 20); g.fill();
    if (kk > 0) { g.save(); g.globalAlpha = kk; g.fillStyle = C.cem; rr(cx - 80, cy - 70, 160, 140, 20); g.fill(); g.restore(); }
    txt(String(i + 1), cx, cy + 24, { f: 'InterD', w: 900, size: 64, color: kk > .5 ? C.noche : 'rgba(255,255,255,.5)', align: 'center' }); }
  if (e.etiqueta) conAlfa(cl(k / e.valor), () => textoBloque(e.etiqueta, W / 2, 480 + Math.ceil(e.valor / cols) * 175 + 40, 900, 46, { align: 'center', w: 800, color: '#fff' }));
};
