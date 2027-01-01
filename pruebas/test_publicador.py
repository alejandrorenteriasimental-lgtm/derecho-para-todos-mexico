"""Publicador del calendario: solo versiones aprobadas exactas; Facebook programado, Instagram a la hora; paro de
emergencia ante archivos no aprobados o errores no transitorios; sin autorización solo simula."""
import hashlib, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sistema"))
import publicador, publicar

CAL = json.loads((Path(__file__).resolve().parent.parent / "data" / "calendario_lanzamiento.json").read_text())


@pytest.fixture
def ent(tmp_path, monkeypatch):
    monkeypatch.setattr(publicador, "PAUSA", tmp_path / "pausa.json")
    monkeypatch.setattr(publicar, "LIBRO", tmp_path / "ops.jsonl")
    monkeypatch.setattr(publicador, "VERSIONES_IG", tmp_path / "versiones_ig.json")   # sin versiones cortas salvo que la prueba las cree
    archivos = {}
    def bajar(e, carpeta, env):
        f = tmp_path / e["archivo"]
        if not f.exists(): f.write_bytes(archivos.get(e["pieza"], b"falso"))
        return f
    return {"tmp": tmp_path, "bajar": bajar, "archivos": archivos}


def test_aprobaciones_del_calendario_coinciden_con_el_registro():
    for d in CAL["dias"]:
        for fmt in ("imagen", "reel"):
            if fmt not in d: continue                 # un día puede tener una sola pieza aprobada todavía
            e = d[fmt]; a = publicador.ultima_decision(e["pieza"])
            assert a["decision"] == "APROBADA" and a["version"] == e["version"] and a["huella_archivo"] == e["sha256"], e["pieza"]


def test_archivo_distinto_al_aprobado_detiene_todo(ent):
    r = publicador.ejecutar(datetime(2026, 11, 1, tzinfo=timezone.utc), env={}, bajar=ent["bajar"])
    assert r["pausa"] and "no es el aprobado" in r["pausa"] and publicador.PAUSA.exists()
    r2 = publicador.ejecutar(datetime(2026, 11, 1, tzinfo=timezone.utc), env={}, bajar=ent["bajar"])
    assert r2["pausa"] and not r2["acciones"]                         # pausado: no se envía nada hasta revisarlo


def test_sin_autorizacion_simula_con_archivos_aprobados(ent, monkeypatch):
    monkeypatch.setattr(publicador, "comprobar", lambda e, f, ahora=None: True)
    r = publicador.ejecutar(datetime(2026, 11, 3, tzinfo=timezone.utc), env={}, bajar=ent["bajar"])   # todo el calendario cae dentro de 28 días
    assert r["modo"] == "simulacion" and not r.get("pausa")
    ahora = datetime(2026, 11, 3, tzinfo=timezone.utc)
    esperadas = sum(1 for d in CAL["dias"] for f in ("imagen", "reel")
                    if f in d and timedelta(minutes=20) < publicador.hora_utc(d["fecha"], d[f]["hora"]) - ahora < timedelta(days=28))
    assert {a.get("facebook") for a in r["acciones"]} == {"SIMULADO"} and len(r["acciones"]) == esperadas >= 14


def test_instagram_solo_en_su_ventana(ent, monkeypatch):
    monkeypatch.setattr(publicador, "comprobar", lambda e, f, ahora=None: True)
    hora = publicador.hora_utc("2026-11-23", "09:00")
    r = publicador.ejecutar(hora.replace(minute=5), env={}, bajar=ent["bajar"])
    ig = [a for a in r["acciones"] if "instagram" in a]
    assert len(ig) == 1 and ig[0]["pieza"] == "I20261123-T084" and ig[0]["instagram"] == "SIMULADO"


def test_pausa_por_variable(ent):
    r = publicador.ejecutar(datetime(2026, 11, 1, tzinfo=timezone.utc), env={"PAUSA_PUBLICACION": "1"}, bajar=ent["bajar"])
    assert r["pausa"] and not r["acciones"]


