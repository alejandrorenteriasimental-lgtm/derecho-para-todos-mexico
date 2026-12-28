"""Fase 2 (25-12-2026): aprobación delegada y sustitución en el calendario (sistema/fase2.py).
· La pieza anterior pasa a respaldo_formato_anterior (no se borra) y la nueva ocupa su lugar: carrusel ↔ imagen, Reel ↔ Reel.
· Si la anterior ya está programada en alguna red, la nueva queda en fase2_en_espera (sin hueco ni duplicado).
· revisar_choques restituye la anterior si el publicador la programó entre la sustitución y el push.
· El publicador acepta un día con carrusel en lugar de imagen y usa el copy de la fase 2."""
import json, sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sistema"))
import fase2, publicador, ciclo


def viejo(pid, hora="19:00"):
    return {"pieza": pid, "version": "v" + pid[-4:], "hora": hora, "archivo": f"{pid}.mp4", "sha256": "s" * 64, "asset_id": 1}


@pytest.fixture
def entorno(tmp_path, monkeypatch):
    cal = tmp_path / "cal.json"
    cal.write_text(json.dumps({"dias": [
        {"fecha": "2027-01-22", "imagen": viejo("I20270131-T156", "09:00"), "reel": viejo("R20270127-T152")},
        {"fecha": "2027-01-21", "imagen": viejo("I20270130-T155", "09:00"), "reel": viejo("R20270125-T150")}]}))
    reg = {
        "F2-20270122-R": {"estado": "APROBADA", "fecha": "2027-01-22", "hora": "19:00", "clave": "2027-01-22|Reel explicación", "tema": "Maternidad",
                          "revision": {"version": "a" * 16}, "decision": {"fecha": "2026-12-25T20:00:00+00:00"}, "huella_archivo": "b" * 64,
                          "archivos": [{"archivo": "F2_0122.mp4", "sha256": "b" * 64, "asset_id": 9}], "portada": {"archivo": "p.jpg", "sha256": "c" * 64, "asset_id": 10},
                          "controles": {"ok": True, "duracion_s": 75.9}},
        "F2-20270122-C": {"estado": "APROBADA", "fecha": "2027-01-22", "hora": "09:00", "clave": "2027-01-22|Carrusel (6 tarjetas)", "tema": "Maternidad",
                          "revision": {"version": "d" * 16}, "decision": {"fecha": "2026-12-25T20:00:00+00:00"}, "huella_archivo": "e" * 64,
                          "archivos": [{"archivo": f"C_{i}.png", "sha256": str(i) * 64, "asset_id": 20 + i} for i in range(1, 7)]},
        "F2-20270121-R": {"estado": "APROBADA", "fecha": "2027-01-21", "hora": "19:00", "clave": "2027-01-21|Reel documento animado", "tema": "X",
                          "revision": {"version": "f" * 16}, "decision": {"fecha": "2026-12-25T20:00:00+00:00"}, "huella_archivo": "g" * 64,
                          "archivos": [{"archivo": "F2_0121.mp4", "sha256": "g" * 64, "asset_id": 30}]}}
    r = tmp_path / "fase2.json"; r.write_text(json.dumps(reg))
    monkeypatch.setattr(fase2, "REG", r)
    lz = tmp_path / "lanz.json"; lz.write_text(json.dumps({"aprobacion": {"fase2": {}}}))
    monkeypatch.setattr(fase2, "LANZ", lz)
    ops = [json.dumps({"pieza": "R20270125-T150", "modo": "real", "fase": "CONFIRMADA", "video_id": "1"})]
    return cal, ops


def test_sustituye_si_la_anterior_no_esta_programada(entorno):
    cal, ops = entorno
    inf = fase2.al_calendario(["F2-20270122-C", "F2-20270122-R"], cal, ops)
    assert [x["resultado"] for x in inf] == ["SUSTITUIDA", "SUSTITUIDA"]
    d = next(x for x in json.loads(cal.read_text())["dias"] if x["fecha"] == "2027-01-22")
    assert "imagen" not in d and d["carrusel"]["pieza"] == "F2-20270122-C" and len(d["carrusel"]["tarjetas"]) == 6
    assert d["carrusel"]["sha256"] == "e" * 64 and d["carrusel"]["clave_copy"] == "2027-01-22|Carrusel (6 tarjetas)"
    assert d["reel"]["pieza"] == "F2-20270122-R" and d["reel"]["asset_id"] == 9 and d["reel"]["portada"]["asset_id"] == 10
    assert d["respaldo_formato_anterior"]["imagen"]["pieza"] == "I20270131-T156"
    assert d["respaldo_formato_anterior"]["reel"]["pieza"] == "R20270127-T152"
    # idempotente
    assert fase2.al_calendario(["F2-20270122-R"], cal, ops)[0]["resultado"] == "YA_EN_CALENDARIO"


