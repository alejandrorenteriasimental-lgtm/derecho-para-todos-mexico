"""Motor v2: produce un video (Reel 1080x1920 o documental 1920x1080) a partir de una especificación JSON.
Narración local (voz configurable, diccionario de pronunciación) → tiempos por oración y palabra → render cuadro a
cuadro de escena2.html en Chromium (Playwright; canvas → JPEG) → música y efectos propios sincronizados → mezcla con
compresión lateral (la música baja cuando habla la voz) y sonoridad −14 LUFS → MP4.
Uso: python pilotos/motor2/producir2.py pilotos/specs2/A_caso.json   Costo: 0 MXN (todo local)."""
import base64, json, re, subprocess, sys, time
from pathlib import Path
import numpy as np
import soundfile as sf

RAIZ = Path(__file__).resolve().parents[2]
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "sistema")); sys.path.insert(0, str(AQUI))
import voces, sonido2  # noqa: E402

FPS = 30
LEX = json.loads((AQUI / "pronunciacion.json").read_text())


def lexico(s):
    for k, v in {**LEX["siglas"], **LEX["texto"]}.items():
        s = re.sub(r"(?<![\wÁÉÍÓÚáéíóúñÑ])" + re.escape(k) + r"(?![\wÁÉÍÓÚáéíóúñÑ])", v, s)
    return s


def inverso(s):
    for k, v in LEX["siglas"].items():
        s = s.replace(v, k)
    return s


def sintetizar_prosodia(texto, voz, pausa):
    """Dirección de voz por oración (Kokoro no admite SSML): preguntas un poco más lentas y con más pausa; oraciones
    con datos (artículos, cifras, plazos) más lentas para que se entiendan; microfundidos para evitar chasquidos;
    pausa breve tras «:»."""
    piezas, tiempos, t, sr0 = [], [], 0.0, 24000
    for f in voces.frases(texto):
        v = dict(voz); base = voz.get("velocidad", 1.0)
        if f.endswith("?"): v["velocidad"] = base * .95
        elif re.search(r"\d|artículo|meses|días|por ciento|pesos|años|horas", f, re.I): v["velocidad"] = base * .96
        a, sr = voces.sintetizar_frase(f, v); sr0 = sr
        idx = np.where(np.abs(a) > .006)[0]
        if len(idx): a = a[max(0, idx[0] - int(.03 * sr)): idx[-1] + int(.09 * sr)]
        n = min(len(a) // 4, int(.012 * sr)); a = a.copy()
        if n: a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
        pz = pausa * (1.45 if f.endswith("?") else 1.0) + (.08 if ":" in f else 0)
        tiempos.append((f, round(t, 3), round(t + len(a) / sr, 3)))
        piezas += [a.astype(np.float32), np.zeros(int(pz * sr), np.float32)]; t += len(a) / sr + pz
    return np.concatenate(piezas), sr0, tiempos


# Posproducción de voz v3: limpieza de graves, menos «caja», presencia y aire suaves, de-esser, compresión ligera y una
# sala muy discreta (quita la sequedad artificial), sonoridad −16 LUFS.
CADENA_V3 = ("highpass=f=80,equalizer=f=320:t=q:w=1.1:g=-2.5,equalizer=f=3200:t=q:w=1.4:g=2,highshelf=f=9500:g=1.5,"
             "deesser=i=0.4,acompressor=threshold=0.1:ratio=2.2:attack=6:release=140:makeup=1.25,"
             "aecho=0.9:0.55:18|31:0.07|0.05,alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=8,aresample=48000")


def voz_config(spec):
    if spec.get("voz"): return spec["voz"]
    return json.loads((AQUI / "voz.json").read_text())["voz"]


def narrar(spec, tmp):
    voz = voz_config(spec); vel = spec.get("velocidad")
    if vel: voz = {**voz, "velocidad": vel}
    t = .5; sr0 = 24000; pistas = [np.zeros(int(.5 * sr0), np.float32)]; palabras = []; nf = 0
    if voz.get("motor") == "kokoro" and voz.get("modelo"):
        from kokoro_onnx import Kokoro
        voces._cache["k"] = Kokoro(str(RAIZ / voz["modelo"]), str(RAIZ / "models/voices-v1.0.bin"))
    for e in spec["escenas"]:
        pausa = e.get("pausa", spec.get("pausa", .45))
        if not e.get("texto"):
            e["ini"], e["fin"] = round(t, 3), round(t + e.get("dur", 2.5), 3); e["marcas"] = [0]
            pistas.append(np.zeros(int(e.get("dur", 2.5) * sr0), np.float32)); t += e.get("dur", 2.5); continue
        audio, sr, ors = sintetizar_prosodia(lexico(e["texto"]), voz, e.get("pausa_oracion", .32)); sr0 = sr
        idx = np.where(np.abs(audio) > .006)[0]
        if len(idx): audio = audio[: idx[-1] + int(.08 * sr)]
        dur = len(audio) / sr; extra = e.get("extra", 0)
        e["ini"], e["fin"] = round(t, 3), round(t + dur + pausa + extra, 3)
        e["marcas"] = [round(a, 3) for _, a, _ in ors] + [round(dur, 3)]
        for o, a, b in ors:
            ws = inverso(o).split(); tot = sum(len(w) + 1 for w in ws) or 1; acc = 0
            for w in ws:
                ini = t + a + (b - a) * acc / tot; acc += len(w) + 1
                palabras.append({"t": re.sub(r"[«»\"]", "", w), "ini": round(ini, 3), "fin": round(t + a + (b - a) * acc / tot, 3), "frase": nf})
            nf += 1
        pistas += [audio, np.zeros(int((pausa + extra) * sr), np.float32)]
        t += dur + pausa + extra
    spec["escenas"][-1]["fin"] = round(t + spec.get("cola", 1.0), 3)
    spec["duracion"] = spec["escenas"][-1]["fin"]; spec["palabras"] = palabras
    crudo = tmp / "voz_cruda.wav"; sf.write(crudo, np.concatenate(pistas), sr0)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(crudo), "-af", CADENA_V3, "-ac", "1", str(tmp / "voz.wav")], check=True)
    return spec


