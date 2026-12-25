"""TikTok: envío del Reel aprobado del día siguiente a la BANDEJA de @aquidicelaley como borrador (Content Posting API,
permiso video.upload). El responsable lo publica desde la app (abre el borrador, pega el texto y toca «Publicar»).

Decisión del responsable (2-11-2026): publicar en todas las redes; en TikTok, mientras la app no pase la auditoría de
TikTok (sin ella, la publicación directa por API queda privada), el sistema deja el borrador y le recuerda publicarlo.
Mismo método que usa Cronista Imposible, pero con app, credenciales y archivos propios de Aquí Dice la Ley.

Reglas:
  · Solo versiones aprobadas exactas y fuera del plazo de veto (publicador.comprobar), igual que Facebook.
  · Versión larga (16-11-2026): si el calendario trae dia["reel"]["tiktok"] aprobada, fuera de veto y con su huella, se
    envía esa (más de 60 s, programa de Recompensas); si no, el Reel normal. Nunca las dos el mismo día.
  · Modo real solo con PUBLICAR=1, LANZAMIENTO_AUTORIZADO=SI, TIKTOK=1, los secretos TIKTOK_CLIENT_KEY,
    TIKTOK_CLIENT_SECRET, TIKTOK_CLAVE y el archivo cifrado de tokens (estado/tiktok_token.enc). Sin eso, simula.
  · Tokens: TikTok puede entregar una clave de renovación nueva en cada renovación. Se guarda CIFRADA (Fernet con una
    llave derivada de TIKTOK_CLAVE, que solo vive en los secretos) en estado/tiktok_token.enc y se confirma en git en
    cada ejecución, para no perderla. Nunca se imprime ni se registra en claro.
  · Idempotencia: marca «…-tt» en estado/operaciones.jsonl. Un envío sin confirmación no se repite solo (AMBIGUA).
  · Un error de TikTok no detiene Facebook, Instagram ni YouTube (corre en su propio flujo, tiktok.yml).
  · Modo DIRECTO (3-12-2026, preparado para después de la auditoría de TikTok; docs/tiktok_auditoria.md): solo si
    data/lanzamiento.json trae TIKTOK_MODO="directo" Y la pieza exacta (pieza, versión y huella) tiene el consentimiento
    del responsable registrado en estado/tiktok_consentimientos.json (página «Programar publicaciones» → issue →
    tiktok-consentimiento.yml). Entonces, a su hora (fase «directo»), se consulta creator_info, se valida lo elegido
    (privacidad dentro de privacy_level_options, interacciones, divulgación comercial, duración ≤
    max_video_post_duration_sec) y se publica con /post/publish/video/init/ (alcance video.publish). Sin consentimiento,
    o con cualquier impedimento previo a la subida, se usa la bandeja como hoy. Por omisión: TIKTOK_MODO="bandeja".
Costo: 0 MXN.

Uso: python sistema/tiktok.py [AAAA-MM-DD]     (fecha del calendario a enviar; por omisión, mañana en CDMX)
     TIKTOK_FASE=directo python sistema/tiktok.py   (publicación directa de HOY; solo actúa con TIKTOK_MODO=directo)
"""
import base64, hashlib, json, os, re, sys, time, urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publicar, publicador
from publicar import SinRed, marca, operacion, registrar

RAIZ = Path(__file__).resolve().parent.parent
TOKENS = RAIZ / "estado" / "tiktok_token.enc"
CONSENTIMIENTOS = RAIZ / "estado" / "tiktok_consentimientos.json"
API = "https://open.tiktokapis.com/v2"
TOKEN_URL = f"{API}/oauth/token/"
SECRETOS = ("TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET", "TIKTOK_CLAVE")


class ErrorTikTok(Exception):
    def __init__(self, estado, mensaje, transitorio=False):
        super().__init__(f"HTTP {estado}: {mensaje}"); self.estado = estado; self.transitorio = transitorio


class TikTokAmbigua(Exception): pass


# ── tokens cifrados ──────────────────────────────────────────────────────────────────────────────────────────────
def _fernet(clave):
    from cryptography.fernet import Fernet
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(("aquidicelaley-tiktok:" + clave).encode()).digest()))


