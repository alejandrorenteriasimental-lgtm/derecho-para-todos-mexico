// Escenarios ilustrados (mundo en coordenadas de 1080 de ancho; la cámara los recorre).
'use strict';
function cielo(c1, c2, y0 = 0, y1 = H) { const gr = g.createLinearGradient(0, y0, 0, y1); gr.addColorStop(0, c1); gr.addColorStop(1, c2); g.fillStyle = gr; g.fillRect(-600, y0 - 600, W + 1200, y1 - y0 + 1200); }
function piso(y, c1, c2, lineas = true) {
  const gr = g.createLinearGradient(0, y, 0, y + 900); gr.addColorStop(0, c1); gr.addColorStop(1, c2); g.fillStyle = gr; g.fillRect(-600, y, W + 1200, 1600);
  if (lineas) { g.strokeStyle = 'rgba(0,0,0,.06)'; g.lineWidth = 3; for (let i = -12; i <= 12; i++) { g.beginPath(); g.moveTo(W / 2 + i * 40, y); g.lineTo(W / 2 + i * 260, y + 1400); g.stroke(); } }
}
// Oficina al atardecer: ventana con ciudad, persianas que proyectan franjas de luz, escritorio con monitor, planta y repisa.
function oficina(t, o = {}) {
  cielo('#EFE0C6', '#E2CCA8', -200, 1100); piso(1100, '#B99B78', '#8F7458');
  // ventana
  const vx = 90, vy = 260, vw = 560, vh = 600;
  const gc = g.createLinearGradient(0, vy, 0, vy + vh); gc.addColorStop(0, '#F6B067'); gc.addColorStop(.6, '#F3C98E'); gc.addColorStop(1, '#E7D3B2');
  g.fillStyle = gc; rr(vx, vy, vw, vh, 10); g.fill();
  g.fillStyle = 'rgba(255,240,200,.85)'; circ(vx + 400, vy + 330, 60); g.fill();
  for (let i = 0; i < 9; i++) { const bh = 170 + ((i * 97) % 240); g.fillStyle = i % 2 ? '#B98A73' : '#A47A66'; g.fillRect(vx + 10 + i * 62, vy + vh - bh, 54, bh); g.fillStyle = 'rgba(255,230,170,.5)'; for (let j = 0; j < 5; j++) if ((i + j) % 3) g.fillRect(vx + 20 + i * 62, vy + vh - bh + 24 + j * 30, 10, 12); }
  g.fillStyle = 'rgba(80,60,50,.55)'; for (let j = 0; j < 14; j++) g.fillRect(vx, vy + 16 + j * 42, vw, 8); // persianas
  g.strokeStyle = '#F8EEDB'; g.lineWidth = 18; rr(vx, vy, vw, vh, 10); g.stroke();
  // franjas de luz sobre la pared y el piso
  g.save(); g.globalCompositeOperation = 'screen'; g.globalAlpha = .22 + .04 * Math.sin(t * .7);
  g.fillStyle = '#FFD9A0'; for (let j = 0; j < 7; j++) { g.beginPath(); g.moveTo(vx + vw + 10, vy + 40 + j * 80); g.lineTo(vx + vw + 380, vy + 260 + j * 110); g.lineTo(vx + vw + 380, vy + 300 + j * 110); g.lineTo(vx + vw + 10, vy + 70 + j * 80); g.closePath(); g.fill(); }
  g.restore();
  // repisa y reloj
  g.fillStyle = '#8C6A4F'; g.fillRect(720, 470, 300, 16); g.fillStyle = '#5B7F8E'; g.fillRect(740, 390, 40, 80); g.fillStyle = '#C46A4B'; g.fillRect(786, 400, 30, 70); g.fillStyle = '#E2B45A'; g.fillRect(822, 380, 36, 90);
  g.fillStyle = '#FFF8EA'; circ(900, 330, 56); g.fill(); g.strokeStyle = C.cafe; g.lineWidth = 7; g.stroke();
  const hr = (o.hora || 18) / 12 * Math.PI * 2 - Math.PI / 2; g.lineWidth = 6; g.beginPath(); g.moveTo(900, 330); g.lineTo(900 + Math.cos(hr) * 28, 330 + Math.sin(hr) * 28); g.stroke();
  g.lineWidth = 4; g.beginPath(); g.moveTo(900, 330); g.lineTo(900 + Math.cos(-Math.PI / 2 + t * .2) * 42, 330 + Math.sin(-Math.PI / 2 + t * .2) * 42); g.stroke();
  // escritorio
  sombraSuave(560, 1130, 520, 40, .25);
  g.fillStyle = '#6E4E37'; rr(140, 980, 840, 46, 10); g.fill(); g.fillStyle = '#5A3F2C'; g.fillRect(180, 1026, 30, 200); g.fillRect(910, 1026, 30, 200);
  g.fillStyle = '#2A3140'; rr(600, 800, 260, 170, 10); g.fill(); g.fillStyle = '#3E7C9B'; rr(614, 814, 232, 142, 6); g.fill(); g.fillStyle = '#2A3140'; g.fillRect(714, 966, 30, 16);
  g.fillStyle = 'rgba(255,255,255,.35)'; for (let i = 0; i < 4; i++) g.fillRect(632, 836 + i * 26, 120 + (i % 2) * 60, 8);
  g.fillStyle = '#F1E6D2'; rr(260, 950, 180, 30, 4); g.fill(); // papeles
  // planta
  g.fillStyle = '#B5663F'; rr(40, 1030, 110, 120, 14); g.fill();
  for (let i = 0; i < 7; i++) { g.save(); g.translate(95, 1035); g.rotate(-1.2 + i * .4 + Math.sin(t * .8 + i) * .03); g.fillStyle = i % 2 ? '#3E7C6B' : '#4F9580'; g.beginPath(); g.ellipse(0, -90, 22, 90, 0, 0, Math.PI * 2); g.fill(); g.restore(); }
}
// Pasillo de noche frente a la puerta de una casa.
function pasillo(t, o = {}) {
  cielo('#1B2B44', '#13213A', -200, 1180); piso(1180, '#2A3550', '#151D2E', false);
  // lámpara de pared
  const gl = g.createRadialGradient(840, 420, 0, 840, 420, 520); gl.addColorStop(0, 'rgba(255,200,120,.38)'); gl.addColorStop(1, 'rgba(255,200,120,0)'); g.fillStyle = gl; g.fillRect(200, -100, 1100, 1100);
  g.fillStyle = '#F7D9A0'; rr(816, 380, 48, 70, 12); g.fill(); g.fillStyle = '#5B4632'; g.fillRect(834, 450, 12, 30);
  // marco y puerta
  const dx = 300, dy = 330, dw = 420, dh = 850, sac = o.sacudida || 0;
  g.fillStyle = '#3A2B22'; g.fillRect(dx - 30, dy - 30, dw + 60, dh + 30);
  g.save(); g.translate(sac * Math.sin(t * 80) * 4, 0);
  const gp = g.createLinearGradient(dx, 0, dx + dw, 0); gp.addColorStop(0, '#6B4A33'); gp.addColorStop(1, '#5A3D2A'); g.fillStyle = gp; g.fillRect(dx, dy, dw, dh);
  g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 6; g.strokeRect(dx + 50, dy + 60, dw - 100, 300); g.strokeRect(dx + 50, dy + 420, dw - 100, 360);
  g.fillStyle = '#E2B45A'; circ(dx + dw - 60, dy + 470, 16); g.fill(); g.fillRect(dx + dw - 70, dy + 470, 40, 10);
  g.fillStyle = '#111'; circ(dx + dw / 2, dy + 200, 9); g.fill(); g.fillStyle = 'rgba(255,220,150,.6)'; circ(dx + dw / 2, dy + 200, 4); g.fill();
  g.restore();
  // luz bajo la puerta con sombras de pies del otro lado
  g.fillStyle = 'rgba(255,214,150,.9)'; g.fillRect(dx, dy + dh - 6, dw, 6);
  if (o.pies) { g.fillStyle = 'rgba(10,14,24,.95)'; const m = Math.sin(t * 1.3) * 10; g.fillRect(dx + 110 + m, dy + dh - 6, 70, 6); g.fillRect(dx + 240 - m, dy + dh - 6, 70, 6); }
  const gs = g.createLinearGradient(0, dy + dh, 0, dy + dh + 200); gs.addColorStop(0, 'rgba(255,214,150,.25)'); gs.addColorStop(1, 'rgba(255,214,150,0)'); g.fillStyle = gs; g.fillRect(dx - 60, dy + dh, dw + 120, 200);
  // tapete
  g.fillStyle = '#7A2E3A'; g.beginPath(); g.ellipse(dx + dw / 2, dy + dh + 70, 230, 36, 0, 0, Math.PI * 2); g.fill();
}
// Escritorio con el documento oficial bajo una lámpara.
function escritorio(t) {
  const gr = g.createRadialGradient(W * .55, H * .36, 60, W * .5, H * .45, H * .8); gr.addColorStop(0, '#5C4330'); gr.addColorStop(1, '#22170F'); g.fillStyle = gr; g.fillRect(-800, -800, W + 1600, H + 1600);
  g.strokeStyle = 'rgba(0,0,0,.18)'; g.lineWidth = 2; for (let i = -40; i < 80; i++) { g.beginPath(); g.moveTo(-800, i * 46 + Math.sin(i) * 8); g.bezierCurveTo(200, i * 46 + 20, 700, i * 46 - 20, W + 800, i * 46 + Math.cos(i) * 8); g.stroke(); }
}
// Fondo de estudio oscuro con retícula tenue (explicadores).
function estudio(t, o = {}) {
  const gr = g.createRadialGradient(W / 2, H * .38, 50, W / 2, H * .5, H * .85); gr.addColorStop(0, o.c1 || '#1E3A5C'); gr.addColorStop(1, o.c2 || '#0B1626'); g.fillStyle = gr; g.fillRect(-800, -800, W + 1600, H + 1600);
  g.fillStyle = 'rgba(255,255,255,.05)'; for (let x = -400; x < W + 400; x += 60) for (let y = -400; y < H + 400; y += 60) g.fillRect(x, y, 3, 3);
}
// Página auténtica del documento oficial con perspectiva leve, resaltador y lupa.
function lineasDeCita(meta, texto) {
  const ws = meta.palabras; const lim = w => (w || '').replace(/[«»",.;:()]/g, ''); const obj = texto.split(/\s+/).map(lim);
  for (let i = 0; i < ws.length; i++) {
    let ok = true; for (let j = 0; j < Math.min(obj.length, 6); j++) if (lim(ws[i + j]?.t) !== obj[j]) { ok = false; break; }
    if (ok) { const sel = ws.slice(i, i + obj.length); const L = []; sel.forEach(w => { let l = L.find(q => Math.abs(q.top - w.top) < 3); if (!l) { l = { x0: w.x0, x1: w.x1, top: w.top, bottom: w.bottom }; L.push(l); } else { l.x0 = Math.min(l.x0, w.x0); l.x1 = Math.max(l.x1, w.x1); l.bottom = Math.max(l.bottom, w.bottom); } }); return L; }
  }
  return [];
}
function paginaOficial(img, meta, o) {
  // o: {cx, cy (centro en pantalla), escala (px por pt), foco {x,y} en pt, resaltes [[lineas, progreso, color]], rot, lupa}
  if (!img) return; const s = o.escala, fx = o.foco.x, fy = o.foco.y;
  g.save(); g.translate(o.cx, o.cy); g.rotate(o.rot || 0); g.translate(-fx * s, -fy * s);
  const Wp = meta.ancho_pt * s, Hp = meta.alto_pt * s;
  g.save(); g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 60; g.shadowOffsetY = 30; g.fillStyle = '#fff'; g.fillRect(0, 0, Wp, Hp); g.restore();
  g.drawImage(img, 0, 0, Wp, Hp);
  for (const [L, k, color] of (o.resaltes || [])) {
    const tot = L.reduce((a, l) => a + (l.x1 - l.x0), 0); let rest = tot * cl(k);
    g.save(); g.globalCompositeOperation = 'multiply'; g.fillStyle = color || 'rgba(242,181,68,.85)';
    for (const l of L) { const w = Math.min(rest, l.x1 - l.x0); if (w <= 0) break; rest -= w; const pad = 2.5; g.beginPath(); g.roundRect((l.x0 - pad) * s, (l.top - pad) * s, (w + pad * 2) * s, (l.bottom - l.top + pad * 2) * s, 4 * s); g.fill(); }
    g.restore();
  }
  g.restore();
  // luz de lámpara y viñeta
  const gl = g.createRadialGradient(o.cx, o.cy - 200, 100, o.cx, o.cy, Math.max(W, H) * .9); gl.addColorStop(0, 'rgba(255,230,180,.12)'); gl.addColorStop(1, 'rgba(0,0,0,.45)'); g.fillStyle = gl; g.fillRect(0, 0, W, H);
}
