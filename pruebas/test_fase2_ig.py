"""Fase 2 (02-01-2027): versión corta SOLO para Instagram de los Reels aprobados (F2-AAAAMMDD-R-IG).
· Instagram rechaza por API los Reels de más de ~45 s (2-11-2026); los Reels de la fase 2 duran 62–89 s.
· La versión corta vive en pilotos/specs_fase2_ig/<sid>_IG.json y se registra en estado/versiones_ig.json.
· Solo se aprueba si el Reel de origen está APROBADO, la especificación no cambió y la huella coincide; la fila lleva
  canal «delegada» (72 h de veto) y versión = sha256[:16], que es lo que comprueba publicador.version_ig.
· Una pieza de origen retenida por reforma retiene también su versión -IG."""
import json, sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sistema"))
import fase2, publicador


def test_ids_ig():
    assert fase2.es_ig("F2-20270105-R-IG") and fase2.es_ig("F2-20270105-K-IG")
    assert not fase2.es_ig("F2-20270105-R") and not fase2.es_ig("F2-20270105-C-IG")
    assert not fase2.es_fase2("F2-20270105-R-IG")          # el calendario y el tablero no la confunden con una pieza del día
    assert fase2.base_ig("F2-20270105-R-IG") == "F2-20270105-R"


@pytest.fixture
def ent(tmp_path, monkeypatch):
    raiz = tmp_path
    (raiz / "estado").mkdir(); (raiz / "pilotos" / "specs_fase2_ig").mkdir(parents=True)
    sp = raiz / "pilotos" / "specs_fase2_ig" / "F2_0105_renuncia_IG.json"
    sp.write_text(json.dumps({"id": "F2_0105_renuncia_IG", "escenas": []}))
    mp4 = raiz / "pilotos" / "salida2" / "F2_0105_renuncia_IG" / "F2_0105_renuncia_IG.mp4"; mp4.parent.mkdir(parents=True); mp4.write_bytes(b"video corto")
    monkeypatch.setattr(fase2, "RAIZ", raiz); monkeypatch.setattr(fase2, "SPECS_IG", raiz / "pilotos" / "specs_fase2_ig")
    monkeypatch.setattr(fase2, "VERSIONES_IG", raiz / "estado" / "versiones_ig.json")
    reg = raiz / "estado" / "fase2.json"; reg.write_text(json.dumps({"F2-20270105-R": {"estado": "APROBADA"}})); monkeypatch.setattr(fase2, "REG", reg)
    monkeypatch.setattr(fase2, "clave_de", lambda pid: ("2027-01-05|Reel caso cotidiano", {"fecha": "2027-01-05"}))
    monkeypatch.setattr(fase2, "spec_reel", lambda clave: (None, "F2_0105_renuncia", "F2_0105_renuncia"))
    subidos = []
    def subir(pid, rutas, env=None, http=None):
        subidos.append(pid); return [{"archivo": p.name, "sha256": fase2.sha256(p), "asset_id": 77, "asset": f"{pid}__x__{p.name}", "release": fase2.ETIQUETA} for p in rutas]
    monkeypatch.setattr(fase2, "subir", subir)
    return {"raiz": raiz, "sp": sp, "mp4": mp4, "subidos": subidos}


def test_archivos_ig_usa_spec_corta_y_portada_del_reel(ent):
    sp, (mp4,), portada, meta = fase2.archivos("F2-20270105-R-IG")
    assert sp == ent["sp"] and mp4 == ent["mp4"] and meta["de"] == "F2-20270105-R" and meta["id_salida"] == "F2_0105_renuncia_IG"
    with pytest.raises(fase2.NoPreparable): fase2.archivos("F2-20270105-K-IG")      # sin clip de documental en este escenario


def test_preparar_y_aprobar_ig(ent):
    with pytest.raises(fase2.NoPreparable): fase2.preparar_ig("F2-20270105-R-IG", {"ok": False, "fallas": ["x"]})
    v = fase2.preparar_ig("F2-20270105-R-IG", {"ok": True, "fallas": [], "duracion_s": 43.9})
    assert v["estado"] == "PENDIENTE_APROBACION" and v["asset_id"] == 77 and v["de"] == "F2-20270105-R"
    assert publicador.version_ig.__doc__  # el publicador la lee por «<pieza>-IG»
    with pytest.raises(ValueError): fase2.aprobar_ig("F2-20270105-R-IG", "0" * 12, "Claude")        # huella ajena
    fila = fase2.aprobar_ig("F2-20270105-R-IG", v["sha256"][:12], "Claude")
    assert fila["canal"] == "delegada" and fila["version"] == v["sha256"][:16] and fila["huella_archivo"] == v["sha256"]
    assert json.loads((ent["raiz"] / "estado" / "versiones_ig.json").read_text())["F2-20270105-R-IG"]["estado"] == "APROBADA"
    linea = json.loads((ent["raiz"] / "estado" / "aprobaciones.jsonl").read_text().splitlines()[-1])
    assert linea["pieza"] == "F2-20270105-R-IG"