def test_espera_si_la_anterior_ya_esta_programada(entorno):
    cal, ops = entorno
    inf = fase2.al_calendario(["F2-20270121-R"], cal, ops)
    assert inf[0]["resultado"] == "EN_ESPERA" and inf[0]["redes"] == ["facebook"]
    d = next(x for x in json.loads(cal.read_text())["dias"] if x["fecha"] == "2027-01-21")
    assert d["reel"]["pieza"] == "R20270125-T150"            # sin hueco ni duplicado
    assert d["fase2_en_espera"]["reel"]["pieza"] == "F2-20270121-R"
    assert "fase2_en_espera" not in publicador.FORMATOS


def test_revisar_choques_restituye(entorno):
    cal, ops = entorno
    fase2.al_calendario(["F2-20270122-R"], cal, ops)
    ops2 = ops + [json.dumps({"pieza": "R20270127-T152", "modo": "real", "fase": "CONFIRMADA"})]
    hechos = fase2.revisar_choques(cal, ops2)
    assert hechos == [{"fecha": "2027-01-22", "restituida": "R20270127-T152", "en_espera": "F2-20270122-R"}]
    d = next(x for x in json.loads(cal.read_text())["dias"] if x["fecha"] == "2027-01-22")
    assert d["reel"]["pieza"] == "R20270127-T152" and "sustituida" not in d["reel"]
    assert d["fase2_en_espera"]["reel"]["pieza"] == "F2-20270122-R" and "respaldo_formato_anterior" not in d


def test_no_entra_sin_aprobacion(entorno, monkeypatch):
    cal, ops = entorno
    reg = json.loads(fase2.REG.read_text()); reg["F2-20270122-R"]["estado"] = "REVISION_HUMANA"; fase2.REG.write_text(json.dumps(reg))
    with pytest.raises(ValueError): fase2.al_calendario(["F2-20270122-R"], cal, ops)


def test_desde_efectivo_acepta_carrusel():
    ok = {"version": "v", "sha256": "s", "asset_id": 1}
    car = {"version": "v", "sha256": "s", "tarjetas": [{"archivo": "a"}]}
    dias = [{"fecha": "2026-11-16", "imagen": ok, "reel": ok}, {"fecha": "2026-11-17", "carrusel": car, "reel": ok}, {"fecha": "2026-11-18", "reel": ok}]
    env = {"ADELANTO_AUTORIZADO": "2026-11-16", "ADELANTO_RESERVA": "2", "PUBLICAR_DESDE": "2026-11-23"}
    assert publicador.desde_efectivo(env, {"dias": dias}) == "2026-11-16"
    env["ADELANTO_RESERVA"] = "3"
    assert publicador.desde_efectivo(env, {"dias": dias}) == "2026-11-23"


def test_texto_y_titulo_de_fase2(entorno, monkeypatch, tmp_path):
    c = tmp_path / "copys.json"
    c.write_text(json.dumps({"piezas": {"2027-01-22|Reel explicación": {"facebook": "FB", "tiktok": "TT #derecholaboral"}}}))
    monkeypatch.setattr(fase2, "COPYS", c)
    assert publicador.texto("F2-20270122-R") == "FB" and publicador.titulo("F2-20270122-R") == "Maternidad"
    import tiktok
    assert tiktok.texto_tiktok("F2-20270122-R") == "TT #derecholaboral"


def test_ciclo_reconoce_pieza_sustituida(entorno, monkeypatch):
    cal, ops = entorno
    fase2.al_calendario(["F2-20270122-C"], cal, ops)
    monkeypatch.setattr(ciclo, "RAIZ", cal.parent)
    (cal.parent / "data").mkdir(); (cal.parent / "data" / "calendario_lanzamiento.json").write_text(cal.read_text())
    assert ciclo._en_calendario("I20270131-T156") and ciclo._en_calendario("R20270127-T152") and not ciclo._en_calendario("X")


