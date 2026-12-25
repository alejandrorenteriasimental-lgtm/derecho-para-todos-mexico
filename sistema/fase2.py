"""Fase 2 (01-01 al 28-02-2027): control final, aprobación delegada, respaldo en una versión del repositorio y entrada al
calendario de lanzamiento de los Reels (pilotos/specs_fase2 → MP4 del motor 2) y de los carruseles (pilotos/carruseles_f2
→ PNG 1080×1350).

Identificadores: F2-AAAAMMDD-R (Reel de las 19:00) y F2-AAAAMMDD-C (carrusel de las 09:00). Registro: estado/fase2.json.
Versión = SHA-256 (16 hex) de la especificación + huella del archivo (Reel) o huella del conjunto de tarjetas (carrusel).
La fila de aprobación (estado/aprobaciones.jsonl) lleva esa versión y huella_archivo = sha256 del MP4 o huella_conjunto
de las tarjetas, que es lo que comprueba publicador.comprobar_decision.

Sustitución en el calendario (orden del responsable, 25-12-2026): el carrusel ocupa el lugar de la «imagen» y el Reel el
del «reel». La pieza anterior pasa a dia["respaldo_formato_anterior"] (no se borra). Si la anterior YA está programada o
publicada en alguna red (estado/operaciones.jsonl, CONFIRMADA en modo real), la nueva NO entra a ese lugar: queda en
dia["fase2_en_espera"] hasta que el responsable confirme la cancelación de lo programado (data/lanzamiento.json,
aprobacion.fase2: «La cancelación de publicaciones antiguas ya programadas se confirma con el responsable»). Así no hay
huecos ni duplicados. revisar_choques() deshace una sustitución si, entre la sustitución y el push, el publicador alcanzó
a programar la pieza anterior.

Uso:
    python sistema/fase2.py producir <ID> ...         (GitHub Actions, fase2.yml: render, control, respaldo → REVISION_HUMANA)
    python sistema/fase2.py calendario <ID> ...       (solo piezas APROBADAS)
    python sistema/fase2.py choques                   (revisión antes del push)
"""
import csv, hashlib, json, os, re, sys, urllib.parse
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

RAIZ = Path(__file__).resolve().parent.parent
REG = RAIZ / "estado" / "fase2.json"
CAL = RAIZ / "data" / "calendario_lanzamiento.json"
OPS = RAIZ / "estado" / "operaciones.jsonl"
CSV_F2 = RAIZ / "docs" / "fase2" / "calendario_fase2.csv"
COPYS = RAIZ / "docs" / "fase2" / "copys_fase2.json"
PORTADAS = [RAIZ / "pilotos" / "portadas_f2" / f"{x}.json" for x in ("reels_enero", "reels_febrero")]
ETIQUETA = "fase2-2027"
ID_RE = re.compile(r"F2-(\d{8})-([RC])")
LUGAR = {"R": ("reel", "reel"), "C": ("imagen", "carrusel")}      # (lugar del formato anterior, clave nueva)
APROBACION = "delegada (72 h de veto)"


class NoPreparable(ValueError): pass


def ahora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def es_fase2(pid):
    return bool(ID_RE.fullmatch(str(pid or "")))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def huella_conjunto(shas):
    return hashlib.sha256("\n".join(shas).encode()).hexdigest()   # igual que publicador.huella_conjunto


def cargar():
    try: return json.loads(REG.read_text())
    except (OSError, ValueError): return {}


def guardar(reg):
    REG.parent.mkdir(parents=True, exist_ok=True)
    REG.write_text(json.dumps(reg, ensure_ascii=False, indent=1, sort_keys=True) + "\n")


def filas_csv():
    return list(csv.DictReader(CSV_F2.open(encoding="utf-8")))


def id_de(clave):
    fecha, fmt = clave.split("|", 1)
    return f"F2-{fecha.replace('-', '')}-{'C' if fmt.startswith('Carrusel') else 'R'}"


