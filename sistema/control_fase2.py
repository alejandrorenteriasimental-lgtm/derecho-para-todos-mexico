"""Control final de una pieza de la fase 2 antes de su aprobación delegada (sistema/fase2.py).

Reel: MP4 1080×1920 con audio, sin cortar la última palabra narrada y ≤ 90 s; cuadros muestreados cada 2 s sin cuadros
vacíos ni congelados (hoja de contacto en pilotos/salida2/control_f2/<ID>.jpg para la revisión visual); narración
transcrita con Whisper (sherpa-onnx) contra el texto del guion, WER ≤ 3 % con equivalencia de notación (cifras en
número o en letra); portada presente; copy de la clave sin fallas (copys_fase2.revisar); no retenida por reforma.
Carrusel: número y tamaño de tarjetas (1080×1350), cita literal presente en la página oficial (carruseles_f2.controles)
y copy sin fallas. Las citas en pantalla de los Reels se cotejan aparte con pruebas/test_citas_en_pantalla.py (lote).

Uso: python sistema/control_fase2.py <ID> ...   Costo: 0 MXN (todo local)."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fase2

RAIZ = fase2.RAIZ
SAL = RAIZ / "pilotos" / "salida2" / "control_f2"
WER_MAX = 0.03


def sondeo(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", str(mp4)],
                       capture_output=True, text=True, check=True)
    j = json.loads(r.stdout); v = next(s for s in j["streams"] if s["codec_type"] == "video")
    return {"w": v["width"], "h": v["height"], "audio": any(s["codec_type"] == "audio" for s in j["streams"]), "dur": float(j["format"]["duration"])}


def cuadros(mp4, cada=2.0, ancho=180, alto=320):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf", f"fps=1/{cada},scale={ancho}:{alto}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                       capture_output=True, check=True)
    a = np.frombuffer(r.stdout, np.uint8)
    return a.reshape(-1, alto, ancho)


def hoja(mp4, destino, cada=4.0):
    destino.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vf", f"fps=1/{cada},scale=216:384,tile=8x3", "-frames:v", "1", "-q:v", "4", str(destino)], check=True)


def _num(t):
    from num2words import num2words
    t = re.sub(r"(?<=\d)[,.](?=\d{3}\b)", "", t)
    t = re.sub(r"\b911\b", " nueve uno uno ", t)   # 02-01-2027: el número de emergencias se narra dígito por dígito
    t = re.sub(r"\d+", lambda m: " " + num2words(int(m.group()), lang="es") + " ", t)
    return re.sub(r"ientas\b", "ientos", t.replace("%", " por ciento "))


def wer_equivalente(ref, hyp):
    import voces
    return min(voces.wer(ref, hyp), voces.wer(_num(voces.normalizar(ref)), _num(hyp)))


def texto_narrado(sid):
    s = json.loads((RAIZ / "pilotos" / "salida2" / sid / "spec_resuelto.json").read_text())
    return " ".join(e.get("texto", "") for e in s["escenas"]), max((w["fin"] for w in s.get("palabras") or []), default=None)


def por_escenas(voz, sid):
    """Transcribe cada escena por separado (cortes en los límites de escena del spec_resuelto, sin margen)."""
    import tempfile, soundfile as sf, voces
    s = json.loads((RAIZ / "pilotos" / "salida2" / sid / "spec_resuelto.json").read_text())
    a, sr = sf.read(voz, dtype="float32"); textos = []
    with tempfile.TemporaryDirectory() as t:
        for i, e in enumerate(s["escenas"]):
            seg = a[int(e["ini"] * sr): int(e["fin"] * sr)]
            if len(seg) < sr // 4: continue
            f = Path(t) / f"{i}.wav"; sf.write(f, seg, sr); textos.append(voces.transcribir(f))
    return " ".join(textos)


def control_copy(clave):
    import copys_fase2
    _, fallas = copys_fase2.revisar()
    return [f"{k}: {f}" for k, fs in fallas.items() if k.startswith(clave) for f in fs]


def reel(pid):
    import voces
    sp, (mp4,), portada, meta = fase2.archivos(pid); sid = meta["id_salida"]; fallas = []; c = {"pieza": pid, "clave": meta["clave"]}
    if not mp4.exists(): return {**c, "ok": False, "fallas": ["sin MP4"]}
    s = sondeo(mp4); ref, dur_spec = texto_narrado(sid); c["duracion_s"] = round(s["dur"], 1)
    if (s["w"], s["h"]) != (1080, 1920): fallas.append(f"tamaño {s['w']}×{s['h']}")
    if not s["audio"]: fallas.append("sin audio")
    if dur_spec and s["dur"] < dur_spec + 0.3: fallas.append(f"el video ({s['dur']:.1f} s) corta la última palabra ({dur_spec:.1f} s)")
    if s["dur"] > 90.0: fallas.append(f"duración {s['dur']:.1f} s > 90 s")
    if fase2.es_ig(pid) and s["dur"] > fase2.IG_MAX_S: fallas.append(f"versión de Instagram de {s['dur']:.1f} s > {fase2.IG_MAX_S:.0f} s")
    q = cuadros(mp4); med = q.reshape(len(q), -1).mean(1); dev = q.reshape(len(q), -1).std(1)
    vacios = int(((med < 6) | (dev < 4)).sum()); dif = np.abs(np.diff(q.astype(np.int16), axis=0)).reshape(len(q) - 1, -1).mean(1)
    congelados = int((dif < 0.5).sum())
    c["cuadros"] = {"muestras": int(len(q)), "vacios": vacios, "congelados": congelados}
    if vacios: fallas.append(f"{vacios} cuadros vacíos")
    if congelados > max(2, len(q) // 6): fallas.append(f"{congelados} pares de cuadros congelados")
    hoja(mp4, SAL / f"{pid}.jpg"); c["hoja"] = str((SAL / f"{pid}.jpg").relative_to(RAIZ))
    voz = RAIZ / "pilotos" / "salida2" / sid / "voz.wav"
    hyp = voces.transcribir(voz); w = wer_equivalente(ref, hyp)
    if w > WER_MAX:   # Whisper en ventanas fijas de 28 s puede perder una frase en el corte: se mide escena por escena
        hyp2 = por_escenas(voz, sid); w2 = wer_equivalente(ref, hyp2)
        if w2 < w: hyp, w = hyp2, w2; c["wer_por_escena"] = True
    c["wer_pct"] = round(100 * w, 1)
    if w > WER_MAX: fallas.append(f"WER {100 * w:.1f} % > {100 * WER_MAX:.0f} %"); c["transcripcion"] = hyp
    if not portada: fallas.append("sin portada")
    fallas += control_copy(meta["clave"])
    import publicador
    if publicador.retenida_por_reforma(pid): fallas.append("retenida por reforma")
    return {**c, "ok": not fallas, "fallas": fallas}


def carrusel(pid):
    from PIL import Image
    sys.path.insert(0, str(RAIZ / "pilotos" / "motor2"))
    import carruseles_f2
    sp, pngs, _, meta = fase2.archivos(pid); spec = json.loads(sp.read_text()); fallas = []
    docs = {k: json.loads((RAIZ / spec[cl] / "pagina.json").read_text()) for k, cl in (("doc", "doc_dir"), ("doc2", "doc2_dir")) if spec.get(cl)}
    fallas += carruseles_f2.controles(spec, docs)
    if len(pngs) != len(spec["tarjetas"]): fallas.append(f"{len(pngs)} PNG para {len(spec['tarjetas'])} tarjetas")
    for p in pngs:
        if Image.open(p).size != (1080, 1350): fallas.append(f"{p.name}: tamaño {Image.open(p).size}")
    fallas += control_copy(meta["clave"])
    return {"pieza": pid, "clave": meta["clave"], "tarjetas": len(pngs), "ok": not fallas, "fallas": fallas}


WER_MAX_CLIP = 0.05     # el clip conserva la música de fondo del documental


def clip(pid):
    """Clip vertical de documental (F2-…-K): 1080×1920 con audio, 30–75 s, cuadros sin vacíos ni congelados (hoja de
    contacto), narración transcrita con Whisper contra el texto de sus subtítulos (los del documental aprobado en esos
    tramos), portada, copy sin fallas y documental de origen no retenido por reforma."""
    import tempfile, voces, publicador
    sp, (mp4,), portada, meta = fase2.archivos(pid); cid = meta["id_salida"]; spec = json.loads(sp.read_text()); fallas = []
    c = {"pieza": pid, "clave": meta["clave"], "documental": spec["documental"]}
    if not mp4.exists(): return {**c, "ok": False, "fallas": ["sin MP4"]}
    s = sondeo(mp4); c["duracion_s"] = round(s["dur"], 1)
    if (s["w"], s["h"]) != (1080, 1920): fallas.append(f"tamaño {s['w']}×{s['h']}")
    if not s["audio"]: fallas.append("sin audio")
    if not 30.0 <= s["dur"] <= 75.0: fallas.append(f"duración {s['dur']:.1f} s fuera de 30–75 s")
    if fase2.es_ig(pid) and s["dur"] > fase2.IG_MAX_S: fallas.append(f"versión de Instagram de {s['dur']:.1f} s > {fase2.IG_MAX_S:.0f} s")
    q = cuadros(mp4); med = q.reshape(len(q), -1).mean(1); dev = q.reshape(len(q), -1).std(1)
    vacios = int(((med < 6) | (dev < 4)).sum()); dif = np.abs(np.diff(q.astype(np.int16), axis=0)).reshape(len(q) - 1, -1).mean(1)
    congelados = int((dif < 0.5).sum()); c["cuadros"] = {"muestras": int(len(q)), "vacios": vacios, "congelados": congelados}
    if vacios: fallas.append(f"{vacios} cuadros vacíos")
    if congelados > max(2, len(q) // 4): fallas.append(f"{congelados} pares de cuadros congelados")
    hoja(mp4, SAL / f"{pid}.jpg"); c["hoja"] = str((SAL / f"{pid}.jpg").relative_to(RAIZ))
    subs = Path("/tmp/fase2_clip") / spec["documental"] / f"{cid}_subtitulos.json"
    if subs.exists():
        ref = " ".join(x[2] for x in json.loads(subs.read_text()))
        with tempfile.TemporaryDirectory() as t:
            w = Path(t) / "a.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-ac", "1", "-ar", "16000", str(w)], check=True)
            hyp = voces.transcribir(w)
        e = wer_equivalente(ref, hyp); c["wer_pct"] = round(100 * e, 1)
        if e > WER_MAX_CLIP: fallas.append(f"WER {100 * e:.1f} % > {100 * WER_MAX_CLIP:.0f} %"); c["transcripcion"] = hyp
    else: fallas.append("sin subtítulos del clip para cotejar la narración")
    if not portada: fallas.append("sin portada")
    fallas += control_copy(meta["clave"])
    if publicador.retenida_por_reforma(spec["documental"]): fallas.append("documental retenido por reforma")
    return {**c, "ok": not fallas, "fallas": fallas}


def controlar(pid):
    es_clip = pid.endswith("-K") or (fase2.es_ig(pid) and fase2.base_ig(pid).endswith("-K"))
    return carrusel(pid) if pid.endswith("-C") else clip(pid) if es_clip else reel(pid)


if __name__ == "__main__":
    for x in sys.argv[1:]:
        print(json.dumps(controlar(x if fase2.es_fase2(x) else fase2.id_de(x)), ensure_ascii=False))