def test_ids():
    assert fase2.es_fase2("F2-20270122-R") and fase2.es_fase2("F2-20270122-C") and not fase2.es_fase2("R20270122-T1")
    assert fase2.id_de("2027-01-22|Carrusel (6 tarjetas)") == "F2-20270122-C" and fase2.id_de("2027-01-22|Reel explicación") == "F2-20270122-R"


def test_portada_solo_con_su_huella(tmp_path):
    import hashlib
    f = tmp_path / "p.jpg"; f.write_bytes(b"portada")
    e = {"pieza": "F2-20270122-R", "portada": {"archivo": "p.jpg", "sha256": hashlib.sha256(b"portada").hexdigest(), "asset_id": 1}}
    assert publicador.portada_de(e, tmp_path, {}, lambda x, c, env: f) == f
    e["portada"]["sha256"] = "0" * 64
    assert publicador.portada_de(e, tmp_path, {}, lambda x, c, env: f) is None
    assert publicador.portada_de({"pieza": "x"}, tmp_path, {}, None) is None


def test_version_para_aprobar_y_fusion(tmp_path, monkeypatch):
    sp = tmp_path / "spec.json"; sp.write_text('{"id": "X"}')
    monkeypatch.setattr(fase2, "RAIZ", tmp_path); monkeypatch.setattr(fase2, "REG", tmp_path / "f2.json")
    reg = {"F2-20270122-R": {"spec": "spec.json", "huella_archivo": "b" * 64, "estado": "REVISION_HUMANA"}}
    v1 = fase2.version("F2-20270122-R", reg)[0]
    assert v1 and len(v1) == 16
    sp.write_text('{"id": "X", "cambio": 1}')
    assert fase2.version("F2-20270122-R", reg)[0] != v1            # la especificación cambió: la versión preparada ya no vale
    c = {"F2-20270122-C": {"spec": "spec.json", "huella_archivo": fase2.huella_conjunto(["1", "2"]), "archivos": [{"sha256": "1"}, {"sha256": "3"}]}}
    assert fase2.version("F2-20270122-C", c)[0] is None             # tarjetas que no forman la huella registrada
    fase2.guardar({"F2-20270122-R": {"estado": "APROBADA", "x": 1}})
    fr = tmp_path / "fr.json"; fr.write_text(json.dumps({"F2-20270122-R": {"estado": "REVISION_HUMANA"}, "F2-20270123-R": {"estado": "REVISION_HUMANA"}}))
    r = fase2.fusionar([fr])
    assert r["F2-20270122-R"]["estado"] == "APROBADA" and r["F2-20270123-R"]["estado"] == "REVISION_HUMANA"


# ── 25-12-2026: cancelación confirmada por el responsable → sustitución con retiro red por red ──────────────────────
@pytest.fixture
def confirmada(entorno, monkeypatch):
    fase2.LANZ.write_text(json.dumps({"aprobacion": {"fase2": {"cancelacion_confirmada": {"fecha": "2026-12-25"}}}}))
    return entorno


def test_confirmada_sustituye_y_marca_retiro(confirmada):
    cal, ops = confirmada
    inf = fase2.al_calendario(["F2-20270121-R"], cal, ops)
    assert inf[0]["resultado"] == "SUSTITUIDA"
    d = next(x for x in json.loads(cal.read_text())["dias"] if x["fecha"] == "2027-01-21")
    assert d["reel"]["pieza"] == "F2-20270121-R"
    assert d["respaldo_formato_anterior"]["reel"]["retirar"] == {"facebook": "pendiente"}
    # revisar_choques ya no restituye: agrega la red nueva a la lista de retiro
    ops2 = ops + [json.dumps({"pieza": "R20270125-T150", "modo": "real", "fase": "CONFIRMADA", "red": "youtube", "video_id": "y"})]
    h = fase2.revisar_choques(cal, ops2)
    assert h == [{"fecha": "2027-01-21", "por_retirar": "R20270125-T150", "redes": ["youtube"]}]
    d = next(x for x in json.loads(cal.read_text())["dias"] if x["fecha"] == "2027-01-21")
    assert d["reel"]["pieza"] == "F2-20270121-R" and set(d["respaldo_formato_anterior"]["reel"]["retirar"]) == {"facebook", "youtube"}


