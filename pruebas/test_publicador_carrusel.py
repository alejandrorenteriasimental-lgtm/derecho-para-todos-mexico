"""Fase 2 (22-12-2026): carruseles y clips en el publicador. Facebook: el carrusel es UNA publicación programada con
sus tarjetas como fotos no publicadas (temporary=true); Instagram: contenedores por tarjeta + uno CAROUSEL, publicado a
la hora. Clips: se tratan como Reels (Facebook, YouTube e Instagram). Toda tarjeta debe ser idéntica a la aprobada."""
import hashlib, json, sys
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sistema"))
import publicador, publicar, instagram

ENV = {"PUBLICAR": "1", "LANZAMIENTO_AUTORIZADO": "SI", "META_PAGE_ID": "P1", "META_PAGE_TOKEN": "TOK", "META_IG_ID": "IG1"}


def sha(b): return hashlib.sha256(b).hexdigest()


@pytest.fixture
def cal(tmp_path, monkeypatch):
    """Calendario de prueba con un carrusel de 3 tarjetas y un clip, ambos con aprobación registrada."""
    tarjetas_bytes = [f"tarjeta {i}".encode() for i in range(1, 4)]
    tarjetas = [{"archivo": f"C_X_{i}.png", "sha256": sha(b), "asset_id": 100 + i} for i, b in enumerate(tarjetas_bytes, 1)]
    hc = publicador.huella_conjunto([t["sha256"] for t in tarjetas]); clip = b"clip mp4"
    dias = [{"fecha": "2027-01-05", "carrusel": {"pieza": "C20270105", "version": hc[:16], "hora": "09:00", "sha256": hc, "tarjetas": tarjetas,
                                              "clave_copy": "2027-01-05|Carrusel (6 tarjetas)"},
             "clip": {"pieza": "K20270105", "version": sha(clip)[:16], "hora": "13:00", "archivo": "K_final.mp4", "sha256": sha(clip),
                      "asset_id": 7, "titulo": "Clip de prueba", "copy": {"facebook": "Copy FB del clip", "instagram": "Copy IG del clip", "youtube": "Copy YT"}}}]
    c = tmp_path / "cal.json"; c.write_text(json.dumps({"dias": dias}))
    ap = tmp_path / "aprob.jsonl"
    ap.write_text("\n".join(json.dumps({"pieza": e["pieza"], "decision": "APROBADA", "version": e["version"], "huella_archivo": e["sha256"]})
                            for e in (dias[0]["carrusel"], dias[0]["clip"])) + "\n")
    copys = tmp_path / "copys.json"
    copys.write_text(json.dumps({"piezas": {"2027-01-05|Carrusel (6 tarjetas)": {"facebook": "Copy FB del carrusel", "instagram": "Copy IG del carrusel"}}}))
    for k, v in (("CAL", c), ("APROB", ap), ("COPYS_F2", copys), ("PAUSA", tmp_path / "pausa.json"), ("VERSIONES_IG", tmp_path / "v.json"),
                 ("RETENIDAS_REFORMA", tmp_path / "ret.json")):
        monkeypatch.setattr(publicador, k, v)
    monkeypatch.setattr(publicar, "LIBRO", tmp_path / "ops.jsonl")
    contenido = {t["archivo"]: b for t, b in zip(tarjetas, tarjetas_bytes)}; contenido["K_final.mp4"] = clip
    def bajar(e, carpeta, env):
        f = tmp_path / e["archivo"]
        if not f.exists(): f.write_bytes(contenido[e["archivo"]])
        return f
    return {"tmp": tmp_path, "bajar": bajar, "dias": dias, "contenido": contenido}