def t_frase(spec, e, frase):
    norm = lambda w: re.sub(r"[^a-z0-9ñ]", "", w.lower().translate(str.maketrans("áéíóúü", "aeiouu")))
    ws = [w for w in spec["palabras"] if e["ini"] - .01 <= w["ini"] < e["fin"]]; obj = [norm(x) for x in frase.split()]
    for i in range(len(ws)):
        if all(i + j < len(ws) and norm(ws[i + j]["t"]) == o for j, o in enumerate(obj)): return ws[i]["ini"]
    return None


SFX_ESCENA = {  # efectos por tipo de escena: (instante local o frase, tipo, ganancia)
    "a_gancho": [(.2, "maquina", 1), (.35, "maquina", 1), (.5, "maquina", 1), (.65, "maquina", 1), ("le dicen", "papel", 1)],
    "a_pregunta": [(.1, "latido", 1), (.9, "latido", .8), (.15, "pop", 1)],
    "a_caminos": [("dos caminos", "pop", 1), ("que la reinstalen", "pop", 1), ("tres meses", "pop", 1)],
    "a_vencidos": [(1.3, "sello", 1), ("salarios vencidos", "subida", .8)],
    "a_resumen": [(.4, "palomita", 1), (1.3, "palomita", 1), (2.2, "palomita", 1)],
    "b_puerta": [(.3, "golpe_puerta", 1), (.45, "golpe_puerta", .9), (.75, "golpe_puerta", 1), (1.2, "golpe_puerta", 1), (1.35, "golpe_puerta", .8), (1.65, "golpe_puerta", 1)],
    "b_doc": [(.1, "papel", 1)],
    "b_juez": [(.4, "pop", 1), (1.0, "pop", 1), ("puede expedir", "sello", 1)],
    "b_orden": [("el lugar", "palomita", 1), ("las personas", "palomita", 1), ("los objetos", "palomita", 1), ("la diligencia", "sello", .8)],
    "b_flagrancia": [(.1, "pop", 1)],
    "c_gancho": [(.2, "pop", 1)],
    "c_si": [(.05, "pop", 1.2)],
    "c_calculo": [(.5, "tic", 1), ("veinticinco por ciento", "pop", 1), ("mil pesos", "caja", 1)],
    "c_minimo": [(1.0, "pop", 1)],
    "c_recibo": [(1.0, "palomita", 1), (1.8, "palomita", 1)],
    "d_tv": [(0, "tv", 1)],
    "d_reloj": [("una escenificación", "sello", 1)],
    "d_doc": [(.1, "papel", 1)],
    "d_consulado": [("el primer contacto", "subida", .7)],
    "cierre": [(.05, "barrido", .6)],
}


