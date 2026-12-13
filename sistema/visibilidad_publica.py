"""Comprueba, SIN sesión iniciada, si el público puede ver publicaciones de la Página y de las otras redes.
Abre cada URL con un navegador limpio (sin cookies), guarda captura y un resumen del texto visible.
Solo lectura: no inicia sesión, no publica, no interactúa. Uso: python sistema/visibilidad_publica.py URL [URL...]"""
import json, os, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

SAL = Path("registro/visibilidad"); SAL.mkdir(parents=True, exist_ok=True)
marca = time.strftime("%Y-%m-%dT%H%M")
res = []
with sync_playwright() as p:
    nav = p.chromium.launch()
    for i, url in enumerate(sys.argv[1:] or os.environ.get("URLS", "").split()):
        ctx = nav.new_context(locale="es-MX", viewport={"width": 1280, "height": 900},
                              user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36")
        pg = ctx.new_page()
        try:
            r = pg.goto(url, wait_until="domcontentloaded", timeout=45000); pg.wait_for_timeout(6000)
            texto = pg.inner_text("body")[:1500]
            cap = SAL / f"{marca}_{i}.png"; pg.screenshot(path=str(cap))
            res.append({"url": url, "http": r.status if r else None, "final": pg.url, "titulo": pg.title(), "texto": texto, "captura": str(cap)})
        except Exception as e:
            res.append({"url": url, "error": str(e)[:300]})
        ctx.close()
    nav.close()
(SAL / f"{marca}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
for r in res: print(r.get("url"), "|", r.get("titulo"), "|", (r.get("texto") or r.get("error", ""))[:300].replace("\n", " "))
