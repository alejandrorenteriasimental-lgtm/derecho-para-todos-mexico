"""14-12-2026: Reels de Instagram por video_url directo (prueba no pública: contenedor FINISHED con 72 s y cover_url)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sistema"))
import instagram, publicador


class GFalso:
    def __init__(self): self.posts = []
    def post(self, ruta, **k): self.posts.append((ruta, k)); return {"id": "C1"}


def test_video_url_directo_sin_carga_reanudable():
    g = GFalso()
    cid = instagram.crear_contenedor(g, "IG", "reel", "x.mp4", "texto", page=None, video_url="https://ejemplo/v.mp4")
    assert cid == "C1" and len(g.posts) == 1
    ruta, k = g.posts[0]
    assert k["video_url"] == "https://ejemplo/v.mp4" and "upload_type" not in k and k["media_type"] == "REELS"


def test_url_publica_solo_con_ig_via():
    assert publicador.url_publica({"asset_id": 1}, env={}) is None
    class R:
        def __enter__(s): return s
        def __exit__(s, *a): pass
        def read(s): return b'{"browser_download_url": "https://github.com/x/releases/download/t/a.mp4"}'
    u = publicador.url_publica({"asset_id": 1}, env={"IG_VIA": "video_url"}, abrir=lambda *a, **k: R())
    assert u.endswith("a.mp4")
