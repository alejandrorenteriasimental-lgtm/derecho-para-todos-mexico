"""TikTok · página «Programar publicaciones» (publicación directa tras la auditoría de TikTok; docs/tiktok_auditoria.md).

La página es estática (GitHub Pages, carpeta sitio/) y NUNCA ve secretos ni tokens. El intercambio es así:

  preparar   (tiktok-programacion.yml)  → escribe estado/tiktok_programacion.json: las piezas aprobadas de los próximos
             días (pieza, versión, huella, texto, video de vista previa) y, solo en modo directo con conexión real, la
             información del creador (creator_info: apodo, avatar, opciones de privacidad, interacciones permitidas y
             duración máxima). La página lo lee.
  consentir  (tiktok-consentimiento.yml) → la página abre un issue prellenado con lo que el responsable eligió para UNA
             pieza (privacidad sin valor por omisión, comentarios/dúo/stitch, divulgación comercial, texto) y su
             consentimiento expreso (Music Usage Confirmation). El flujo solo acepta issues abiertos por el dueño del
             repositorio; valida contra la programación vigente y lo guarda en estado/tiktok_consentimientos.json.
             sistema/tiktok.py solo publica en directo las piezas con ese consentimiento (y con TIKTOK_MODO=directo).

Uso: python sistema/tiktok_programar.py preparar [días]
     python sistema/tiktok_programar.py consentir      (lee ISSUE_BODY, ISSUE_NUMBER, ISSUE_AUTHOR, REPO_OWNER)
Costo: 0 MXN.
"""
import base64, json, os, re, sys, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publicar, publicador, tiktok

RAIZ = Path(__file__).resolve().parent.parent
PROGRAMACION = RAIZ / "estado" / "tiktok_programacion.json"
REPO = "alejandrorenteriasimental-lgtm/derecho-para-todos-mexico"
HORA_TIKTOK = "20:00"          # hora de publicación en TikTok (la misma del recordatorio actual)
HORA_DIRECTO = "19:53"         # corrida de tiktok.yml que publica en directo (cron 53 1 * * * UTC)
CORTE = "20:30"                # la noche anterior: antes de que tiktok.yml (20:41) mande el borrador a la bandeja
MARCADOR = "adl-tiktok-consentimiento"
CAMPOS_BOOL = ("permitir_comentarios", "permitir_duo", "permitir_stitch", "divulgacion_comercial", "tu_marca",
               "contenido_de_marca", "is_aigc", "musica_confirmada", "politica_contenido_de_marca_confirmada")


class ConsentimientoInvalido(Exception): pass


# ── preparar ─────────────────────────────────────────────────────────────────────────────────────────────────────
def pieza_esperada(e):
    """La pieza que tiktok.py mandaría ese día: la versión larga si existe y deriva de esta versión del Reel; si no, el Reel."""
    v = e.get("tiktok")
    if v and v.get("de_version") == e.get("version"): return v, "larga"
    return e, "reel"


def _avatar(url, abrir=urllib.request.urlopen):
    """El avatar de creator_info caduca en 2 h: se guarda incrustado (data URI) para que la página lo siga mostrando."""
    if not url: return None
    try:
        with abrir(urllib.request.Request(url), timeout=30) as r:
            tipo = r.headers.get("Content-Type", "image/jpeg").split(";")[0]
            datos = r.read(300_000)
        return f"data:{tipo};base64,{base64.b64encode(datos).decode()}"
    except Exception:
        return None


def url_video(x, env, repo, abrir=urllib.request.urlopen):
    """Dirección pública del MP4 aprobado (asset del release) para la vista previa. None si no se puede saber."""
    if not x.get("asset_id"): return None
    cab = {"Accept": "application/vnd.github+json"}
    if env.get("GITHUB_TOKEN"): cab["Authorization"] = f'Bearer {env["GITHUB_TOKEN"]}'
    try:
        with abrir(urllib.request.Request(f'https://api.github.com/repos/{repo}/releases/assets/{x["asset_id"]}', headers=cab), timeout=30) as r:
            return json.loads(r.read()).get("browser_download_url")
    except Exception:
        return None


