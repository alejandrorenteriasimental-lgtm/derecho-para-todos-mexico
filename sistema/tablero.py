"""Tablero de seguimiento por pieza (determinista, sin IA, 0 MXN). Une la última lectura de métricas de Facebook e
Instagram (registro/metricas_redes/AAAA-MM-DD.json, que escribe meta-prueba.yml en modo «metricas»), los datos públicos de
TikTok y YouTube que existan en registro/metricas_publicas/*.json, y el tema/formato de cada guion. Cada dato faltante
queda marcado con su causa («sin permiso», «sin dato»): nunca se estima.

Salida: registro/tablero.csv (una fila por pieza y red) y registro/tablero_resumen.json (por tema, formato, red y estilo).
Uso: python sistema/tablero.py
"""
import csv, glob, json, statistics as st
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
COLS = ["pieza", "red", "formato", "estilo", "tema", "fecha", "vistas", "alcance", "retencion_3s", "tiempo_medio_s", "completado_pct",
        "seguidores_nuevos", "comentarios", "compartidos", "guardados", "minutos_produccion", "nota"]


def tema(pid):
    g = RAIZ / "piezas" / pid / "guion.json"
    if not g.exists(): return ""
    d = json.loads(g.read_text()); f = next(iter(d.get("fuentes", {}).values()), {})
    return f.get("documento", "")


def filas_meta():
    archivos = sorted(glob.glob(str(RAIZ / "registro/metricas_redes/*.json")))
    if not archivos: return []
    d = json.loads(Path(archivos[-1]).read_text()); out = []
    for x in d.get("facebook", {}).get("por_pieza", []):
        ins = x.get("insights") or {}
        out.append({"pieza": x.get("pieza"), "red": "facebook", "formato": x.get("formato"), "fecha": (x.get("programada_cdmx") or "")[:10],
                    "vistas": ins.get("post_media_view"), "alcance": ins.get("post_total_media_view_unique"), "comentarios": x.get("comentarios"),
                    "compartidos": x.get("compartidos"), "nota": "sin permiso (pages_read_user_content)" if x.get("error_nodo") else ""})
    for x in d.get("instagram", {}).get("medios", []):
        ins = x.get("insights") or {}
        out.append({"pieza": x.get("pieza"), "red": "instagram", "formato": x.get("formato"), "fecha": (x.get("creado") or "")[:10],
                    "vistas": ins.get("views"), "alcance": ins.get("reach"), "comentarios": x.get("comentarios"), "compartidos": ins.get("shares"),
                    "guardados": ins.get("saved"), "tiempo_medio_s": ins.get("ig_reels_avg_watch_time"),
                    "nota": "" if ins else "sin permiso (instagram_manage_insights)"})
    return out


def filas_publicas():
    out = []
    for f in sorted(glob.glob(str(RAIZ / "registro/metricas_publicas/*.json"))):
        for x in json.loads(Path(f).read_text()):
            out.append({**x, "nota": x.get("nota", "dato público (sin retención)")})
    return out


def main():
    filas = filas_meta() + filas_publicas()
    for r in filas:
        pid = r.get("pieza") or ""
        r["estilo"] = "v3" if pid.startswith("V2_") or "-V3" in pid else "v1"
        r["tema"] = r.get("tema") or tema(pid)
        for c in COLS: r.setdefault(c, None)
    (RAIZ / "registro").mkdir(exist_ok=True)
    with open(RAIZ / "registro/tablero.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, extrasaction="ignore"); w.writeheader(); w.writerows(filas)
    resumen = {}
    for clave in ("red", "formato", "tema", "estilo"):
        grupos = {}
        for r in filas:
            if isinstance(r.get("vistas"), (int, float)): grupos.setdefault(r.get(clave) or "?", []).append(r["vistas"])
        resumen[clave] = {k: {"piezas": len(v), "mediana_vistas": st.median(v)} for k, v in grupos.items()}
    resumen["filas"] = len(filas); resumen["sin_dato"] = sum(1 for r in filas if r.get("vistas") is None)
    (RAIZ / "registro/tablero_resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=1))
    print(json.dumps({"filas": len(filas), "sin_dato": resumen["sin_dato"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