def test_simulacion_programa_carrusel_y_clip_en_facebook_y_clip_en_youtube(cal):
    ahora = publicador.hora_utc("2027-01-05", "09:00") - timedelta(days=2)
    r = publicador.ejecutar(ahora, env={}, bajar=cal["bajar"])
    acc = {a["formato"]: a for a in r["acciones"]}
    assert not r.get("pausa") and acc["carrusel"]["facebook"] == "SIMULADO" and acc["clip"]["facebook"] == "SIMULADO"
    assert "youtube" in acc["clip"] and "youtube" not in acc["carrusel"]
    ops = [json.loads(l) for l in (cal["tmp"] / "ops.jsonl").read_text().splitlines()]
    assert any(o["formato"] == "carrusel" and o["tarjetas"] == 3 for o in ops)


def test_carrusel_va_a_instagram_a_la_hora_sin_depender_de_ig_reels(cal):
    r = publicador.ejecutar(publicador.hora_utc("2027-01-05", "09:00") + timedelta(minutes=5), env={}, bajar=cal["bajar"])
    acc = {a["formato"]: a for a in r["acciones"]}
    assert acc["carrusel"]["instagram"] == "SIMULADO" and "instagram" not in acc["clip"]


def test_tarjeta_alterada_detiene_todo(cal):
    (cal["tmp"] / "C_X_2.png").write_bytes(b"otra imagen")
    r = publicador.ejecutar(publicador.hora_utc("2027-01-05", "09:00") - timedelta(days=2), env={}, bajar=cal["bajar"])
    assert r["pausa"] and "C_X_2.png no es la aprobada" in r["pausa"] and publicador.PAUSA.exists()


def test_tarjetas_reordenadas_no_coinciden_con_la_huella_aprobada(cal):
    e = cal["dias"][0]["carrusel"]; e2 = {**e, "tarjetas": [e["tarjetas"][1], e["tarjetas"][0], e["tarjetas"][2]]}
    f = publicador.bajar_entrada(e2, cal["tmp"], {}, cal["bajar"])
    with pytest.raises(publicador.NoAprobada, match="huella del carrusel"):
        publicador.comprobar_entrada(e2, f)


def test_copy_por_plataforma(cal):
    e = cal["dias"][0]["carrusel"]; k = cal["dias"][0]["clip"]
    assert publicador.texto_red(e, "facebook") == "Copy FB del carrusel" and publicador.texto_red(e, "instagram") == "Copy IG del carrusel"
    assert publicador.texto_red(k, "youtube") == "Copy YT" and publicador.titulo_de(k) == "Clip de prueba"


class FBFalso:
    def __init__(self): self.fotos, self.feed, self.publicadas = [], [], []
    def __call__(self, metodo, url, cab=None, datos=None, timeout=60):
        assert cab.get("Authorization") == "OAuth TOK"
        p = urlparse(url).path; r = lambda d: (200, json.dumps(d).encode())
        if p.endswith("/P1/photos"):
            assert b'name="published"\r\n\r\nfalse' in datos and b'name="temporary"\r\n\r\ntrue' in datos
            self.fotos.append(f"F{len(self.fotos) + 1}"); return r({"id": self.fotos[-1]})
        if p.endswith("/P1/scheduled_posts") or p.endswith("/P1/posts"):
            return r({"data": [{"id": i, "message": m} for i, m in self.publicadas]})
        if p.endswith("/P1/feed"):
            c = {k: v[0] for k, v in parse_qs(datos.decode()).items()}; self.feed.append(c)
            self.publicadas.append(("P1_99", c["message"])); return r({"id": "P1_99"})
        raise AssertionError(f"ruta inesperada {metodo} {url}")