def leer_tokens(clave, archivo=None):
    archivo = Path(archivo or TOKENS)
    if not archivo.exists(): return None
    return json.loads(_fernet(clave).decrypt(archivo.read_bytes()))


def guardar_tokens(clave, datos, archivo=None):
    archivo = Path(archivo or TOKENS); archivo.parent.mkdir(parents=True, exist_ok=True)
    guardar = {k: datos[k] for k in ("access_token", "refresh_token", "open_id", "expira", "renovacion_expira", "scope") if k in datos}
    archivo.write_bytes(_fernet(clave).encrypt(json.dumps(guardar).encode()))


def _json(estado, cuerpo):
    try: d = json.loads(cuerpo or b"{}")
    except ValueError: raise ErrorTikTok(estado, f"respuesta no JSON: {cuerpo[:120]!r}", transitorio=estado >= 500)
    err = d.get("error")
    codigo = err.get("code") if isinstance(err, dict) else err
    if estado >= 400 or (codigo and codigo != "ok"):
        msg = (err.get("message") if isinstance(err, dict) else None) or d.get("error_description") or str(codigo)
        raise ErrorTikTok(estado, f"{codigo}: {msg}", transitorio=estado >= 500 or estado == 429 or codigo == "rate_limit_exceeded")
    return d


def _con_vencimientos(d, ahora):
    return {**d, "expira": (ahora + timedelta(seconds=int(d.get("expires_in", 0)))).isoformat(),
            "renovacion_expira": (ahora + timedelta(seconds=int(d.get("refresh_expires_in", 0)))).isoformat()}


def canjear_codigo(env, codigo, redirect_uri, http=publicar.http_real, archivo=None, ahora=None):
    """Conexión inicial (una vez): canjea el código de autorización de OAuth por tokens y los guarda cifrados."""
    datos = urllib.parse.urlencode({"client_key": env["TIKTOK_CLIENT_KEY"], "client_secret": env["TIKTOK_CLIENT_SECRET"],
                                    "code": codigo, "grant_type": "authorization_code", "redirect_uri": redirect_uri}).encode()
    d = _json(*http("POST", TOKEN_URL, {"Content-Type": "application/x-www-form-urlencoded"}, datos))
    guardar_tokens(env["TIKTOK_CLAVE"], _con_vencimientos(d, ahora or datetime.now(timezone.utc)), archivo)
    return {"open_id": d.get("open_id"), "alcances": d.get("scope")}


def token_vigente(env, http=publicar.http_real, archivo=None, ahora=None):
    """Devuelve un token de acceso válido; si vence en menos de 1 h, lo renueva y guarda la clave de renovación nueva."""
    ahora = ahora or datetime.now(timezone.utc)
    t = leer_tokens(env["TIKTOK_CLAVE"], archivo)
    if not t: raise ErrorTikTok(0, "sin tokens: falta la conexión inicial (tiktok-conectar.yml)")
    if datetime.fromisoformat(t["expira"]) - ahora > timedelta(hours=1): return t["access_token"]
    if datetime.fromisoformat(t["renovacion_expira"]) <= ahora:
        raise ErrorTikTok(0, "la clave de renovación venció: repetir la conexión inicial (tiktok-conectar.yml)")
    datos = urllib.parse.urlencode({"client_key": env["TIKTOK_CLIENT_KEY"], "client_secret": env["TIKTOK_CLIENT_SECRET"],
                                    "grant_type": "refresh_token", "refresh_token": t["refresh_token"]}).encode()
    d = _json(*http("POST", TOKEN_URL, {"Content-Type": "application/x-www-form-urlencoded"}, datos))
    guardar_tokens(env["TIKTOK_CLAVE"], _con_vencimientos({**t, **d}, ahora), archivo)
    return d["access_token"]


# ── envío a la bandeja ───────────────────────────────────────────────────────────────────────────────────────────
def modo_tiktok(env=os.environ, archivo=None):
    modo, motivo = publicar.modo_operacion(env)
    if modo != "real": return "simulacion", motivo
    if env.get("TIKTOK") != "1": return "simulacion", "TIKTOK distinto de 1"
    faltan = [k for k in SECRETOS if not env.get(k)]
    if faltan: return "simulacion", f"faltan secretos de TikTok: {', '.join(faltan)}"
    if not Path(archivo or TOKENS).exists(): return "simulacion", "falta la conexión inicial de TikTok (tiktok-conectar.yml)"
    return "real", "condiciones de lanzamiento y de TikTok cumplidas"


