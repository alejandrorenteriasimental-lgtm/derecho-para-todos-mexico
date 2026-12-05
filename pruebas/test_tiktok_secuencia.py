import sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sistema"))
import tiktok

CAL = {"dias": [{"fecha": f"2026-12-0{d}", "reel": {"pieza": f"R{d}"}} for d in range(4, 9)]}


def test_manda_la_primera_sin_enviar():
    enviados = {"R5"}
    ver = lambda e, env: e["pieza"] in enviados
    assert tiktok.siguiente_sin_enviar(date(2026, 12, 5), {}, CAL, ver) == "2026-12-06"
    enviados.clear()
    assert tiktok.siguiente_sin_enviar(date(2026, 12, 5), {}, CAL, ver) == "2026-12-05"


def test_no_se_adelanta_de_mas():
    ver = lambda e, env: True
    assert tiktok.siguiente_sin_enviar(date(2026, 12, 4), {}, CAL, ver) is None