def creador(env, http=publicar.http_real, abrir=urllib.request.urlopen, archivo=None):
    """creator_info solo en modo directo con conexión real; si no, (None, motivo). Nunca devuelve tokens."""
    if tiktok.modo_publicacion(env) != "directo": return None, "TIKTOK_MODO=bandeja: la publicación directa no está activa"
    if env.get("TIKTOK") != "1": return None, "TIKTOK distinto de 1"
    faltan = [k for k in tiktok.SECRETOS if not env.get(k)]          # leer creator_info no publica nada: no exige PUBLICAR ni Meta
    if faltan: return None, f"faltan secretos de TikTok: {', '.join(faltan)}"
    if not Path(archivo or tiktok.TOKENS).exists(): return None, "falta la conexión inicial de TikTok (tiktok-conectar.yml)"
    try:
        d = tiktok.consultar_creador(tiktok.token_vigente(env, http, archivo), http)
    except (tiktok.ErrorTikTok, publicar.SinRed) as x:
        return None, f"creator_info: {x}"[:300]
    return {"nickname": d.get("creator_nickname"), "username": d.get("creator_username"),
            "avatar": _avatar(d.get("creator_avatar_url"), abrir),
            "privacy_level_options": d.get("privacy_level_options") or [],
            "comment_disabled": bool(d.get("comment_disabled")), "duet_disabled": bool(d.get("duet_disabled")),
            "stitch_disabled": bool(d.get("stitch_disabled")),
            "max_video_post_duration_sec": d.get("max_video_post_duration_sec"),
            "consultado": datetime.now(timezone.utc).isoformat(timespec="seconds")}, None


def preparar(env=os.environ, dias=7, ahora=None, http=publicar.http_real, abrir=urllib.request.urlopen, salida=None,
             consentimientos=None, archivo=None):
    ahora = ahora or datetime.now(timezone.utc)
    hoy = ahora.astimezone(publicador.MX).date()
    cal = json.loads(publicador.CAL.read_text())
    desde = publicador.desde_efectivo(env, cal); hasta = env.get("PUBLICAR_HASTA")
    repo = env.get("GITHUB_REPOSITORY") or REPO
    piezas = []
    for d in cal["dias"]:
        f = d["fecha"]
        if not (hoy.isoformat() <= f <= (hoy + timedelta(days=dias)).isoformat()) or "reel" not in d: continue
        if (desde and f < desde) or (hasta and f > hasta): continue
        x, variante = pieza_esperada(d["reel"])
        hora = publicador.hora_utc(f, HORA_TIKTOK)
        if hora <= ahora: continue
        try: titulo = publicador.texto(d["reel"]["pieza"])
        except (OSError, KeyError, ValueError): continue
        c = tiktok.consentimiento(x["pieza"], x["version"], x.get("sha256"), consentimientos)
        piezas.append({"fecha": f, "hora": HORA_TIKTOK, "publica_utc": hora.isoformat(), "pieza": x["pieza"],
                       "version": x["version"], "sha256": x.get("sha256"), "variante": variante,
                       "titulo": titulo, "tema": publicador.titulo(d["reel"]["pieza"]),
                       "duracion_s": x.get("duracion_s"),
                       "video_url": url_video(x, env, repo, abrir),
                       "limite_consentimiento_utc": publicador.hora_utc((datetime.fromisoformat(f) - timedelta(days=1)).date().isoformat(), CORTE).isoformat(),
                       "consentimiento": {"estado": "REGISTRADO", "issue": c.get("issue"), "privacy_level": c.get("privacy_level")} if c else None})
    cr, motivo = creador(env, http, abrir, archivo)
    out = {"version_esquema": 1, "generado": ahora.isoformat(timespec="seconds"), "repositorio": repo,
           "modo": tiktok.modo_publicacion(env), "hora_publicacion_cdmx": HORA_TIKTOK, "corte_cdmx": f"{CORTE} del día anterior",
           "creador": cr, "creador_motivo": motivo, "piezas": piezas}
    salida = Path(salida or PROGRAMACION); salida.parent.mkdir(parents=True, exist_ok=True)
    previo = None
    if salida.exists():
        try: previo = json.loads(salida.read_text())
        except ValueError: pass
    sin_fecha = lambda o: {k: v for k, v in (o or {}).items() if k != "generado"}
    if previo is None or sin_fecha(previo) != sin_fecha(out):    # no ensuciar git si solo cambió la hora de generación
        salida.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    return out


