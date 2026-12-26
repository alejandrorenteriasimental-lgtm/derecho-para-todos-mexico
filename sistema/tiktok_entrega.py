"""TikTok · entrega diaria para publicar a mano (25-12-2026).

La API de borradores de TikTok (bandeja) no acepta texto ni portada para video: el borrador llega sin descripción y con
la portada que elija la app. Esta página reúne, para hoy y los próximos 7 días, lo que el responsable necesita al
publicar desde la app: fecha y hora, enlace al video aprobado, copy definitivo de TikTok con botón «Copiar», portada
(imagen diseñada cuando existe y segundo sugerido del video) y el recordatorio de activar «Contenido generado por IA».

Salida: sitio/tiktok/index.html (página móvil, noindex; GitHub Pages, rama gh-pages, la publica tiktok-programacion.yml).
Solo muestra piezas del calendario con aprobación vigente de su versión exacta (las que tiktok.py enviaría).
Uso: python sistema/tiktok_entrega.py [días]   Costo: 0 MXN.
"""
import html, json, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fase2, publicador, tiktok, tiktok_programar

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "sitio" / "tiktok" / "index.html"
RESPALDO = RAIZ / "estado" / "respaldo.json"
REPO = tiktok_programar.REPO
SEGUNDO_PORTADA = 1.0       # el gancho con el título en pantalla aparece en el primer segundo en ambos formatos
DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def url_asset(release, asset, repo=REPO):
    return f"https://github.com/{repo}/releases/download/{release}/{asset}" if release and asset else None


def enlaces(x, repo=REPO):
    """(video, portada) públicos del release para la pieza x del calendario (Reel o su versión larga de TikTok)."""
    if fase2.es_fase2(x["pieza"]):
        v = fase2.cargar().get(x["pieza"]) or {}
        a = next((a for a in v.get("archivos", []) if a.get("sha256") == x.get("sha256")), None) or {}
        p = v.get("portada") or {}
        return url_asset(a.get("release"), a.get("asset"), repo), url_asset(p.get("release"), p.get("asset"), repo)
    try: r = json.loads(RESPALDO.read_text()).get(x["pieza"]) or {}
    except (OSError, ValueError): r = {}
    a = r.get(x.get("archivo")) or next((v for k, v in r.items() if k.endswith(".mp4") and v.get("sha256") == x.get("sha256")), {})
    return url_asset(a.get("release"), a.get("asset"), repo), None


def vigente(e, ahora):
    """Aprobación vigente de la versión exacta (las delegadas en veto se muestran, marcadas)."""
    try:
        publicador.comprobar_decision(e, ahora); return "lista"
    except publicador.EnPlazoDeVeto as x: return f"en plazo de veto ({str(x).rsplit('hasta ', 1)[-1][:16].replace('T', ' ')} UTC)"
    except publicador.NoAprobada: return None


def piezas(dias=7, ahora=None, env=os.environ, cal=None):
    ahora = ahora or datetime.now(timezone.utc)
    hoy = ahora.astimezone(publicador.MX).date()
    cal = cal or json.loads(publicador.CAL.read_text())
    hasta = env.get("PUBLICAR_HASTA"); out = []
    for d in sorted(cal["dias"], key=lambda d: d["fecha"]):
        f = d["fecha"]
        if not (hoy.isoformat() <= f <= (hoy + timedelta(days=dias)).isoformat()) or "reel" not in d: continue
        if hasta and f > hasta: continue
        e = d["reel"]; estado = vigente(e, ahora)
        if not estado: continue
        x, variante = tiktok_programar.pieza_esperada(e)
        video, portada = enlaces(x)
        try: copy = tiktok.texto_tiktok(e["pieza"])
        except (OSError, KeyError, ValueError): copy = ""
        out.append({"fecha": f, "hora": tiktok_programar.HORA_TIKTOK, "pieza": x["pieza"], "version": x["version"], "variante": variante,
                    "tema": publicador.titulo(e["pieza"]), "copy": copy, "video": video, "portada": portada,
                    "segundo_portada": SEGUNDO_PORTADA, "duracion_s": x.get("duracion_s") or e.get("duracion_s"), "estado": estado,
                    "fase2": bool(e.get("fase2"))})
    out += clips(dias, ahora, env, cal)
    return sorted(out, key=lambda p: (p["fecha"], p["hora"]))


def clips(dias=7, ahora=None, env=os.environ, cal=None):
    """26-12-2026: clips verticales de documental de la fase 2 (dia["clip"], 14:00). TikTok los recibe por esta página
    (la bandeja de la API admite una pieza por día y es la del Reel)."""
    ahora = ahora or datetime.now(timezone.utc); hoy = ahora.astimezone(publicador.MX).date()
    cal = cal or json.loads(publicador.CAL.read_text()); hasta = env.get("PUBLICAR_HASTA"); out = []
    for d in sorted(cal["dias"], key=lambda d: d["fecha"]):
        f = d["fecha"]; e = d.get("clip")
        if not e or not e.get("fase2") or not (hoy.isoformat() <= f <= (hoy + timedelta(days=dias)).isoformat()): continue
        if hasta and f > hasta: continue
        estado = vigente(e, ahora)
        if not estado: continue
        video, portada = enlaces(e)
        try: copy = publicador.texto_red(e, "tiktok")
        except Exception: copy = ""
        out.append({"fecha": f, "hora": e["hora"], "pieza": e["pieza"], "version": e["version"], "variante": "clip", "tema": publicador.titulo_de(e),
                    "copy": copy, "video": video, "portada": portada, "segundo_portada": SEGUNDO_PORTADA, "duracion_s": e.get("duracion_s"),
                    "estado": estado, "fase2": True})
    return out


