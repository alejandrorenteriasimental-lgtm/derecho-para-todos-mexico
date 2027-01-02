"""Publicación del calendario de lanzamiento (data/calendario_lanzamiento.json) en Facebook e Instagram.

Reglas (instrucción del responsable, 28-10-2026):
  · Solo piezas con aprobación humana de su VERSIÓN EXACTA: antes de enviar cualquier archivo se comprueba que la
    última decisión registrada (estado/aprobaciones.jsonl) es APROBADA, que su versión y su huella de archivo coinciden
    con el calendario y que el SHA-256 del archivo descargado del respaldo es el mismo. Si algo no coincide, no se envía.
  · Facebook: se PROGRAMA con anticipación (Meta admite fechas futuras). Instagram no admite programación por API:
    se publica cuando llega la hora (este módulo corre a las 09:00 y 19:00 CDMX con publicacion.yml).
  · Modo real solo con PUBLICAR=1, LANZAMIENTO_AUTORIZADO=SI y los secretos de Meta (publicar.modo_operacion).
    Sin eso, solo se simula y se registra qué se haría.
  · PARO DE EMERGENCIA: si existe estado/pausa_publicacion.json, o la variable PAUSA_PUBLICACION=1, no se envía nada.
    Ante cualquier error no transitorio el propio módulo crea ese archivo (se detiene solo) y deja el motivo.
    Para reanudar se borra el archivo después de revisar la causa.

  · Fase 2 (22-12-2026): además de «imagen» y «reel», un día puede llevar «carrusel» (lista «tarjetas» con archivo,
    sha256 y asset_id de cada una; la huella aprobada es huella_conjunto de las tarjetas en orden) y «clip» (video de
    documental: igual que un Reel en Facebook, YouTube e Instagram). El copy puede venir por red («clave_copy» hacia
    docs/fase2/copys_fase2.json o «copy» como diccionario por red).

Uso: python sistema/publicador.py [AAAA-MM-DDTHH:MM]   (hora UTC opcional para pruebas)
"""
import hashlib, json, os, sys, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publicar, instagram, youtube, fase2

RAIZ = Path(__file__).resolve().parent.parent
CAL = RAIZ / "data" / "calendario_lanzamiento.json"
PAUSA = RAIZ / "estado" / "pausa_publicacion.json"
APROB = RAIZ / "estado" / "aprobaciones.jsonl"
MX = timezone(timedelta(hours=-6))
VENTANA_IG = timedelta(hours=3)   # predeterminada; IG_VENTANA_H en data/lanzamiento.json la amplía (23-11: 12 h)
INICIO_FASE2 = "2027-01-01"   # 1-01-2027: regla del responsable (25-12): desde esta fecha (CDMX) ninguna red publica el formato anterior
VETO = timedelta(hours=72)             # aprobación delegada en Claude: el responsable puede vetar durante 72 h (29-10-2026)          # si una ejecución se retrasa, se publica dentro de esta ventana; después, se avisa


class NoAprobada(Exception): pass


def duracion(mp4):
    import subprocess
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                                    capture_output=True, text=True, timeout=60).stdout.strip())
    except (ValueError, OSError, subprocess.SubprocessError):
        return None


def reel_ig_permitido(env, e=None, f=None, medir=None):
    """IG_REELS: «1» = todos; «corto» = solo Reels de duración ≤ IG_REEL_MAX_S (diagnóstico del 2-11: el Reel completo de
    38 s pasa y el de 58 s falla con 2207076); cualquier otro valor = ninguno."""
    modo = env.get("IG_REELS")
    if modo == "1": return True
    if modo == "corto" and f is not None:
        d = (medir or duracion)(f); tope = float(env.get("IG_REEL_MAX_S") or 38)
        return d is not None and d <= tope
    return False


def pausado(env=os.environ):
    if env.get("PAUSA_PUBLICACION") == "1": return "variable PAUSA_PUBLICACION=1"
    if PAUSA.exists():
        try: return json.loads(PAUSA.read_text()).get("motivo", "pausa manual")
        except ValueError: return "pausa manual"
    return None