def clave_de(pid):
    m = ID_RE.fullmatch(pid); f = m.group(1); fecha = f"{f[:4]}-{f[4:6]}-{f[6:]}"
    for r in filas_csv():
        if r["fecha"] == fecha and ((m.group(2) == "C") == r["formato"].startswith("Carrusel")) and (m.group(2) == "C" or r["formato"].startswith("Reel")):
            return f'{r["fecha"]}|{r["formato"]}', r
    raise NoPreparable(f"{pid}: sin fila en calendario_fase2.csv")


def spec_reel(clave):
    """Especificación del Reel (por la «clave» de su portada) y su id de salida."""
    for p in PORTADAS:
        for sid, s in json.loads(p.read_text())["portadas"].items():
            if s.get("clave") == clave:
                for d in ("specs_fase2", "specs2"):
                    f = RAIZ / "pilotos" / d / f"{sid}.json"
                    if f.exists(): return f, json.loads(f.read_text())["id"], sid
    raise NoPreparable(f"{clave}: sin especificación de Reel")


def spec_carrusel(clave):
    mmdd = clave[5:7] + clave[8:10]
    xs = sorted((RAIZ / "pilotos" / "carruseles_f2").glob(f"C_{mmdd}_*.json"))
    if len(xs) != 1: raise NoPreparable(f"{clave}: {len(xs)} especificaciones de carrusel")
    return xs[0]


def archivos(pid):
    """(spec, [archivos en orden], portada|None, meta)."""
    clave, fila = clave_de(pid)
    if pid.endswith("-C"):
        sp = spec_carrusel(clave); cid = json.loads(sp.read_text())["id"]
        d = RAIZ / "pilotos" / "salida2" / "carruseles_f2" / cid
        pngs = sorted(d.glob(f"{cid}_*.png"), key=lambda p: int(p.stem.rsplit("_", 1)[1]))
        return sp, pngs, None, {"clave": clave, "fila": fila, "id_salida": cid}
    sp, sid, pid_portada = spec_reel(clave)
    mp4 = RAIZ / "pilotos" / "salida2" / sid / f"{sid}.mp4"
    portada = RAIZ / "pilotos" / "salida2" / "portadas_f2" / f"{pid_portada}.jpg"
    return sp, [mp4], portada if portada.exists() else None, {"clave": clave, "fila": fila, "id_salida": sid}


def version(pid, reg=None):
    """(versión, huella de la especificación, huella del archivo) para APROBAR: la especificación vigente en el repositorio
    y la huella del archivo respaldado (estado/fase2.json), que es la que el publicador comprueba al descargarlo. Si la
    especificación cambió después de preparar la pieza, la versión cambia y la aprobación no se registra."""
    v = (reg if reg is not None else cargar()).get(pid) or {}
    if not v.get("huella_archivo") or not v.get("spec"): return None, None, None
    sp = RAIZ / v["spec"]
    if not sp.exists(): return None, None, None
    hs = sha256(sp); ha = v["huella_archivo"]
    if pid.endswith("-C") and huella_conjunto([a["sha256"] for a in v.get("archivos", [])]) != ha: return None, hs, ha
    return hashlib.sha256(f"{hs}\n{ha}".encode()).hexdigest()[:16], hs, ha


def version_local(pid):
    """(versión, huella de la especificación, huella del archivo o del conjunto) con lo que hay hoy en disco."""
    sp, fs, _, _ = archivos(pid)
    if not fs or not all(f.exists() for f in fs): return None, None, None
    hs = sha256(sp); shas = [sha256(f) for f in fs]
    ha = shas[0] if pid.endswith("-R") else huella_conjunto(shas)
    return hashlib.sha256(f"{hs}\n{ha}".encode()).hexdigest()[:16], hs, ha