def enviar_a_bandeja(pieza_id, mp4, huella, modo=None, env=os.environ, http=publicar.http_real, libro=None, archivo=None,
                     dormir=time.sleep, ahora=None):
    etiqueta = marca(pieza_id, huella) + "-tt"
    if env.get("TIKTOK_REENVIO"): etiqueta += "-r" + env["TIKTOK_REENVIO"]   # 23-11: reenvío manual pedido por el responsable
    if modo is None: modo, motivo = modo_tiktok(env, archivo)
    else: motivo = "modo indicado por quien llama"
    base = {"pieza": pieza_id, "marca": etiqueta, "modo": modo, "formato": "reel", "red": "tiktok"}
    if modo == "simulacion":
        if (operacion(etiqueta, "simulacion", libro) or {}).get("fase") != "SIMULADA":
            registrar({**base, "fase": "SIMULADA", "motivo": motivo}, libro)
        return {"estado": "SIMULADO", "marca": etiqueta, "motivo": motivo}
    op = operacion(etiqueta, "real", libro) or {}
    if op.get("fase") == "CONFIRMADA": return {"estado": "EN_BANDEJA", "publish_id": op["publish_id"], "marca": etiqueta, "origen": "libro"}
    if op.get("fase") in ("SUBIENDO", "AMBIGUA"):
        if op.get("fase") == "SUBIENDO": registrar({**base, "fase": "AMBIGUA", "motivo": "envío previo sin confirmación"}, libro)
        raise TikTokAmbigua(f"{pieza_id}: envío previo a TikTok sin confirmación; revisar la bandeja antes de reintentar")
    tok = token_vigente(env, http, archivo, ahora)
    datos = Path(mp4).read_bytes(); n = len(datos)
    cab = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"}
    ini = _json(*http("POST", f"{API}/post/publish/inbox/video/init/", cab,
                      json.dumps({"source_info": {"source": "FILE_UPLOAD", "video_size": n, "chunk_size": n, "total_chunk_count": 1}}).encode()))
    pid, url = ini["data"]["publish_id"], ini["data"]["upload_url"]
    registrar({**base, "fase": "SUBIENDO", "publish_id": pid}, libro)
    try:
        est, cuerpo = http("PUT", url, {"Content-Type": "video/mp4", "Content-Range": f"bytes 0-{n - 1}/{n}", "Content-Length": str(n)}, datos, timeout=600)
        if est >= 400: _json(est, cuerpo)
        estado = "PROCESSING_UPLOAD"
        for _ in range(18):
            s = _json(*http("POST", f"{API}/post/publish/status/fetch/", cab, json.dumps({"publish_id": pid}).encode()))
            estado = (s.get("data") or {}).get("status", estado)
            if estado in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE", "FAILED"): break
            dormir(10)
    except SinRed as e:
        registrar({**base, "fase": "AMBIGUA", "publish_id": pid, "error": str(e)}, libro)
        raise TikTokAmbigua(f"{pieza_id}: envío sin respuesta: {e}")
    except ErrorTikTok as e:
        registrar({**base, "fase": "AMBIGUA" if e.transitorio else "FALLIDA", "publish_id": pid, "error": str(e)}, libro); raise
    if estado == "FAILED":
        registrar({**base, "fase": "FALLIDA", "publish_id": pid, "estado_remoto": estado}, libro)
        raise ErrorTikTok(200, f"TikTok rechazó el video ({pid})")
    if estado not in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE"):
        registrar({**base, "fase": "AMBIGUA", "publish_id": pid, "estado_remoto": estado}, libro)
        raise TikTokAmbigua(f"{pieza_id}: TikTok sigue procesando ({estado}); revisar la bandeja")
    registrar({**base, "fase": "CONFIRMADA", "publish_id": pid, "estado_remoto": estado}, libro)
    return {"estado": "EN_BANDEJA", "publish_id": pid, "marca": etiqueta, "origen": "inbox"}


