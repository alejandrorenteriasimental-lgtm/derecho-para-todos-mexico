"""Tablero de producción de la fase 2 (determinista, sin IA). Lee docs/fase2/calendario_fase2.csv y
docs/fase2/estado_piezas.json (lo actualiza cada sesión de producción) y escribe docs/fase2/tablero.md y tablero.json.
Uso: python sistema/tablero_fase2.py"""
import csv, json
from datetime import date, datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent; D = RAIZ / "docs/fase2"
ETAPAS = ["guion", "juridico", "render", "portada", "copy", "aprobada"]
REDES = ["facebook", "instagram", "tiktok", "youtube"]


def clave(r): return f"{r['fecha']}|{r['formato']}"


def generar(hoy=None):
    hoy = hoy or date.today()
    cal = list(csv.DictReader(open(D / "calendario_fase2.csv")))
    est = json.loads((D / "estado_piezas.json").read_text()) if (D / "estado_piezas.json").exists() else {}
    tot = len(cal); cuenta = {e: 0 for e in ETAPAS}; prog = {r: 0 for r in REDES}; errores = []
    for r in cal:
        s = est.get(clave(r), {})
        for e in ETAPAS: cuenta[e] += bool(s.get(e))
        for red in REDES: prog[red] += s.get("programada", {}).get(red) is True
        errores += [f"{clave(r)}: {x}" for x in s.get("errores", [])]
    pend = tot - cuenta["aprobada"]
    ini = date(2026, 12, 14); dias = max(1, (hoy - ini).days + 1); ritmo = cuenta["aprobada"] / dias
    limite = date(2026, 12, 27); quedan = max(0, (limite - hoy).days + 1)
    necesario = pend / quedan if quedan else float("inf")
    nombre = {"facebook": "Facebook", "instagram": "Instagram", "tiktok": "TikTok", "youtube": "YouTube"}
    previstas = {red: sum(1 for r in cal if nombre[red] in r["plataformas"]) for red in REDES}
    res = {"actualizado": datetime.now(timezone.utc).isoformat(timespec="minutes"), "piezas": tot, "pendientes": pend, "etapas": cuenta,
           "programadas_por_red": prog, "publicaciones_previstas": previstas, "errores": errores[-20:],
           "ritmo_aprobadas_por_dia": round(ritmo, 1), "necesario_por_dia_hasta_27_dic": round(necesario, 1),
           "proyeccion": "en tiempo" if ritmo >= necesario else "por debajo del ritmo necesario",
           "gasto_mxn": 0.0}
    (D / "tablero.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    md = [f"# Tablero de producción · fase 2", f"Actualizado: {res['actualizado']} UTC · gasto: $0.00 MXN", "",
          "| Etapa | Hechas | de |", "|---|---|---|"] + [f"| {e} | {cuenta[e]} | {tot} |" for e in ETAPAS]
    md += ["", "| Red | Programadas | Previstas |", "|---|---|---|"] + [f"| {red} | {prog[red]} | {previstas[red]} |" for red in REDES]
    md += ["", f"Ritmo: {res['ritmo_aprobadas_por_dia']} aprobadas/día · necesario: {res['necesario_por_dia_hasta_27_dic']}/día · **{res['proyeccion']}**", "",
           "Errores recientes:" if errores else "Sin errores registrados."] + [f"- {x}" for x in errores[-20:]]
    try:
        pl = json.loads((D / "plataformas.json").read_text())
        md += ["", "## Plataformas", "| Red | Publicación automática | Programación | Portadas | Métricas | Intervención |", "|---|---|---|---|---|---|"]
        md += [f"| {k} | {v['publicacion_automatica']} | {v['programacion']} | {v['portadas']} | {v['metricas']} | {v['intervencion']} |" for k, v in pl.items() if isinstance(v, dict)]
        pr = json.loads((D / "pendientes_responsable.json").read_text())
        md += ["", "## Lo que necesito del responsable"] + [f"{i+1}. **{a['accion']}** · {a['tiempo']} · {a['cuando']} · {a['bloquea']}" for i, a in enumerate(pr)]
    except (OSError, ValueError, KeyError):
        pass
    md += ["", "## Hitos", "- 23-12-2026: primeros 14 días listos", "- 31-12-2026: producción completa y programación preparada", "- 01-01-2027: lanzamiento", "- 28-02-2027: cierre de la fase 2",
           "", "Plan y decisiones: docs/fase2/plan_produccion.md · Calendario: docs/fase2/calendario_fase2.csv"]
    (D / "tablero.md").write_text("\n".join(md) + "\n")
    return res


if __name__ == "__main__":
    print(json.dumps(generar(), ensure_ascii=False, indent=1))
