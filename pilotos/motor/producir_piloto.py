"""Produce un piloto de video (estilos A, B, C o D) a partir de una especificación JSON.
Narración Kokoro local → tiempos por oración y palabra → render cuadro a cuadro de escena.html con Chromium
(Playwright) → mezcla de voz, música propia y efectos sintetizados → MP4 1080x1920 (o el tamaño del spec).
Todo es local y gratuito. Uso: python pilotos/motor/producir_piloto.py pilotos/specs/P1.json"""
import json, re, subprocess, sys, time, wave
from pathlib import Path
import numpy as np
import soundfile as sf

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "sistema"))
import voces, musica  # noqa: E402

FPS = 30
PAUSA = 0.35
SR = 48000


def narrar(spec, tmp):
    voz = spec.get("voz") or json.loads((RAIZ / "sistema/config_voz.json").read_text())["voz"]
    t, pistas, palabras, nfrase = 0.4, [np.zeros(int(0.4 * 24000), np.float32)], [], 0
    sr0 = 24000
    for e in spec["escenas"]:
        audio, sr, ors = voces.sintetizar(e["texto"], voz, pausa=0.3, con_tiempos=True); sr0 = sr
        idx = np.where(np.abs(audio) > 0.006)[0]
        if len(idx): audio = audio[: idx[-1] + int(0.06 * sr)]
        dur = len(audio) / sr
        e["ini"], e["fin"] = round(t, 3), round(t + dur + PAUSA, 3)
        e["marcas"] = [round(a, 3) for _, a, _ in ors] + [round(dur, 3)]
        for o, a, b in ors:            # palabras: reparto proporcional a la longitud dentro de cada oración
            ws = o.split(); tot = sum(len(w) + 1 for w in ws); acc = 0
            for w in ws:
                ini = t + a + (b - a) * acc / tot; acc += len(w) + 1
                palabras.append({"t": re.sub(r"[«»\"]", "", w), "ini": round(ini, 3), "fin": round(t + a + (b - a) * acc / tot, 3), "frase": nfrase})
            nfrase += 1
        pistas += [audio, np.zeros(int(PAUSA * sr), np.float32)]
        t += dur + PAUSA
    spec["escenas"][-1]["fin"] = round(t + 0.6, 3)
    spec["duracion"] = round(t + 0.6, 3); spec["palabras"] = palabras
    crudo = tmp / "voz_cruda.wav"; sf.write(crudo, np.concatenate(pistas), sr0)
    voces.postproceso(crudo, tmp / "voz.wav")
    return spec


def efectos(spec, tmp):
    """Diseño sonoro sintetizado (propio, sin licencias): barrido al cambiar de escena y «pop» en cada aparición."""
    n = int(spec["duracion"] * SR) + SR; pista = np.zeros(n, np.float32); rng = np.random.default_rng(3)
    def poner(x, t):
        i = int(t * SR); j = min(n, i + len(x)); pista[i:j] += x[: j - i]
    ruido = rng.standard_normal(int(0.45 * SR)).astype(np.float32)
    env = np.sin(np.linspace(0, np.pi, len(ruido))) ** 2
    # barrido: ruido filtrado con pendiente (aprox. con media móvil variable)
    k = np.cumsum(ruido); m = np.zeros(len(ruido), np.float32); m[8:] = (k[8:] - k[:-8]) / 8; sweep = m * env * 0.25
    tt = np.arange(int(0.09 * SR)) / SR
    pop = (np.sin(2 * np.pi * (900 - 5000 * tt) * tt) * np.exp(-tt * 45)).astype(np.float32) * 0.22
    for i, e in enumerate(spec["escenas"]):
        if i: poner(sweep, max(0, e["ini"] - 0.18))
        for m in e["marcas"][1:-1]: poner(pop, e["ini"] + m)
    sf.write(tmp / "sfx.wav", pista, SR)


def render(spec, salida, ancho=1080, alto=1920):
    from playwright.sync_api import sync_playwright
    n = int(spec["duracion"] * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(salida)], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": ancho, "height": alto})
        pg.goto((RAIZ / "pilotos/motor/escena.html").as_uri())
        info = pg.evaluate("s=>cargar(s)", spec)
        lienzo = pg.locator("#c")
        for f in range(n):
            pg.evaluate(f"render({f / FPS})")
            ff.stdin.write(lienzo.screenshot(type="jpeg", quality=92))
        b.close()
    ff.stdin.close(); ff.wait()
    return info


def main(ruta):
    t0 = time.time(); spec = json.loads(Path(ruta).read_text())
    sal = RAIZ / "pilotos/salida" / spec["id"]; sal.mkdir(parents=True, exist_ok=True); tmp = sal
    for clave, img in (("doc_dir", "pagina"), ("doc2_dir", "pagina2")):
        if spec.get(clave):
            d = RAIZ / spec[clave]; spec.setdefault("imagenes", {})[img] = (d / "pagina.png").as_uri()
            spec["doc" if img == "pagina" else "doc2"] = json.loads((d / "pagina.json").read_text())
    spec = narrar(spec, tmp); t1 = time.time()
    efectos(spec, tmp); musica.pad(spec["duracion"] + 1, semilla=spec.get("semilla", 7), salida=str(tmp / "musica.wav"))
    info = render(spec, tmp / "video.mp4", spec.get("ancho", 1080), spec.get("alto", 1920)); t2 = time.time()
    final = sal / f"{spec['id']}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp / "video.mp4"), "-i", str(tmp / "voz.wav"), "-i", str(tmp / "musica.wav"), "-i", str(tmp / "sfx.wav"),
                    "-filter_complex", "[2:a]volume=0.13[m];[3:a]volume=0.9[s];[1:a][m][s]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", str(final)], check=True)
    (tmp / "video.mp4").unlink()
    t3 = time.time()
    rep = {"id": spec["id"], "estilo": spec["estilo"], "duracion_s": spec["duracion"], "cuadros": int(spec["duracion"] * FPS),
           "seg_voz": round(t1 - t0, 1), "seg_render": round(t2 - t1, 1), "seg_mezcla": round(t3 - t2, 1), "seg_total": round(t3 - t0, 1),
           "cuadros_por_seg": round(spec["duracion"] * FPS / max(0.1, t2 - t1), 2), "lineas_cita": info}
    (sal / "spec_resuelto.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    (sal / "rendimiento.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    print(json.dumps(rep, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