# ── publicación directa (Direct Post; requiere auditoría de TikTok y el alcance video.publish) ─────────────────────
MODOS = ("bandeja", "directo")
PRIVACIDADES = ("PUBLIC_TO_EVERYONE", "MUTUAL_FOLLOW_FRIENDS", "FOLLOWER_OF_CREATOR", "SELF_ONLY")
MAX_TITULO = 2200                       # runas UTF-16 (referencia de Direct Post)
TRAMO = 10 * 1024 * 1024                # subida en tramos solo si el archivo pasa de 64 MB (reglas de Media Transfer)


class NoPublicable(Exception):
    """Impedimento ANTES de enviar contenido a TikTok (no hay nada que reintentar a ciegas)."""


def modo_publicacion(env=os.environ):
    """«bandeja» (por omisión, flujo actual) o «directo» (solo con TIKTOK_MODO=directo en data/lanzamiento.json)."""
    m = (env.get("TIKTOK_MODO") or "bandeja").strip().lower()
    return m if m in MODOS else "bandeja"


def consentimiento(pieza_id, version, sha256=None, archivo=None):
    """Consentimiento vigente del responsable para ESA versión exacta (y ese archivo, si se da la huella)."""
    archivo = Path(archivo or CONSENTIMIENTOS)
    if not archivo.exists(): return None
    try: c = (json.loads(archivo.read_text()).get("piezas") or {}).get(pieza_id)
    except ValueError: return None
    if not c or c.get("revocado") or c.get("version") != version: return None
    if sha256 and c.get("sha256") and c["sha256"] != sha256: return None
    if c.get("musica_confirmada") is not True: return None
    return c


def _utf16(t): return len(t.encode("utf-16-le")) // 2


def duracion_mp4(ruta):
    """Duración en segundos leyendo el átomo mvhd del MP4 (sin ffprobe). None si no se puede leer."""
    import struct
    try: b = Path(ruta).read_bytes()
    except OSError: return None
    def cajas(ini, fin):
        i = ini
        while i + 8 <= fin:
            tam, tipo = struct.unpack(">I4s", b[i:i + 8]); cab = 8
            if tam == 1: tam = struct.unpack(">Q", b[i + 8:i + 16])[0]; cab = 16
            elif tam == 0: tam = fin - i
            if tam < cab: return
            yield tipo, i + cab, i + tam
            i += tam
    for tipo, a, z in cajas(0, len(b)):
        if tipo != b"moov": continue
        for t2, a2, z2 in cajas(a, z):
            if t2 != b"mvhd": continue
            v = b[a2]
            if v == 1: escala, dur = struct.unpack(">IQ", b[a2 + 20:a2 + 32])
            else: escala, dur = struct.unpack(">II", b[a2 + 12:a2 + 20])
            return dur / escala if escala else None
    return None


def consultar_creador(tok, http=publicar.http_real):
    """POST /v2/post/publish/creator_info/query/ (alcance video.publish). Lanza ErrorTikTok si TikTok no permite publicar."""
    cab = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"}
    return _json(*http("POST", f"{API}/post/publish/creator_info/query/", cab, b"{}")).get("data") or {}


