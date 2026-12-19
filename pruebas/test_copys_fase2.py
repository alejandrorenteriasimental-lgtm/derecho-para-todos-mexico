import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sistema"))
import copys_fase2


def test_copys_fase2_sin_fallas():
    piezas, fallas = copys_fase2.revisar()
    assert piezas and not fallas, fallas
