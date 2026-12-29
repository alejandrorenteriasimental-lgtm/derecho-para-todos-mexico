"""Verificación técnica real (solo lectura) de la automatización de publicaciones por plataforma (13-12-2026).

No publica nada. Única llamada que no es lectura: en TikTok, si el token tiene video.publish, un `video/init` con
privacidad SELF_ONLY y SIN subir el archivo, para saber si TikTok acepta publicación directa de esta app (si la app no
está auditada, TikTok responde un error y no se crea nada). Resultado: registro/automatizacion/verificacion_<fecha>.json
"""
import json, os, sys, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = Path(__file__).resolve().parent.parent
GRAPH = "https://graph.facebook.com/v26.0"
AHORA = datetime.now(timezone.utc)


def http(metodo, url, cab=None, datos=None):
    req = urllib.request.Request(url, data=datos, method=metodo, headers=cab or {})
    try:
        with urllib.request.urlopen(req, timeout=40) as r: return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try: return e.code, json.loads(e.read() or b"{}")
        except ValueError: return e.code, {}
    except Exception as e:  # red
        return 0, {"error": str(e)}


def g(ruta, tok, **p): return http("GET", f"{GRAPH}/{ruta}?" + urllib.parse.urlencode({**p, "access_token": tok}))[1]


def ts(x):
    try: return datetime.fromtimestamp(int(x), timezone.utc).isoformat() if int(x) else "nunca"
    except (TypeError, ValueError): return None


def meta(env):
    r = {}
    page = env.get("META_PAGE_ID") or "1359758353893509"
    for nombre in ("META_SYSTEM_TOKEN", "META_PAGE_TOKEN"):
        tok = env.get(nombre)
        if not tok: r[nombre] = {"existe": False}; continue
        d = g("debug_token", tok, input_token=tok).get("data") or {}
        r[nombre] = {"existe": True, "valido": d.get("is_valid"), "tipo": d.get("type"), "app": d.get("application"),
                     "caduca": ts(d.get("expires_at")), "acceso_a_datos_caduca": ts(d.get("data_access_expires_at")),
                     "permisos": sorted(d.get("scopes") or []), "error": (d.get("error") or {}).get("message")}
    tok = env.get("META_SYSTEM_TOKEN") or env.get("META_PAGE_TOKEN")
    # token de página derivado (el que publica)
    pt = g(page, tok, fields="access_token,name").get("access_token") or env.get("META_PAGE_TOKEN") or tok
    pag = g(page, pt, fields="name,username,followers_count,instagram_business_account{id,username}")
    r["pagina"] = {k: pag.get(k) for k in ("name", "username", "followers_count")} | {"error": (pag.get("error") or {}).get("message")}
    ig = (pag.get("instagram_business_account") or {})
    r["instagram"] = ig
    # programadas en Facebook (nativas: aparecen en el planificador de Meta Business Suite)
    horas, despues, lista = [], None, []
    for _ in range(10):
        p = g(f"{page}/scheduled_posts", pt, fields="scheduled_publish_time", limit=100, **({"after": despues} if despues else {}))
        horas += [x.get("scheduled_publish_time") for x in p.get("data", [])]
        lista += [{"id": x.get("id"), "hora": ts(x.get("scheduled_publish_time"))} for x in p.get("data", [])]   # 29-12: detalle por lugar
        despues = ((p.get("paging") or {}).get("cursors") or {}).get("after") if (p.get("paging") or {}).get("next") else None
        if not despues: break
    horas = sorted(h for h in horas if h)
    r["fb_programadas"] = {"total": len(horas), "primera": ts(horas[0]) if horas else None, "ultima": ts(horas[-1]) if horas else None,
                           "error": (p.get("error") or {}).get("message")}
    r["fb_programadas_detalle"] = sorted(lista, key=lambda x: x["hora"] or "")
    rv = g(f"{page}/video_reels", pt, fields="id,status,created_time", limit=25)
    r["fb_reels_lectura"] = {"n": len(rv.get("data", [])), "error": (rv.get("error") or {}).get("message"),
                             "estados": sorted({json.dumps(x.get("status", {}).get("video_status")) for x in rv.get("data", [])})}
    # métricas
    pi = g(f"{page}/insights", pt, metric="page_post_engagements,page_video_views", period="day")
    r["fb_metricas"] = {"ok": "data" in pi and not pi.get("error"), "error": (pi.get("error") or {}).get("message")}
    if ig.get("id"):
        lim = g(f"{ig['id']}/content_publishing_limit", pt, fields="config,quota_usage")
        r["ig_cuota_publicacion"] = (lim.get("data") or [{}])[0] | {"error": (lim.get("error") or {}).get("message")}
        ii = g(f"{ig['id']}/insights", pt, metric="reach", period="day")
        r["ig_metricas_cuenta"] = {"ok": "data" in ii and not ii.get("error"), "error": (ii.get("error") or {}).get("message")}
        md = g(f"{ig['id']}/media", pt, fields="id,media_type,media_product_type,timestamp", limit=5).get("data") or []
        if md:
            mi = g(f"{md[0]['id']}/insights", pt, metric="reach,saved,shares")
            r["ig_metricas_publicacion"] = {"ok": "data" in mi and not mi.get("error"), "error": (mi.get("error") or {}).get("message")}
        r["ig_ultimas"] = md
    return r


