import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sistema"))
import copys

def test_ejemplos_nuevos_pasan_y_formato_anterior_no():
    d = json.loads((Path(__file__).resolve().parent.parent / "docs/fase2/copys_ejemplos.json").read_text())
    lote = [(f"{t}/{p}", p, c[p]) for t, c in d["temas"].items() for p in ("facebook", "instagram", "tiktok", "youtube_descripcion")]
    assert all(v["ok"] for v in copys.revisar_lote(lote).values())
    assert all(not copys.revisar(c["antes"], "facebook")["ok"] for c in d["temas"].values() if c.get("antes"))

def test_detecta_ia_fuentes_relleno_y_repeticion():
    assert not copys.revisar("En este video te explicamos tus derechos. Video creado con IA. Fuente: LFT. " * 1 + "palabra " * 10, "facebook")["ok"]
    r = copys.revisar_lote([("a", "tiktok", "¿Te despidieron? esto debes saber hoy mismo #a"), ("b", "tiktok", "¿Te despidieron? otra cosa distinta que saber hoy #b")])
    assert not r["a"]["ok"] and not r["b"]["ok"]