def pausar(motivo):
    PAUSA.parent.mkdir(parents=True, exist_ok=True)
    PAUSA.write_text(json.dumps({"desde": datetime.now(timezone.utc).isoformat(timespec="seconds"), "motivo": motivo}, ensure_ascii=False, indent=1))


def ultima_decision(pieza):
    d = None
    for l in APROB.read_text().splitlines():
        x = json.loads(l)
        if x.get("pieza") == pieza: d = x
    return d


class EnPlazoDeVeto(Exception): pass


def plazo_de_veto(d, ahora):
    """Una aprobación delegada (canal «delegada») solo habilita la publicación cuando terminan las 72 h de aviso."""
    if d and d.get("canal") == "delegada":
        fin = datetime.fromisoformat(d["fecha"]) + VETO
        if ahora < fin: return fin
    return None


RETENIDAS_REFORMA = RAIZ / "estado" / "retenidas_reforma.json"


def retenida_por_reforma(pieza):
    """13-12: protocolo de reformas. Si la vigilancia detectó que el texto oficial citado cambió, la pieza no se
    programa ni se publica hasta que la revisión editorial la corrija o la libere (estado/retenidas_reforma.json)."""
    try: r = json.loads(RETENIDAS_REFORMA.read_text())
    except (OSError, ValueError): return None
    ps = r.get("piezas") or {}
    return ps.get(pieza) or (ps.get(pieza[:-3]) if str(pieza).endswith("-IG") else None)   # la versión corta -IG sigue a su pieza de origen


def comprobar_decision(entrada, ahora=None):
    rr = retenida_por_reforma(entrada["pieza"])
    if rr: raise NoAprobada(f'{entrada["pieza"]}: retenida por posible reforma ({rr.get("motivo", "")[:160]}); requiere revisión editorial')
    """La parte de comprobar() que no necesita el archivo: última decisión APROBADA de esa versión y huella, fuera de veto."""
    d = ultima_decision(entrada["pieza"])
    if not d or d.get("decision") != "APROBADA": raise NoAprobada(f'{entrada["pieza"]}: sin aprobación vigente')
    fin = plazo_de_veto(d, ahora or datetime.now(timezone.utc))
    if fin: raise EnPlazoDeVeto(f'{entrada["pieza"]}: aprobación delegada; plazo de veto hasta {fin.isoformat(timespec="minutes")}')
    if d.get("version") != entrada["version"]: raise NoAprobada(f'{entrada["pieza"]}: versión aprobada {d.get("version")} ≠ calendario {entrada["version"]}')
    if d.get("huella_archivo") != entrada["sha256"]: raise NoAprobada(f'{entrada["pieza"]}: huella aprobada distinta del calendario')
    return d


def comprobar(entrada, archivo, ahora=None):
    """Aprobación de la versión exacta + archivo idéntico al aprobado (+ plazo de veto si la aprobación es delegada)."""
    comprobar_decision(entrada, ahora)
    sha = hashlib.sha256(Path(archivo).read_bytes()).hexdigest()
    if sha != entrada["sha256"]: raise NoAprobada(f'{entrada["pieza"]}: el archivo descargado no es el aprobado ({sha[:12]})')
    return True


def descargar(entrada, destino, env=os.environ, abrir=urllib.request.urlopen):
    destino = Path(destino); destino.mkdir(parents=True, exist_ok=True); f = destino / entrada["archivo"]
    if f.exists() and hashlib.sha256(f.read_bytes()).hexdigest() == entrada["sha256"]: return f
    repo = env.get("GITHUB_REPOSITORY", "alejandrorenteriasimental-lgtm/derecho-para-todos-mexico")
    req = urllib.request.Request(f'https://api.github.com/repos/{repo}/releases/assets/{entrada["asset_id"]}',
                                 headers={"Accept": "application/octet-stream", "Authorization": f'Bearer {env.get("GITHUB_TOKEN", "")}'})
    with abrir(req, timeout=300) as r: f.write_bytes(r.read())
    return f