# ── consentir ────────────────────────────────────────────────────────────────────────────────────────────────────
def extraer(cuerpo):
    m = re.search(r"```json\s*(\{.*?\})\s*```", cuerpo or "", re.S)
    if not m: raise ConsentimientoInvalido("el issue no trae el bloque JSON de la página «Programar publicaciones»")
    try: d = json.loads(m.group(1))
    except ValueError as x: raise ConsentimientoInvalido(f"JSON ilegible: {x}")
    if d.get("tipo") != MARCADOR: raise ConsentimientoInvalido("el bloque no es un consentimiento de TikTok")
    return d


def validar(d, prog, ahora):
    """Mismas reglas que la página (Content Sharing Guidelines) y que tiktok.info_post; la programación vigente manda."""
    p = next((x for x in prog.get("piezas", []) if x["pieza"] == d.get("pieza")), None)
    if not p: raise ConsentimientoInvalido(f"{d.get('pieza')}: no está en la programación vigente de los próximos días")
    if d.get("version") != p["version"] or d.get("sha256") != p.get("sha256"):
        raise ConsentimientoInvalido(f"{p['pieza']}: la versión revisada no es la vigente ({p['version']}); recargar la página")
    if datetime.fromisoformat(p["publica_utc"]) <= ahora: raise ConsentimientoInvalido(f"{p['pieza']}: su hora de publicación ya pasó")
    if d.get("accion") == "revocar": return p
    for k in CAMPOS_BOOL:
        if k in d and not isinstance(d[k], bool): raise ConsentimientoInvalido(f"{k} debe ser verdadero o falso")
    if d.get("musica_confirmada") is not True: raise ConsentimientoInvalido("falta el consentimiento expreso (Music Usage Confirmation)")
    cr = prog.get("creador")
    if not cr: raise ConsentimientoInvalido("no hay información vigente del creador (creator_info): la cuenta debe autorizar video.publish")
    if d.get("creador_username") != cr.get("username"): raise ConsentimientoInvalido("la cuenta mostrada en la página no es la conectada")
    if d.get("privacy_level") not in (cr.get("privacy_level_options") or []):
        raise ConsentimientoInvalido(f"privacidad no elegida o no disponible para la cuenta ({d.get('privacy_level')!r})")
    for k, apagado in (("permitir_comentarios", "comment_disabled"), ("permitir_duo", "duet_disabled"), ("permitir_stitch", "stitch_disabled")):
        if d.get(k) and cr.get(apagado): raise ConsentimientoInvalido(f"{k}: la cuenta lo tiene desactivado en TikTok")
    if d.get("divulgacion_comercial"):
        if not (d.get("tu_marca") or d.get("contenido_de_marca")):
            raise ConsentimientoInvalido("divulgación comercial activa: indicar «Tu marca», «Contenido de marca» o ambas")
        if d.get("contenido_de_marca") and d.get("privacy_level") == "SELF_ONLY":
            raise ConsentimientoInvalido("el contenido de marca no puede ser privado")
        if d.get("contenido_de_marca") and d.get("politica_contenido_de_marca_confirmada") is not True:
            raise ConsentimientoInvalido("falta aceptar la Branded Content Policy")
    tope = cr.get("max_video_post_duration_sec")
    if tope and p.get("duracion_s") and float(p["duracion_s"]) > float(tope):
        raise ConsentimientoInvalido(f"el video dura {p['duracion_s']} s y la cuenta admite {tope} s")
    t = d.get("titulo") or ""
    if not t.strip() or tiktok._utf16(t) > tiktok.MAX_TITULO: raise ConsentimientoInvalido("texto vacío o de más de 2200 caracteres")
    return p


