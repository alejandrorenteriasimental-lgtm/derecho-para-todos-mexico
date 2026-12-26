"""Clips verticales de documental en la fase 2 (26-12-2026): F2-AAAAMMDD-K.
· Identificador, fila del calendario y especificación por fecha; versión con la huella del MP4.
· Entran al lugar «clip» del día (no sustituyen nada) y aparecen en la página de TikTok con su copy.
· Formato v2: subtítulos del documental re-temporizados a los tramos del clip, partidos a ≤30 caracteres, silencios recortados."""
import json, sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sistema"))
import fase2, publicador, tiktok_entrega, clips_documental as cd


def test_ids_y_filas():
    assert fase2.es_fase2("F2-20270104-K") and fase2.id_de("2027-01-04|Clip 1/3 del documental") == "F2-20270104-K"
    clave, fila = fase2.clave_de("F2-20270105-K")
    assert clave == "2027-01-05|Clip 2/3 del documental" and fila["hora_cdmx"] == "14:00"
    sp, fs, _, meta = fase2.archivos("F2-20270104-K")
    c = json.loads(sp.read_text())
    assert c["fecha"] == "2027-01-04" and fs[0].name == "D20270103-T001_clip1.mp4" and meta["titulo"] == c["titulo"]
    assert set(c["fuente"]) == {"video", "srt"} and all(len(x["sha256"]) == 64 for x in c["fuente"].values())


def test_cada_clip_tiene_copy_por_red():
    p = json.loads(fase2.COPYS.read_text())["piezas"]
    for n in (1, 2, 3):
        pl = p[f"2027-01-0{3 + n}|Clip {n}/3 del documental"]
        assert set(pl) == {"facebook", "instagram", "tiktok", "youtube_descripcion"} and len(set(pl.values())) == 4


def test_subtitulos_y_tramos():
    srt = "1\n00:00:10,000 --> 00:00:12,000\nUna frase corta.\n\n2\n00:00:12,000 --> 00:00:16,000\n" \
          "Esta es una frase bastante más larga que treinta caracteres\n\n3\n00:00:40,000 --> 00:00:42,000\nOtra parte.\n"
    subs = cd.leer_srt(srt)
    assert subs[0] == (10.0, 12.0, "Una frase corta.")
    tr = cd.ajustar_tramos([(8.0, 18.0), (39.0, 44.0)], subs)
    assert tr == [(9.65, 16.6), (39.65, 42.6)]
    sc, dur = cd.subtitulos_clip(tr, subs)
    assert abs(dur - (6.95 + 2.95)) < 1e-6 and all(len(t) <= 30 for _, _, t in sc)
    assert abs(sc[0][0] - 0.35) < 1e-6                       # 10.0 - 9.65
    assert abs(sc[-1][0] - (6.95 + 0.35)) < 1e-6 and sc[-1][2] == "Otra parte."
    assert " ".join(t for _, _, t in sc[1:-1]) == "Esta es una frase bastante más larga que treinta caracteres"


def _clip_reg():
    return {"F2-20270104-K": {"estado": "APROBADA", "fecha": "2027-01-04", "hora": "14:00", "clave": "2027-01-04|Clip 1/3 del documental",
                              "tema": "¿Puede un juez obligar al Congreso?", "revision": {"version": "k" * 16},
                              "decision": {"fecha": "2026-12-26T21:00:00+00:00"}, "huella_archivo": "m" * 64,
                              "archivos": [{"archivo": "c1.mp4", "sha256": "m" * 64, "asset_id": 5, "asset": "F2-20270104-K__mmm__c1.mp4", "release": "fase2-2027"}],
                              "portada": {"archivo": "c1.jpg", "sha256": "n" * 64, "asset_id": 6, "asset": "F2-20270104-K__nnn__c1.jpg", "release": "fase2-2027"},
                              "controles": {"ok": True, "duracion_s": 58.6}}}


def test_al_calendario_agrega_el_clip(tmp_path, monkeypatch):
    cal = tmp_path / "cal.json"
    cal.write_text(json.dumps({"dias": [{"fecha": "2027-01-04", "reel": {"pieza": "F2-20270104-R", "version": "x", "hora": "19:00", "fase2": True}}]}))
    r = tmp_path / "f2.json"; r.write_text(json.dumps(_clip_reg())); monkeypatch.setattr(fase2, "REG", r)
    inf = fase2.al_calendario(["F2-20270104-K"], cal, [], confirmada=True)
    assert inf[0]["resultado"] == "AGREGADA"
    d = json.loads(cal.read_text())["dias"][0]
    assert d["clip"]["pieza"] == "F2-20270104-K" and d["clip"]["hora"] == "14:00" and d["clip"]["asset_id"] == 5
    assert d["clip"]["portada"]["asset_id"] == 6 and d["reel"]["pieza"] == "F2-20270104-R" and "respaldo_formato_anterior" not in d
    assert publicador.texto_red(d["clip"], "youtube").startswith("Del documental")


def test_tiktok_muestra_el_clip(tmp_path, monkeypatch):
    reg = _clip_reg(); e = fase2.entrada("F2-20270104-K", reg); e["clave_copy"] = "2027-01-04|Clip 1/3 del documental"
    cal = tmp_path / "cal.json"; cal.write_text(json.dumps({"dias": [{"fecha": "2027-01-04", "clip": e}]}))
    ap = tmp_path / "ap.jsonl"
    ap.write_text(json.dumps({"pieza": "F2-20270104-K", "decision": "APROBADA", "version": "k" * 16, "huella_archivo": "m" * 64,
                              "canal": "delegada", "fecha": "2026-12-20T00:00:00+00:00"}) + "\n")
    r = tmp_path / "f2.json"; r.write_text(json.dumps(reg))
    for m, k, v in ((publicador, "CAL", cal), (publicador, "APROB", ap), (publicador, "RETENIDAS_REFORMA", tmp_path / "x.json"), (fase2, "REG", r)):
        monkeypatch.setattr(m, k, v)
    ps = tiktok_entrega.piezas(7, datetime(2027, 1, 2, 18, tzinfo=timezone.utc), {})
    assert [(p["pieza"], p["hora"], p["variante"]) for p in ps] == [("F2-20270104-K", "14:00", "clip")]
    assert ps[0]["copy"].startswith("Un juez sí") and ps[0]["video"].endswith("F2-20270104-K__mmm__c1.mp4")
