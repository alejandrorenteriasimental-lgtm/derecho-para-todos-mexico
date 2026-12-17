"""«Documento vivo»: toma el PDF OFICIAL de una ley, encuentra la página donde está una cita literal y devuelve
la imagen de esa página (alta resolución) y los rectángulos de la cita, para animar zoom y subrayado sobre el
documento auténtico. Corre en GitHub Actions (el portal oficial no es accesible desde otros entornos).
Uso: python sistema/documento_vivo.py URL_PDF "texto literal a buscar" salida_dir [ancla]"""
import json, re, subprocess, sys, urllib.request, unicodedata
from pathlib import Path
import pdfplumber

def norm(s):
    s = unicodedata.normalize("NFC", s)
    return re.sub(r"\s+", " ", s.replace("­", "")).strip()

def main(url, cita, sal, ancla=None):
    sal = Path(sal); sal.mkdir(parents=True, exist_ok=True)
    pdf = sal / "fuente.pdf"
    if not pdf.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (AquiDiceLaLey; verificacion)"})
        pdf.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    objetivo = norm(cita)[:60]
    with pdfplumber.open(pdf) as doc:      # 17-12-2026: también el texto íntegro por página (para verificar cada dato del guion)
        (sal / "texto.txt").write_text("".join(f"\n\n===== PÁGINA {k + 1} =====\n{p.extract_text() or ''}"
                                               for k, p in enumerate(doc.pages)).strip() + "\n")
    with pdfplumber.open(pdf) as doc:
        portada = norm(doc.pages[0].extract_text() or "")[:600]
        for i, pg in enumerate(doc.pages):
            txt = norm(pg.extract_text() or "")
            if objetivo in txt and (not ancla or norm(ancla) in txt):
                hits = pg.search(norm(cita)[:120], regex=False, case=True) or pg.search(objetivo, regex=False)
                rects = [{"x0": h["x0"], "top": h["top"], "x1": h["x1"], "bottom": h["bottom"]} for h in hits]
                # líneas de la cita: palabras dentro del bloque encontrado
                palabras = pg.extract_words(keep_blank_chars=False)
                ancho, alto = float(pg.width), float(pg.height)
                break
        else:
            raise SystemExit(f"no se encontró la cita en {url}")
    subprocess.run(["pdftoppm", "-r", "220", "-f", str(i + 1), "-l", str(i + 1), "-png", "-singlefile", str(pdf), str(sal / "pagina")], check=True)
    meta = {"url": url, "pagina": i + 1, "ancho_pt": ancho, "alto_pt": alto, "dpi": 220, "cita": cita,
            "rectangulos_pt": rects, "portada": portada,
            "palabras": [{"t": w["text"], "x0": w["x0"], "top": w["top"], "x1": w["x1"], "bottom": w["bottom"]} for w in palabras]}
    (sal / "pagina.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    pdf.unlink()      # no se versiona el PDF completo (pesa); queda la página y su URL oficial
    print(json.dumps({k: meta[k] for k in ("url", "pagina", "rectangulos_pt")}, ensure_ascii=False))

if __name__ == "__main__":
    main(*sys.argv[1:])