def eventos(spec):
    ev = []
    for i, e in enumerate(spec["escenas"]):
        if i: ev.append((e["ini"] - .22, "barrido", .7))
        for cuando, tipo, gan in SFX_ESCENA.get(e["tipo"], []) + [tuple(x) for x in e.get("sfx", [])]:
            t = e["ini"] + cuando if isinstance(cuando, (int, float)) else t_frase(spec, e, cuando)
            if t is not None: ev.append((t, tipo, gan))
    return ev


def render(spec, salida):
    from playwright.sync_api import sync_playwright
    n = int(spec["duracion"] * FPS); ancho, alto = spec.get("ancho", 1080), spec.get("alto", 1920)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", str(salida)], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--disable-web-security", "--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": ancho, "height": alto})
        pg.on("console", lambda m: print("[js]", m.text) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: print("[js-error]", e))
        pg.goto((AQUI / "escena2.html").as_uri())
        pg.evaluate("s=>cargar(s)", spec)
        for f in range(n):
            d = pg.evaluate(f"(()=>{{render({f / FPS});return cv.toDataURL('image/jpeg',.9)}})()")
            ff.stdin.write(base64.b64decode(d.split(",", 1)[1]))
        b.close()
    ff.stdin.close(); ff.wait()


def cuadro(spec_resuelto, t, salida):
    """Un cuadro suelto (para revisión visual rápida)."""
    from playwright.sync_api import sync_playwright
    spec = json.loads(Path(spec_resuelto).read_text())
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"]); pg = b.new_page(viewport={"width": spec.get("ancho", 1080), "height": spec.get("alto", 1920)})
        pg.on("pageerror", lambda e: print("[js-error]", e)); pg.goto((AQUI / "escena2.html").as_uri()); pg.evaluate("s=>cargar(s)", spec)
        for i, tt in enumerate(t):
            d = pg.evaluate(f"(()=>{{render({tt});return cv.toDataURL('image/jpeg',.85)}})()"); Path(f"{salida}_{i}.jpg").write_bytes(base64.b64decode(d.split(",", 1)[1]))
        b.close()


def preparar(spec):
    for clave, img in (("doc_dir", "pagina"), ("doc2_dir", "pagina2")):
        if spec.get(clave):
            d = RAIZ / spec[clave]; spec.setdefault("imagenes", {})[img] = (d / "pagina.png").as_uri()
            spec["doc" if img == "pagina" else "doc2"] = json.loads((d / "pagina.json").read_text())
    return spec


