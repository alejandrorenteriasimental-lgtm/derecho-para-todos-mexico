"""Lectura de métricas de Facebook e Instagram para la auditoría semanal (desde 7-12-2026). SOLO LECTURA: únicamente GET.

Qué lee (token de Página con read_insights / pages_read_engagement / instagram_basic; ver docs/meta_publicacion.md):
  · Página: seguidores y serie diaria (page_follows, page_daily_follows_unique, page_media_view, page_post_engagements).
  · Cada publicación ya publicada de la Página (published_posts): reacciones, comentarios, veces compartida e
    insights (post_media_view, post_total_media_view_unique, post_clicks); cada Reel (video_reels): video_insights
    (reproducciones, alcance, tiempo medio visto).
  · Instagram: seguidores, cada medio (likes, comentarios) e insights por medio (reach, views, saved, shares,
    total_interactions, ig_reels_avg_watch_time). Si Meta niega un permiso, se registra el error y no se insiste.
Cada métrica se pide por separado cuando un grupo falla, para que una métrica retirada no borre las demás.
Une cada publicación con su pieza mediante estado/operaciones.jsonl (post_id, video_id, media_id).
Salida: registro/metricas_redes/AAAA-MM-DD.json. Costo: 0 MXN.
Uso: python sistema/metricas_redes.py [desde AAAA-MM-DD]   (variables META_SYSTEM_TOKEN/META_PAGE_TOKEN y META_PAGE_ID)
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
GRAPH = "https://graph.facebook.com/v26.0"
PAGINA = "1359758353893509"
IG = "17841456017575703"
LANZAMIENTO = "2026-11-16"

M_POST = ["post_media_view", "post_total_media_view_unique", "post_clicks", "post_reactions_by_type_total"]
M_REEL = ["blue_reels_play_count", "fb_reels_total_plays", "post_impressions_unique", "post_video_avg_time_watched",
          "post_video_view_time", "post_video_social_actions"]
M_PAGINA = ["page_follows", "page_daily_follows_unique", "page_daily_unfollows_unique", "page_media_view",
            "page_post_engagements", "page_video_views"]
M_IG = ["reach", "views", "saved", "shares", "likes", "comments", "total_interactions"]
M_IG_REEL = ["ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]
M_IG_CUENTA = ["reach", "follower_count", "views", "total_interactions"]

LLAMADAS = {"n": 0}


def get(ruta, tok, **params):
    LLAMADAS["n"] += 1
    url = ruta if ruta.startswith("http") else f"{GRAPH}/{ruta}?" + urllib.parse.urlencode({**params, "access_token": tok})
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="GET"), timeout=40) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try: return json.loads(e.read() or b"{}")
        except Exception: return {"error": {"message": f"HTTP {e.code}"}}
    except Exception as e:
        return {"error": {"message": str(e)[:200]}}


def err(d):
    e = d.get("error")
    return None if not e else f"{e.get('code')}/{e.get('error_subcode')}: {str(e.get('message'))[:160]}"


def paginar(ruta, tok, maximo=20, **params):
    datos, d = [], get(ruta, tok, **params)
    for _ in range(maximo):
        if "error" in d: return datos, err(d)
        datos += d.get("data", [])
        sig = (d.get("paging") or {}).get("next")
        if not sig: break
        d = get(sig, tok)
    return datos, None


def insights(objeto, tok, metricas, sufijo="insights", **extra):
    """Pide el grupo; si falla, una por una. Devuelve ({métrica: valor}, {métrica: error})."""
    def leer(lista):
        d = get(f"{objeto}/{sufijo}", tok, metric=",".join(lista), **extra)
        if "error" in d: return None, err(d)
        out = {}
        for m in d.get("data", []):
            vals = m.get("values") or []
            out[m["name"]] = vals[-1].get("value") if len(vals) == 1 or not extra.get("period") else [
                {"fecha": v.get("end_time", "")[:10], "valor": v.get("value")} for v in vals]
            if "total_value" in m: out[m["name"]] = (m["total_value"] or {}).get("value")
        return out, None
    res, e = leer(metricas)
    if res is not None: return res, {}
    res, errores = {}, {}
    for m in metricas:
        r, e = leer([m])
        if r is None: errores[m] = e
        else: res.update(r)
    return res, errores


def mapa_piezas():
    """post_id / video_id / media_id → pieza, formato, red (solo operaciones reales confirmadas)."""
    m = {}
    f = RAIZ / "estado" / "operaciones.jsonl"
    for linea in f.read_text().splitlines() if f.exists() else []:
        try: o = json.loads(linea)
        except Exception: continue
        if o.get("modo") != "real" or o.get("fase") != "CONFIRMADA": continue
        for k in ("post_id", "video_id", "media_id"):
            if o.get(k): m[str(o[k])] = {"pieza": o.get("pieza"), "red": o.get("red", "facebook"), "formato": o.get("formato")}
    return m


def leer_todo(tok, desde=LANZAMIENTO, hasta=None):
    hasta = hasta or date.today().isoformat()
    piezas = mapa_piezas()
    out = {"fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"), "desde": desde, "hasta": hasta,
           "solo_lectura": True, "errores": {}, "facebook": {}, "instagram": {}}
    # --- Página
    pag = get(PAGINA, tok, fields="name,followers_count,fan_count")
    out["facebook"]["pagina"] = {k: pag.get(k) for k in ("name", "followers_count", "fan_count")} if "error" not in pag else {}
    if "error" in pag: out["errores"]["pagina"] = err(pag)
    serie, e = {}, {}
    ini = date.fromisoformat(desde)
    fin = date.fromisoformat(hasta) + timedelta(days=1)
    while ini < fin:                                   # tramos de ≤ 90 días
        t = min(ini + timedelta(days=90), fin)
        r, ee = insights(PAGINA, tok, M_PAGINA, period="day", since=ini.isoformat(), until=t.isoformat())
        for k, v in r.items(): serie.setdefault(k, []).extend(v if isinstance(v, list) else [v])
        e.update(ee); ini = t
    out["facebook"]["pagina_serie_diaria"] = serie
    if e: out["errores"]["pagina_insights"] = e
    # --- Publicaciones de la Página (fotos y demás)
    posts, e = paginar(f"{PAGINA}/published_posts", tok, limit=50, since=desde,
                       fields="id,created_time,message,permalink_url,status_type,shares,"
                              "reactions.summary(total_count).limit(0),comments.summary(total_count).limit(0)")
    if e: out["errores"]["published_posts"] = e
    lista, err_post = [], {}
    for p in posts:
        pid = p["id"].split("_")[-1]
        ins, ee = insights(p["id"], tok, M_POST)
        for k, v in ee.items(): err_post.setdefault(k, v)
        lista.append({"id": p["id"], **piezas.get(pid, piezas.get(p["id"], {})), "creado": p.get("created_time"),
                      "tipo": p.get("status_type"), "texto": (p.get("message") or "")[:90], "url": p.get("permalink_url"),
                      "reacciones": ((p.get("reactions") or {}).get("summary") or {}).get("total_count"),
                      "comentarios": ((p.get("comments") or {}).get("summary") or {}).get("total_count"),
                      "compartidos": (p.get("shares") or {}).get("count", 0), "insights": ins})
    out["facebook"]["publicaciones"] = lista
    if err_post: out["errores"]["post_insights"] = err_post
    # --- Reels de la Página
    reels, e = paginar(f"{PAGINA}/video_reels", tok, limit=50,
                       fields="id,description,created_time,post_id,length,permalink_url,status")
    if e: out["errores"]["video_reels"] = e
    lista, err_reel = [], {}
    for v in reels:
        if (v.get("created_time") or "")[:10] < desde: continue
        st = (v.get("status") or {}).get("video_status")
        ins, ee = insights(v["id"], tok, M_REEL, sufijo="video_insights")
        for k, x in ee.items(): err_reel.setdefault(k, x)
        lista.append({"id": v["id"], **piezas.get(str(v["id"]), {}), "creado": v.get("created_time"), "estado": st,
                      "duracion_s": v.get("length"), "texto": (v.get("description") or "")[:90],
                      "url": v.get("permalink_url"), "insights": ins})
    out["facebook"]["reels"] = lista
    if err_reel: out["errores"]["reel_insights"] = err_reel
    # --- Verificación por pieza (7-12-2026): published_posts exige pages_read_user_content, que la app no tiene; se lee
    #     cada objeto que el publicador confirmó (estado/operaciones.jsonl) y cuya hora programada ya pasó.
    horas = {}
    cal = RAIZ / "data" / "calendario_lanzamiento.json"
    if cal.exists():
        for d in json.loads(cal.read_text()).get("dias", []):
            for f in ("imagen", "reel"):
                if d.get(f): horas[d[f]["pieza"]] = f"{d['fecha']}T{d[f].get('hora', '00:00')}"
    hoy = datetime.now(timezone(timedelta(hours=-6))).strftime("%Y-%m-%dT%H:%M")
    por_pieza, err_pp = [], {}
    for oid, info in mapa_piezas().items():
        if info["red"] != "facebook" or not (desde <= horas.get(info["pieza"], "9999") <= hoy): continue
        es_video = info["pieza"].startswith("R")
        if es_video:
            nodo = get(oid, tok, fields="status,published,created_time,permalink_url,length,post_id")
            ins, ee = insights(oid, tok, M_REEL, sufijo="video_insights")
        else:
            nodo = get(f"{PAGINA}_{oid}", tok, fields="is_published,created_time,permalink_url,shares,"
                       "reactions.summary(total_count).limit(0),comments.summary(total_count).limit(0)")
            ins, ee = insights(f"{PAGINA}_{oid}", tok, M_POST)
        for k, x in ee.items(): err_pp.setdefault(k, x)
        por_pieza.append({"id": oid, **info, "programada_cdmx": horas.get(info["pieza"]), "error_nodo": err(nodo),
                          "publicada": nodo.get("published", nodo.get("is_published")),
                          "estado_video": (nodo.get("status") or {}).get("video_status"),
                          "creado": nodo.get("created_time"), "url": nodo.get("permalink_url"),
                          "duracion_s": nodo.get("length"),
                          "reacciones": ((nodo.get("reactions") or {}).get("summary") or {}).get("total_count"),
                          "comentarios": ((nodo.get("comments") or {}).get("summary") or {}).get("total_count"),
                          "compartidos": (nodo.get("shares") or {}).get("count"), "insights": ins})
    out["facebook"]["por_pieza"] = sorted(por_pieza, key=lambda x: x["programada_cdmx"] or "")
    if err_pp: out["errores"]["por_pieza_insights"] = err_pp
    # --- Instagram
    cta = get(IG, tok, fields="username,followers_count,follows_count,media_count")
    out["instagram"]["cuenta"] = cta if "error" not in cta else {}
    if "error" in cta: out["errores"]["ig_cuenta"] = err(cta)
    t0 = datetime.fromisoformat(desde).replace(tzinfo=timezone.utc)
    r, ee = insights(IG, tok, M_IG_CUENTA, period="day", metric_type="total_value",
                     since=int(max(t0, datetime.now(timezone.utc) - timedelta(days=29)).timestamp()),
                     until=int(datetime.now(timezone.utc).timestamp()))
    out["instagram"]["cuenta_insights_ultimos_dias"] = r
    if ee: out["errores"]["ig_cuenta_insights"] = ee
    medios, e = paginar(f"{IG}/media", tok, limit=50,
                        fields="id,caption,media_type,media_product_type,timestamp,like_count,comments_count,permalink")
    if e: out["errores"]["ig_media"] = e
    lista, err_ig, negado = [], {}, False
    for mm in medios:
        if (mm.get("timestamp") or "")[:10] < desde: continue
        ins = {}
        if not negado:
            mets = M_IG + (M_IG_REEL if mm.get("media_product_type") == "REELS" else [])
            ins, ee = insights(mm["id"], tok, mets)
            for k, x in ee.items(): err_ig.setdefault(k, x)
            if ee and len(ee) == len(mets) and any(("/10" in x or x.startswith("10/") or "permission" in x.lower()) for x in ee.values()):
                negado = True                       # sin instagram_manage_insights: no insistir
        lista.append({"id": mm["id"], **piezas.get(str(mm["id"]), {}), "creado": mm.get("timestamp"),
                      "tipo": mm.get("media_product_type"), "texto": (mm.get("caption") or "")[:90],
                      "url": mm.get("permalink"), "likes": mm.get("like_count"), "comentarios": mm.get("comments_count"),
                      "insights": ins})
    out["instagram"]["medios"] = lista
    if err_ig: out["errores"]["ig_media_insights"] = err_ig
    out["llamadas_get"] = LLAMADAS["n"]
    return out


if __name__ == "__main__":
    sys.path.insert(0, str(RAIZ / "sistema"))
    import publicar
    try:
        tok = publicar.token_pagina(os.environ)
    except Exception as e:
        print(f"No se obtuvo el token de Página: {e}"); sys.exit(1)
    if not tok:
        print("Falta el secreto META_PAGE_TOKEN; no se hizo ninguna llamada."); sys.exit(0)
    desde = sys.argv[1] if len(sys.argv) > 1 else LANZAMIENTO
    r = leer_todo(tok, desde)
    d = RAIZ / "registro" / "metricas_redes"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{date.today().isoformat()}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(json.dumps({k: r[k] for k in ("fecha", "errores", "llamadas_get")}, ensure_ascii=False, indent=1))
    print("FB publicaciones:", len(r["facebook"].get("publicaciones", [])), "· FB reels:", len(r["facebook"].get("reels", [])),
          "· IG medios:", len(r["instagram"].get("medios", [])))