def test_reubicar_en_espera_e_imagen_sin_lugar(entorno, monkeypatch):
    cal, ops = entorno
    fase2.al_calendario(["F2-20270121-R"], cal, ops)                       # sin confirmación: queda en espera
    ops2 = ops + [json.dumps({"pieza": "I20270130-T155", "modo": "real", "fase": "CONFIRMADA", "formato": "imagen", "post_id": "p1"})]
    fase2.LANZ.write_text(json.dumps({"aprobacion": {"fase2": {"cancelacion_confirmada": {"fecha": "2026-12-25"}}}}))
    r = fase2.reubicar(cal, ops2)
    assert [x["resultado"] for x in r["reubicadas"]] == ["SUSTITUIDA"]
    assert {"fecha": "2027-01-21", "anterior": "I20270130-T155", "redes": ["facebook"]} in r["sin_lugar"]
    d = next(x for x in json.loads(cal.read_text())["dias"] if x["fecha"] == "2027-01-21")
    assert "imagen" not in d and "fase2_en_espera" not in d and d["reel"]["pieza"] == "F2-20270121-R"
    assert d["respaldo_formato_anterior"]["imagen"]["retirar"] == {"facebook": "pendiente"}


def _http_falso(llamadas, fb_ok=True):
    def http(metodo, url, cab=None, datos=None, timeout=60):
        llamadas.append((metodo, url, datos))
        if "oauth2" in url: return 200, b'{"access_token": "t"}'
        if metodo == "DELETE": return (200, b'{"success": true}') if fb_ok else (400, b'{"error": {"code": 100, "message": "no existe"}}')
        if metodo == "PUT": return 200, json.dumps({"id": "y1", "status": {"privacyStatus": "private"}}).encode()
        return 200, b"{}"
    return http


def test_retiro_solo_con_la_nueva_confirmada(confirmada, tmp_path):
    from datetime import datetime, timezone
    cal, ops = confirmada
    old = [json.dumps({"pieza": "R20270125-T150", "marca": "#m", "modo": "real", "fase": "CONFIRMADA", "video_id": "fb1"}),
           json.dumps({"pieza": "R20270125-T150", "marca": "#m-yt", "modo": "real", "fase": "CONFIRMADA", "red": "youtube", "video_id": "y1"})]
    fase2.al_calendario(["F2-20270121-R"], cal, old)
    libro = tmp_path / "ops.jsonl"; libro.write_text("\n".join(old) + "\n")
    env = {"META_PAGE_ID": "pg", "META_PAGE_TOKEN": "tk", "PUBLICAR": "1", "LANZAMIENTO_AUTORIZADO": "SI", "YOUTUBE": "1",
           "YT_CLIENT_ID": "a", "YT_CLIENT_SECRET": "b", "YT_REFRESH_TOKEN": "c"}
    ahora = datetime(2026, 12, 29, 18, tzinfo=timezone.utc); ll = []
    leer = lambda: libro.read_text().splitlines()
    # 1) la nueva aún no está confirmada en ninguna red: no se toca nada
    r = fase2.retirar_anteriores(ahora, "real", env, _http_falso(ll), _http_falso(ll), cal, leer(), libro)
    assert {x["estado"] for x in r} == {"ESPERA_NUEVA_CONFIRMADA"} and not ll
    # 2) la nueva queda confirmada en Facebook: se cancela solo en Facebook
    with libro.open("a") as h: h.write(json.dumps({"pieza": "F2-20270121-R", "modo": "real", "fase": "CONFIRMADA", "video_id": "n1"}) + "\n")
    r = fase2.retirar_anteriores(ahora, "real", env, _http_falso(ll), _http_falso(ll), cal, leer(), libro)
    est = {x["red"]: x["estado"] for x in r}
    assert est == {"facebook": "RETIRADA", "youtube": "ESPERA_NUEVA_CONFIRMADA"}
    assert [c[0] for c in ll] == ["DELETE"] and ll[0][1].endswith("/fb1")
    assert fase2.ya_programada("R20270125-T150", leer()) == {"youtube"}
    # 3) confirmada también en YouTube: privado sin publishAt; Facebook no se vuelve a tocar
    with libro.open("a") as h: h.write(json.dumps({"pieza": "F2-20270121-R", "modo": "real", "fase": "CONFIRMADA", "red": "youtube", "video_id": "n2"}) + "\n")
    ll.clear(); r = fase2.retirar_anteriores(ahora, "real", env, _http_falso(ll), _http_falso(ll), cal, leer(), libro)
    assert [x["estado"] for x in r] == ["RETIRADA"] and r[0]["red"] == "youtube"
    put = [c for c in ll if c[0] == "PUT"][0]; cuerpo = json.loads(put[2])
    assert cuerpo["id"] == "y1" and cuerpo["status"]["publishAt"] is None and cuerpo["status"]["privacyStatus"] == "private"
    assert fase2.ya_programada("R20270125-T150", leer()) == set()
    ll.clear(); assert fase2.retirar_anteriores(ahora, "real", env, _http_falso(ll), _http_falso(ll), cal, leer(), libro) == [] and not ll