# ── respaldo en una versión (release) del repositorio ────────────────────────────────────────────────────────────
def subir(pid, rutas, env=os.environ, http=None):
    """Sube cada archivo como asset «<ID>__<sha12>__<nombre>» del release fase2-2027. Idempotente."""
    import respaldo
    http = http or respaldo.http_real
    repo = env.get("GITHUB_REPOSITORY") or "alejandrorenteriasimental-lgtm/derecho-para-todos-mexico"; token = env.get("GITHUB_TOKEN")
    if not token: raise NoPreparable("sin GITHUB_TOKEN para respaldar")
    rel = respaldo._release(repo, token, http, ETIQUETA)
    existentes = {a["name"]: a for a in rel.get("assets", [])}
    if len(existentes) + len(rutas) > respaldo.LIMITE_ASSETS: raise NoPreparable(f"release {ETIQUETA} lleno")
    out = []
    for p in rutas:
        h = sha256(p); nombre = f"{pid}__{h[:12]}__{p.name}"
        a = existentes.get(nombre)
        if not a:
            url = rel["upload_url"].split("{")[0] + "?" + urllib.parse.urlencode({"name": nombre})
            tipo = {".mp4": "video/mp4", ".png": "image/png", ".jpg": "image/jpeg"}.get(p.suffix, "application/octet-stream")
            st, a = http("POST", url, token, p.read_bytes(), tipo)
            if st not in (200, 201): raise NoPreparable(f"no se pudo respaldar {p.name}: HTTP {st} {str(a)[:200]}")
        out.append({"archivo": p.name, "sha256": h, "bytes": p.stat().st_size, "asset_id": a["id"], "asset": nombre, "release": ETIQUETA})
    return out


def preparar(pid, controles, env=os.environ, http=None):
    """Registra la pieza en REVISION_HUMANA con su versión, sus controles (deben estar todos en verde) y su respaldo."""
    if not controles.get("ok"): raise NoPreparable(f"{pid}: controles con fallas: {controles.get('fallas')}")
    sp, fs, portada, meta = archivos(pid)
    v, hs, ha = version_local(pid)
    if not v: raise NoPreparable(f"{pid}: faltan archivos")
    sub = subir(pid, fs + ([portada] if portada else []), env, http)
    reg = cargar(); previo = reg.get(pid) or {}
    if previo.get("estado") == "APROBADA" and (previo.get("revision") or {}).get("version") == v:
        return previo
    reg[pid] = {"clave": meta["clave"], "fecha": meta["fila"]["fecha"], "hora": meta["fila"]["hora_cdmx"], "formato": meta["fila"]["formato"],
                "tema": meta["fila"]["tema"], "fundamento": meta["fila"]["fundamento"], "spec": str(sp.relative_to(RAIZ)), "id_salida": meta["id_salida"],
                "archivos": sub[:len(fs)], "portada": sub[len(fs)] if portada else None, "huella_guion": hs, "huella_archivo": ha,
                "estado": "REVISION_HUMANA", "revision": {"version": v, "preparada": ahora()}, "controles": controles}
    guardar(reg); return reg[pid]


def pendientes():
    return [{"pieza": k, "version": (v.get("revision") or {}).get("version"), "formato": v.get("formato")}
            for k, v in cargar().items() if v.get("estado") == "REVISION_HUMANA"]


def decidir(pid, decision, ver, por, nota="", canal="chat"):
    import revision
    reg = cargar(); v = reg.get(pid)
    permitido = {"REVISION_HUMANA": ("APROBADA", "RECHAZADA"), "APROBADA": ("RECHAZADA",)}
    if not v or decision not in permitido.get(v.get("estado"), ()):
        raise ValueError(f"{pid}: estado {v.get('estado') if v else 'desconocido'}; no admite «{decision}»")
    actual, hs, ha = version(pid)
    preparada = (v.get("revision") or {}).get("version")
    if not actual or ver != actual or ver != preparada:
        raise ValueError(f"{pid}: la versión {ver} no es la vigente (preparada {preparada}, actual {actual}); no se registró")
    if decision == "RECHAZADA" and not nota.strip(): raise ValueError("un rechazo necesita el motivo (--nota)")
    fila = revision.registrar(pid, decision, ver, hs, ha, {"nombre": por}, canal, nota or f"fase 2: {v.get('formato')} {v.get('fecha')}")
    v.update(estado=decision, decision={"fecha": fila["fecha"], "canal": canal, "por": por, "nota": nota})
    guardar(reg); return fila


