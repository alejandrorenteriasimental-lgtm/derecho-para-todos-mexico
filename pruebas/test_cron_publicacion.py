"""Regresión 1-12-2026: el cron de GitHub omitió la ejecución de las 09:03 del 30-11 y la imagen no salió en Instagram.
El flujo de publicación debe tener al menos 3 ejecuciones programadas dentro de la ventana de Instagram de cada horario."""
import json, re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _horas_cron():
    s = (RAIZ / ".github/workflows/publicacion.yml").read_text(encoding="utf-8")
    return [int(h) * 60 + int(m) for m, h in re.findall(r'cron:\s*"(\d+) (\d+) \* \* \*"', s)]


def test_respaldo_en_ventana_instagram():
    ventana = float(json.loads((RAIZ / "data/lanzamiento.json").read_text(encoding="utf-8"))["IG_VENTANA_H"]) * 60
    crons = _horas_cron()
    for hora_pub in (15 * 60, 1 * 60):          # imagen 09:00 CDMX (15:00 UTC), Reel 19:00 CDMX (01:00 UTC)
        dentro = [c for c in crons if 0 <= (c - hora_pub) % 1440 <= ventana / 2]
        assert len(dentro) >= 3, (hora_pub, dentro)
