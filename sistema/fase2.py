"""Fase 2 (01-01 al 28-02-2027): control final, aprobación delegada, respaldo en una versión del repositorio y entrada al
calendario de lanzamiento de los Reels (pilotos/specs_fase2 → MP4 del motor 2) y de los carruseles (pilotos/carruseles_f2
→ PNG 1080×1350).

Identificadores: F2-AAAAMMDD-R (Reel de las 19:00), F2-AAAAMMDD-C (carrusel de las 09:00) y F2-AAAAMMDD-K (clip vertical
de un documental, 14:00; 26-12-2026). Registro: estado/fase2.json.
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
ID_RE = re.compile(r"F2-(\d{8})-([RCK])")
ID_IG_RE = re.compile(r"(F2-\d{8}-[RK])-IG")   # 02-01-2027: versión corta SOLO para Instagram de un Reel o clip aprobado (≤ IG_MAX_S)
SPECS_IG = RAIZ / "pilotos" / "specs_fase2_ig"
VERSIONES_IG = RAIZ / "estado" / "versiones_ig.json"
IG_MAX_S = 45.0          # tope de la API de Instagram observado el 2-11-2026 (IG_REEL_MAX_S = 45.5), con margen
LUGAR = {"R": ("reel", "reel"), "C": ("imagen", "carrusel"), "K": ("clip", "clip")}   # K: clip del documental (14:00; sin pieza anterior)      # (lugar del formato anterior, clave nueva)
APROBACION = "delegada (72 h de veto)"


class NoPreparable(ValueError): pass


def ahora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def es_fase2(pid):
    return bool(ID_RE.fullmatch(str(pid or "")))


def es_ig(pid):
    return bool(ID_IG_RE.fullmatch(str(pid or "")))


def base_ig(pid):
    return ID_IG_RE.fullmatch(pid).group(1)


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
    return f"F2-{fecha.replace('-', '')}-{'C' if fmt.startswith('Carrusel') else 'K' if fmt.startswith('Clip') else 'R'}"


def clave_de(pid):
    m = ID_RE.fullmatch(pid); f = m.group(1); fecha = f"{f[:4]}-{f[4:6]}-{f[6:]}"
    pref = {"C": "Carrusel", "K": "Clip", "R": "Reel"}[m.group(2)]
    for r in filas_csv():
        if r["fecha"] == fecha and r["formato"].startswith(pref):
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


def spec_clip(fecha):
    """Especificación del clip vertical de la fase 2 (documentales/<D>/clips_f2/clip<n>.json; sistema/clips_documental.py v2)."""
    xs = [p for p in sorted((RAIZ / "documentales").glob("*/clips_f2/clip*.json"))
          if not p.stem.endswith("_IG") and json.loads(p.read_text()).get("fecha") == fecha]
    if len(xs) != 1: raise NoPreparable(f"{fecha}: {len(xs)} especificaciones de clip")
    return xs[0]


def archivos(pid):
    """(spec, [archivos en orden], portada|None, meta)."""
    if es_ig(pid): return archivos_ig(pid)
    clave, fila = clave_de(pid)
    if pid.endswith("-K"):
        sp = spec_clip(fila["fecha"]); c = json.loads(sp.read_text()); cid = f'{c["documental"]}_clip{c["n"]}'
        mp4 = sp.parent / f"{cid}.mp4"; portada = sp.parent / f"{cid}.jpg"
        return sp, [mp4], portada if portada.exists() else None, {"clave": clave, "fila": fila, "id_salida": cid, "titulo": c["titulo"]}
    if pid.endswith("-C"):
        sp = spec_carrusel(clave); cid = json.loads(sp.read_text())["id"]
        d = RAIZ / "pilotos" / "salida2" / "carruseles_f2" / cid
        pngs = sorted(d.glob(f"{cid}_*.png"), key=lambda p: int(p.stem.rsplit("_", 1)[1]))
        return sp, pngs, None, {"clave": clave, "fila": fila, "id_salida": cid}
    sp, sid, pid_portada = spec_reel(clave)
    mp4 = RAIZ / "pilotos" / "salida2" / sid / f"{sid}.mp4"
    portada = RAIZ / "pilotos" / "salida2" / "portadas_f2" / f"{pid_portada}.jpg"
    return sp, [mp4], portada if portada.exists() else None, {"clave": clave, "fila": fila, "id_salida": sid}


def archivos_ig(pid):
    """Versión corta de Instagram de un Reel: pilotos/specs_fase2_ig/<sid>_IG.json (mismo tema, mismas fuentes y citas
    literales que el Reel aprobado; solo se quitan escenas o se condensa la narración) → pilotos/salida2/<sid>_IG/. Usa la
    portada del Reel aprobado. De un clip (-K-IG, 02-01-2027): documentales/<D>/clips_f2/clip<n>_IG.json, solo con
    tramos contenidos en los del clip aprobado y del mismo documental (ni narración nueva ni otras escenas)."""
    base = base_ig(pid)
    if base.endswith("-K"): return archivos_ig_clip(pid, base)
    clave, fila = clave_de(base); _, sid, pid_portada = spec_reel(clave)
    sp = SPECS_IG / f"{sid}_IG.json"
    if not sp.exists(): raise NoPreparable(f"{pid}: falta {sp.relative_to(RAIZ)}")
    sid_ig = json.loads(sp.read_text())["id"]
    mp4 = RAIZ / "pilotos" / "salida2" / sid_ig / f"{sid_ig}.mp4"
    portada = RAIZ / "pilotos" / "salida2" / "portadas_f2" / f"{pid_portada}.jpg"
    return sp, [mp4], portada if portada.exists() else None, {"clave": clave, "fila": fila, "id_salida": sid_ig, "de": base}


def comprobar_tramos_ig(corta, clip):
    """La versión corta de un clip solo puede quitar material: mismo documental y archivos fuente, y cada tramo dentro de
    un tramo del clip aprobado, en el mismo orden."""
    if corta.get("documental") != clip["documental"] or corta.get("fuente") != clip["fuente"]:
        raise NoPreparable("la versión corta no usa el mismo documental aprobado")
    if not corta.get("tramos"): raise NoPreparable("la versión corta no tiene tramos")
    previo = -1.0
    for a, b in corta["tramos"]:
        if not (a < b and a >= previo and any(x - 1e-6 <= a and b <= y + 1e-6 for x, y in clip["tramos"])):
            raise NoPreparable(f"tramo {a}–{b} fuera de los tramos del clip aprobado")
        previo = b


def archivos_ig_clip(pid, base):
    clave, fila = clave_de(base); sp0 = spec_clip(fila["fecha"]); c = json.loads(sp0.read_text())
    sp = sp0.with_name(f"{sp0.stem}_IG.json")
    if not sp.exists(): raise NoPreparable(f"{pid}: falta {sp.relative_to(RAIZ)}")
    ci = json.loads(sp.read_text()); comprobar_tramos_ig(ci, c)
    cid = ci["id"]; mp4 = sp.parent / f"{cid}.mp4"; portada = sp.parent / f"{cid}.jpg"
    return sp, [mp4], portada if portada.exists() else None, {"clave": clave, "fila": fila, "id_salida": cid, "de": base, "titulo": ci["titulo"]}


def cargar_ig():
    try: return json.loads(VERSIONES_IG.read_text())
    except (OSError, ValueError): return {}


def preparar_ig(pid, controles, env=os.environ, http=None):
    """Registra la versión corta en estado/versiones_ig.json como PENDIENTE_APROBACION (forma de sistema/version_ig.py:
    sha256 y asset_id del MP4 respaldado). El publicador solo la usa en Instagram cuando está APROBADA y fuera de veto."""
    if not controles.get("ok"): raise NoPreparable(f"{pid}: controles con fallas: {controles.get('fallas')}")
    sp, (mp4,), _, meta = archivos_ig(pid)
    if not mp4.exists(): raise NoPreparable(f"{pid}: falta el MP4")
    (a,) = subir(pid, [mp4], env, http)
    reg = cargar_ig(); previo = reg.get(pid) or {}
    if previo.get("estado") == "APROBADA" and previo.get("sha256") == a["sha256"]: return previo
    reg[pid] = {"de": meta["de"], "fase2": True, "estado": "PENDIENTE_APROBACION", "fecha": ahora(), "spec": str(sp.relative_to(RAIZ)),
                "huella_guion": sha256(sp), "duracion_s": controles.get("duracion_s"), "sha256": a["sha256"], "asset_id": a["asset_id"],
                "asset": a["asset"], "release": ETIQUETA, "controles": controles}
    guardar_ig(reg); return reg[pid]


def guardar_ig(reg):
    VERSIONES_IG.write_text(json.dumps(reg, ensure_ascii=False, indent=1))


def aprobar_ig(pid, sha12, por, delegada=True):
    """Aprobación (delegada, 72 h de veto) de una versión corta de la fase 2: solo si el Reel de origen está APROBADO,
    la especificación corta no cambió desde que se produjo y la huella coincide. Fila en estado/aprobaciones.jsonl con
    versión = sha256[:16] del MP4 (lo que comprueba publicador.version_ig)."""
    reg = cargar_ig(); v = reg.get(pid)
    if not v or v.get("estado") != "PENDIENTE_APROBACION": raise ValueError(f"{pid}: estado {v and v.get('estado')}; no se puede aprobar")
    if len(sha12) < 12 or not v["sha256"].startswith(sha12): raise ValueError(f"{pid}: la huella {sha12} no es la del archivo producido")
    if (cargar().get(v["de"]) or {}).get("estado") != "APROBADA": raise ValueError(f"{pid}: el Reel de origen {v['de']} no está APROBADO")
    if sha256(RAIZ / v["spec"]) != v["huella_guion"]: raise ValueError(f"{pid}: la especificación cambió después de producirla")
    fila = {"pieza": pid, "decision": "APROBADA", "version": v["sha256"][:16], "huella_archivo": v["sha256"], "por": {"nombre": por},
            "fecha": ahora(), "canal": "delegada" if delegada else "chat", "nota": f"fase 2: versión corta solo para Instagram de {v['de']}"}
    with (RAIZ / "estado" / "aprobaciones.jsonl").open("a") as h: h.write(json.dumps(fila, ensure_ascii=False) + "\n")
    v.update(estado="APROBADA", aprobada=fila["fecha"], aprobada_por=por, canal=fila["canal"]); guardar_ig(reg)
    return fila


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
    ha = shas[0] if not pid.endswith("-C") else huella_conjunto(shas)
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
                "tema": meta.get("titulo") or meta["fila"]["tema"], "fundamento": meta["fila"]["fundamento"], "spec": str(sp.relative_to(RAIZ)), "id_salida": meta["id_salida"],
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


def _ops(ops):
    for l in (ops if ops is not None else (OPS.read_text().splitlines() if OPS.exists() else [])):
        try: o = json.loads(l) if isinstance(l, str) else l
        except ValueError: continue
        if isinstance(o, dict): yield o


def ya_programada(pieza, ops=None):
    """Redes donde la pieza ya quedó programada o publicada (operación CONFIRMADA en modo real) y no se retiró después
    (fase RETIRADA, 25-12-2026: retiro del formato anterior al confirmarse la pieza nueva de esa fecha en esa red)."""
    redes = set()
    for o in _ops(ops):
        if o.get("pieza") != pieza or o.get("modo") != "real": continue
        red = o.get("red") or "facebook"
        if o.get("fase") == "CONFIRMADA" and o.get("formato") not in ("miniatura",): redes.add(red)
        elif o.get("fase") == "RETIRADA": redes.discard(red)
    return redes


def operacion_confirmada(pieza, red, ops=None):
    """Última operación CONFIRMADA (real) de la pieza en la red, con su marca e id remoto; None si no hay o se retiró."""
    ult = None
    for o in _ops(ops):
        if o.get("pieza") != pieza or o.get("modo") != "real" or (o.get("red") or "facebook") != red: continue
        if o.get("formato") == "miniatura": continue
        if o.get("fase") == "CONFIRMADA": ult = o
        elif o.get("fase") == "RETIRADA": ult = None
    return ult


LANZ = RAIZ / "data" / "lanzamiento.json"
INICIO = "2027-01-01"      # regla del responsable (25-12-2026): desde esta fecha todas las redes pasan juntas a la fase 2


def cancelacion_confirmada(archivo=None):
    """data/lanzamiento.json → aprobacion.fase2.cancelacion_confirmada (25-12-2026): el responsable confirmó retirar lo
    programado del formato anterior del 01-01 al 28-02-2027, solo después de confirmar la nueva pieza en cada red."""
    try: a = json.loads(Path(archivo or LANZ).read_text())
    except (OSError, ValueError): return False
    return bool(((a.get("aprobacion") or {}).get("fase2") or {}).get("cancelacion_confirmada"))


def al_calendario(pids, cal_path=None, ops=None, confirmada=None):
    """Con la cancelación confirmada por el responsable, la pieza anterior ya programada pasa a respaldo con
    «retirar» = {red: "pendiente"}; el publicador la retira de cada red solo cuando la nueva queda confirmada ahí."""
    cal_path = Path(cal_path or CAL); cal = json.loads(cal_path.read_text()); reg = cargar()
    confirmada = cancelacion_confirmada() if confirmada is None else confirmada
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
            if redes and not confirmada:
                dia.setdefault("fase2_en_espera", {})[nueva] = {**e, "motivo": f'{viejo["pieza"]} ya está programada en {", ".join(sorted(redes))}; '
                                                                "la sustitución espera la confirmación del responsable para cancelarla"}
                informe.append({"pieza": pid, "fecha": fecha, "resultado": "EN_ESPERA", "anterior": viejo["pieza"], "redes": sorted(redes)}); continue
            r = {**viejo, "sustituida": ahora(), "por": pid}
            if redes: r["retirar"] = {red: "pendiente" for red in sorted(redes)}
            dia.setdefault("respaldo_formato_anterior", {})[lugar] = r
            del dia[lugar]
        (dia.get("fase2_en_espera") or {}).pop(nueva, None)
        if dia.get("fase2_en_espera") == {}: dia.pop("fase2_en_espera")
        dia[nueva] = e
        informe.append({"pieza": pid, "fecha": fecha, "resultado": "SUSTITUIDA" if viejo else "AGREGADA", "anterior": (viejo or {}).get("pieza")})
    cal["dias"].sort(key=lambda d: d["fecha"])
    cal_path.write_text(json.dumps(cal, ensure_ascii=False, indent=1) + "\n")
    return informe


def revisar_choques(cal_path=None, ops=None, confirmada=None):
    """Si una pieza anterior quedó programada después de sustituirse (carrera con publicacion.yml), se restituye y la
    nueva vuelve a la espera: nunca dos publicaciones para el mismo lugar. Con la cancelación confirmada, en lugar de
    restituirla se marca para retiro en esa red."""
    cal_path = Path(cal_path or CAL); cal = json.loads(cal_path.read_text())
    confirmada = cancelacion_confirmada() if confirmada is None else confirmada
    ops = ops if ops is not None else (OPS.read_text().splitlines() if OPS.exists() else [])
    hechos = []
    for dia in cal["dias"]:
        for lugar, viejo in list((dia.get("respaldo_formato_anterior") or {}).items()):
            nueva = "carrusel" if lugar == "imagen" else "reel"
            e = dia.get(nueva)
            if not e or not e.get("fase2"): e = None
            redes = ya_programada(viejo["pieza"], ops)
            if redes and confirmada:     # cancelación confirmada: no se restituye; se agrega la red a la lista de retiro
                nuevas = {r: "pendiente" for r in redes if r not in (viejo.get("retirar") or {})}
                if nuevas:
                    viejo.setdefault("retirar", {}).update(nuevas); hechos.append({"fecha": dia["fecha"], "por_retirar": viejo["pieza"], "redes": sorted(nuevas)})
                continue
            if not e: continue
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


def reubicar(cal_path=None, ops=None, desde=INICIO, hasta="2027-02-28"):
    """Con la cancelación confirmada: (1) cada pieza de fase2_en_espera entra a su lugar (la anterior a respaldo, con
    «retirar»); (2) la imagen del formato anterior de un día de la fase 2 sin carrusel también pasa a respaldo (desde el
    01-01 el formato anterior no se publica en ninguna red; ese día la fase 2 no lleva pieza de las 09:00)."""
    if not cancelacion_confirmada(): return {"reubicadas": [], "sin_lugar": [], "motivo": "cancelación no confirmada"}
    cal_path = Path(cal_path or CAL); cal = json.loads(cal_path.read_text())
    pids = [e["pieza"] for d in cal["dias"] if desde <= d["fecha"] <= hasta for e in (d.get("fase2_en_espera") or {}).values()]
    inf = al_calendario(pids, cal_path, ops, confirmada=True) if pids else []
    cal = json.loads(cal_path.read_text()); sin = []
    for d in cal["dias"]:
        if not (desde <= d["fecha"] <= hasta): continue
        for lugar in ("imagen", "reel"):
            v = d.get(lugar)
            if not v or v.get("fase2"): continue
            if lugar == "reel": continue        # todo día de la fase 2 lleva Reel nuevo; un Reel anterior aquí lo resuelve al_calendario
            if (d.get("carrusel") or {}).get("fase2"): continue
            redes = ya_programada(v["pieza"], ops)
            r = {**v, "sustituida": ahora(), "por": (d.get("reel") or {}).get("pieza"), "motivo": "la fase 2 no lleva pieza de las 09:00 este día"}
            if redes: r["retirar"] = {red: "pendiente" for red in sorted(redes)}
            d.setdefault("respaldo_formato_anterior", {})[lugar] = r; del d[lugar]
            sin.append({"fecha": d["fecha"], "anterior": v["pieza"], "redes": sorted(redes)})
    cal_path.write_text(json.dumps(cal, ensure_ascii=False, indent=1) + "\n")
    return {"reubicadas": inf, "sin_lugar": sin}


def retirar_anteriores(ahora_utc, modo, env, http, http_yt, cal_path=None, ops=None, libro=None, margen_min=15):
    """Retiro del formato anterior (orden del responsable, 25-12-2026): para cada pieza en respaldo_formato_anterior con
    «retirar», en cada red pendiente, SOLO si la pieza nueva de esa fecha ya está CONFIRMADA en esa red:
      · Facebook → se cancela la publicación programada (DELETE del objeto programado; el archivo queda en el release).
      · YouTube → privado sin publishAt (no se borra).
    Nunca retira si faltan menos de margen_min minutos para su hora (riesgo de dejar hueco o de chocar con la publicación);
    deja constancia en el libro de operaciones (fase RETIRADA) y el resultado en el informe del publicador."""
    import publicar, youtube
    from datetime import timedelta as _td
    cal = json.loads(Path(cal_path or CAL).read_text()); res = []
    if not cancelacion_confirmada(): return res
    for dia in cal["dias"]:
        if dia["fecha"] < INICIO: continue
        for lugar, viejo in (dia.get("respaldo_formato_anterior") or {}).items():
            pend = [r for r, est in (viejo.get("retirar") or {}).items()]
            if not pend: continue
            nueva = dia.get("carrusel" if lugar == "imagen" else "reel")
            if not (nueva or {}).get("fase2"): nueva = dia.get("reel") if (dia.get("reel") or {}).get("fase2") else None
            for red in pend:
                op = operacion_confirmada(viejo["pieza"], red, ops)
                a = {"fecha": dia["fecha"], "anterior": viejo["pieza"], "red": red, "nueva": (nueva or {}).get("pieza")}
                if not op: continue                                  # ya retirada (o nunca confirmada)
                if not nueva: a["estado"] = "SIN_PIEZA_NUEVA"; res.append(a); continue
                if red not in ya_programada(nueva["pieza"], ops): a["estado"] = "ESPERA_NUEVA_CONFIRMADA"; res.append(a); continue
                h, m = map(int, viejo["hora"].split(":"))
                cuando = datetime.fromisoformat(dia["fecha"]).replace(hour=h, minute=m, tzinfo=timezone(_td(hours=-6))).astimezone(timezone.utc)
                if cuando - ahora_utc < _td(minutes=margen_min): a["estado"] = "FUERA_DE_TIEMPO"; res.append(a); continue
                modo_red = modo if red == "facebook" else (youtube.modo_youtube(env)[0] if modo == "real" else modo)
                base = {"pieza": viejo["pieza"], "marca": op.get("marca"), "modo": modo_red, "formato": op.get("formato") or lugar, "red": red,
                        "sustituida_por": nueva["pieza"]}
                if modo_red != "real": a["estado"] = "SIMULADO"; res.append(a); continue
                try:
                    if red == "facebook":
                        obj = op.get("post_id") or op.get("video_id")
                        g = publicar.Graph(publicar.token_pagina(env, http), http)
                        try:
                            r = publicar._json(*http("DELETE", f"{publicar.GRAPH}/{obj}", g._cab()))
                            if r.get("success") is False: raise publicar.ErrorGraph(200, None, "DELETE sin éxito", transitorio=True)
                            metodo = "cancelada (DELETE del programado)"
                        except publicar.ErrorGraph as x:
                            if x.estado == 404 or x.codigo == 100: metodo = "inexistente en la Página (ya cancelada)"
                            else: raise
                        publicar.registrar({**base, "fase": "RETIRADA", "objeto": obj, "metodo": metodo}, libro)
                    elif red == "youtube":
                        tok = youtube.token_acceso(env, http_yt)
                        cab = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"}

                        def _status(privacidad, **extra):
                            cuerpo = json.dumps({"id": op["video_id"], "status": {"privacyStatus": privacidad, "selfDeclaredMadeForKids": False,
                                                                                  "embeddable": True, **extra}}).encode()
                            return (youtube._json(*http_yt("PUT", "https://www.googleapis.com/youtube/v3/videos?part=status", cab, cuerpo))
                                    .get("status") or {})
                        # 28-12-2026: omitir publishAt NO lo borra (corrida 52391131516: 10 videos siguieron programados).
                        # 1) publishAt: null explícito; 2) si sigue programado, privado→no listado→privado (cambiar la privacidad
                        # cancela la programación); el video nunca queda público y termina privado sin publishAt.
                        st = _status("private", publishAt=None); metodo = "privado sin publishAt (publishAt: null)"
                        if st.get("publishAt") or st.get("privacyStatus") != "private":
                            _status("unlisted"); st = _status("private")    # siempre vuelve a privado, aunque no se cancele
                            metodo = "privado sin publishAt (vía no listado)"
                        if st.get("publishAt") or st.get("privacyStatus") != "private":
                            raise youtube.ErrorYouTube(200, f"el video sigue programado: {st}")
                        publicar.registrar({**base, "fase": "RETIRADA", "objeto": op["video_id"], "metodo": metodo}, libro)
                    else:
                        a["estado"] = "RED_SIN_RETIRO_AUTOMATICO"; res.append(a); continue
                    a["estado"] = "RETIRADA"; a["metodo"] = metodo
                except (publicar.ErrorGraph, publicar.SinRed, youtube.ErrorYouTube, KeyError) as x:
                    a["estado"] = "ERROR"; a["error"] = str(x)[:300]
                res.append(a)
    return res


def producir(ids, env=os.environ):
    """En GitHub Actions (fase2.yml): render del Reel si falta (motor 2), portadas, control final y respaldo en el release.
    Deja cada pieza en REVISION_HUMANA (controles en verde) o en CONTROL_FALLIDO con sus fallas. No aprueba ni publica."""
    import subprocess, control_fase2
    res = {}
    reel = lambda i: i.endswith("-R") or (es_ig(i) and base_ig(i).endswith("-R"))
    if any(reel(i) for i in ids) and not all(archivos(i)[2] for i in ids if reel(i)):
        subprocess.run([sys.executable, "pilotos/motor2/portadas_f2.py", *[str(p) for p in PORTADAS]], cwd=RAIZ, check=True)
    for pid in ids:
        try:
            sp, fs, _, meta = archivos(pid)
            if pid.endswith("-K") or (es_ig(pid) and base_ig(pid).endswith("-K")): producir_clip(sp, env)
            if reel(pid) and not fs[0].exists():
                r = subprocess.run([sys.executable, "pilotos/motor2/producir2.py", str(sp)], cwd=RAIZ, capture_output=True, text=True)
                if r.returncode: raise NoPreparable(f"render: {r.stderr[-400:]}")
            c = control_fase2.controlar(pid)
            if c["ok"] and es_ig(pid):
                x = preparar_ig(pid, c, env); res[pid] = {"estado": x["estado"], "sha256": x["sha256"][:16], "duracion_s": x["duracion_s"]}
            elif es_ig(pid):
                reg = cargar_ig(); reg[pid] = {**(reg.get(pid) or {}), "de": meta["de"], "fase2": True, "estado": "CONTROL_FALLIDO", "controles": c, "fecha": ahora()}
                guardar_ig(reg); res[pid] = {"estado": "CONTROL_FALLIDO", "fallas": c["fallas"]}
            elif c["ok"]:
                x = preparar(pid, c, env); res[pid] = {"estado": x["estado"], "version": x["revision"]["version"]}
            else:
                reg = cargar(); reg[pid] = {**(reg.get(pid) or {}), "estado": "CONTROL_FALLIDO", "controles": c, "clave": meta["clave"], "fecha": meta["fila"]["fecha"]}
                guardar(reg); res[pid] = {"estado": "CONTROL_FALLIDO", "fallas": c["fallas"]}
        except Exception as x:   # una pieza no detiene las demás
            res[pid] = {"estado": "ERROR", "error": str(x)[:400]}
        print(json.dumps({pid: res[pid]}, ensure_ascii=False), flush=True)
    return res


def producir_clip(sp, env=os.environ):
    """Clip vertical v2 desde el documental aprobado: descarga del release el MP4 y el SRT (huellas del spec), arma el clip
    (clips_documental.clip_v2) y su portada (cuadro de 1.0 s)."""
    import subprocess, publicador, clips_documental
    c = json.loads(Path(sp).read_text()); tmp = Path("/tmp/fase2_clip") / c["documental"]; fx = {}
    for k in ("video", "srt"):
        a = c["fuente"][k]; f = publicador.descargar({**a, "pieza": c["documental"]}, tmp, env)
        if sha256(f) != a["sha256"]: raise NoPreparable(f'{c["documental"]}: {a["archivo"]} no coincide con la huella del documental aprobado')
        fx[k] = f
    cid = c.get("id") or f'{c["documental"]}_clip{c["n"]}'; mp4 = Path(sp).parent / f"{cid}.mp4"   # -K-IG: «…_clip<n>_IG»
    subs = clips_documental.leer_srt(fx["srt"].read_text(encoding="utf-8"))
    r = clips_documental.clip_v2(fx["video"], c["tramos"], subs, c["titulo"], mp4, tmp / f"_tmp{c['n']}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.0", "-i", str(mp4), "-frames:v", "1", "-q:v", "2", str(mp4.with_suffix(".jpg"))], check=True)
    (tmp / f"{cid}_subtitulos.json").write_text(json.dumps(clips_documental.subtitulos_clip(clips_documental.ajustar_tramos(c["tramos"], subs), subs)[0], ensure_ascii=False))
    return r


def fusionar(fragmentos):
    """Une al registro las entradas producidas en paralelo. Nunca pisa una pieza ya APROBADA."""
    reg = cargar(); rig = cargar_ig()
    for f in fragmentos:
        for pid, v in json.loads(Path(f).read_text()).items():
            destino = rig if es_ig(pid) else reg
            if (destino.get(pid) or {}).get("estado") == "APROBADA": continue
            destino[pid] = v
    guardar(reg); guardar_ig(rig); return reg


ESTADO_PIEZAS = RAIZ / "docs" / "fase2" / "estado_piezas.json"


def actualizar_estado_piezas(cal_path=None, ops=None):
    """docs/fase2/estado_piezas.json: aprobada, versión, lugar en el calendario y programación por red. «programada»
    es True solo cuando la red confirmó la programación o publicación (operaciones.jsonl); si no, dice por qué falta."""
    est = json.loads(ESTADO_PIEZAS.read_text()); reg = cargar(); rig = cargar_ig()
    cal = json.loads(Path(cal_path or CAL).read_text()); ops = ops if ops is not None else (OPS.read_text().splitlines() if OPS.exists() else [])
    lugar = {}
    for d in cal["dias"]:
        for k in ("reel", "carrusel", "clip"):
            if (d.get(k) or {}).get("fase2"): lugar[d[k]["pieza"]] = "calendario"
        for k, e in (d.get("fase2_en_espera") or {}).items(): lugar[e["pieza"]] = "en_espera"
    for clave, s in est.items():
        if not clave.split("|")[1].startswith(("Reel", "Carrusel", "Clip")): continue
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
        if pid[-1] in "RK" and "instagram" not in redes and (v.get("controles") or {}).get("duracion_s", 0) > 45.5:
            vi = rig.get(f"{pid}-IG") or {}
            if "instagram" in ya_programada(f"{pid}-IG", ops): s["programada"]["instagram"] = True
            elif vi.get("estado") == "APROBADA": s["programada"]["instagram"] = f"versión corta {pid}-IG ({vi.get('duracion_s')} s) aprobada: se publica a la hora, al terminar su veto de 72 h"
            elif vi.get("estado"): s["programada"]["instagram"] = f"versión corta {pid}-IG: {vi['estado']}"
            else: s["programada"]["instagram"] = "no aplica: más de 45.5 s (tope de Instagram por API); sin versión corta todavía"
        if f"{pid}-IG" in rig: s["version_instagram"] = {k: rig[f"{pid}-IG"].get(k) for k in ("estado", "duracion_s")}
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
    elif acc == "reubicar": print(json.dumps(reubicar(), ensure_ascii=False, indent=1))
    elif acc == "pendientes": print(json.dumps(pendientes(), ensure_ascii=False, indent=1))
    elif acc == "producir":
        r = producir(args)
        if os.environ.get("FRAGMENTO"):
            reg = {**cargar(), **cargar_ig()}; Path(os.environ["FRAGMENTO"]).write_text(json.dumps({k: reg[k] for k in args if k in reg}, ensure_ascii=False, indent=1))
    elif acc == "fusionar": fusionar(args)
    elif acc == "aprobar-ig":   # python sistema/fase2.py aprobar-ig <ID>-IG <sha12> "<quién>"
        print(json.dumps(aprobar_ig(args[0], args[1], " ".join(args[2:]) or "Claude (aprobación delegada)"), ensure_ascii=False))
    elif acc == "estado": actualizar_estado_piezas()
    elif acc == "grupos":   # IDs → lista JSON de grupos para la matriz de fase2.yml
        n = int(os.environ.get("GRUPOS", "4")); ids = args
        print(json.dumps([" ".join(ids[i::n]) for i in range(min(n, len(ids)))]))
    else: sys.exit(f"acción desconocida: {acc}")
