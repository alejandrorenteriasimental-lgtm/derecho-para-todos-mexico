"""Control jurídico automático (13-12-2026): toda cita que el motor muestra en pantalla como texto literal debe existir,
palabra por palabra, en la página oficial descargada (pagina.json). Evita desviaciones entre guion e imagen."""
import json, re, unicodedata
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
n = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip()

def test_citas_literales_en_documento_oficial():
    fallas = []
    for f in [*(RAIZ / "pilotos/specs2").glob("*.json"), *(RAIZ / "pilotos/specs_fase2").glob("*.json")]:
        s = json.loads(f.read_text())
        for e in s["escenas"]:
            if e["tipo"] not in ("doc_cita", "b_orden", "b_cita"): continue
            clave = "doc2_dir" if (e.get("doc") == "doc2" or e["tipo"] == "b_orden") else "doc_dir"
            d = json.loads((RAIZ / s[clave] / "pagina.json").read_text())
            texto = n(" ".join(w["t"] for w in d["palabras"]).replace("- ", ""))
            if n(e.get("citaTexto") or e["cita"]) not in texto: fallas.append(f"{f.name}:{e['tipo']}")
    assert not fallas, fallas


def test_citas_de_carruseles_en_documento_oficial():
    fallas = []
    for f in (RAIZ / "pilotos/carruseles_f2").glob("*.json"):
        s = json.loads(f.read_text())
        for t in s["tarjetas"]:
            if t["tipo"] != "literal": continue
            d = json.loads((RAIZ / s["doc2_dir" if t.get("doc") == "doc2" else "doc_dir"] / "pagina.json").read_text())
            if n(t["cita"]) not in n(" ".join(w["t"] for w in d["palabras"]).replace("- ", "")): fallas.append(f.name)
    assert not fallas, fallas