def consentir(cuerpo, issue, autor, dueno, ahora=None, programacion=None, archivo=None):
    """Registra (o revoca) el consentimiento de UNA pieza. Solo el dueño del repositorio puede hacerlo."""
    ahora = ahora or datetime.now(timezone.utc)
    if not autor or autor.lower() != (dueno or "").lower():
        raise ConsentimientoInvalido(f"solo el responsable ({dueno}) puede programar publicaciones")
    d = extraer(cuerpo)
    prog = json.loads(Path(programacion or PROGRAMACION).read_text())
    p = validar(d, prog, ahora)
    archivo = Path(archivo or tiktok.CONSENTIMIENTOS); archivo.parent.mkdir(parents=True, exist_ok=True)
    todo = json.loads(archivo.read_text()) if archivo.exists() else {"descripcion": (
        "Consentimientos del responsable por pieza para la publicación directa en TikTok (página «Programar publicaciones» → "
        "issue → tiktok-consentimiento.yml). Solo se publica en directo la versión exacta consentida; sin TIKTOK_MODO=directo "
        "no tiene efecto. No contiene tokens."), "piezas": {}}
    if d.get("accion") == "revocar":
        if p["pieza"] in todo["piezas"]:
            todo["piezas"][p["pieza"]].update(revocado=True, revocado_en=ahora.isoformat(timespec="seconds"), revocado_issue=issue)
        msg = f"Consentimiento de {p['pieza']} revocado: esa pieza vuelve al flujo de borrador en la bandeja."
    else:
        reg = {k: d.get(k, False) for k in CAMPOS_BOOL}
        reg.update(pieza=p["pieza"], version=p["version"], sha256=p.get("sha256"), fecha=p["fecha"], hora=p["hora"],
                   privacy_level=d["privacy_level"], titulo=d["titulo"], creador_username=d.get("creador_username"),
                   issue=issue, autor=autor, registrado=ahora.isoformat(timespec="seconds"), revocado=False)
        if not reg["divulgacion_comercial"]: reg["tu_marca"] = reg["contenido_de_marca"] = False
        todo["piezas"][p["pieza"]] = reg
        tarde = ahora >= datetime.fromisoformat(p["limite_consentimiento_utc"])
        msg = (f"Consentimiento registrado: {p['pieza']} (versión {p['version']}) se publicará en TikTok el {p['fecha']} a las "
               f"{p['hora']} (CDMX) con privacidad {d['privacy_level']}, si TIKTOK_MODO=directo está activo."
               + (" Aviso: llegó después del corte; si el borrador ya está en la bandeja, esa pieza no se publica en directo." if tarde else ""))
    archivo.write_text(json.dumps(todo, ensure_ascii=False, indent=1) + "\n")
    return {"ok": True, "pieza": p["pieza"], "mensaje": msg}


if __name__ == "__main__":
    accion = sys.argv[1] if len(sys.argv) > 1 else "preparar"
    if accion == "preparar":
        r = preparar(publicador.con_autorizacion(os.environ), dias=int(sys.argv[2]) if len(sys.argv) > 2 else 7)
        print(json.dumps({"piezas": len(r["piezas"]), "modo": r["modo"], "creador": bool(r["creador"]), "motivo": r["creador_motivo"]}, ensure_ascii=False))
    elif accion == "consentir":
        env = os.environ
        try:
            r = consentir(env.get("ISSUE_BODY", ""), int(env.get("ISSUE_NUMBER") or 0), env.get("ISSUE_AUTHOR"), env.get("REPO_OWNER"))
        except (ConsentimientoInvalido, OSError, ValueError) as x:
            r = {"ok": False, "mensaje": f"No se registró: {x}"}
        Path(env.get("RESULTADO") or "/tmp/consentimiento.json").write_text(json.dumps(r, ensure_ascii=False))
        print(json.dumps(r, ensure_ascii=False))
    else:
        sys.exit(__doc__)