def test_reel_de_instagram_en_espera_no_detiene_lo_demas(ent, monkeypatch):
    """28-10: la carga de Reels a IG aún falla; sin IG_REELS=1 el Reel no se intenta en IG y nada se pausa."""
    monkeypatch.setattr(publicador, "comprobar", lambda e, f, ahora=None: True)
    hora = publicador.hora_utc("2026-11-23", "19:00")
    r = publicador.ejecutar(hora.replace(minute=5), env={}, bajar=ent["bajar"])
    ig = [a for a in r["acciones"] if "instagram" in a]
    assert len(ig) == 1 and ig[0]["pieza"] == "R20261123-T031" and ig[0]["instagram"] == "REEL_IG_EN_ESPERA" and not r.get("pausa")
    r2 = publicador.ejecutar(hora.replace(minute=5), env={"IG_REELS": "1"}, bajar=ent["bajar"])
    assert [a["instagram"] for a in r2["acciones"] if "instagram" in a] == ["SIMULADO"]


def test_autorizacion_registrada_y_variable_tiene_prioridad(tmp_path):
    a = tmp_path / "l.json"; a.write_text(json.dumps({"PUBLICAR": "1", "LANZAMIENTO_AUTORIZADO": "SI", "IG_REELS": "0"}))
    e = publicador.con_autorizacion({"META_PAGE_ID": "P", "META_PAGE_TOKEN": "T"}, a)
    assert publicar.modo_operacion(e)[0] == "real"
    assert publicar.modo_operacion(publicador.con_autorizacion({"PUBLICAR": "0", "META_PAGE_ID": "P", "META_PAGE_TOKEN": "T"}, a))[0] == "simulacion"


def test_aprobacion_delegada_respeta_72_horas_de_veto(monkeypatch):
    """29-10-2026: el responsable delegó la aprobación en Claude con 72 h de aviso para vetar."""
    ahora = datetime(2026, 11, 10, 12, tzinfo=timezone.utc)
    d = {"decision": "APROBADA", "canal": "delegada", "fecha": "2026-11-09T12:00:00+00:00"}
    assert publicador.plazo_de_veto(d, ahora) is not None                       # 24 h después: aún en plazo
    assert publicador.plazo_de_veto(d, ahora + timedelta(hours=48)) is None     # 72 h cumplidas
    assert publicador.plazo_de_veto({**d, "canal": "chat"}, ahora) is None      # aprobación directa del responsable
    e = {"pieza": "X", "version": "v", "sha256": "h"}
    monkeypatch.setattr(publicador, "ultima_decision", lambda p: {**d, "version": "v", "huella_archivo": "h"})
    with pytest.raises(publicador.EnPlazoDeVeto):
        publicador.comprobar(e, __file__, ahora)
    monkeypatch.setattr(publicador, "ultima_decision", lambda p: {**d, "decision": "RECHAZADA"})   # vetada
    with pytest.raises(publicador.NoAprobada):
        publicador.comprobar(e, __file__, ahora + timedelta(days=5))


def test_reels_de_ig_solo_cortos(ent, monkeypatch):
    """IG_REELS=corto: solo Reels de duración ≤ IG_REEL_MAX_S (2-11: 38 s pasa, 58 s falla con 2207076)."""
    assert publicador.reel_ig_permitido({"IG_REELS": "corto", "IG_REEL_MAX_S": "38"}, f="x", medir=lambda f: 37.9)
    assert not publicador.reel_ig_permitido({"IG_REELS": "corto", "IG_REEL_MAX_S": "38"}, f="x", medir=lambda f: 58.1)
    assert not publicador.reel_ig_permitido({"IG_REELS": "corto"}, f="x", medir=lambda f: None)
    assert not publicador.reel_ig_permitido({"IG_REELS": "0"}, f="x", medir=lambda f: 10)
    assert publicador.reel_ig_permitido({"IG_REELS": "1"})
    monkeypatch.setattr(publicador, "comprobar", lambda e, f, ahora=None: True)
    monkeypatch.setattr(publicador, "duracion", lambda f: 30.0)
    hora = publicador.hora_utc("2026-11-23", "19:00")
    r = publicador.ejecutar(hora.replace(minute=5), env={"IG_REELS": "corto"}, bajar=ent["bajar"])
    assert [a["instagram"] for a in r["acciones"] if "instagram" in a] == ["SIMULADO"]
    monkeypatch.setattr(publicador, "duracion", lambda f: 58.0)
    r = publicador.ejecutar(hora.replace(minute=5), env={"IG_REELS": "corto"}, bajar=ent["bajar"])
    assert [a["instagram"] for a in r["acciones"] if "instagram" in a] == ["REEL_IG_EN_ESPERA"]