def info_post(creador, c, duracion=None):
    """Arma post_info con lo que el responsable eligió para la pieza y lo valida contra creator_info (reglas de UX de las
    Content Sharing Guidelines). Lanza NoPublicable con el motivo si algo no cuadra."""
    opciones = creador.get("privacy_level_options") or []
    priv = c.get("privacy_level")
    if priv not in PRIVACIDADES: raise NoPublicable(f"privacidad no elegida o inválida ({priv!r})")
    if priv not in opciones: raise NoPublicable(f"la privacidad elegida ({priv}) ya no está entre las opciones de la cuenta {opciones}")
    tope = creador.get("max_video_post_duration_sec")
    if tope and duracion and duracion > float(tope): raise NoPublicable(f"el video dura {duracion:.1f} s y la cuenta admite {tope} s")
    titulo = c.get("titulo") or ""
    if not titulo.strip(): raise NoPublicable("texto vacío")
    if _utf16(titulo) > MAX_TITULO: raise NoPublicable(f"el texto pasa de {MAX_TITULO} caracteres")
    comercial = bool(c.get("divulgacion_comercial"))
    tu_marca, de_marca = bool(c.get("tu_marca")), bool(c.get("contenido_de_marca"))
    if comercial and not (tu_marca or de_marca): raise NoPublicable("divulgación comercial activa sin indicar «Tu marca» o «Contenido de marca»")
    if not comercial: tu_marca = de_marca = False
    if de_marca and priv == "SELF_ONLY": raise NoPublicable("el contenido de marca no puede publicarse como privado")
    return {"title": titulo, "privacy_level": priv,
            "disable_comment": bool(creador.get("comment_disabled")) or not c.get("permitir_comentarios"),
            "disable_duet": bool(creador.get("duet_disabled")) or not c.get("permitir_duo"),
            "disable_stitch": bool(creador.get("stitch_disabled")) or not c.get("permitir_stitch"),
            "brand_content_toggle": de_marca, "brand_organic_toggle": tu_marca,
            "is_aigc": bool(c.get("is_aigc", True))}


def _tramos(n):
    if n <= 64 * 1024 * 1024: return n, 1
    return TRAMO, n // TRAMO                     # el último tramo absorbe el resto (≤ 128 MB)


def publicar_directo(pieza_id, mp4, huella, c, modo=None, env=os.environ, http=publicar.http_real, libro=None, archivo=None,
                     dormir=time.sleep, ahora=None):
    """Direct Post de la versión aprobada con el consentimiento c. Idempotente (marca «…-ttd»)."""
    etiqueta = marca(pieza_id, huella) + "-ttd"
    if modo is None: modo, motivo = modo_tiktok(env, archivo)
    else: motivo = "modo indicado por quien llama"
    base = {"pieza": pieza_id, "marca": etiqueta, "modo": modo, "formato": "reel", "red": "tiktok", "via": "directo",
            "consentimiento": c.get("issue")}
    if modo == "simulacion":
        if (operacion(etiqueta, "simulacion", libro) or {}).get("fase") != "SIMULADA":
            registrar({**base, "fase": "SIMULADA", "motivo": motivo}, libro)
        return {"estado": "SIMULADO", "marca": etiqueta, "motivo": motivo, "via": "directo"}
    op = operacion(etiqueta, "real", libro) or {}
    if op.get("fase") == "CONFIRMADA": return {"estado": "PUBLICADO", "publish_id": op["publish_id"], "marca": etiqueta, "origen": "libro", "via": "directo"}
    if op.get("fase") in ("SUBIENDO", "AMBIGUA"):
        if op.get("fase") == "SUBIENDO": registrar({**base, "fase": "AMBIGUA", "motivo": "publicación previa sin confirmación"}, libro)
        raise TikTokAmbigua(f"{pieza_id}: publicación directa previa sin confirmación; revisar el perfil antes de reintentar")
    try:
        tok = token_vigente(env, http, archivo, ahora)
        creador = consultar_creador(tok, http)                     # siempre la información más reciente, justo antes de publicar
    except ErrorTikTok as x:                                       # TikTok pide detener e intentar después; nada se ha enviado
        raise NoPublicable(f"creator_info: {x}")
    post_info = info_post(creador, c, duracion_mp4(mp4))
    datos = Path(mp4).read_bytes(); n = len(datos); tramo, total = _tramos(n)
    cab = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"}
    ini = _json(*http("POST", f"{API}/post/publish/video/init/", cab, json.dumps(
        {"post_info": post_info, "source_info": {"source": "FILE_UPLOAD", "video_size": n, "chunk_size": tramo, "total_chunk_count": total}},
        ensure_ascii=False).encode()))
    pid, url = ini["data"]["publish_id"], ini["data"]["upload_url"]
    registrar({**base, "fase": "SUBIENDO", "publish_id": pid, "privacidad": post_info["privacy_level"]}, libro)
    try:
        for i in range(total):
            a = i * tramo; z = n - 1 if i == total - 1 else a + tramo - 1
            est, cuerpo = http("PUT", url, {"Content-Type": "video/mp4", "Content-Range": f"bytes {a}-{z}/{n}", "Content-Length": str(z - a + 1)},
                               datos[a:z + 1], timeout=600)
            if est >= 400: _json(est, cuerpo)
        estado, falla = "PROCESSING_UPLOAD", None
        for _ in range(30):
            s = _json(*http("POST", f"{API}/post/publish/status/fetch/", cab, json.dumps({"publish_id": pid}).encode()))
            d = s.get("data") or {}; estado = d.get("status", estado); falla = d.get("fail_reason")
            if estado in ("PUBLISH_COMPLETE", "FAILED"): break
            dormir(10)
    except SinRed as e:
        registrar({**base, "fase": "AMBIGUA", "publish_id": pid, "error": str(e)}, libro)
        raise TikTokAmbigua(f"{pieza_id}: publicación sin respuesta: {e}")
    except ErrorTikTok as e:
        registrar({**base, "fase": "AMBIGUA" if e.transitorio else "FALLIDA", "publish_id": pid, "error": str(e)}, libro); raise
    if estado == "FAILED":
        registrar({**base, "fase": "FALLIDA", "publish_id": pid, "estado_remoto": estado, "error": falla}, libro)
        raise ErrorTikTok(200, f"TikTok rechazó la publicación ({pid}): {falla}")
    if estado != "PUBLISH_COMPLETE":
        registrar({**base, "fase": "AMBIGUA", "publish_id": pid, "estado_remoto": estado}, libro)
        raise TikTokAmbigua(f"{pieza_id}: TikTok sigue procesando ({estado}); revisar el perfil")
    registrar({**base, "fase": "CONFIRMADA", "publish_id": pid, "estado_remoto": estado}, libro)
    return {"estado": "PUBLICADO", "publish_id": pid, "marca": etiqueta, "origen": "directo", "via": "directo",
            "privacidad": post_info["privacy_level"]}