# ── calendario ───────────────────────────────────────────────────────────────────────────────────────────────────
def entrada(pid, reg=None):
    v = (reg or cargar())[pid]
    if v.get("estado") != "APROBADA": raise ValueError(f"{pid}: no está APROBADA")
    e = {"pieza": pid, "version": v["revision"]["version"], "hora": v["hora"], "clave_copy": v["clave"], "titulo": v["tema"],
         "fase2": True, "aprobada": v["decision"]["fecha"], "aprobacion": APROBACION, "release": ETIQUETA}
    if pid.endswith("-C"):
        e["tarjetas"] = [{k: t[k] for k in ("archivo", "sha256", "asset_id")} for t in v["archivos"]]
        e["sha256"] = v["huella_archivo"]
    else:
        a = v["archivos"][0]; e.update(archivo=a["archivo"], sha256=a["sha256"], asset_id=a["asset_id"])
        if v.get("controles", {}).get("duracion_s"): e["duracion_s"] = v["controles"]["duracion_s"]
        if v.get("portada"): e["portada"] = {k: v["portada"][k] for k in ("archivo", "sha256", "asset_id")}
    return e


def ya_programada(pieza, ops=None):
    """Redes donde la pieza ya quedó programada o publicada (operación CONFIRMADA en modo real)."""
    redes = set()
    for l in (ops if ops is not None else (OPS.read_text().splitlines() if OPS.exists() else [])):
        try: o = json.loads(l) if isinstance(l, str) else l
        except ValueError: continue
        if o.get("pieza") == pieza and o.get("modo") == "real" and o.get("fase") == "CONFIRMADA": redes.add(o.get("red") or "facebook")
    return redes


def al_calendario(pids, cal_path=None, ops=None):
    cal_path = Path(cal_path or CAL); cal = json.loads(cal_path.read_text()); reg = cargar()
    ops = ops if ops is not None else (OPS.read_text().splitlines() if OPS.exists() else [])
    dias = {d["fecha"]: d for d in cal["dias"]}; informe = []
    for pid in pids:
        e = entrada(pid, reg); fecha = reg[pid]["fecha"]; lugar, nueva = LUGAR[pid[-1]]
        dia = dias.get(fecha)
        if dia is None:
            dia = {"fecha": fecha}; cal["dias"].append(dia); dias[fecha] = dia
        if (dia.get(nueva) or {}).get("pieza") == pid and dia[nueva].get("version") == e["version"]:
            informe.append({"pieza": pid, "fecha": fecha, "resultado": "YA_EN_CALENDARIO"}); continue
        viejo = dia.get(lugar)
        if viejo and not viejo.get("fase2"):
            redes = ya_programada(viejo["pieza"], ops)
            if redes:
                dia.setdefault("fase2_en_espera", {})[nueva] = {**e, "motivo": f'{viejo["pieza"]} ya está programada en {", ".join(sorted(redes))}; '
                                                                "la sustitución espera la confirmación del responsable para cancelarla"}
                informe.append({"pieza": pid, "fecha": fecha, "resultado": "EN_ESPERA", "anterior": viejo["pieza"], "redes": sorted(redes)}); continue
            dia.setdefault("respaldo_formato_anterior", {})[lugar] = {**viejo, "sustituida": ahora(), "por": pid}
            del dia[lugar]
        (dia.get("fase2_en_espera") or {}).pop(nueva, None)
        if dia.get("fase2_en_espera") == {}: dia.pop("fase2_en_espera")
        dia[nueva] = e
        informe.append({"pieza": pid, "fecha": fecha, "resultado": "SUSTITUIDA" if viejo else "AGREGADA", "anterior": (viejo or {}).get("pieza")})
    cal["dias"].sort(key=lambda d: d["fecha"])
    cal_path.write_text(json.dumps(cal, ensure_ascii=False, indent=1) + "\n")
    return informe


