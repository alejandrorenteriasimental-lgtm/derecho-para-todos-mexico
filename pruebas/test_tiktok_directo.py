"""TikTok · publicación directa (Direct Post), preparada para después de la auditoría (docs/tiktok_auditoria.md).
Sin red. Garantías: por omisión nada cambia (bandeja); el modo directo exige TIKTOK_MODO=directo Y el consentimiento de la
versión exacta; creator_info se consulta justo antes de publicar y manda (privacidad, interacciones, duración); cualquier
impedimento previo a la subida deja el borrador en la bandeja, como hoy; la página y el flujo de consentimiento validan
lo mismo y solo aceptan al dueño del repositorio."""
import json, re, struct, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sistema"))
import publicador, publicar, tiktok, tiktok_programar as tp

RAIZ = Path(__file__).resolve().parent.parent
REAL = {"PUBLICAR": "1", "LANZAMIENTO_AUTORIZADO": "SI", "META_PAGE_ID": "1", "META_PAGE_TOKEN": "t", "TIKTOK": "1",
        "TIKTOK_CLIENT_KEY": "k", "TIKTOK_CLIENT_SECRET": "s", "TIKTOK_CLAVE": "clave-secreta"}
DIRECTO = {**REAL, "TIKTOK_MODO": "directo"}
AHORA = datetime(2026, 12, 11, 3, tzinfo=timezone.utc)
CREADOR = {"creator_avatar_url": "https://avatar/x.jpg", "creator_username": "aquidicelaley", "creator_nickname": "Aquí Dice la Ley",
           "privacy_level_options": ["PUBLIC_TO_EVERYONE", "MUTUAL_FOLLOW_FRIENDS", "SELF_ONLY"],
           "comment_disabled": False, "duet_disabled": False, "stitch_disabled": True, "max_video_post_duration_sec": 600}


def mp4(segundos, escala=1000):
    """MP4 mínimo con moov/mvhd (versión 0) para medir la duración sin ffprobe."""
    mvhd = bytes([0, 0, 0, 0]) + struct.pack(">IIII", 0, 0, escala, int(segundos * escala)) + b"\0" * 80
    caja = lambda t, c: struct.pack(">I", 8 + len(c)) + t + c
    return caja(b"ftyp", b"isom\0\0\0\0") + caja(b"moov", caja(b"mvhd", mvhd)) + caja(b"mdat", b"x" * 10)


def eleccion(**k):
    c = {"privacy_level": "PUBLIC_TO_EVERYONE", "titulo": "¿Vale una confesión sin abogado?", "permitir_comentarios": True,
         "permitir_duo": False, "permitir_stitch": False, "divulgacion_comercial": False, "tu_marca": False,
         "contenido_de_marca": False, "is_aigc": True, "musica_confirmada": True, "issue": 7}
    c.update(k); return c


@pytest.fixture
def ent(tmp_path, monkeypatch):
    monkeypatch.setattr(publicar, "LIBRO", tmp_path / "ops.jsonl")
    monkeypatch.setattr(tiktok, "TOKENS", tmp_path / "tt.enc")
    monkeypatch.setattr(tiktok, "CONSENTIMIENTOS", tmp_path / "consent.json")
    monkeypatch.setattr(publicador, "PAUSA", tmp_path / "pausa.json")
    tiktok.guardar_tokens("clave-secreta", {"access_token": "A1", "refresh_token": "R1", "open_id": "o",
                                            "expira": (AHORA + timedelta(hours=10)).isoformat(),
                                            "renovacion_expira": (AHORA + timedelta(days=300)).isoformat()})
    f = tmp_path / "r.mp4"; f.write_bytes(mp4(45.2))
    return f


class Http:
    def __init__(self, creador=None, estado_final="PUBLISH_COMPLETE", error_creador=None):
        self.llamadas = []; self.creador = creador or CREADOR; self.estado_final = estado_final; self.error_creador = error_creador
    def urls(self): return [u.split("/v2/")[-1] for _, u, _, _ in self.llamadas]
    def __call__(self, metodo, url, cab=None, datos=None, timeout=60):
        self.llamadas.append((metodo, url, cab, datos))
        ok = {"code": "ok", "message": ""}
        if url.endswith("/creator_info/query/"):
            if self.error_creador: return self.error_creador
            return 200, json.dumps({"data": self.creador, "error": ok}).encode()
        if url.endswith("/publish/video/init/"):
            return 200, json.dumps({"data": {"publish_id": "D1", "upload_url": "https://subida/d"}, "error": ok}).encode()
        if url.endswith("/inbox/video/init/"):
            return 200, json.dumps({"data": {"publish_id": "B1", "upload_url": "https://subida/b"}, "error": ok}).encode()
        if metodo == "PUT": return 201, b""
        if url.endswith("/status/fetch/"):
            fin = self.estado_final if "D1" in datos.decode() else "SEND_TO_USER_INBOX"
            return 200, json.dumps({"data": {"status": fin, "fail_reason": "video_pull_failed" if fin == "FAILED" else None}, "error": ok}).encode()
        raise AssertionError(url)