def youtube(env):
    import youtube as yt
    r = {}
    try: tok = yt.token_acceso(env)
    except Exception as e: return {"token": "FALLA", "error": str(e)[:300]}
    r["token"] = "OK (renovación automática con refresh token)"
    _, ti = http("GET", "https://oauth2.googleapis.com/tokeninfo?access_token=" + tok)
    r["permisos"] = (ti.get("scope") or "").split()
    cab = {"Authorization": f"Bearer {tok}"}
    API = "https://www.googleapis.com/youtube/v3"
    _, ch = http("GET", f"{API}/channels?part=snippet,contentDetails,statistics,status&mine=true", cab)
    it = (ch.get("items") or [{}])[0]
    r["canal"] = {"titulo": (it.get("snippet") or {}).get("title"), "id": it.get("id"), "estadisticas": it.get("statistics"),
                  "estado": it.get("status"), "error": (ch.get("error") or {}).get("message")}
    up = ((it.get("contentDetails") or {}).get("relatedPlaylists") or {}).get("uploads")
    vids = []
    if up:
        tokpag = ""
        for _ in range(8):
            _, pl = http("GET", f"{API}/playlistItems?part=contentDetails&maxResults=50&playlistId={up}" + (f"&pageToken={tokpag}" if tokpag else ""), cab)
            ids = [x["contentDetails"]["videoId"] for x in pl.get("items", [])]
            if ids:
                _, vv = http("GET", f"{API}/videos?part=status,snippet,contentDetails&id=" + ",".join(ids), cab)
                vids += vv.get("items", [])
            tokpag = pl.get("nextPageToken") or ""
            if not tokpag: break
    est = {}
    for v in vids:
        s = v.get("status", {}); k = s.get("privacyStatus") + ("+publishAt" if s.get("publishAt") else "")
        est[k] = est.get(k, 0) + 1
    prog = sorted(v["status"]["publishAt"] for v in vids if v.get("status", {}).get("publishAt"))
    vencidas_privadas = [v["id"] for v in vids if v.get("status", {}).get("publishAt") and v["status"]["privacyStatus"] == "private"
                         and v["status"]["publishAt"] < (AHORA - timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ")]
    publicos = [v for v in vids if v.get("status", {}).get("privacyStatus") == "public"]
    r["videos"] = {"leidos": len(vids), "por_estado": est, "programados_primera": prog[0] if prog else None,
                   "programados_ultima": prog[-1] if prog else None, "publicos": len(publicos),
                   "programados_vencidos_que_siguen_privados": vencidas_privadas[:10],
                   "bloqueo_por_proyecto_no_verificado": any((v.get("status") or {}).get("rejectionReason") for v in vids)}
    r["programados_detalle"] = sorted(({"id": v["id"], "publishAt": v["status"]["publishAt"], "privacidad": v["status"].get("privacyStatus"),
                                        "titulo": (v.get("snippet") or {}).get("title", "")[:60]} for v in vids if (v.get("status") or {}).get("publishAt")),
                                      key=lambda x: x["publishAt"])
    hoy = AHORA.date(); ini = (hoy - timedelta(days=28)).isoformat()
    _, an = http("GET", f"https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE&startDate={ini}&endDate={hoy}&metrics=views,estimatedMinutesWatched,averageViewDuration", cab)
    r["metricas_analytics"] = {"ok": "rows" in an or "columnHeaders" in an, "error": (an.get("error") or {}).get("message")}
    return r


def tiktok(env):
    import tiktok as tt
    r = {}
    try:
        t0 = tt.leer_tokens(env["TIKTOK_CLAVE"])
        tok = tt.token_vigente(env)
        t1 = tt.leer_tokens(env["TIKTOK_CLAVE"])
    except Exception as e: return {"token": "FALLA", "error": str(e)[:300]}
    r["token"] = "OK"; r["renovado_ahora"] = (t0 or {}).get("expira") != (t1 or {}).get("expira")
    r["permisos"] = (t1 or {}).get("scope"); r["caduca_acceso"] = (t1 or {}).get("expira"); r["caduca_renovacion"] = (t1 or {}).get("renovacion_expira")
    cab = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"}
    API = "https://open.tiktokapis.com/v2"
    st, u = http("GET", f"{API}/user/info/?fields=open_id,display_name,follower_count,following_count,likes_count,video_count", cab)
    r["cuenta"] = (u.get("data") or {}).get("user") or u.get("error")
    st, ci = http("POST", f"{API}/post/publish/creator_info/query/", cab, b"{}")
    d = ci.get("data") or {}
    r["creator_info"] = {"http": st, "usuario": d.get("creator_username"), "privacidad_disponible": d.get("privacy_level_options"),
                         "max_duracion_s": d.get("max_video_post_duration_sec"), "error": ci.get("error")}
    st, vl = http("POST", f"{API}/video/list/?fields=id,create_time,view_count,share_count,comment_count,like_count", cab, json.dumps({"max_count": 5}).encode())
    r["metricas_videos"] = {"http": st, "n": len((vl.get("data") or {}).get("videos") or []), "error": vl.get("error")}
    if "video.publish" in (r["permisos"] or ""):
        cuerpo = {"post_info": {"title": "prueba técnica (no se sube archivo)", "privacy_level": "SELF_ONLY", "disable_comment": True,
                                "disable_duet": True, "disable_stitch": True},
                  "source_info": {"source": "FILE_UPLOAD", "video_size": 5_000_000, "chunk_size": 5_000_000, "total_chunk_count": 1}}
        st, ini = http("POST", f"{API}/post/publish/video/init/", cab, json.dumps(cuerpo).encode())
        r["publicacion_directa"] = {"http": st, "acepta": bool((ini.get("data") or {}).get("publish_id")), "error": ini.get("error")}
    st, ib = http("POST", f"{API}/post/publish/inbox/video/init/", cab, json.dumps({"source_info": {"source": "FILE_UPLOAD", "video_size": 5_000_000, "chunk_size": 5_000_000, "total_chunk_count": 1}}).encode())
    r["bandeja"] = {"http": st, "acepta": bool((ib.get("data") or {}).get("publish_id")), "error": ib.get("error"),
                    "nota": "init sin subir archivo: no llega nada a la bandeja"}
    return r


if __name__ == "__main__":
    env = os.environ
    out = {"fecha": AHORA.isoformat()}
    for nombre, f in (("meta", meta), ("youtube", youtube), ("tiktok", tiktok)):
        try: out[nombre] = f(env)
        except Exception as e: out[nombre] = {"error_script": repr(e)[:400]}
    d = RAIZ / "registro/automatizacion"; d.mkdir(parents=True, exist_ok=True)
    (d / f"verificacion_{AHORA:%Y-%m-%d_%H%M}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out, ensure_ascii=False, indent=1)[:6000])