def fecha_larga(f):
    d = datetime.fromisoformat(f).date()
    return f"{DIAS_SEMANA[d.weekday()]} {d.day} de {MESES[d.month - 1]}"


CSS = """*{box-sizing:border-box}body{margin:0;font:16px/1.45 -apple-system,system-ui,Segoe UI,Roboto,sans-serif;background:#0B1626;color:#F4F1EA}
header{padding:18px 16px 8px}h1{font-size:20px;margin:0 0 4px}header p{margin:0;color:#C9D3E0;font-size:14px}
main{padding:8px 12px 40px;max-width:640px;margin:0 auto}article{background:#14243A;border-radius:14px;padding:14px;margin:12px 0;border:1px solid #23395A}
.f{font-weight:700;font-size:17px}.h{color:#F5B83D;font-weight:700}.t{margin:6px 0 10px;color:#C9D3E0}
.ia{display:block;background:#3A1E1E;border:1px solid #B5473A;border-radius:10px;padding:8px 10px;margin:10px 0;font-weight:700}
textarea{width:100%;min-height:150px;border-radius:10px;border:1px solid #2F4A70;background:#0B1626;color:#F4F1EA;padding:10px;font-family:inherit;font-size:15px;line-height:1.4}
.b{display:inline-block;margin:8px 8px 0 0;padding:11px 14px;border-radius:10px;background:#F5B83D;color:#0B1626;font-weight:700;text-decoration:none;border:0;font-size:15px}
.b2{background:#23395A;color:#F4F1EA}.p{display:flex;gap:12px;align-items:flex-start;margin-top:10px}.p img{width:96px;border-radius:8px;border:1px solid #2F4A70}
.m{font-size:13px;color:#9FB0C6}.v{color:#F5B83D;font-size:13px}footer{color:#9FB0C6;font-size:12px;padding:0 16px 30px;text-align:center}"""

JS = """function copiar(id,b){var t=document.getElementById(id);var ok=function(){b.textContent='¡Copiado!';setTimeout(function(){b.textContent='Copiar texto'},1800)};
if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t.value).then(ok,function(){t.select();document.execCommand('copy');ok()})}else{t.select();document.execCommand('copy');ok()}}"""


def pagina(ps, generado):
    e = html.escape
    arts = []
    for i, p in enumerate(ps):
        dur = f" · {p['duracion_s']:.0f} s" if p.get("duracion_s") else ""
        video = f'<a class="b b2" href="{e(p["video"])}" download>Descargar video</a>' if p.get("video") else '<span class="m">Video: sin enlace público todavía</span>'
        img = f'<img src="{e(p["portada"])}" alt="Portada de {e(p["tema"])}" loading="lazy">' if p.get("portada") else ""
        port_txt = (f'Portada: sube esta imagen (<a class="v" href="{e(p["portada"])}" download>descargar</a>) o elige el cuadro del segundo {p["segundo_portada"]:g}.'
                    if p.get("portada") else f'Portada: elige el cuadro del segundo {p["segundo_portada"]:g} (título del gancho).')
        veto = "" if p["estado"] == "lista" else f'<div class="v">Aprobación delegada {e(p["estado"])}: publícala solo después.</div>'
        arts.append(f"""<article><div class="f">{e(fecha_larga(p['fecha']).capitalize())} · <span class="h">{e(p['hora'])} h</span></div>
<div class="t">{e(p['tema'])}<span class="m">{dur} · {e(p['pieza'])} v{e(p['version'])}</span></div>{veto}
<span class="ia">Antes de publicar, activa la etiqueta «Contenido generado por IA» en las opciones de la publicación</span>
<textarea id="c{i}" readonly>{e(p['copy'])}</textarea>
<button class="b" onclick="copiar('c{i}',this)">Copiar texto</button>{video}
<div class="p">{img}<div class="m">{port_txt}</div></div></article>""")
    cuerpo = "\n".join(arts) or '<article>No hay piezas aprobadas para estos días.</article>'
    return f"""<!DOCTYPE html>
<html lang="es-MX"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow,noarchive"><title>TikTok · entrega diaria · Aquí Dice la Ley</title>
<style>{CSS}</style></head><body>
<header><h1>TikTok · entrega diaria</h1><p>Hoy y los próximos 7 días. Publica desde la app a la hora indicada con el texto y la portada de cada día.</p></header>
<main>{cuerpo}</main>
<footer>Actualizado {e(generado)} (hora del centro de México). Solo piezas con aprobación vigente de su versión exacta.</footer>
<script>{JS}</script></body></html>
"""


def generar(dias=7, ahora=None, env=os.environ, salida=None):
    ahora = ahora or datetime.now(timezone.utc)
    ps = piezas(dias, ahora, env)
    salida = Path(salida or SALIDA); salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(pagina(ps, ahora.astimezone(publicador.MX).strftime("%d-%m-%Y %H:%M")), encoding="utf-8")
    return ps


if __name__ == "__main__":
    ps = generar(int(sys.argv[1]) if len(sys.argv) > 1 else 7, env=publicador.con_autorizacion(os.environ))
    print(json.dumps([{k: p[k] for k in ("fecha", "pieza", "estado", "video")} for p in ps], ensure_ascii=False, indent=1))