def _version_larga(e, carpeta, env, bajar, ahora, res):
    """Versión larga solo para TikTok (16-11-2026, sistema/tiktok_largo.py): se usa si el calendario la tiene para ESTA
    versión del Reel, está aprobada en su versión exacta, terminó su plazo de veto y el archivo descargado tiene su huella.
    Si algo no se cumple, se registra el motivo y se envía el Reel normal, como siempre."""
    v = e.get("tiktok")
    if not v: return None, None
    if v.get("de_version") != e.get("version"):
        res["variante_omitida"] = f'{v.get("pieza")}: deriva de otra versión del Reel ({v.get("de_version")})'; return None, None
    try:
        publicador.comprobar_decision(e, ahora)          # la variante hereda el contenido del Reel: si el Reel no vale (veto), ella tampoco
        f = bajar(v, carpeta, env); publicador.comprobar(v, f, ahora)
        return v, f
    except (publicador.EnPlazoDeVeto, publicador.NoAprobada, OSError, KeyError, ValueError) as x:
        res["variante_omitida"] = f"{v.get('pieza')}: {x}"[:300]
        return None, None


def _ya_enviado(e, env):
    """Si el Reel o su versión larga ya se envió (o quedó sin confirmación) en modo real, esa es la pieza del día: nunca
    se mandan las dos a la bandeja ni se reintenta a ciegas un envío ambiguo."""
    modo = modo_tiktok(env)[0]
    for x in [y for y in (e.get("tiktok"), e) if y]:
        op = operacion(marca(x["pieza"], x["version"]) + "-tt", modo) or {}
        if modo == "real" and op.get("fase") in ("CONFIRMADA", "SUBIENDO", "AMBIGUA"): return x
    return None


ADELANTO_MAX_DIAS = 3

# 13-12: texto corto para TikTok. Los hashtags no admiten acentos (TikTok borró la «í» de #AquíDiceLaLey → #AquDicelaLey).
TEMAS_HASHTAG = [("trabaj|despid|salari|patr|vacacion|aguinaldo|jornada|IMSS|utilidades|renuncia|incapacidad", "#derechoslaborales #trabajo"),
                 ("polic|detenid|Ministerio P|cateo|prisi|juez|delito|abogado|flagrancia|sentencia", "#tusderechos #justicia"),
                 ("compra|precio|tienda|consumidor|Profeco|garant|proveedor", "#derechosdelconsumidor #profeco"),
                 ("Constituci", "#constitucion")]


