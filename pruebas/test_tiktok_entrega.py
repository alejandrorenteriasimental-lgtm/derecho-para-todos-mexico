"""Entrega diaria de TikTok (25-12-2026): página móvil noindex con hora, video, copy con «Copiar», portada y etiqueta de IA;
solo piezas aprobadas en su versión exacta, de hoy a 7 días."""
import json, sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sistema"))
import fase2, publicador, tiktok_entrega


def test_pagina(tmp_path, monkeypatch):
    dias = [{"fecha": "2027-01-22", "reel": {"pieza": "F2-20270122-R", "version": "a" * 16, "hora": "19:00", "sha256": "b" * 64, "asset_id": 9, "fase2": True}},
            {"fecha": "2027-01-23", "reel": {"pieza": "F2-20270123-R", "version": "c" * 16, "hora": "19:00", "sha256": "d" * 64, "asset_id": 8, "fase2": True}},
            {"fecha": "2027-02-10", "reel": {"pieza": "F2-20270210-R", "version": "e" * 16, "hora": "19:00", "sha256": "f" * 64, "asset_id": 7, "fase2": True}}]
    cal = tmp_path / "cal.json"; cal.write_text(json.dumps({"dias": dias}))
    ap = tmp_path / "ap.jsonl"
    ap.write_text(json.dumps({"pieza": "F2-20270122-R", "decision": "APROBADA", "version": "a" * 16, "huella_archivo": "b" * 64,
                              "canal": "delegada", "fecha": "2026-12-20T00:00:00+00:00"}) + "\n")   # 23-01: sin aprobación → no aparece
    reg = {"F2-20270122-R": {"tema": "Licencia de maternidad", "clave": "2027-01-22|Reel explicación",
                             "archivos": [{"sha256": "b" * 64, "asset": "F2-20270122-R__bbb__x.mp4", "release": "fase2-2027"}],
                             "portada": {"asset": "F2-20270122-R__ccc__p.jpg", "release": "fase2-2027"}}}
    r = tmp_path / "f2.json"; r.write_text(json.dumps(reg)); c = tmp_path / "copys.json"
    c.write_text(json.dumps({"piezas": {"2027-01-22|Reel explicación": {"facebook": "FB", "tiktok": "Copy de TikTok <b> #derecholaboral"}}}))
    for m, k, v in ((publicador, "CAL", cal), (publicador, "APROB", ap), (publicador, "RETENIDAS_REFORMA", tmp_path / "x.json"),
                    (fase2, "REG", r), (fase2, "COPYS", c)):
        monkeypatch.setattr(m, k, v)
    sal = tmp_path / "index.html"
    ps = tiktok_entrega.generar(7, datetime(2027, 1, 20, 18, tzinfo=timezone.utc), {}, sal)
    assert [p["pieza"] for p in ps] == ["F2-20270122-R"]
    h = sal.read_text()
    assert 'name="robots" content="noindex' in h and 'name="viewport"' in h
    assert "Contenido generado por IA" in h and "Copiar texto" in h and "Copy de TikTok &lt;b&gt; #derecholaboral" in h
    assert "releases/download/fase2-2027/F2-20270122-R__bbb__x.mp4" in h and "F2-20270122-R__ccc__p.jpg" in h
    assert "Viernes 22 de enero" in h and "20:00 h" in h and "segundo 1" in h