def test_no_aprueba_si_cambia_la_spec_o_el_origen_no_esta_aprobado(ent):
    v = fase2.preparar_ig("F2-20270105-R-IG", {"ok": True, "fallas": [], "duracion_s": 43.9})
    ent["sp"].write_text(json.dumps({"id": "F2_0105_renuncia_IG", "escenas": [1]}))
    with pytest.raises(ValueError, match="cambió"): fase2.aprobar_ig("F2-20270105-R-IG", v["sha256"][:12], "Claude")
    fase2.REG.write_text(json.dumps({"F2-20270105-R": {"estado": "RECHAZADA"}}))
    with pytest.raises(ValueError, match="origen"): fase2.aprobar_ig("F2-20270105-R-IG", v["sha256"][:12], "Claude")


def test_fusionar_envia_ig_a_versiones_ig(ent, tmp_path):
    f = tmp_path / "frag.json"
    f.write_text(json.dumps({"F2-20270105-R-IG": {"estado": "PENDIENTE_APROBACION", "sha256": "a" * 64}, "F2-20270106-R": {"estado": "REVISION_HUMANA"}}))
    fase2.fusionar([f])
    assert "F2-20270105-R-IG" in json.loads(fase2.VERSIONES_IG.read_text())
    assert "F2-20270105-R-IG" not in json.loads(fase2.REG.read_text()) and "F2-20270106-R" in json.loads(fase2.REG.read_text())


def test_fusionar_no_pisa_ig_aprobada(ent, tmp_path):
    fase2.VERSIONES_IG.write_text(json.dumps({"F2-20270105-R-IG": {"estado": "APROBADA", "sha256": "b" * 64}}))
    f = tmp_path / "frag.json"; f.write_text(json.dumps({"F2-20270105-R-IG": {"estado": "CONTROL_FALLIDO"}}))
    fase2.fusionar([f])
    assert json.loads(fase2.VERSIONES_IG.read_text())["F2-20270105-R-IG"]["estado"] == "APROBADA"


def test_retencion_por_reforma_alcanza_la_version_ig(tmp_path, monkeypatch):
    r = tmp_path / "ret.json"; r.write_text(json.dumps({"piezas": {"F2-20270105-R": {"motivo": "cambió el art. 79"}}}))
    monkeypatch.setattr(publicador, "RETENIDAS_REFORMA", r)
    assert publicador.retenida_por_reforma("F2-20270105-R-IG")
    assert not publicador.retenida_por_reforma("F2-20270106-R-IG")


def test_specs_ig_del_repositorio_mismas_citas_literales_y_mas_cortas():
    """Cada especificación corta: mismo Reel de origen, citas literales tomadas sin cambios del original, y menos texto."""
    raiz = Path(__file__).resolve().parent.parent
    for sp in sorted((raiz / "pilotos" / "specs_fase2_ig").glob("*_IG.json")):
        c = json.loads(sp.read_text()); o = json.loads((raiz / "pilotos" / "specs_fase2" / f"{c['id'][:-3]}.json").read_text())
        assert c["id"] == o["id"] + "_IG" and c["fecha"] == o["fecha"] and c.get("doc_dir") == o.get("doc_dir")
        citas_o = {e["cita"] for e in o["escenas"] if e.get("cita")}
        assert {e["cita"] for e in c["escenas"] if e.get("cita")} <= citas_o, sp.name
        assert c["escenas"][-1]["tipo"] == "cierre" and "no asesoría legal" in c["escenas"][-1]["texto"], sp.name
        largo = lambda s: sum(len(e.get("texto", "")) for e in s["escenas"])
        assert largo(c) <= 0.75 * largo(o), sp.name