def test_retiro_no_actua_tarde_ni_en_simulacion(confirmada, tmp_path):
    from datetime import datetime, timezone
    cal, _ = confirmada
    old = [json.dumps({"pieza": "R20270125-T150", "marca": "#m", "modo": "real", "fase": "CONFIRMADA", "video_id": "fb1"}),
           json.dumps({"pieza": "F2-20270121-R", "modo": "real", "fase": "CONFIRMADA", "video_id": "n1"})]
    fase2.al_calendario(["F2-20270121-R"], cal, old[:1]); ll = []
    tarde = datetime(2027, 1, 22, 0, 55, tzinfo=timezone.utc)      # 18:55 CDMX del 21-01: faltan 5 min
    r = fase2.retirar_anteriores(tarde, "real", {}, _http_falso(ll), _http_falso(ll), cal, old, tmp_path / "l.jsonl")
    assert r[0]["estado"] == "FUERA_DE_TIEMPO" and not ll
    r = fase2.retirar_anteriores(datetime(2026, 12, 29, tzinfo=timezone.utc), "simulacion", {}, _http_falso(ll), _http_falso(ll), cal, old, tmp_path / "l.jsonl")
    assert r[0]["estado"] == "SIMULADO" and not ll


def test_retiro_youtube_si_publishat_persiste(confirmada, tmp_path):
    """28-12-2026: YouTube conservó publishAt al omitirlo; con null tampoco → no listado y de vuelta a privado."""
    from datetime import datetime, timezone
    cal, ops = confirmada
    old = [json.dumps({"pieza": "R20270125-T150", "marca": "#m-yt", "modo": "real", "fase": "CONFIRMADA", "red": "youtube", "video_id": "y1"}),
           json.dumps({"pieza": "F2-20270121-R", "modo": "real", "fase": "CONFIRMADA", "red": "youtube", "video_id": "n2"})]
    fase2.al_calendario(["F2-20270121-R"], cal, old[:1])
    libro = tmp_path / "ops.jsonl"; libro.write_text("\n".join(old) + "\n")
    env = {"META_PAGE_ID": "pg", "META_PAGE_TOKEN": "tk", "PUBLICAR": "1", "LANZAMIENTO_AUTORIZADO": "SI", "YOUTUBE": "1",
           "YT_CLIENT_ID": "a", "YT_CLIENT_SECRET": "b", "YT_REFRESH_TOKEN": "c"}
    for terco, esperado in ((1, "RETIRADA"), (99, "ERROR")):
        libro.write_text("\n".join(old) + "\n")
        ll = []; estado = {"p": "private", "pa": "2027-01-22T01:00:00Z", "n": 0}
        def http(metodo, url, cab=None, datos=None):
            ll.append((metodo, url, datos))
            if "oauth2" in url: return 200, b'{"access_token": "t"}'
            st = json.loads(datos)["status"]; estado["n"] += 1
            if estado["n"] > terco: estado["pa"] = None          # el cambio de privacidad cancela la programación
            estado["p"] = st["privacyStatus"]
            return 200, json.dumps({"id": "y1", "status": {"privacyStatus": estado["p"], **({"publishAt": estado["pa"]} if estado["pa"] else {})}}).encode()
        r = fase2.retirar_anteriores(datetime(2026, 12, 29, 18, tzinfo=timezone.utc), "real", env, http, http, cal, libro.read_text().splitlines(), libro)
        assert [x["estado"] for x in r] == [esperado]
        privs = [json.loads(c[2])["status"]["privacyStatus"] for c in ll if c[0] == "PUT"]
        assert privs == ["private", "unlisted", "private"] and estado["p"] == "private"   # nunca público; termina privado
        if esperado == "RETIRADA": assert "no listado" in r[0]["metodo"]