def texto_tiktok(pieza_id, copy_completo=None):
    """Descripción para TikTok (≤ 600 caracteres): pregunta-gancho, respuesta breve con su fuente, aviso y hashtags
    sin acentos. Solo reordena y recorta el texto ya aprobado (no agrega afirmaciones nuevas)."""
    import unicodedata
    if publicador.fase2.es_fase2(pieza_id):           # 25-12: la fase 2 ya tiene su copy definitivo de TikTok (copys_fase2.json)
        return publicador.fase2.copy_de(pieza_id, "tiktok")[:600]
    c = copy_completo if copy_completo is not None else publicador.texto(pieza_id)
    try:
        g = json.loads((publicador.RAIZ / "piezas" / pieza_id / "guion.json").read_text())
        titulo = g.get("titulo") or ""
        f1 = next(iter((g.get("fuentes") or {}).values()), {}) if isinstance(g.get("fuentes"), dict) else {}
        cita_fuente = f1.get("cita", "")
    except Exception:
        titulo, cita_fuente = "", ""
    parrafos = [x.strip() for x in c.split("\n\n") if x.strip()]
    fuente = next((x for x in parrafos if x.startswith("Fuente")), "") or (f"Fuente: {cita_fuente}." if cita_fuente else "")
    cuerpo = [x for x in parrafos if not x.startswith(("Fuente", "Esto es información general")) and x != titulo]
    resp = cuerpo[0] if cuerpo else ""
    if len(resp) > 300: resp = resp[:297].rsplit(" ", 1)[0] + "…"
    tags = ["#AquiDiceLaLey"]
    for patron, t in TEMAS_HASHTAG:
        if re.search(patron, c): tags.append(t); break
    tags += ["#leyesmexico", "#mexico"]
    lim = lambda x: unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode()
    partes = [titulo, resp, fuente, "Información general, no asesoría legal.", " ".join(lim(t) for t in tags)]
    return "\n\n".join(x for x in partes if x)[:600]



def siguiente_sin_enviar(desde, env, cal=None, ver=None):
    """4-12: TikTok lleva su propia secuencia (el responsable publica a mano y puede ir adelantado). Cada noche se manda
    la PRIMERA pieza del calendario, a partir de mañana, que aún no esté en la bandeja; nunca más de ADELANTO_MAX_DIAS
    por delante ni dos veces la misma. Si todo está enviado en ese tramo, devuelve None (no se manda nada nuevo)."""
    ver = ver or _ya_enviado
    dias = {d["fecha"]: d for d in (cal or json.loads(publicador.CAL.read_text()))["dias"]}
    for n in range(ADELANTO_MAX_DIAS):
        f = (desde + timedelta(days=n)).isoformat()
        d = dias.get(f)
        if not d or "reel" not in d: return f
        if not ver(d["reel"], env): return f
    return None


