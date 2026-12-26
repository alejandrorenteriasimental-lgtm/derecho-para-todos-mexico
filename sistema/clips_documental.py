"""Clips verticales (9:16) a partir de un documental horizontal: elige tramos completos por capítulo/escena
(30–75 s, sin cortar oraciones), los reencuadra con fondo desenfocado y título fijo arriba, y añade la etiqueta del
documental de origen. Todo con FFmpeg (gratuito). Uso:
  python sistema/clips_documental.py VIDEO.mp4 linea_tiempo.json SALIDA_DIR "Título del documental" [n=3]
linea_tiempo.json: {"escenas":[{"ini":s,"fin":s,"titulo":"…"}...]} (la que produce documental.py o el motor de pilotos)."""
import json, re, subprocess, sys
from pathlib import Path

FUENTE = str(Path(__file__).resolve().parent.parent / "fuentes/InterDisplay-Black.otf")

def tramos(escenas, n=3, minimo=30, maximo=75):
    """Agrupa escenas contiguas hasta 30–75 s; devuelve los n grupos más largos dentro del rango."""
    grupos, act = [], []
    for e in escenas:
        act.append(e); dur = act[-1]["fin"] - act[0]["ini"]
        if dur >= minimo:
            if dur > maximo and len(act) > 1: act.pop(); grupos.append(act); act = [e]
            else: grupos.append(act); act = []
    grupos = [g for g in grupos if minimo <= g[-1]["fin"] - g[0]["ini"] <= maximo]
    return sorted(grupos, key=lambda g: -(g[-1]["fin"] - g[0]["ini"]))[:n]

def esc(s):  # texto para drawtext
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")

