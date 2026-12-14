"""Portadas v1 (13-12-2026): 10 Instagram, 10 TikTok, 5 miniaturas de YouTube y simulaciones de perfil.
Uso: python pilotos/motor2/portadas.py  → pilotos/salida2/portadas/"""
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]; SAL = RAIZ / "pilotos/salida2/portadas"; SAL.mkdir(parents=True, exist_ok=True)
TEMAS = ["despido", "cateo", "prima", "renuncia", "aguinaldo", "garantia", "deudas", "horas", "deposito", "herencia"]
YT = ["cassez", "jornada", "divorcio", "pension", "deposito"]
F = lambda s, w="Bold": ImageFont.truetype(str(RAIZ / f"fuentes/Inter-{w}.otf"), s)
def guardar(durl, f): f.write_bytes(base64.b64decode(durl.split(",", 1)[1])); return Image.open(f).convert("RGB")
with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"]); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.on("pageerror", lambda e: print("[js-error]", e)); pg.goto((AQUI / "portadas.html").as_uri()); pg.evaluate("cargar()")
    ig, tt, yt, cajas = [], [], [], {}
    for i, t in enumerate(TEMAS):
        ig.append(guardar(pg.evaluate(f"dibujarPortada('{t}','ig')"), SAL / f"ig_{i+1:02d}_{t}.jpg")); cajas[f"ig_{t}"] = pg.evaluate("CAJAS")
        tt.append(guardar(pg.evaluate(f"dibujarPortada('{t}','tt')"), SAL / f"tt_{i+1:02d}_{t}.jpg")); cajas[f"tt_{t}"] = pg.evaluate("CAJAS")
    for i, t in enumerate(YT): yt.append(guardar(pg.evaluate(f"dibujarYT('{t}')"), SAL / f"yt_{i+1}_{t}.jpg")); cajas[f"yt_{t}"] = pg.evaluate("CAJAS")
    b.close()
recorte = lambda im: im.crop((0, 240, 1080, 1680))          # lo que muestra la cuadrícula (3:4)
def perfil(ims, titulo, sub, oscuro, vistas):
    tw, th, gap = 360, 480, 4; filas = (len(ims) + 2) // 3; cab = 330
    lien = Image.new("RGB", (3 * tw + 2 * gap, cab + filas * (th + gap)), (0, 0, 0) if oscuro else (255, 255, 255)); d = ImageDraw.Draw(lien)
    col = (255, 255, 255) if oscuro else (20, 20, 20); gris = (160, 160, 160)
    d.ellipse((30, 40, 190, 200), fill=(11, 22, 38)); d.rectangle((92, 80, 102, 160), fill=(242, 181, 68)); d.text((110, 120), "ADL", font=F(30), fill=(255, 255, 255), anchor="lm")
    d.text((220, 70), "aquidicelaley", font=F(40), fill=col); d.text((220, 125), titulo, font=F(28, "Regular"), fill=gris)
    d.text((30, 230), sub, font=F(28, "SemiBold"), fill=col); d.text((30, 272), "Información general, no asesoría legal.", font=F(26, "Regular"), fill=gris)
    for i, im in enumerate(ims):
        x, y = (i % 3) * (tw + gap), cab + (i // 3) * (th + gap); lien.paste(recorte(im).resize((tw, th)), (x, y))
        if vistas: d.text((x + 16, y + th - 20), "▷", font=F(30), fill=(255, 255, 255), anchor="ls")
    return lien
perfil(ig[::-1][:9] + [], "Medio de divulgación jurídica · México", "Tus derechos, con la ley en la mano", False, False).save(SAL / "simulacion_cuadricula_instagram.jpg", quality=90)
perfil(tt[::-1][:9], "Seguidores · Me gusta", "El derecho explicado con casos reales", True, True).save(SAL / "simulacion_perfil_tiktok.jpg", quality=90)
# hojas de contacto
def hoja(ims, w, h, cols, nombre):
    filas = (len(ims) + cols - 1) // cols; L = Image.new("RGB", (cols * w, filas * h), "white")
    for i, im in enumerate(ims): L.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
    L.save(SAL / nombre, quality=88)
hoja(ig, 216, 384, 5, "hoja_ig.jpg"); hoja(tt, 216, 384, 5, "hoja_tt.jpg"); hoja(yt, 640, 360, 2, "hoja_yt.jpg")
# zonas seguras: recorte de cuadrícula y franja inferior de TikTok
z = ig[0].copy(); d = ImageDraw.Draw(z, "RGBA"); d.rectangle((0, 0, 1080, 240), fill=(229, 100, 90, 110)); d.rectangle((0, 1680, 1080, 1920), fill=(229, 100, 90, 110)); d.rectangle((0, 1560, 1080, 1680), fill=(242, 181, 68, 70)); z.resize((540, 960)).save(SAL / "zonas_seguras_ejemplo.jpg", quality=88)
# control automático de portadas: zona segura, tamaño mínimo, brevedad y diferenciación (huella perceptual)
import json, imagehash
def huella(im): return imagehash.phash(im.resize((270, 480)))
ctl = {}
for k, cj in cajas.items():
    yt_ = k.startswith("yt_"); W, H = (1280, 720) if yt_ else (1080, 1920); y0, y1 = (30, 690) if yt_ else (300, 1560)
    f = []
    if any(c["x0"] < 30 or c["x1"] > W - 30 or c["y0"] < y0 or c["y1"] > y1 for c in cj): f.append("título fuera de la zona segura")
    if any(c["size"] < (80 if yt_ else 100) for c in cj): f.append("título pequeño para verse en la cuadrícula")
    if sum(c["palabras"] for c in cj) > 7: f.append("título largo (más de 7 palabras)")
    ctl[k] = f
for nombre, grupo in (("ig", ig), ("tt", tt)):
    hs = [huella(im) for im in grupo]
    for i in range(len(hs)):
        for j in range(i + 1, len(hs)):
            if hs[i] - hs[j] < 12: ctl[f"{nombre}_{TEMAS[i]}"].append(f"muy parecida a {TEMAS[j]} (distancia {hs[i]-hs[j]})")
(SAL / "control_portadas.json").write_text(json.dumps(ctl, ensure_ascii=False, indent=1))
print("ok", len(ig), len(tt), len(yt), "fallas:", {k: v for k, v in ctl.items() if v})