def test_estado_piezas_muestra_la_version_corta(ent, tmp_path, monkeypatch):
    est = tmp_path / "est.json"; est.write_text(json.dumps({"2027-01-05|Reel caso cotidiano": {}}))
    cal = tmp_path / "cal.json"; cal.write_text(json.dumps({"dias": [{"fecha": "2027-01-05", "reel": {"pieza": "F2-20270105-R", "fase2": True}}]}))
    monkeypatch.setattr(fase2, "ESTADO_PIEZAS", est)
    fase2.REG.write_text(json.dumps({"F2-20270105-R": {"estado": "APROBADA", "controles": {"duracion_s": 65.4}}}))
    e = fase2.actualizar_estado_piezas(cal, ops=[])["2027-01-05|Reel caso cotidiano"]
    assert "sin versión corta" in e["programada"]["instagram"]
    fase2.VERSIONES_IG.write_text(json.dumps({"F2-20270105-R-IG": {"estado": "APROBADA", "duracion_s": 39.8}}))
    e = fase2.actualizar_estado_piezas(cal, ops=[])["2027-01-05|Reel caso cotidiano"]
    assert "F2-20270105-R-IG" in e["programada"]["instagram"] and e["version_instagram"]["estado"] == "APROBADA"
    ops = [json.dumps({"pieza": "F2-20270105-R-IG", "modo": "real", "red": "instagram", "fase": "CONFIRMADA"})]
    assert fase2.actualizar_estado_piezas(cal, ops=ops)["2027-01-05|Reel caso cotidiano"]["programada"]["instagram"] is True


def test_numero_de_emergencias_se_coteja_digito_por_digito():
    import control_fase2
    assert "nueve uno uno" in control_fase2._num("llama al 911.")
    assert "cuatrocientos sesenta y nueve" in control_fase2._num("artículo 469")


# ── 02-01-2027: versión corta de los clips de documental (F2-AAAAMMDD-K-IG) ──

def _clip(tmp_path, monkeypatch, tramos_ig, **otros):
    d = tmp_path / "documentales" / "D1" / "clips_f2"; d.mkdir(parents=True)
    fuente = {"video": {"archivo": "v.mp4", "sha256": "a" * 64}, "srt": {"archivo": "v.srt", "sha256": "b" * 64}}
    c = {"documental": "D1", "n": 1, "fecha": "2027-01-07", "titulo": "T", "tramos": [[10, 30], [50, 70]], "fuente": fuente}
    (d / "clip1.json").write_text(json.dumps(c))
    (d / "clip1_IG.json").write_text(json.dumps({**c, "id": "D1_clip1_IG", "de": "F2-20270107-K", "tramos": tramos_ig, **otros}))
    monkeypatch.setattr(fase2, "RAIZ", tmp_path)
    monkeypatch.setattr(fase2, "clave_de", lambda pid: ("2027-01-07|Clip 1/3 del documental", {"fecha": "2027-01-07"}))
    return d


def test_clip_ig_solo_recorta_el_clip_aprobado(tmp_path, monkeypatch):
    d = _clip(tmp_path, monkeypatch, [[10.5, 20], [55, 69.5]])
    assert fase2.spec_clip("2027-01-07") == d / "clip1.json"          # la spec corta no duplica la del clip del día
    sp, (mp4,), _, meta = fase2.archivos("F2-20270107-K-IG")
    assert sp == d / "clip1_IG.json" and mp4 == d / "D1_clip1_IG.mp4" and meta["de"] == "F2-20270107-K" and meta["id_salida"] == "D1_clip1_IG"


@pytest.mark.parametrize("tramos,otros", [([[5, 20]], {}), ([[25, 55]], {}), ([[55, 60], [10, 20]], {}), ([[10, 20]], {"documental": "D2"})])
def test_clip_ig_rechaza_material_nuevo(tmp_path, monkeypatch, tramos, otros):
    _clip(tmp_path, monkeypatch, tramos, **otros)
    with pytest.raises(fase2.NoPreparable): fase2.archivos("F2-20270107-K-IG")


def test_specs_ig_reales_de_clips():
    """Cada clip_<n>_IG.json del repositorio queda dentro de su clip aprobado y estimado en ≤ 45 s."""
    raiz = Path(__file__).resolve().parent.parent; n = 0
    for sp in sorted(raiz.glob("documentales/*/clips_f2/clip*_IG.json")):
        ci = json.loads(sp.read_text()); c = json.loads(sp.with_name(sp.name.replace("_IG", "")).read_text())
        fase2.comprobar_tramos_ig(ci, c); n += 1
        assert ci["de"] == "F2-" + c["fecha"].replace("-", "") + "-K" and ci["id"] == f'{c["documental"]}_clip{c["n"]}_IG'
        assert sum(b - a for a, b in ci["tramos"]) <= fase2.IG_MAX_S
    assert n >= 40