def ejecutar(fecha=None, env=os.environ, http=publicar.http_real, bajar=publicador.descargar, carpeta="/tmp/tiktok", ahora=None,
             fase=None, consentimientos=None):
    """fase «bandeja» (cada noche, pieza de MAÑANA; flujo de siempre) o «directo» (a la hora de publicar, pieza de HOY;
    solo hace algo con TIKTOK_MODO=directo). En modo directo, la noche anterior NO se manda a la bandeja la pieza que ya
    tiene consentimiento: se publica sola a su hora. Lo que no tiene consentimiento sigue el camino de la bandeja."""
    ahora = ahora or datetime.now(timezone.utc)
    fase = fase or env.get("TIKTOK_FASE") or "bandeja"
    directo = modo_publicacion(env) == "directo"
    if fase == "directo" and not directo:
        return {"ahora": ahora.isoformat(timespec="minutes"), "red": "tiktok", "fase": fase, "estado": "MODO_BANDEJA"}
    hoy = ahora.astimezone(publicador.MX).date()
    if not fecha and fase != "directo":
        fecha = siguiente_sin_enviar(hoy + timedelta(days=1), env)
    fecha = fecha or (hoy if fase == "directo" else hoy + timedelta(days=1)).isoformat()
    res = {"ahora": ahora.isoformat(timespec="minutes"), "fecha": fecha, "red": "tiktok"}
    if directo: res.update(modo_tiktok="directo", fase=fase)
    p = publicador.pausado(env)
    if p: return {**res, "pausa": p}
    dia = next((d for d in json.loads(publicador.CAL.read_text())["dias"] if d["fecha"] == fecha), None)
    if not dia: return {**res, "estado": "SIN_REEL_EN_CALENDARIO"}
    desde = publicador.desde_efectivo(env, json.loads(publicador.CAL.read_text()))   # 16-11: el responsable incluyó TikTok en el adelanto
    if desde and fecha < desde: return {**res, "estado": "SIN_AUTORIZACION_DE_PUBLICACION"}
    if env.get("PUBLICAR_HASTA") and fecha > env["PUBLICAR_HASTA"]: return {**res, "estado": "SIN_AUTORIZACION_DE_PUBLICACION"}
    if "reel" not in dia: return {**res, "estado": "SIN_REEL_EN_CALENDARIO"}
    e = dia["reel"]; res.update(pieza=e["pieza"], version=e["version"], variante="reel")
    try:
        previo = None if env.get("TIKTOK_REENVIO") else _ya_enviado(e, env)
        if previo:                                    # idempotencia: una sola pieza por día en la bandeja (Reel o versión larga)
            if fase == "directo":                     # ya hay borrador en la bandeja: no se publica además en directo
                res.update(pieza=previo["pieza"], version=previo["version"], estado="YA_EN_BANDEJA"); return res
            r = enviar_a_bandeja(previo["pieza"], None, previo["version"], env=env, http=http, ahora=ahora)
            res.update(pieza=previo["pieza"], version=previo["version"], variante="larga" if previo is not e else "reel")
        else:
            elegido, f = _version_larga(e, carpeta, env, bajar, ahora, res)
            if elegido is None:
                elegido = e; f = bajar(e, carpeta, env); publicador.comprobar(e, f, ahora)
            res.update(pieza=elegido["pieza"], version=elegido["version"], variante="larga" if elegido is not e else "reel")
            c = consentimiento(elegido["pieza"], elegido["version"], elegido.get("sha256"), consentimientos) if directo else None
            if directo and c and fase != "directo":
                res["estado"] = "PROGRAMADA_DIRECTO"; res["consentimiento"] = c.get("issue"); return res
            r = None
            if directo and c:
                try:
                    r = publicar_directo(elegido["pieza"], f, elegido["version"], c, env=env, http=http, ahora=ahora)
                except NoPublicable as x:            # nada se envió a TikTok: se deja el borrador en la bandeja, como hoy
                    res["directo_omitido"] = str(x)[:300]
            elif directo and fase == "directo":
                res["directo_omitido"] = "sin consentimiento registrado para esta versión exacta"
            if r is None:
                r = enviar_a_bandeja(elegido["pieza"], f, elegido["version"], env=env, http=http, ahora=ahora)
        res["estado"] = r["estado"]
        if r.get("via"): res["via"] = r["via"]
        res["copy"] = publicador.texto(e["pieza"])        # el recordatorio lo entrega al responsable para pegarlo (mismo texto del Reel)
        res["copy_tiktok"] = texto_tiktok(e["pieza"], res["copy"])
    except publicador.EnPlazoDeVeto as x: res["estado"] = "EN_PLAZO_DE_VETO"; res["detalle"] = str(x)
    except publicador.NoAprobada as x: res["estado"] = "NO_APROBADA"; res["error"] = str(x)
    except (ErrorTikTok, TikTokAmbigua, SinRed) as x: res["estado"] = "ERROR"; res["error"] = str(x)
    return res


if __name__ == "__main__":
    r = ejecutar(sys.argv[1] if len(sys.argv) > 1 else None, env=publicador.con_autorizacion(os.environ))
    if r.get("estado") == "MODO_BANDEJA":                # fase «directo» con el modo de siempre: nada que hacer ni registrar
        print(json.dumps(r, ensure_ascii=False)); sys.exit(0)
    out = RAIZ / "registro" / "tiktok.jsonl"; out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a") as h: h.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in r.items() if k != "copy"}, ensure_ascii=False, indent=1))