def test_publicar_hasta_no_programa_fechas_posteriores(ent, monkeypatch):
    # 3-11-2026: la aprobación no equivale a autorización de publicación; solo se programa hasta PUBLICAR_HASTA
    monkeypatch.setattr(publicador, "comprobar", lambda e, f, ahora=None: True)
    r = publicador.ejecutar(datetime(2026, 11, 20, tzinfo=timezone.utc), env={"PUBLICAR_HASTA": "2026-11-25"}, bajar=ent["bajar"])
    assert r["acciones"] and all(a["fecha"] <= "2026-11-25" for a in r["acciones"])
    r2 = publicador.ejecutar(datetime(2026, 11, 20, tzinfo=timezone.utc), env={}, bajar=ent["bajar"])
    assert any(a["fecha"] > "2026-11-25" for a in r2["acciones"])


def test_publicar_desde_no_programa_dias_de_adelanto(ent, monkeypatch):
    # 3-11-2026: los días previos al 23-11 pueden estar en el calendario, pero no se programan sin autorización expresa
    monkeypatch.setattr(publicador, "comprobar", lambda e, f, ahora=None: True)
    r = publicador.ejecutar(datetime(2026, 11, 20, tzinfo=timezone.utc), env={"PUBLICAR_DESDE": "2026-11-24"}, bajar=ent["bajar"])
    assert r["acciones"] and all(a["fecha"] >= "2026-11-24" for a in r["acciones"])
    r2 = publicador.ejecutar(datetime(2026, 11, 20, tzinfo=timezone.utc), env={}, bajar=ent["bajar"])
    assert any(a["fecha"] < "2026-11-24" for a in r2["acciones"])


def test_autorizacion_lee_publicar_desde_del_archivo():
    env = publicador.con_autorizacion({})
    assert env.get("PUBLICAR_DESDE") == "2026-11-23"


def test_reel_largo_usa_en_instagram_solo_la_version_corta_aprobada(ent, monkeypatch, tmp_path):
    # 3-11-2026, opción c: el original sigue en Facebook; en Instagram va la versión -IG solo si el responsable la aprobó
    monkeypatch.setattr(publicador, "comprobar", lambda e, f, ahora=None: True)
    monkeypatch.setattr(publicador, "reel_ig_permitido", lambda env, e=None, f=None, medir=None: False)
    vistos = []
    monkeypatch.setattr(publicador.instagram, "publicar_ig", lambda pid, fmt, f, t, v, **k: vistos.append(pid) or {"estado": "SIMULADO"})
    dia = CAL["dias"][0]; cuando = publicador.hora_utc(dia["fecha"], dia["reel"]["hora"])
    vig = tmp_path / "versiones_ig.json"; monkeypatch.setattr(publicador, "VERSIONES_IG", vig)
    pid = dia["reel"]["pieza"]
    vig.write_text(json.dumps({f"{pid}-IG": {"estado": "PENDIENTE_APROBACION", "sha256": "a" * 64, "asset_id": 1}}))
    r = publicador.ejecutar(cuando + timedelta(minutes=5), env={"IG_REELS": "corto"}, bajar=ent["bajar"])
    assert [a["instagram"] for a in r["acciones"] if a.get("instagram")] == ["REEL_IG_EN_ESPERA"] and not vistos
    vig.write_text(json.dumps({f"{pid}-IG": {"estado": "APROBADA", "sha256": "a" * 64, "asset_id": 1}}))
    r = publicador.ejecutar(cuando + timedelta(minutes=5), env={"IG_REELS": "corto"}, bajar=ent["bajar"])
    assert vistos == [f"{pid}-IG"] and "versión corta" in [a["instagram"] for a in r["acciones"] if a.get("instagram")][0]


