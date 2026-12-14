"""Control editorial automático de copys (13-12-2026). Determinista, sin IA ni costo.

Revisa cada copy contra la línea editorial de la fase 2: breve, natural, sin menciones rutinarias a la IA, sin listas
de fuentes ni enlaces, pocos hashtags y emojis, sin fórmulas de relleno, y que el lote no empiece ni termine igual.
Uso: python sistema/copys.py docs/fase2/copys_ejemplos.json
"""
import json, re, sys, unicodedata
from collections import Counter

LIMITES = {"facebook": (15, 45), "instagram": (15, 45), "tiktok": (8, 30), "youtube_descripcion": (12, 45)}
IA = r"\b(inteligencia artificial|generad[oa] (con|por|mediante) ia|creado con ia|voz (generada|sintética)|hecho con ia|con ia\b)"
RELLENO = [r"\ben este video\b", r"\bte (explicamos|presentamos|contamos)\b", r"\bdescubre\b", r"\bno te lo pierdas\b", r"\bsumérgete\b",
           r"\bconoce (las|los|el|la)\b", r"\b¿sabías que\b", r"\bsíguenos\b", r"\bdale like\b", r"\ba continuación\b", r"\bes importante destacar\b",
           r"\ben resumen\b", r"\bsin duda\b", r"\bdesbloquea\b", r"\bguía definitiva\b"]
FUENTES = r"(https?://|www\.|\bfuente[s]?:|\bbibliograf|\breferencias?:)"
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


def palabras(t): return [w for w in re.findall(r"[\wáéíóúüñÁÉÍÓÚÜÑ%$.,]+", re.sub(r"#\w+", "", t)) if re.search(r"\w", w)]


def _sin(t): return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


CTA = r"(compárte|comparte|guárda|guarda esto|mándaselo|envíaselo|etiqueta a|cuéntanos|comenta|síguenos)"


def revisar(texto, plataforma, fecha=None, hipotetico=True):
    """fecha: AAAA-MM-DD de publicación (referencias temporales); hipotetico: la pieza es un caso hipotético o recreación."""
    fallas = []
    if hipotetico and re.search(r"\bcasos? real(es)?\b", texto, re.I): fallas.append("dice «caso real» en una pieza hipotética o recreada")
    if fecha and fecha[5:7] in ("01", "02") and re.search(r"diciembre", texto, re.I) and re.search(r"\b(llega|llegue|este diciembre|antes del 20 de diciembre, )\b", texto, re.I):
        fallas.append("referencia temporal en futuro sobre diciembre en una pieza de enero o febrero")
    n = len(palabras(texto)); lo, hi = LIMITES.get(plataforma, (12, 45))
    if not lo <= n <= hi: fallas.append(f"extensión: {n} palabras (meta {lo}–{hi})")
    if re.search(IA, texto, re.I): fallas.append("menciona la IA en el copy (el aviso obligatorio va en la etiqueta de la plataforma)")
    if re.search(FUENTES, texto, re.I): fallas.append("incluye fuentes o enlaces (van en el registro interno)")
    for r in RELLENO:
        if re.search(r, texto, re.I): fallas.append(f"fórmula de relleno: «{re.search(r, texto, re.I).group(0)}»")
    tags = re.findall(r"#\w+", texto)
    if len(tags) > 3: fallas.append(f"{len(tags)} hashtags (máximo 3)")
    if len(EMOJI.findall(texto)) > 1: fallas.append("más de un emoji")
    if texto.count("«") >= 1 and len(re.findall(r"«[^»]{80,}»", texto)): fallas.append("cita literal larga (va en el video)")
    return {"palabras": n, "hashtags": len(tags), "fallas": fallas, "ok": not fallas}


def revisar_lote(copys):
    """copys: lista de (id, plataforma, texto). Agrega fallas de repetición dentro del lote."""
    res = {k: revisar(t, p) for k, p, t in copys}
    cierre = [k for k, p, t in copys if re.sub(r"#\w+", "", t).strip().endswith("?") or re.search(CTA, re.sub(r"#\w+", "", t).strip().split(".")[-1] or "", re.I)]
    if len(copys) >= 4 and len(cierre) > 0.4 * len(copys):
        for k in cierre: res[k]["fallas"].append("demasiados copys del lote terminan en pregunta o llamada a la acción"); res[k]["ok"] = False
    for p in {p for _, p, _ in copys}:
        grupo = [(k, t) for k, pp, t in copys if pp == p]
        ini = Counter(" ".join(_sin(t).split()[:2]) for _, t in grupo); fin = Counter(" ".join(re.sub(r"#\w+", "", _sin(t)).split()[-2:]) for _, t in grupo)
        for k, t in grupo:
            if ini[" ".join(_sin(t).split()[:2])] > 1: res[k]["fallas"].append("empieza igual que otro copy del lote"); res[k]["ok"] = False
            if fin[" ".join(re.sub(r"#\w+", "", _sin(t)).split()[-2:])] > 1: res[k]["fallas"].append("termina igual que otro copy del lote"); res[k]["ok"] = False
    return res


if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    lote = []
    for tema, c in d["temas"].items():
        for p in ("facebook", "instagram", "tiktok", "youtube_descripcion"): lote.append((f"{tema}/{p}", p, c[p]))
        for p in ("facebook", "instagram", "tiktok", "youtube_descripcion"):
            f = revisar(c[p], p, c.get("fecha_publicacion"))
            if not f["ok"]: print("FECHA/HIPOTÉTICO", tema, p, f["fallas"])
        if c.get("antes"): lote.append((f"{tema}/antes", "facebook", c["antes"]))
    r = revisar_lote([x for x in lote if not x[0].endswith("/antes")])
    r.update({k: revisar(t, p) for k, p, t in lote if k.endswith("/antes")})
    for k, v in r.items(): print(("OK   " if v["ok"] else "FALLA"), k, v["palabras"], "; ".join(v["fallas"]))