def test_facebook_un_solo_feed_con_las_tarjetas_y_sin_duplicar(tmp_path):
    pngs = []
    for i in range(3):
        f = tmp_path / f"t{i}.png"; f.write_bytes(b"png%d" % i); pngs.append(f)
    fb, libro = FBFalso(), tmp_path / "ops.jsonl"
    r = publicar.publicar_carrusel("C1", pngs, "Copy aprobado", "h" * 16, 1800000000, env=ENV, http=fb, libro=libro)
    assert r["estado"] == "PROGRAMADO" and fb.fotos == ["F1", "F2", "F3"] and len(fb.feed) == 1
    c = fb.feed[0]
    assert [json.loads(c[f"attached_media[{i}]"])["media_fbid"] for i in range(3)] == ["F1", "F2", "F3"]
    assert c["published"] == "false" and c["scheduled_publish_time"] == "1800000000" and c["message"] == "Copy aprobado"
    r2 = publicar.publicar_carrusel("C1", pngs, "Copy aprobado", "h" * 16, 1800000000, env=ENV, http=fb, libro=libro)
    assert r2["origen"] == "libro" and len(fb.feed) == 1 and len(fb.fotos) == 3


def test_facebook_carrusel_rechaza_menos_de_dos_tarjetas(tmp_path):
    f = tmp_path / "t.png"; f.write_bytes(b"x")
    with pytest.raises(publicar.ErrorGraph, match="de 2 a 10"):
        publicar.publicar_carrusel("C1", [f], "Copy", "h" * 16, env=ENV, http=FBFalso(), libro=tmp_path / "o.jsonl")


class IGCarruselFalso:
    def __init__(self): self.contenedores, self.publicados, self.fotos = {}, [], 0
    def __call__(self, metodo, url, cab=None, datos=None, timeout=60):
        u = urlparse(url); p = u.path; r = lambda d: (200, json.dumps(d).encode())
        campos = {k: v[0] for k, v in parse_qs(datos.decode()).items()} if datos and cab.get("Content-Type", "").startswith("application/x-www") else {}
        if p.endswith("/P1/photos"): self.fotos += 1; return r({"id": f"F{self.fotos}"})
        if p.split("/")[-1].startswith("F"): return r({"images": [{"width": 1080, "source": f"https://scontent.example/{p.split('/')[-1]}.png"}]})
        if p.endswith("/IG1/media") and metodo == "POST":
            cid = f"C{len(self.contenedores) + 1}"; self.contenedores[cid] = campos; return r({"id": cid})
        if p.endswith("/IG1/media") and metodo == "GET": return r({"data": [{"id": m, "caption": c} for m, c in self.publicados]})
        if p.split("/")[-1] in self.contenedores: return r({"status_code": "FINISHED"})
        if p.endswith("/IG1/media_publish"):
            cid = campos["creation_id"]; self.publicados.append(("M1", self.contenedores[cid]["caption"])); return r({"id": "M1"})
        raise AssertionError(f"ruta inesperada {metodo} {url}")


def test_instagram_carrusel_hijos_y_un_solo_media_publish(tmp_path):
    pngs = []
    for i in range(3):
        f = tmp_path / f"t{i}.png"; f.write_bytes(b"png%d" % i); pngs.append(f)
    ig, libro = IGCarruselFalso(), tmp_path / "ops.jsonl"
    r = instagram.publicar_ig("C1", "carrusel", pngs, "Copy IG", "h" * 16, env=ENV, http=ig, libro=libro, dormir=lambda s: None)
    assert r["estado"] == "PUBLICADO" and ig.fotos == 3 and len(ig.publicados) == 1
    hijos = [c for c, v in ig.contenedores.items() if v.get("is_carousel_item") == "true"]
    padre = [v for v in ig.contenedores.values() if v.get("media_type") == "CAROUSEL"]
    assert len(hijos) == 3 and len(padre) == 1 and padre[0]["children"] == ",".join(hijos) and padre[0]["caption"] == "Copy IG"
    assert all("caption" not in ig.contenedores[h] for h in hijos)
    r2 = instagram.publicar_ig("C1", "carrusel", pngs, "Copy IG", "h" * 16, env=ENV, http=ig, libro=libro, dormir=lambda s: None)
    assert r2["origen"] == "libro" and len(ig.publicados) == 1
