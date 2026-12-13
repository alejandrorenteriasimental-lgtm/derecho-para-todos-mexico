"""Renderiza los carruseles v2 (PNG 1080×1350 + PDF). Uso: python pilotos/motor2/carruseles2.py"""
import base64, json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
RAIZ = Path(__file__).resolve().parents[2]; AQUI = Path(__file__).resolve().parent
CARR = {"despido": {"doc": "pilotos/doc_lft48", "cita": "que se le reinstale en el trabajo que desempeñaba"},
        "prima": {"doc": "pilotos/doc_lft80", "cita": "Los trabajadores tendrán derecho a una prima no menor de veinticinco por ciento"}}
sal = RAIZ / "pilotos/salida2/carruseles"; sal.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"]); pg = b.new_page(viewport={"width": 1080, "height": 1350})
    pg.on("pageerror", lambda e: print("[js-error]", e)); pg.on("console", lambda m: print("[js]", m.text) if m.type == "error" else None)
    pg.goto((AQUI / "carrusel2.html").as_uri())
    for nombre, c in CARR.items():
        d = RAIZ / c["doc"]; spec = {"imagenes": {"pagina": (d / "pagina.png").as_uri()}, "doc": json.loads((d / "pagina.json").read_text()), "cita": c["cita"]}
        pg.evaluate("s=>cargar(s)", spec); n = pg.evaluate(f"CAR['{nombre}'].length"); ims = []
        for i in range(n):
            png = base64.b64decode(pg.evaluate(f"dibujar('{nombre}',{i})").split(",", 1)[1]); f = sal / f"{nombre}_{i + 1}.png"; f.write_bytes(png); ims.append(Image.open(f).convert("RGB"))
        ims[0].save(sal / f"Carrusel_{nombre}.pdf", save_all=True, append_images=ims[1:], resolution=150)
        hoja = Image.new("RGB", (n * 360, 450)); [hoja.paste(im.resize((360, 450)), (i * 360, 0)) for i, im in enumerate(ims)]; hoja.save(sal / f"{nombre}_hoja.jpg", quality=88)
    b.close()
print("ok")