def url_publica(entrada, env=os.environ, abrir=urllib.request.urlopen):
    """URL pública del archivo en las versiones del repositorio público (IG la descarga con video_url). None si falla."""
    if env.get("IG_VIA") != "video_url" or not entrada.get("asset_id"): return None
    repo = env.get("GITHUB_REPOSITORY", "alejandrorenteriasimental-lgtm/derecho-para-todos-mexico")
    try:
        req = urllib.request.Request(f'https://api.github.com/repos/{repo}/releases/assets/{entrada["asset_id"]}',
                                     headers={"Accept": "application/vnd.github+json", "Authorization": f'Bearer {env.get("GITHUB_TOKEN", "")}'})
        with abrir(req, timeout=60) as r: return json.loads(r.read()).get("browser_download_url")
    except Exception:
        return None


VERSIONES_IG = RAIZ / "estado" / "versiones_ig.json"


def version_ig(pieza):
    """Versión corta para Instagram (piezas/<ID>-IG) solo si está APROBADA por el responsable; si no, None."""
    try: v = json.loads(VERSIONES_IG.read_text()).get(f"{pieza}-IG")
    except (OSError, ValueError): return None
    if not v or v.get("estado") != "APROBADA" or not v.get("asset_id"): return None
    return {"pieza": f"{pieza}-IG", "version": v["sha256"][:16], "sha256": v["sha256"], "asset_id": v["asset_id"], "archivo": f"{pieza}-IG_final.mp4"}


def texto(pieza):
    if fase2.es_fase2(pieza): return fase2.copy_de(pieza, "facebook")    # 25-12: piezas de la fase 2 (sin guion.json)
    g = json.loads((RAIZ / "piezas" / pieza / "guion.json").read_text())
    return g.get("copy") or g["titulo"]


COPYS_F2 = RAIZ / "docs" / "fase2" / "copys_fase2.json"
FORMATOS = ("imagen", "reel", "carrusel", "clip")   # 22-12-2026: fase 2 suma carruseles y clips de documental
VIDEO = ("reel", "clip")


def texto_red(e, red):
    """Copy de la entrada para una red. Fase 2: «clave_copy» (fecha|formato) apunta a docs/fase2/copys_fase2.json, que
    tiene un copy distinto por plataforma (youtube usa youtube_descripcion); también se admite «copy» como diccionario
    por red dentro de la entrada. Si falta el de la red, el de facebook.
    Sin clave: el copy de piezas/<ID>/guion.json, como en la fase 1."""
    if e.get("clave_copy") or isinstance(e.get("copy"), dict):
        pl = e["copy"] if isinstance(e.get("copy"), dict) else json.loads(COPYS_F2.read_text())["piezas"][e["clave_copy"]]
        t = (pl.get("youtube_descripcion") or pl.get("youtube") if red == "youtube" else pl.get(red)) or pl.get("facebook")
        if not t: raise NoAprobada(f'{e["pieza"]}: sin copy de {red}')
        return t
    return texto(e["pieza"])


def titulo_de(e):
    return e.get("titulo") or titulo(e["pieza"])


def huella_conjunto(shas):
    """Huella de un carrusel: SHA-256 de las huellas de sus tarjetas, en orden (cambiar o reordenar una tarjeta la cambia)."""
    return hashlib.sha256("\n".join(shas).encode()).hexdigest()


def bajar_entrada(e, carpeta, env, bajar):
    """Carrusel → lista de archivos (una entrada por tarjeta, con su archivo, sha256 y asset_id); otro formato → archivo."""
    if e.get("tarjetas"): return [bajar({**t, "pieza": e["pieza"]}, carpeta, env) for t in e["tarjetas"]]
    return bajar(e, carpeta, env)


def comprobar_entrada(e, f, ahora=None):
    """Para un carrusel: aprobación de la versión exacta, cada tarjeta idéntica a la aprobada y huella del conjunto igual
    a la del calendario (la que se aprobó)."""
    if not isinstance(f, list): return comprobar(e, f, ahora)
    comprobar_decision(e, ahora)
    if len(f) != len(e["tarjetas"]): raise NoAprobada(f'{e["pieza"]}: número de tarjetas distinto del aprobado')
    for t, a in zip(e["tarjetas"], f):
        sha = hashlib.sha256(Path(a).read_bytes()).hexdigest()
        if sha != t["sha256"]: raise NoAprobada(f'{e["pieza"]}: la tarjeta {t["archivo"]} no es la aprobada ({sha[:12]})')
    if huella_conjunto([t["sha256"] for t in e["tarjetas"]]) != e["sha256"]:
        raise NoAprobada(f'{e["pieza"]}: la huella del carrusel no coincide con la aprobada')
    return True