def main(ruta, solo_audio=False, narracion=None):
    t0 = time.time(); spec = preparar(json.loads(Path(ruta).read_text()))
    import os
    if os.environ.get("VOZ"): spec["voz"] = json.loads(os.environ["VOZ"])
    sal = RAIZ / "pilotos/salida2" / spec["id"]; sal.mkdir(parents=True, exist_ok=True)
    if narracion:   # narración ya producida (p. ej. en GitHub Actions con una voz que requiere Hugging Face)
        previo = json.loads((Path(narracion) / "spec_resuelto.json").read_text())
        for k in ("escenas", "duracion", "palabras", "voz"): spec[k] = previo.get(k, spec.get(k))
        for e in spec["escenas"]: e.pop("_T", None)
        import shutil; shutil.copy(Path(narracion) / "voz.wav", sal / "voz.wav")
        for tipo, dur in (spec.get("silenciar") or {}).items():   # escena sin voz (p. ej. cierre solo visual)
            e = next(e for e in spec["escenas"] if e["tipo"] == tipo); a, sr = sf.read(sal / "voz.wav", dtype="float32")
            i, j = int(e["ini"] * sr), int(e["fin"] * sr); a = np.concatenate([a[:i], np.zeros(int(dur * sr), np.float32), a[j:]])
            delta = dur - (e["fin"] - e["ini"]); spec["palabras"] = [w for w in spec["palabras"] if not (e["ini"] <= w["ini"] < e["fin"])]
            for w in spec["palabras"]:
                if w["ini"] >= e["fin"]: w["ini"] += delta; w["fin"] += delta
            e["fin"] = e["ini"] + dur; e["marcas"] = [0]
            for e2 in spec["escenas"][spec["escenas"].index(e) + 1:]: e2["ini"] += delta; e2["fin"] += delta
            spec["duracion"] = spec["escenas"][-1]["fin"]; sf.write(sal / "voz.wav", a, sr)
            shutil.copy(sal / "voz.wav", sal / "voz_sin_atempo.wav")
        x = float(spec.get("atempo", 1.0))
        if x != 1.0:   # acelera la narración sin cambiar el tono y reescala todos los tiempos
            fuente_voz = sal / "voz_sin_atempo.wav" if (sal / "voz_sin_atempo.wav").exists() else Path(narracion) / "voz.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(fuente_voz), "-filter:a", f"atempo={x}", str(sal / "voz.wav")], check=True)
            for e in spec["escenas"]:
                e["ini"], e["fin"] = round(e["ini"] / x, 3), round(e["fin"] / x, 3); e["marcas"] = [round(m / x, 3) for m in e.get("marcas", [])]
            for w in spec["palabras"]: w["ini"], w["fin"] = round(w["ini"] / x, 3), round(w["fin"] / x, 3)
            spec["duracion"] = round(spec["duracion"] / x, 3)
    else:
        spec = narrar(spec, sal)
    t1 = time.time()
    m = sonido2.musica(spec["duracion"], spec["escenas"], spec.get("musica", "menor")); sf.write(sal / "musica.wav", m, sonido2.SR)
    sf.write(sal / "sfx.wav", sonido2.efectos(spec["duracion"], eventos(spec)), sonido2.SR)
    (sal / "spec_resuelto.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    if solo_audio: print("audio listo", spec["duracion"]); return
    render(spec, sal / "video.mp4"); t2 = time.time()
    final = sal / f"{spec['id']}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(sal / "video.mp4"), "-i", str(sal / "voz.wav"), "-i", str(sal / "musica.wav"), "-i", str(sal / "sfx.wav"),
                    "-filter_complex",
                    "[1:a]aresample=48000,asplit=2[v1][v2];[2:a]volume=%s[m0];[m0][v2]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[m];"
                    "[3:a]volume=0.85[s];[v1][m][s]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" % spec.get("vol_musica", .55),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)], check=True)
    (sal / "video.mp4").unlink(); t3 = time.time()
    rep = {"id": spec["id"], "estilo": spec.get("estilo"), "duracion_s": spec["duracion"], "cuadros": int(spec["duracion"] * FPS), "voz": voz_config(spec),
           "seg_voz": round(t1 - t0, 1), "seg_render": round(t2 - t1, 1), "seg_mezcla": round(t3 - t2, 1), "seg_total": round(t3 - t0, 1),
           "cuadros_por_seg": round(spec["duracion"] * FPS / max(.1, t2 - t1), 2)}
    (sal / "rendimiento.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1)); print(json.dumps(rep, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1] == "cuadro": cuadro(sys.argv[2], [float(x) for x in sys.argv[4:]], sys.argv[3])
    else:
        nar = sys.argv[sys.argv.index("--narracion") + 1] if "--narracion" in sys.argv else None
        main(sys.argv[1], "--audio" in sys.argv, nar)