def clip(video, ini, fin, titulo, origen, salida):
    f = (f"[0:v]split=2[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.25[bg];"
         f"[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2,"
         f"drawtext=fontfile={FUENTE}:text='{esc(titulo)}':fontcolor=white:fontsize=52:x=(w-tw)/2:y=330:box=1:boxcolor=0x0B1626@0.0,"
         f"drawtext=fontfile={FUENTE}:text='{esc(origen)}':fontcolor=0xF2B544:fontsize=38:x=(w-tw)/2:y=1500,"
         f"drawtext=fontfile={FUENTE}:text='AQUÍ DICE LA LEY':fontcolor=white:fontsize=30:x=60:y=150[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ini), "-to", str(fin), "-i", str(video), "-filter_complex", f, "-map", "[v]", "-map", "0:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", str(salida)], check=True)

def main(video, lt, sal, titulo_doc, n=3):
    escenas = json.loads(Path(lt).read_text())["escenas"]; sal = Path(sal); sal.mkdir(parents=True, exist_ok=True); out = []
    for i, g in enumerate(tramos(escenas, int(n))):
        t = g[0].get("titulo") or g[0].get("capitulo") or titulo_doc
        p = sal / f"clip_{i+1}.mp4"; clip(video, g[0]["ini"], g[-1]["fin"], t, "Documental completo en YouTube", p)
        out.append({"clip": str(p), "ini": g[0]["ini"], "fin": g[-1]["fin"], "duracion": round(g[-1]["fin"] - g[0]["ini"], 1), "titulo": t})
    (sal / "clips.json").write_text(json.dumps(out, ensure_ascii=False, indent=1)); print(json.dumps(out, ensure_ascii=False))



# ── Formato vertical v2 (26-12-2026, clips de la fase 2) ─────────────────────────────────────────────────────────────
# El v1 dejaba el cuadro 16:9 completo al centro (texto pequeño en móvil). El v2: (1) recorta el cuadro al área de
# contenido del documental (sin encabezado ni la banda de subtítulos pequeños; render_documental: MARGEN 120,
# contenido y 150–830, fuente 858, rótulo de recreación en y 118) y lo escala a 1080 de ancho (×1.12 frente al v1);
# (2) subtítulos GRANDES (74 px, ≤30 caracteres, máx. 2 líneas) sobre fondo liso «noche» abajo del cuadro, tomados del SRT del documental y re-temporizados a
# los tramos del clip; (3) título fijo arriba, «Voz generada con IA» y «Documental completo en YouTube» fuera de las
# zonas que tapan los botones de Reels/TikTok; (4) recorta silencios al inicio/fin de cada tramo (≤0.35 s antes de
# la primera palabra, ≤0.6 s después de la última) y funde el audio en cada unión (60 ms).
# Uso: python sistema/clips_documental.py f2 <documental.mp4> <documental.srt> <clips_f2/clip1.json> …  (en Actions: fase2.py producir F2-…-K)
RECORTE = (110, 100, 1700, 800)          # x, y, ancho, alto dentro del cuadro 1920×1080
Y_CUADRO = 470
SUB = {"tam": 74, "y_centro": 1190, "max_car": 30}


def leer_srt(texto):
    out = []
    for bloque in re.split(r"\n\s*\n", texto.strip()):
        ls = bloque.strip().splitlines()
        if len(ls) < 3: continue
        a, b = [sum(float(x) * m for x, m in zip(t.replace(",", ".").split(":"), (3600, 60, 1))) for t in ls[1].split(" --> ")]
        out.append((a, b, " ".join(ls[2:]).strip()))
    return out


def partir(a, b, t, max_car=SUB["max_car"]):
    """Parte un subtítulo largo en piezas de ≤max_car caracteres (por palabras; tiempo proporcional a los caracteres)."""
    ps = t.split(); grupos, act = [], []
    for p in ps:
        if act and len(" ".join(act + [p])) > max_car: grupos.append(act); act = []
        act.append(p)
    if act: grupos.append(act)
    if len(grupos) > 1 and len(" ".join(grupos[-1])) < 8:          # sin colas de una palabra
        cola = grupos.pop(); grupos[-1] += cola
    tot = sum(len(" ".join(g)) for g in grupos) or 1; out, t0 = [], a
    for g in grupos:
        s = " ".join(g); t1 = t0 + (b - a) * len(s) / tot; out.append((t0, t1, s)); t0 = t1
    return out


def ajustar_tramos(tramos, subs, antes=0.35, despues=0.6):
    """Recorta el silencio de cada tramo alrededor de la narración (nunca lo alarga)."""
    out = []
    for a, b in tramos:
        dentro = [s for s in subs if s[0] >= a - 0.01 and s[1] <= b + 0.3]
        if not dentro: out.append((a, b)); continue
        out.append((max(a, dentro[0][0] - antes), min(b, dentro[-1][1] + despues)))
    return out


def subtitulos_clip(tramos, subs):
    """Subtítulos del clip: los del documental dentro de cada tramo, desplazados al tiempo del clip y partidos."""
    out, base = [], 0.0
    for a, b in tramos:
        for s0, s1, t in subs:
            if s1 <= a or s0 >= b: continue
            for x0, x1, x in partir(max(s0, a), min(s1, b), t):
                out.append((base + x0 - a, base + x1 - a, x))
        base += b - a
    return out, base


def _t_ass(s):
    s = max(0.0, s); h = int(s // 3600); m = int(s % 3600 // 60); return f"{h}:{m:02d}:{s % 60:05.2f}"


def ass(subs, ruta):
    cab = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
           "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
           "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           f"Style: S,Inter Display ExtraBold,{SUB['tam']},&H00E6F1F6,&H00E6F1F6,&H00261609,&H64261609,0,0,0,0,100,100,0,0,1,5,0,5,80,80,0,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ev = [f"Dialogue: 0,{_t_ass(a)},{_t_ass(b)},S,,0,0,0,,{{\\pos(540,{SUB['y_centro']})}}{t.replace(chr(10), ' ')}" for a, b, t in subs]
    Path(ruta).write_text(cab + "\n".join(ev) + "\n", encoding="utf-8")


def capa(titulo, ruta):
    """Capa fija 1080×1920 (PNG con transparencia): marca, título, marco del cuadro y leyendas."""
    from PIL import Image, ImageDraw, ImageFont
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import marca
    C = marca.C; R = Path(__file__).resolve().parent.parent / "fuentes"
    F = lambda n, s: ImageFont.truetype(str(R / n), s)
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((80, 150), "AQUÍ DICE LA LEY", font=F("Inter-Bold.otf", 34), fill=C["papel"])
    d.rectangle([80, 200, 160, 206], fill=C["cempasuchil"])
    tam = 72
    while True:
        f = F("InterDisplay-Black.otf", tam); ls, act = [], ""
        for p in titulo.split():
            x = (act + " " + p).strip()
            if f.getlength(x) <= 920: act = x
            else: ls.append(act); act = p
        ls.append(act)
        if len(ls) <= 2 or tam <= 54: break
        tam -= 4
    y = 250 if len(ls) == 2 else 290
    for l in ls:
        d.text((80, y), l, font=f, fill=C["papel"]); y += int(tam * 1.12)
    alto = round(RECORTE[3] * 1080 / RECORTE[2])
    d.rectangle([0, Y_CUADRO - 4, 1080, Y_CUADRO - 1], fill=C["cempasuchil"])
    d.rectangle([0, Y_CUADRO + alto, 1080, Y_CUADRO + alto + 3], fill=C["cempasuchil"])
    fl = F("Inter-Medium.otf", 28); t = "Voz generada con IA"
    d.text((1080 - 80 - fl.getlength(t), Y_CUADRO + alto + 18), t, font=fl, fill=C["bruma"])
    fy = F("Inter-Bold.otf", 40); t = "Documental completo en YouTube"
    d.text(((1080 - fy.getlength(t)) / 2, 1400), t, font=fy, fill=C["cempasuchil"])
    im.save(ruta)
    return alto


def clip_v2(video, tramos, subs, titulo, salida, tmp):
    tmp = Path(tmp); tmp.mkdir(parents=True, exist_ok=True)
    tr = ajustar_tramos(tramos, subs); sc, dur = subtitulos_clip(tr, subs)
    ass(sc, tmp / "subs.ass"); alto = capa(titulo, tmp / "capa.png")
    x, y, w, h = RECORTE; partes = []; entradas = []
    for i, (a, b) in enumerate(tr):          # búsqueda en la entrada (-ss/-t por tramo): no decodifica el documental completo
        entradas += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(video)]
        partes.append(f"[{i}:v]setpts=PTS-STARTPTS[v{i}];"
                      f"[{i}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.06,afade=t=out:st={max(0, b - a - 0.06):.3f}:d=0.06[a{i}];")
    n = len(tr); une = "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cv][ca];"
    fuentes = str(Path(__file__).resolve().parent.parent / "fuentes")
    f = ("".join(partes) + une +
         f"color=c=0x0B1626:s=1080x1920:r=30[bg];"
         f"[cv]crop={w}:{h}:{x}:{y},scale=1080:{alto}[fg];[bg][fg]overlay=0:{Y_CUADRO}:shortest=1[m];[m][{n}:v]overlay=0:0:shortest=1[m2];"
         f"[m2]ass={tmp / 'subs.ass'}:fontsdir={fuentes}[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *entradas, "-loop", "1", "-i", str(tmp / "capa.png"), "-filter_complex", f,
                    "-map", "[v]", "-map", "[ca]", "-t", f"{dur:.3f}", "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", str(salida)], check=True)
    return {"tramos": [[round(a, 2), round(b, 2)] for a, b in tr], "duracion": round(dur, 1), "subtitulos": len(sc)}


def principal_f2(video, srt, *specs):
    """Vista previa local: arma el clip de cada spec (documentales/<D>/clips_f2/clip<n>.json) junto a su spec."""
    subs = leer_srt(Path(srt).read_text(encoding="utf-8")); out = []
    for sp in specs:
        c = json.loads(Path(sp).read_text()); p = Path(sp).parent / f"{c['documental']}_clip{c['n']}.mp4"
        r = clip_v2(video, c["tramos"], subs, c["titulo"], p, Path("/tmp/fase2_clip") / c["documental"] / f"_tmp{c['n']}")
        out.append({"n": c["n"], "fecha": c["fecha"], "clip": p.name, **r}); print(json.dumps(out[-1], ensure_ascii=False), flush=True)
    return out

if __name__ == "__main__":
    if sys.argv[1:2] == ["f2"]: principal_f2(*sys.argv[2:])
    else: main(*sys.argv[1:])
