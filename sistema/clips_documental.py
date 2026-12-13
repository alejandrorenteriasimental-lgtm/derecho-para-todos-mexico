"""Clips verticales (9:16) a partir de un documental horizontal: elige tramos completos por capítulo/escena
(30–75 s, sin cortar oraciones), los reencuadra con fondo desenfocado y título fijo arriba, y añade la etiqueta del
documental de origen. Todo con FFmpeg (gratuito). Uso:
  python sistema/clips_documental.py VIDEO.mp4 linea_tiempo.json SALIDA_DIR "Título del documental" [n=3]
linea_tiempo.json: {"escenas":[{"ini":s,"fin":s,"titulo":"…"}...]} (la que produce documental.py o el motor de pilotos)."""
import json, subprocess, sys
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

if __name__ == "__main__":
    main(*sys.argv[1:])