# ── modo y consentimiento ────────────────────────────────────────────────────────────────────────────────────────
def test_por_omision_el_modo_es_bandeja():
    assert tiktok.modo_publicacion({}) == "bandeja"
    assert tiktok.modo_publicacion({"TIKTOK_MODO": "cualquier cosa"}) == "bandeja"
    assert tiktok.modo_publicacion({"TIKTOK_MODO": "Directo"}) == "directo"
    aut = json.loads((RAIZ / "data" / "lanzamiento.json").read_text())
    assert aut.get("TIKTOK_MODO", "bandeja") == "bandeja"            # hoy sigue el flujo de borradores
    assert publicador.con_autorizacion({}, RAIZ / "data" / "lanzamiento.json").get("TIKTOK_MODO", "bandeja") == "bandeja"


def test_consentimiento_solo_de_la_version_exacta(tmp_path):
    f = tmp_path / "c.json"
    f.write_text(json.dumps({"piezas": {"R1": {**eleccion(), "version": "v1", "sha256": "aa"}}}))
    assert tiktok.consentimiento("R1", "v1", "aa", f)
    assert tiktok.consentimiento("R1", "v2", "aa", f) is None          # otra versión
    assert tiktok.consentimiento("R1", "v1", "bb", f) is None          # otro archivo
    assert tiktok.consentimiento("R2", "v1", None, f) is None
    f.write_text(json.dumps({"piezas": {"R1": {**eleccion(), "version": "v1", "revocado": True}}}))
    assert tiktok.consentimiento("R1", "v1", None, f) is None
    f.write_text(json.dumps({"piezas": {"R1": {**eleccion(musica_confirmada=False), "version": "v1"}}}))
    assert tiktok.consentimiento("R1", "v1", None, f) is None


def test_duracion_mp4_sin_ffprobe(tmp_path):
    f = tmp_path / "a.mp4"; f.write_bytes(mp4(63.1)); assert abs(tiktok.duracion_mp4(f) - 63.1) < 0.01
    f.write_bytes(b"no es mp4"); assert tiktok.duracion_mp4(f) is None


# ── reglas de UX aplicadas en el servidor ────────────────────────────────────────────────────────────────────────
def test_info_post_respeta_creator_info():
    p = tiktok.info_post(CREADOR, eleccion(permitir_stitch=True), 45)
    assert p["privacy_level"] == "PUBLIC_TO_EVERYONE" and p["disable_comment"] is False and p["disable_duet"] is True
    assert p["disable_stitch"] is True                                 # la cuenta lo tiene apagado: manda TikTok
    assert p["brand_content_toggle"] is False and p["brand_organic_toggle"] is False and p["is_aigc"] is True
    for c, motivo in [(eleccion(privacy_level=None), "privacidad"), (eleccion(privacy_level="FOLLOWER_OF_CREATOR"), "opciones"),
                      (eleccion(divulgacion_comercial=True), "Tu marca"),
                      (eleccion(divulgacion_comercial=True, contenido_de_marca=True, privacy_level="SELF_ONLY"), "privado"),
                      (eleccion(titulo=""), "vacío"), (eleccion(titulo="x" * 2201), "2200")]:
        with pytest.raises(tiktok.NoPublicable, match=motivo): tiktok.info_post(CREADOR, c, 45)
    with pytest.raises(tiktok.NoPublicable, match="admite"): tiktok.info_post({**CREADOR, "max_video_post_duration_sec": 60}, eleccion(), 63.1)
    p = tiktok.info_post(CREADOR, eleccion(divulgacion_comercial=True, tu_marca=True), 45)
    assert p["brand_organic_toggle"] is True and p["brand_content_toggle"] is False
    p = tiktok.info_post(CREADOR, eleccion(divulgacion_comercial=False, tu_marca=True), 45)
    assert p["brand_organic_toggle"] is False                          # sin divulgación activa no se marca nada