def portada_de(e, carpeta, env, bajar):
    """25-12: portada diseñada del Reel de la fase 2 (miniatura de Facebook). Solo si el archivo descargado tiene la huella
    registrada; si falta o no coincide, el Reel se programa igual, sin miniatura."""
    p = e.get("portada")
    if not p: return None
    try:
        f = bajar({**p, "pieza": e["pieza"]}, carpeta, env)
        return f if hashlib.sha256(Path(f).read_bytes()).hexdigest() == p["sha256"] else None
    except Exception:
        return None


def titulo(pieza):
    if fase2.es_fase2(pieza): return fase2.titulo_de(pieza)
    g = json.loads((RAIZ / "piezas" / pieza / "guion.json").read_text())
    return g.get("titulo") or (g.get("pieza") or {}).get("titular") or pieza


def hora_utc(fecha, hora):
    h, m = map(int, hora.split(":"))
    return datetime.fromisoformat(fecha).replace(hour=h, minute=m, tzinfo=MX).astimezone(timezone.utc)


AUT = RAIZ / "data" / "lanzamiento.json"


def con_autorizacion(env, archivo=None):
    """Variables del repositorio primero; si no están, la autorización registrada en data/lanzamiento.json."""
    archivo = archivo or AUT
    try: a = json.loads(Path(archivo).read_text())
    except (OSError, ValueError): return dict(env)
    out = dict(env)
    for k in ("PUBLICAR", "LANZAMIENTO_AUTORIZADO", "IG_REELS", "IG_VIA", "IG_REEL_MAX_S", "YOUTUBE", "TIKTOK", "TIKTOK_MODO", "PUBLICAR_HASTA", "PUBLICAR_DESDE", "ADELANTO_AUTORIZADO", "ADELANTO_RESERVA", "IG_VENTANA_H"):
        if not out.get(k) and a.get(k) is not None: out[k] = str(a[k])
    return out


def desde_efectivo(env, cal):
    """6-11: el responsable autorizó iniciar el 16-11 (ADELANTO_AUTORIZADO) solo con la reserva completa: días consecutivos
    desde esa fecha con imagen y Reel aprobados (versión, huella y respaldo) ≥ ADELANTO_RESERVA (45). Si no, PUBLICAR_DESDE."""
    adel = env.get("ADELANTO_AUTORIZADO")
    if adel:
        dias = {d["fecha"]: d for d in cal.get("dias", [])}
        ok = lambda e: bool(e and e.get("version") and e.get("sha256") and (e.get("asset_id") or e.get("tarjetas")))
        f, n = datetime.fromisoformat(adel).date(), 0
        dia = lambda n: dias.get((f + timedelta(n)).isoformat(), {})
        while ok(dia(n).get("reel")) and (ok(dia(n).get("imagen")) or ok(dia(n).get("carrusel"))): n += 1   # 25-12: el carrusel de la fase 2 ocupa el lugar de la imagen
        if n >= int(env.get("ADELANTO_RESERVA") or 45): return adel
    return env.get("PUBLICAR_DESDE")


CUPO_YT_SHORTS = 8     # 29-12-2026: el canal admite ≈10 cargas en 24 h; 2 quedan para los documentales (documental.yml, 11:07 CDMX)


