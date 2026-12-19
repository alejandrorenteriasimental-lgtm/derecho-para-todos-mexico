"""Portadas de la fase 2 desde datos (pilotos/portadas_f2/*.json) → JPG 1080×1920 por pieza, hoja de contacto,
simulación de cuadrícula y control. Una portada vertical por Reel: cover_url de Instagram, miniatura de Facebook y
primer cuadro sugerido en TikTok. Controles (plan de producción, control 4): título dentro de la zona segura del
recorte 3:4 (y 300–1560, x 30–1050), tamaño ≥ 100 px, título de 7 palabras o menos, ningún subtítulo desbordado y
diferenciación entre portadas del lote (huella perceptual, distancia ≥ 12). Si una portada falla, no se exporta.
Uso: python pilotos/motor2/portadas_f2.py [archivo.json ...]   Costo: 0 MXN."""
import base64, io, json, sys
from pathlib import Path
import imagehash
from PIL import Image
from playwright.sync_api import sync_playwright
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]
ENT = RAIZ / "pilotos/portadas_f2"; SAL = RAIZ / "pilotos/salida2/portadas_f2"
DIST_MIN = 12


def controles(cajas, avisos):
    f = []
    if any(c["x0"] < 30 or c["x1"] > 1050 or c["y0"] < 300 or c["y1"] > 1560 for c in cajas): f.append("título fuera de la zona segura")
    if any(c["size"] < 100 for c in cajas): f.append("título pequeño para verse en la cuadrícula")
    if sum(c["palabras"] for c in cajas) > 7: f.append("título largo (más de 7 palabras)")
    return f + avisos


def huella(im): return imagehash.phash(im.resize((270, 480)))


def generar(archivos):
    rep, ims = {}, {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"]); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.on("pageerror", lambda e: print("[js-error]", e)); pg.goto((AQUI / "portadas.html").as_uri()); pg.evaluate("cargar()")
        for a in archivos:
            for pid, s in json.loads(Path(a).read_text())["portadas"].items():
                d = pg.evaluate("s => dibujarF2(s)", s)
                ims[pid] = Image.open(io.BytesIO(base64.b64decode(d.split(",", 1)[1]))).convert("RGB")
                rep[pid] = {"clave": s["clave"], "fallas": controles(pg.evaluate("CAJAS"), pg.evaluate("AVISOS"))}
        b.close()
    hs = {k: huella(im) for k, im in ims.items()}; ks = list(hs)
    for i, a in enumerate(ks):
        for b_ in ks[i + 1:]:
            if hs[a] - hs[b_] < DIST_MIN: rep[a]["fallas"].append(f"muy parecida a {b_} (distancia {hs[a] - hs[b_]})")
    return rep, ims


def main(args):
    archivos = [Path(x) for x in args] or sorted(ENT.glob("*.json")); SAL.mkdir(parents=True, exist_ok=True)
    rep, ims = generar(archivos)
    for k, im in ims.items():
        if not rep[k]["fallas"]: im.save(SAL / f"{k}.jpg", quality=90); rep[k]["archivo"] = f"pilotos/salida2/portadas_f2/{k}.jpg"
    ok = [k for k in ims if not rep[k]["fallas"]]
    if ok:   # hoja de contacto y cuadrícula 3:4 de Instagram (lo más reciente arriba)
        cols, w, h = 6, 180, 320; L = Image.new("RGB", (cols * w, ((len(ok) + cols - 1) // cols) * h), "white")
        for i, k in enumerate(ok): L.paste(ims[k].resize((w, h)), ((i % cols) * w, (i // cols) * h))
        L.save(SAL / "hoja_portadas_f2.jpg", quality=85)
        rec = [ims[k].crop((0, 240, 1080, 1680)).resize((360, 480)) for k in ok[::-1][:12]]
        G = Image.new("RGB", (3 * 360 + 8, 4 * 484), "white")
        for i, im in enumerate(rec): G.paste(im, ((i % 3) * 364, (i // 3) * 484))
        G.save(SAL / "cuadricula_ig_f2.jpg", quality=85)
    (SAL / "control_portadas_f2.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    malas = {k: v["fallas"] for k, v in rep.items() if v["fallas"]}
    print(f"{len(ok)} portadas exportadas de {len(ims)}; fallas: {malas or 'ninguna'}")
    return 1 if malas else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