# ── publicación directa ──────────────────────────────────────────────────────────────────────────────────────────
def test_publica_en_directo_con_lo_elegido_y_no_repite(ent):
    h = Http()
    r = tiktok.publicar_directo("R1", ent, "v1", eleccion(), env=DIRECTO, http=h, ahora=AHORA, dormir=lambda s: None)
    assert r["estado"] == "PUBLICADO" and r["publish_id"] == "D1"
    assert h.urls()[:2] == ["post/publish/creator_info/query/", "post/publish/video/init/"]   # creator_info justo antes
    ini = json.loads(h.llamadas[1][3])
    assert ini["post_info"]["privacy_level"] == "PUBLIC_TO_EVERYONE" and ini["post_info"]["title"].startswith("¿Vale")
    assert ini["post_info"]["disable_comment"] is False and ini["post_info"]["disable_stitch"] is True
    assert ini["source_info"]["source"] == "FILE_UPLOAD" and ini["source_info"]["total_chunk_count"] == 1
    assert publicar.operacion(publicar.marca("R1", "v1") + "-ttd", "real")["fase"] == "CONFIRMADA"
    h2 = Http(); assert tiktok.publicar_directo("R1", ent, "v1", eleccion(), env=DIRECTO, http=h2, ahora=AHORA)["origen"] == "libro"
    assert not h2.llamadas


def test_creator_info_impide_publicar_sin_enviar_nada(ent):
    for err in [(200, json.dumps({"data": {}, "error": {"code": "spam_risk_too_many_posts", "message": "x"}}).encode()),
                (401, json.dumps({"error": {"code": "scope_not_authorized", "message": "x"}}).encode())]:
        h = Http(error_creador=err)
        with pytest.raises(tiktok.NoPublicable, match="creator_info"):
            tiktok.publicar_directo("R1", ent, "v1", eleccion(), env=DIRECTO, http=h, ahora=AHORA)
        assert h.urls() == ["post/publish/creator_info/query/"]


def test_rechazo_en_directo_queda_registrado(ent):
    with pytest.raises(tiktok.ErrorTikTok, match="video_pull_failed"):
        tiktok.publicar_directo("R1", ent, "v1", eleccion(), env=DIRECTO, http=Http(estado_final="FAILED"), ahora=AHORA, dormir=lambda s: None)
    assert publicar.operacion(publicar.marca("R1", "v1") + "-ttd", "real")["fase"] == "FALLIDA"


def test_directo_en_simulacion_no_llama_a_tiktok(ent):
    h = Http(); r = tiktok.publicar_directo("R1", ent, "v1", eleccion(), env={**DIRECTO, "PUBLICAR": "0"}, http=h, ahora=AHORA)
    assert r["estado"] == "SIMULADO" and not h.llamadas


def test_tramos_para_archivos_grandes():
    assert tiktok._tramos(30 * 1024 * 1024) == (30 * 1024 * 1024, 1)
    t, n = tiktok._tramos(100 * 1024 * 1024); assert t == tiktok.TRAMO and n == 10


# ── ejecutar: fases y respaldo en la bandeja ─────────────────────────────────────────────────────────────────────
def _dia():
    return next(d for d in json.loads(publicador.CAL.read_text())["dias"] if "reel" in d and "tiktok" not in d["reel"])


def _consentir(dia, ruta, **k):
    e = dia["reel"]
    ruta.write_text(json.dumps({"piezas": {e["pieza"]: {**eleccion(**k), "version": e["version"], "sha256": e["sha256"]}}}))


@pytest.fixture
def cal(ent, monkeypatch, tmp_path):
    monkeypatch.setattr(publicador, "comprobar", lambda e, f, ahora=None: True)
    return _dia(), (lambda e, carpeta, env: ent), tmp_path / "consent.json"


def test_modo_bandeja_no_cambia_nada(cal):
    dia, bajar, cons = cal
    _consentir(dia, cons)                                              # aunque haya consentimiento, sin TIKTOK_MODO=directo no cuenta
    h = Http(); r = tiktok.ejecutar(dia["fecha"], env=REAL, http=h, bajar=bajar, ahora=AHORA)
    assert r["estado"] == "EN_BANDEJA" and "inbox" in h.urls()[0] and "modo_tiktok" not in r
    assert tiktok.ejecutar(None, env={**REAL, "TIKTOK_FASE": "directo"}, http=Http(), bajar=bajar, ahora=AHORA)["estado"] == "MODO_BANDEJA"