def ejecutar(ahora=None, env=os.environ, http=publicar.http_real, bajar=descargar, carpeta="/tmp/publicacion", http_yt=None):
    ahora = ahora or datetime.now(timezone.utc)
    http_yt = http_yt or (youtube.http_yt if http is publicar.http_real else http)
    modo, motivo = publicar.modo_operacion(env)
    res = {"ahora": ahora.isoformat(timespec="minutes"), "modo": modo, "motivo": motivo, "acciones": []}
    p = pausado(env)
    if p:
        res["pausa"] = p; return res
    _retirar(res, ahora, modo, env, http, http_yt)
    limite_yt = {}                               # 29-12-2026: al primer «límite de subidas» no se intentan más cargas en esta corrida
    cal = json.loads(CAL.read_text())
    hasta = env.get("PUBLICAR_HASTA")            # 3-11: el responsable autoriza la publicación por tramos de fechas
    ventana_ig = timedelta(hours=float(env.get("IG_VENTANA_H") or 0)) or VENTANA_IG   # 23-11: retrasos del cron de GitHub
    desde = desde_efectivo(env, cal)             # 3-11 candado; 6-11 adelanto autorizado condicionado a la reserva de 45 días
    for dia in cal["dias"]:
        if desde and dia["fecha"] < desde:
            continue
        if hasta and dia["fecha"] > hasta:
            continue                               # en el calendario, aprobada o no, pero sin autorización de publicación todavía
        for fmt in FORMATOS:
            if fmt not in dia: continue            # 3-11: un día puede entrar al calendario con una sola pieza aprobada
            e = dia[fmt]; cuando = hora_utc(dia["fecha"], e["hora"])
            acc = {"fecha": dia["fecha"], "formato": fmt, "pieza": e["pieza"], "version": e["version"], "hora_utc": cuando.isoformat(timespec="minutes")}
            try:
                # Facebook: programar con anticipación (más de 20 min y dentro de 28 días)
                if timedelta(minutes=20) < cuando - ahora < timedelta(days=28):
                    f = bajar_entrada(e, carpeta, env, bajar); comprobar_entrada(e, f, ahora)
                    huella = e["version"]
                    if fmt == "imagen":
                        r = publicar.publicar_imagen(e["pieza"], f, texto_red(e, "facebook"), huella, int(cuando.timestamp()), modo=modo, env=env, http=http)
                    elif fmt == "carrusel":
                        r = publicar.publicar_carrusel(e["pieza"], f, texto_red(e, "facebook"), huella, int(cuando.timestamp()), modo=modo, env=env, http=http)
                    else:
                        r = publicar.publicar_reel(e["pieza"], f, texto_red(e, "facebook"), huella, int(cuando.timestamp()), modo=modo, env=env, http=http,
                                                   portada=portada_de(e, carpeta, env, bajar))
                    acc["facebook"] = r.get("estado")
                    if fmt in VIDEO:            # YouTube (Shorts): se programa igual que Facebook; sus errores no detienen nada más
                        try:
                            ry = youtube.publicar_yt(e["pieza"], f, titulo_de(e), texto_red(e, "youtube"), huella, cuando, env=env, http=http_yt,
                                                    limite=limite_yt, cupo=int(env.get("YT_CUPO_SHORTS_24H") or CUPO_YT_SHORTS), ahora=ahora)
                            acc["youtube"] = ry.get("estado")
                        except (youtube.ErrorYouTube, youtube.YouTubeAmbigua, publicar.SinRed, KeyError) as x:
                            acc["youtube"] = str(x).replace("HTTP 0: ", "") if "EN_ESPERA" in str(x) else f"ERROR: {x}"
                # Instagram: publicar al llegar la hora (sin programación por API)
                if dia["fecha"] < INICIO_FASE2 <= ahora.astimezone(MX).date().isoformat() and timedelta(0) <= ahora - cuando <= ventana_ig:
                    acc["instagram"] = "OMITIDA_INICIO_FASE2"   # reintento tardío del formato anterior ya en el 01-01: no se publica
                elif fmt in VIDEO and env.get("IG_REELS") != "1" and timedelta(0) <= ahora - cuando <= ventana_ig and \
                        not reel_ig_permitido(env, e, bajar(e, carpeta, env) if env.get("IG_REELS") == "corto" else None):
                    ig = version_ig(e["pieza"]) if env.get("IG_REELS") == "corto" else None
                    if ig:                                  # versión corta SOLO para Instagram, aprobada por el responsable (3-11)
                        if fase2.es_fase2(e["pieza"]): comprobar_decision(e, ahora)   # 02-01-2027: la pieza de origen sigue aprobada (sin veto)
                        f = bajar(ig, carpeta, env); comprobar(ig, f, ahora)
                        r = instagram.publicar_ig(ig["pieza"], fmt, f, texto_red(e, "instagram"), ig["version"], modo=modo, env=env, http=http)
                        acc["instagram"] = f'{r.get("estado")} (versión corta {ig["pieza"]})'
                    else:
                        acc["instagram"] = "REEL_IG_EN_ESPERA"     # Reel fuera del límite de IG o Reels de IG desactivados; no detiene lo demás
                elif timedelta(0) <= ahora - cuando <= ventana_ig:
                    f = bajar_entrada(e, carpeta, env, bajar); comprobar_entrada(e, f, ahora)
                    r = instagram.publicar_ig(e["pieza"], fmt, f, texto_red(e, "instagram"), e["version"], modo=modo, env=env, http=http,
                                              video_url=url_publica(e, env) if fmt in VIDEO else None)
                    acc["instagram"] = r.get("estado")
                elif ahora - cuando > ventana_ig and modo == "real" and (fmt in ("imagen", "carrusel") or env.get("IG_REELS") in ("1", "corto")):
                    marcas = [publicar.marca(e["pieza"], e["version"]) + "-ig"]
                    ig = version_ig(e["pieza"]) if fmt in VIDEO and env.get("IG_REELS") == "corto" else None
                    if ig: marcas.append(publicar.marca(ig["pieza"], ig["version"]) + "-ig")   # 25-11: la versión corta -IG cuenta como publicada
                    if not any((publicar.operacion(m, "real") or {}).get("fase") == "CONFIRMADA" for m in marcas):
                        acc["instagram"] = "VENCIDA_SIN_PUBLICAR"
            except EnPlazoDeVeto as x:
                acc["espera"] = str(x)                    # no es un error: se intenta en la siguiente ejecución
            except NoAprobada as x:
                acc["error"] = str(x); pausar(f"pieza no aprobada en su versión exacta: {x}"); res["acciones"].append(acc); res["pausa"] = str(x); return res
            except publicar.PublicacionAmbigua as x:
                acc["error"] = f"ambigua: {x}"            # el siguiente ciclo la resuelve consultando el estado remoto
            except publicar.ErrorGraph as x:
                acc["error"] = str(x)
                if not x.transitorio:
                    pausar(f"error de Meta no transitorio en {e['pieza']}: {x}"); res["acciones"].append(acc); res["pausa"] = str(x); return res
            except publicar.SinRed as x:
                acc["error"] = f"sin red: {x}"
            if len(acc) > 5: res["acciones"].append(acc)
    _retirar(res, ahora, modo, env, http, http_yt)
    return res


