"""Control de los copys de la fase 2 (docs/fase2/copys_fase2.json) con sistema/copys.py: cada copy por separado
(con su fecha de publicación) y el lote por plataforma (inicios, cierres y llamadas a la acción repetidos).
Además: el copy debe ser distinto en cada plataforma. Uso: python sistema/copys_fase2.py  Costo: 0 MXN."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import copys
RAIZ = Path(__file__).resolve().parents[1]; ARCH = RAIZ / "docs/fase2/copys_fase2.json"


def revisar(archivo=ARCH):
    piezas = json.loads(Path(archivo).read_text())["piezas"]; lote, fallas = [], {}
    for clave, pl in piezas.items():
        fecha = clave.split("|")[0]
        if len(set(pl.values())) != len(pl): fallas.setdefault(clave, []).append("copy idéntico en dos plataformas")
        for red, t in pl.items():
            r = copys.revisar(t, red, fecha=fecha); lote.append((f"{clave}|{red}", red, t))
            if r["fallas"]: fallas.setdefault(f"{clave}|{red}", []).extend(r["fallas"])
    for k, r in copys.revisar_lote(lote).items():
        for f in r["fallas"]:
            if f not in fallas.get(k, []) and ("lote" in f): fallas.setdefault(k, []).append(f)
    return piezas, fallas


if __name__ == "__main__":
    piezas, fallas = revisar()
    for k, f in fallas.items(): print("FALLA", k, "; ".join(f))
    print(f"{sum(len(p) for p in piezas.values())} copys en {len(piezas)} piezas; {len(fallas)} con fallas")
    sys.exit(1 if fallas else 0)