def test_directo_la_noche_anterior_no_manda_a_la_bandeja_lo_consentido(cal):
    dia, bajar, cons = cal; _consentir(dia, cons)
    h = Http(); r = tiktok.ejecutar(dia["fecha"], env=DIRECTO, http=h, bajar=bajar, ahora=AHORA, fase="bandeja")
    assert r["estado"] == "PROGRAMADA_DIRECTO" and not h.llamadas
    h = Http(); r = tiktok.ejecutar(dia["fecha"], env=DIRECTO, http=h, bajar=bajar, ahora=AHORA, fase="directo")
    assert r["estado"] == "PUBLICADO" and r["via"] == "directo" and "post/publish/video/init/" in h.urls()


def test_directo_sin_consentimiento_usa_la_bandeja(cal):
    dia, bajar, cons = cal
    h = Http(); r = tiktok.ejecutar(dia["fecha"], env=DIRECTO, http=h, bajar=bajar, ahora=AHORA, fase="bandeja")
    assert r["estado"] == "EN_BANDEJA" and "inbox" in h.urls()[0]
    h = Http(); r = tiktok.ejecutar(dia["fecha"], env=DIRECTO, http=h, bajar=bajar, ahora=AHORA, fase="directo")
    assert r["estado"] == "YA_EN_BANDEJA" and not h.llamadas                # nunca las dos cosas el mismo día


def test_directo_con_impedimento_deja_borrador(cal):
    dia, bajar, cons = cal; _consentir(dia, cons, privacy_level="FOLLOWER_OF_CREATOR")   # ya no está entre las opciones
    h = Http(); r = tiktok.ejecutar(dia["fecha"], env=DIRECTO, http=h, bajar=bajar, ahora=AHORA, fase="directo")
    assert r["estado"] == "EN_BANDEJA" and "opciones" in r["directo_omitido"]
    assert "post/publish/video/init/" not in h.urls()


def test_directo_sin_alcance_video_publish_deja_borrador(cal):
    dia, bajar, cons = cal; _consentir(dia, cons)
    h = Http(error_creador=(401, json.dumps({"error": {"code": "scope_not_authorized", "message": "x"}}).encode()))
    r = tiktok.ejecutar(dia["fecha"], env=DIRECTO, http=h, bajar=bajar, ahora=AHORA, fase="directo")
    assert r["estado"] == "EN_BANDEJA" and "scope_not_authorized" in r["directo_omitido"]


def test_directo_respeta_aprobacion_y_veto(ent, monkeypatch, tmp_path):
    dia = _dia(); _consentir(dia, tmp_path / "consent.json")
    monkeypatch.setattr(publicador, "comprobar", lambda e, f, ahora=None: (_ for _ in ()).throw(publicador.EnPlazoDeVeto("veto")))
    h = Http(); r = tiktok.ejecutar(dia["fecha"], env=DIRECTO, http=h, bajar=lambda e, c, env: ent, ahora=AHORA, fase="directo")
    assert r["estado"] == "EN_PLAZO_DE_VETO" and not h.llamadas


# ── página y consentimiento por issue ────────────────────────────────────────────────────────────────────────────
AHORA_P = datetime(2026, 12, 4, 18, tzinfo=timezone.utc)


def _prog(tmp_path, creador=True):
    sin_red = lambda req, timeout=30: (_ for _ in ()).throw(OSError("sin red"))
    out = tp.preparar({}, dias=7, ahora=AHORA_P, abrir=sin_red, salida=tmp_path / "prog.json", consentimientos=tmp_path / "c.json")
    if creador:
        out["creador"] = {"nickname": "Aquí Dice la Ley", "username": "aquidicelaley", "avatar": None,
                          "privacy_level_options": CREADOR["privacy_level_options"], "comment_disabled": False,
                          "duet_disabled": False, "stitch_disabled": True, "max_video_post_duration_sec": 600}
        (tmp_path / "prog.json").write_text(json.dumps(out, ensure_ascii=False))
    return out


def test_preparar_lista_las_piezas_sin_creator_info_en_modo_bandeja(tmp_path):
    out = _prog(tmp_path, creador=False)
    assert out["modo"] == "bandeja" and out["creador"] is None and "bandeja" in out["creador_motivo"]
    assert out["piezas"] and all(p["publica_utc"] > AHORA_P.isoformat() for p in out["piezas"])
    texto = (tmp_path / "prog.json").read_text()
    assert "access_token" not in texto and "refresh_token" not in texto and "client_secret" not in texto