def _retirar(res, ahora, modo, env, http, http_yt):
    """25-12-2026: retiro del formato anterior desde el 01-01, red por red, solo con la pieza nueva ya confirmada en esa
    red. Corre al inicio (lo ya confirmado en corridas anteriores, por si esta se interrumpe) y al final de cada corrida."""
    try:
        ret = fase2.retirar_anteriores(ahora, modo, env, http, http_yt, cal_path=CAL)
    except Exception as x:                          # el retiro nunca detiene la publicación; queda en el informe
        ret = [{"estado": "ERROR", "error": str(x)[:300]}]
    previos = [x for x in res.get("retiros", []) if x.get("estado") == "RETIRADA"]
    hechos = [x for x in ret if x.get("estado") != "ESPERA_NUEVA_CONFIRMADA"]
    if previos or hechos: res["retiros"] = previos + hechos
    espera = sum(1 for x in ret if x.get("estado") == "ESPERA_NUEVA_CONFIRMADA")
    if espera: res["retiros_en_espera"] = espera     # anteriores que esperan la confirmación de la nueva en esa red
    elif "retiros_en_espera" in res: res.pop("retiros_en_espera")


if __name__ == "__main__":
    ahora = datetime.fromisoformat(sys.argv[1]).replace(tzinfo=timezone.utc) if len(sys.argv) > 1 else None
    r = ejecutar(ahora, env=con_autorizacion(os.environ))
    out = RAIZ / "registro" / "publicacion.jsonl"; out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a") as h: h.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps(r, ensure_ascii=False, indent=1))
    sys.exit(1 if r.get("pausa") and r["modo"] == "real" else 0)
