"""Regresión: «No.» al inicio de una respuesta es la negación, no la abreviatura de «número» (Reels 07, 12, 13 y 14-01
se narraron como «Número…» y la medición de WER no lo detectaba porque normaliza igual la referencia)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sistema"))
from normalizar import normalizar  # noqa: E402


def test_no_negacion_se_conserva():
    assert normalizar("No. La Constitución protege").startswith("No.")
    assert "número" not in normalizar("¿Es correcto? No. Desde la reforma").lower()


def test_no_abreviatura_de_numero():
    assert "número veintitrés" in normalizar("Tesis No. 23")