def _issue(p, **k):
    d = {"tipo": tp.MARCADOR, "accion": "programar", "pieza": p["pieza"], "version": p["version"], "sha256": p["sha256"],
         "creador_username": "aquidicelaley", **{x: v for x, v in eleccion().items() if x != "issue"}}
    d.update(k)
    return f"Texto libre\n\n```json\n{json.dumps(d, ensure_ascii=False)}\n```\n"


def test_consentir_solo_el_dueno_y_con_validacion(tmp_path):
    out = _prog(tmp_path); p = out["piezas"][0]
    kw = dict(ahora=AHORA_P, programacion=tmp_path / "prog.json", archivo=tmp_path / "c.json")
    with pytest.raises(tp.ConsentimientoInvalido, match="solo el responsable"):
        tp.consentir(_issue(p), 1, "otra-persona", "alejandrorenteriasimental-lgtm", **kw)
    for cuerpo, motivo in [(_issue(p, privacy_level=None), "privacidad"), (_issue(p, musica_confirmada=False), "Music"),
                           (_issue(p, version="otra"), "versión"), (_issue(p, permitir_stitch=True), "desactivado"),
                           (_issue(p, divulgacion_comercial=True, contenido_de_marca=True, privacy_level="SELF_ONLY"), "privado"),
                           (_issue(p, divulgacion_comercial=True, contenido_de_marca=True), "Branded"),
                           (_issue(p, creador_username="otra"), "cuenta"), ("sin bloque", "bloque JSON")]:
        with pytest.raises(tp.ConsentimientoInvalido, match=motivo):
            tp.consentir(cuerpo, 2, "alejandrorenteriasimental-lgtm", "alejandrorenteriasimental-lgtm", **kw)
    assert not (tmp_path / "c.json").exists()
    r = tp.consentir(_issue(p), 3, "alejandrorenteriasimental-lgtm", "alejandrorenteriasimental-lgtm", **kw)
    assert r["ok"] and p["pieza"] in r["mensaje"]
    assert tiktok.consentimiento(p["pieza"], p["version"], p["sha256"], tmp_path / "c.json")["issue"] == 3
    tp.consentir(_issue(p, accion="revocar"), 4, "alejandrorenteriasimental-lgtm", "alejandrorenteriasimental-lgtm", **kw)
    assert tiktok.consentimiento(p["pieza"], p["version"], p["sha256"], tmp_path / "c.json") is None


def test_sin_creator_info_no_se_acepta_consentimiento(tmp_path):
    p = _prog(tmp_path, creador=False)["piezas"][0]
    with pytest.raises(tp.ConsentimientoInvalido, match="creator_info"):
        tp.consentir(_issue(p), 1, "dueno", "dueno", ahora=AHORA_P, programacion=tmp_path / "prog.json", archivo=tmp_path / "c.json")


def test_creador_en_modo_bandeja_no_consulta_tiktok():
    h = Http(); cr, motivo = tp.creador({**REAL}, http=h)
    assert cr is None and "bandeja" in motivo and not h.llamadas


# ── sitio estático (GitHub Pages) ────────────────────────────────────────────────────────────────────────────────
SITIO = RAIZ / "sitio"


def test_sitio_cumple_lo_minimo_de_la_revision():
    inicio = (SITIO / "index.html").read_text()
    assert 'href="privacidad.html"' in inicio and 'href="terminos.html"' in inicio   # visibles sin abrir menús
    for f in ("privacidad.html", "terminos.html", "programar.html"):
        t = (SITIO / f).read_text(); assert 'lang="es"' in t and 'lang="en"' in t     # español e inglés
    js = (SITIO / "programar.js").read_text()
    assert "Music Usage Confirmation" in js and "music-usage-confirmation" in js and "bc-policy" in js
    html = (SITIO / "programar.html").read_text() + js
    for prohibido in (r"client_secret\s*[:=]\s*['\"]\w", r"access_token\s*[:=]\s*['\"]\w", r"TIKTOK_CLAVE\s*[:=]"):
        assert not re.search(prohibido, html)                          # nada secreto en el frontend
    assert re.search(r'<option value="" disabled selected', js)        # privacidad sin valor por omisión
    assert "checked" not in re.sub(r"\.checked", "", js)               # ninguna interacción marcada de inicio