def revisar_choques(cal_path=None, ops=None):
    """Si una pieza anterior quedó programada después de sustituirse (carrera con publicacion.yml), se restituye y la
    nueva vuelve a la espera: nunca dos publicaciones para el mismo lugar."""
    cal_path = Path(cal_path or CAL); cal = json.loads(cal_path.read_text())
    ops = ops if ops is not None else (OPS.read_text().splitlines() if OPS.exists() else [])
    hechos = []
    for dia in cal["dias"]:
        for lugar, viejo in list((dia.get("respaldo_formato_anterior") or {}).items()):
            nueva = "carrusel" if lugar == "imagen" else "reel"
            e = dia.get(nueva)
            if not e or not e.get("fase2"): continue
            redes = ya_programada(viejo["pieza"], ops)
            if redes:
                dia.setdefault("fase2_en_espera", {})[nueva] = {**e, "motivo": f'{viejo["pieza"]} quedó programada en {", ".join(sorted(redes))} '
                                                                "antes de la sustitución; espera la confirmación del responsable"}
                del dia[nueva]
                dia[lugar] = {k: v for k, v in viejo.items() if k not in ("sustituida", "por")}
                del dia["respaldo_formato_anterior"][lugar]
                if not dia["respaldo_formato_anterior"]: del dia["respaldo_formato_anterior"]
                hechos.append({"fecha": dia["fecha"], "restituida": viejo["pieza"], "en_espera": e["pieza"]})
    if hechos: cal_path.write_text(json.dumps(cal, ensure_ascii=False, indent=1) + "\n")
    return hechos


def producir(ids, env=os.environ):
    """En GitHub Actions (fase2.yml): render del Reel si falta (motor 2), portadas, control final y respaldo en el release.
    Deja cada pieza en REVISION_HUMANA (controles en verde) o en CONTROL_FALLIDO con sus fallas. No aprueba ni publica."""
    import subprocess, control_fase2
    res = {}
    if any(i.endswith("-R") for i in ids) and not all(archivos(i)[2] for i in ids if i.endswith("-R")):
        subprocess.run([sys.executable, "pilotos/motor2/portadas_f2.py", *[str(p) for p in PORTADAS]], cwd=RAIZ, check=True)
    for pid in ids:
        try:
            sp, fs, _, meta = archivos(pid)
            if pid.endswith("-R") and not fs[0].exists():
                r = subprocess.run([sys.executable, "pilotos/motor2/producir2.py", str(sp)], cwd=RAIZ, capture_output=True, text=True)
                if r.returncode: raise NoPreparable(f"render: {r.stderr[-400:]}")
            c = control_fase2.controlar(pid)
            if c["ok"]:
                x = preparar(pid, c, env); res[pid] = {"estado": x["estado"], "version": x["revision"]["version"]}
            else:
                reg = cargar(); reg[pid] = {**(reg.get(pid) or {}), "estado": "CONTROL_FALLIDO", "controles": c, "clave": meta["clave"], "fecha": meta["fila"]["fecha"]}
                guardar(reg); res[pid] = {"estado": "CONTROL_FALLIDO", "fallas": c["fallas"]}
        except Exception as x:   # una pieza no detiene las demás
            res[pid] = {"estado": "ERROR", "error": str(x)[:400]}
        print(json.dumps({pid: res[pid]}, ensure_ascii=False), flush=True)
    return res


def fusionar(fragmentos):
    """Une al registro las entradas producidas en paralelo. Nunca pisa una pieza ya APROBADA."""
    reg = cargar()
    for f in fragmentos:
        for pid, v in json.loads(Path(f).read_text()).items():
            if (reg.get(pid) or {}).get("estado") == "APROBADA": continue
            reg[pid] = v
    guardar(reg); return reg


