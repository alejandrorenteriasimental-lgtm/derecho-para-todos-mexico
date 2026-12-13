"""Vigilancia de reformas sobre contenido YA PRODUCIDO o PROGRAMADO.
Para cada pieza del calendario desde hoy en adelante (imagen, Reel y variantes) vuelve a cotejar sus fuentes contra
el texto oficial vigente (sistema/verificador.py: identidad, vigencia, literal y huella del artículo). Si una fuente
queda CAMBIO_NORMATIVO o RECHAZADA, la pieza entra a estado/retenidas_reforma.json: el publicador deja de programarla
y publicarla hasta que la revisión editorial la corrija o la libere. Las fallas de red solo se registran (no retienen).
Corre en GitHub Actions (acceso a diputados.gob.mx). Uso: python sistema/vigilancia_reformas.py [dias=120]"""
import json, sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verificador, publicador

RAIZ = Path(__file__).resolve().parent.parent
RET = RAIZ / "estado" / "retenidas_reforma.json"


def piezas_futuras(dias):
    hoy = datetime.now(publicador.MX).date(); hasta = hoy + timedelta(days=dias)
    cal = json.loads(publicador.CAL.read_text()); out = []
    for d in cal["dias"]:
        if not (hoy.isoformat() <= d["fecha"] <= hasta.isoformat()): continue
        for fmt in ("imagen", "reel"):
            e = d.get(fmt) or {}
            for x in (e, e.get("tiktok") or {}, e.get("ig") or {}):
                if x.get("pieza"): out.append((d["fecha"], x["pieza"]))
    return out


def main(dias=120):
    memo, memo_ev = {}, {}
    def transp(url, timeout=60):
        if url not in memo:
            try: memo[url] = ("ok", verificador.transporte_resiliente(url))
            except Exception as e: memo[url] = ("err", e)
        t, v = memo[url]
        if t == "err": raise v
        return v
    ret = json.loads(RET.read_text()) if RET.exists() else {"piezas": {}}
    informe = {"fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"), "revisadas": 0, "retenidas_nuevas": [], "transitorias": []}
    for fecha, pid in piezas_futuras(int(dias)):
        g = RAIZ / "piezas" / pid / "guion.json"
        if not g.exists(): continue
        guion = json.loads(g.read_text()); informe["revisadas"] += 1
        if informe["revisadas"] % 20 == 0: print("revisadas", informe["revisadas"], flush=True)
        g2 = verificador.adaptar(guion)
        for f in g2.get("fuentes", []):
            if f.get("nivel") != "oficial": continue
            k = (f.get("url"), str(f.get("articulo")), f.get("literal"), f.get("huella_articulo"))
            if k not in memo_ev: memo_ev[k] = verificador.verificar_fuente(f, transp)
            ev = memo_ev[k]
            if ev["estado"] in ("CAMBIO_NORMATIVO", "RECHAZADA") and pid not in ret["piezas"]:
                ret["piezas"][pid] = {"fecha_publicacion": fecha, "fuente": f.get("id"), "documento": f.get("documento"), "articulo": f.get("articulo"),
                                      "estado": ev["estado"], "motivo": ev["motivo"], "detectado": informe["fecha"]}
                informe["retenidas_nuevas"].append({"pieza": pid, "fecha": fecha, **ret["piezas"][pid]})
            elif ev["estado"] == "RETENER":
                informe["transitorias"].append({"pieza": pid, "motivo": ev["motivo"]})
    RET.write_text(json.dumps(ret, ensure_ascii=False, indent=1))
    sal = RAIZ / "registro" / "vigilancia_reformas"; sal.mkdir(parents=True, exist_ok=True)
    (sal / f"{informe['fecha'][:10]}.json").write_text(json.dumps(informe, ensure_ascii=False, indent=1))
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in informe.items()}, ensure_ascii=False))
    if informe["retenidas_nuevas"]:
        print("::warning title=Reforma detectada::" + "; ".join(f"{x['pieza']} ({x['documento']} art. {x['articulo']})" for x in informe["retenidas_nuevas"])[:900])


if __name__ == "__main__":
    main(*sys.argv[1:])