def test_adelanto_autorizado_solo_con_reserva_completa():
    ok = {"version": "v", "sha256": "s", "asset_id": 1}
    from datetime import date, timedelta as td
    cal = {"dias": [{"fecha": str(date(2026, 11, 16) + td(i)), "imagen": ok, "reel": ok} for i in range(44)]}
    env = {"PUBLICAR_DESDE": "2026-11-23", "ADELANTO_AUTORIZADO": "2026-11-16", "ADELANTO_RESERVA": "45"}
    assert publicador.desde_efectivo(env, cal) == "2026-11-23"          # 44 días: no basta
    cal["dias"].append({"fecha": "2026-12-30", "imagen": ok, "reel": ok})
    assert publicador.desde_efectivo(env, cal) == "2026-11-16"
    cal["dias"][3]["reel"] = {"version": "v"}                              # una pieza sin huella rompe la reserva
    assert publicador.desde_efectivo(env, cal) == "2026-11-23"


def test_version_corta_ig_publicada_no_se_reporta_vencida(ent, monkeypatch, tmp_path):
    # 25-11-2026: el Reel del 23-11 salió en IG como R20261123-T031-IG; pasada su ventana se reportaba VENCIDA_SIN_PUBLICAR
    monkeypatch.setattr(publicador, "comprobar", lambda e, f, ahora=None: True)
    dia = CAL["dias"][0]; cuando = publicador.hora_utc(dia["fecha"], dia["reel"]["hora"])
    pid = dia["reel"]["pieza"]
    vig = tmp_path / "versiones_ig.json"; monkeypatch.setattr(publicador, "VERSIONES_IG", vig)
    vig.write_text(json.dumps({f"{pid}-IG": {"estado": "APROBADA", "sha256": "b" * 64, "asset_id": 1}}))
    env = {"IG_REELS": "corto", "PUBLICAR": "1", "META_PAGE_ID": "P", "META_PAGE_TOKEN": "T"}
    monkeypatch.setattr(publicar, "modo_operacion", lambda env: ("real", "prueba"))
    def ig_de(r): return [a.get("instagram") for a in r["acciones"] if a["pieza"] == pid and a.get("instagram")]
    tarde = cuando + timedelta(days=2)
    monkeypatch.setattr(publicar, "publicar_reel", lambda *a, **k: {"estado": "SIMULADO"})
    monkeypatch.setattr(publicar, "publicar_imagen", lambda *a, **k: {"estado": "SIMULADO"})
    monkeypatch.setattr(publicador.youtube, "publicar_yt", lambda *a, **k: {"estado": "SIMULADO"})
    assert ig_de(publicador.ejecutar(tarde, env=env, bajar=ent["bajar"])) == ["VENCIDA_SIN_PUBLICAR"]
    publicar.registrar({"pieza": f"{pid}-IG", "marca": publicar.marca(f"{pid}-IG", "b" * 16) + "-ig", "modo": "real", "fase": "CONFIRMADA"})
    assert ig_de(publicador.ejecutar(tarde, env=env, bajar=ent["bajar"])) == []


def test_instagram_no_publica_formato_anterior_ya_en_fase2(ent, monkeypatch):
    """1-01-2027: el Reel del 31-12 (19:00 CDMX) reintentado a la 01:30 CDMX del 01-01 ya no se publica en Instagram."""
    monkeypatch.setattr(publicador, "comprobar", lambda e, f, ahora=None: True)
    monkeypatch.setattr(publicador, "comprobar_entrada", lambda e, f, ahora=None: True)
    antes = publicador.hora_utc("2026-12-31", "19:00") + timedelta(minutes=5)      # aún 31-12 en CDMX: sí se intenta
    r = publicador.ejecutar(antes, env={"IG_VENTANA_H": "12", "IG_REELS": "1"}, bajar=ent["bajar"])
    ig = {a["pieza"]: a["instagram"] for a in r["acciones"] if "instagram" in a}
    assert ig.get("R20270109-T134") == "SIMULADO"
    tarde = publicador.hora_utc("2027-01-01", "01:30")                             # ya 01-01 en CDMX, dentro de la ventana de 12 h
    r = publicador.ejecutar(tarde, env={"IG_VENTANA_H": "12", "IG_REELS": "1"}, bajar=ent["bajar"])
    ig = {a["pieza"]: a["instagram"] for a in r["acciones"] if "instagram" in a}
    assert ig.get("R20270109-T134") == "OMITIDA_INICIO_FASE2"