ESTADO_PIEZAS = RAIZ / "docs" / "fase2" / "estado_piezas.json"


def actualizar_estado_piezas(cal_path=None, ops=None):
    """docs/fase2/estado_piezas.json: aprobada, versión, lugar en el calendario y programación por red. «programada»
    es True solo cuando la red confirmó la programación o publicación (operaciones.jsonl); si no, dice por qué falta."""
    est = json.loads(ESTADO_PIEZAS.read_text()); reg = cargar()
    cal = json.loads(Path(cal_path or CAL).read_text()); ops = ops if ops is not None else (OPS.read_text().splitlines() if OPS.exists() else [])
    lugar = {}
    for d in cal["dias"]:
        for k in ("reel", "carrusel"):
            if (d.get(k) or {}).get("fase2"): lugar[d[k]["pieza"]] = "calendario"
        for k, e in (d.get("fase2_en_espera") or {}).items(): lugar[e["pieza"]] = "en_espera"
    for clave, s in est.items():
        if not clave.split("|")[1].startswith(("Reel", "Carrusel")): continue
        pid = id_de(clave); v = reg.get(pid) or {}
        s["pieza"] = pid; s["aprobada"] = v.get("estado") == "APROBADA"
        if v.get("revision"): s["version"] = v["revision"]["version"]
        if v.get("estado") == "CONTROL_FALLIDO": s["control"] = v.get("controles", {}).get("fallas")
        else: s.pop("control", None)
        s["calendario"] = lugar.get(pid, "fuera")
        redes = ya_programada(pid, ops)
        motivo = {"calendario": "en calendario: se programa al terminar el veto de 72 h", "en_espera": "en espera: la pieza anterior ya está programada",
                  "fuera": "sin aprobar"}[s["calendario"]]
        aplica = ("facebook", "instagram") if pid.endswith("-C") else ("facebook", "instagram", "tiktok", "youtube")
        s["programada"] = {r: (True if r in redes else motivo) if r in aplica else "no aplica" for r in ("facebook", "instagram", "tiktok", "youtube")}
        if pid.endswith("-R") and "instagram" not in redes and (v.get("controles") or {}).get("duracion_s", 0) > 45.5:
            s["programada"]["instagram"] = "no aplica: más de 45.5 s (tope de Instagram por API)"
    ESTADO_PIEZAS.write_text(json.dumps(est, ensure_ascii=False, indent=1) + "\n")
    return est


def copy_de(pid, red="facebook"):
    v = cargar().get(pid) or {}
    pl = json.loads(COPYS.read_text())["piezas"].get(v.get("clave") or clave_de(pid)[0]) or {}
    return pl.get(red) or pl.get("facebook") or ""


def titulo_de(pid):
    v = cargar().get(pid) or {}
    return v.get("tema") or clave_de(pid)[1]["tema"]


if __name__ == "__main__":
    acc, args = sys.argv[1], sys.argv[2:]
    if acc == "calendario": print(json.dumps(al_calendario(args), ensure_ascii=False, indent=1))
    elif acc == "choques": print(json.dumps(revisar_choques(), ensure_ascii=False, indent=1))
    elif acc == "pendientes": print(json.dumps(pendientes(), ensure_ascii=False, indent=1))
    elif acc == "producir":
        r = producir(args)
        if os.environ.get("FRAGMENTO"):
            reg = cargar(); Path(os.environ["FRAGMENTO"]).write_text(json.dumps({k: reg[k] for k in args if k in reg}, ensure_ascii=False, indent=1))
    elif acc == "fusionar": fusionar(args)
    elif acc == "estado": actualizar_estado_piezas()
    elif acc == "grupos":   # IDs → lista JSON de grupos para la matriz de fase2.yml
        n = int(os.environ.get("GRUPOS", "4")); ids = args
        print(json.dumps([" ".join(ids[i::n]) for i in range(min(n, len(ids)))]))
    else: sys.exit(f"acción desconocida: {acc}")
