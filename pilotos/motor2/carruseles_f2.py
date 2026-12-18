"""Carruseles de la fase 2 desde JSON (pilotos/carruseles_f2/*.json) → PNG 1080×1350, PDF y hoja de contacto.
Cada JSON trae doc_dir (y doc2_dir opcional) con pagina.json/pagina.png del documento oficial y una lista de tarjetas
(portada, cifra, lista, literal, alerta, cierre). Controles: cita literal presente en la página oficial y ningún texto
desbordado (AVISOS del lienzo). Si falla un control, el carrusel no se exporta.
Uso: python pilotos/motor2/carruseles_f2.py [ID ...]   Costo: 0 MXN."""
import base64, json, re, sys, unicodedata
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
RAIZ = Path(__file__).resolve().parents[2]; AQUI = Path(__file__).resolve().parent
ENT = RAIZ / "pilotos/carruseles_f2"; SAL = RAIZ / "pilotos/salida2/carruseles_f2"
n = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip()


def texto_pagina(meta): return n(" ".join(w["t"] for w in meta["palabras"]).replace("- ", ""))


def controles(spec, docs):
    fallas = []
    if len(spec["tarjetas"]) != 6: fallas.append(f"{len(spec['tarjetas'])} tarjetas (meta: 6)")
    for t in spec["tarjetas"]:
        if t["tipo"] == "literal" and n(t["cita"]) not in texto_pagina(docs[t.get("doc", "doc")]):
            fallas.append(f"cita no encontrada en la página oficial: {t['cita'][:50]}")
    return fallas


def main(ids):
    archivos = sorted(ENT.glob("*.json")) if not ids else [ENT / f"{i}.json" for i in ids]
    rep = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"]); pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.on("pageerror", lambda e: print("[js-error]", e)); pg.goto((AQUI / "carrusel2.html").as_uri())
        for f in archivos:
            spec = json.loads(f.read_text()); docs, imgs = {}, {}
            for k, clave, im in (("doc", "doc_dir", "pagina"), ("doc2", "doc2_dir", "pagina2")):
                if spec.get(clave): d = RAIZ / spec[clave]; docs[k] = json.loads((d / "pagina.json").read_text()); imgs[im] = (d / "pagina.png").as_uri()
            fallas = controles(spec, docs)
            pg.evaluate("s=>cargar(s)", {"imagenes": imgs, "docs": docs, "doc": docs.get("doc"), "cita": ""})
            N = pg.evaluate("s=>cargarGenerico(s)", spec); sal = SAL / spec["id"]; sal.mkdir(parents=True, exist_ok=True); ims = []
            for i in range(N):
                png = base64.b64decode(pg.evaluate(f"dibujar('gen',{i})").split(",", 1)[1]); g = sal / f"{spec['id']}_{i + 1}.png"; g.write_bytes(png); ims.append(Image.open(g).convert("RGB"))
            fallas += pg.evaluate("AVISOS")
            hoja = Image.new("RGB", (N * 360, 450)); [hoja.paste(im.resize((360, 450)), (i * 360, 0)) for i, im in enumerate(ims)]; hoja.save(sal / "hoja.jpg", quality=88)
            if not fallas: ims[0].save(sal / f"{spec['id']}.pdf", save_all=True, append_images=ims[1:], resolution=150)
            rep[spec["id"]] = {"tarjetas": N, "fallas": fallas, "ok": not fallas}; print(("OK   " if not fallas else "FALLA"), spec["id"], "; ".join(fallas))
        b.close()
    return rep


if __name__ == "__main__":
    r = main(sys.argv[1:]); sys.exit(0 if all(v["ok"] for v in r.values()) else 1)
