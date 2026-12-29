"""Calendario de la fase 2 (1-01-2027 al 28-02-2027). Determinista: genera docs/fase2/calendario_fase2.csv y un resumen.
Frecuencia aprobada: 1 Reel original diario, 2 carruseles (martes y viernes), 2 documentales (miércoles y domingo)
y 3 clips por documental. Horas CDMX: carrusel 09:00, documental 12:00, clip 14:00, Reel 19:00.
Uso: python sistema/calendario_fase2.py"""
import csv, json
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
INI, FIN = date(2027, 1, 1), date(2027, 2, 28)
FED, LOCAL, VER = "Fundamento federal identificado; cotejo literal pendiente", "Requiere código local vigente (CDMX por defecto)", "Fuente por verificar antes de producir"
# (tema, fundamento, estado jurídico, estilo)  · estilo: A caso cotidiano · B documento animado · C explicación
REELS = [
 ("¿Trabajas el 1 de enero? Así se paga", "LFT 74 y 75", FED, "C"),
 ("Me despidieron sin causa: ¿qué puedo pedir?", "LFT 48 y 518", "Piloto v3 aprobado por auditoría independiente", "A"),
 ("¿Pueden entrar a tu casa sin orden de un juez?", "CPEUM 16", "Piloto v3 aprobado por auditoría independiente", "B"),
 ("Prima vacacional: haz la cuenta", "LFT 80", "Piloto v3 aprobado por auditoría independiente", "C"),
 ("Renuncié: ¿qué me tienen que pagar?", "LFT 76, 79, 87", FED, "A"),
 ("¿Te pueden encarcelar por deudas?", "CPEUM 17", FED, "B"),
 ("Trabajas sin contrato escrito: tus derechos siguen", "LFT 26", FED, "A"),
 ("Aguinaldo: ¿y si no te lo pagaron?", "LFT 87", FED, "C"),
 ("Desde enero, la jornada máxima baja a 46 horas", "LFT 59, 66 y 68; DOF 01-05-2026 transitorios Segundo a Quinto", "Cotejo literal hecho (LFT 59, 66; DOF transitorios)", "C"),
 ("Horas extra: cómo se pagan", "LFT 66–68", FED, "C"),
 ("Si te detienen, tienes derecho a guardar silencio", "CPEUM 20 B II", FED, "B"),
 ("Vacaciones: cuántos días te tocan", "LFT 76", FED, "C"),
 ("Derecho de petición: la autoridad debe responder", "CPEUM 8", FED, "B"),
 ("Te cobraron más del precio exhibido", "LFPC 7", FED, "A"),
 ("Cuotas escolares: ¿son obligatorias?", "Ley General de Educación", VER, "B"),
 ("El regalo salió defectuoso: garantía y cambio", "LFPC (garantías)", FED, "A"),
 ("¿Te pueden detener sin orden?", "CPEUM 16 (flagrancia)", FED, "B"),
 ("Incapacidad del IMSS: desde qué día paga", "LSS 96", FED, "C"),
 ("Compraste en línea: ¿puedes cancelar?", "LFPC (ventas a distancia)", FED, "A"),
 ("Renunciaste: te deben dar constancia de trabajo", "LFT 132 VII y VIII", FED, "A"),   # sustituye «Cobranza» (17-12-2026): la LPDUSF vigente no regula la cobranza; las disposiciones de Condusef no se pudieron cotejar en fuente oficial
 ("Presunción de inocencia", "CPEUM 20 B I", FED, "B"),
 ("Licencia de maternidad", "LFT 170", FED, "C"),
 ("Licencia de paternidad", "LFT 132 XXVII Bis", FED, "C"),
 ("Te despidieron por estar embarazada", "LFT 133 y 170", FED, "A"),
 ("Día de descanso semanal", "LFT 69", FED, "C"),
 ("Prima dominical", "LFT 71", FED, "C"),
 ("¿Te pueden descontar del sueldo?", "LFT 110", FED, "B"),
 ("Periodo de prueba: cuánto puede durar", "LFT 39-A", FED, "C"),
 ("¿Te pueden pagar con vales o mercancía?", "LFT 88 y 101", FED, "B"),   # sustituye «Si no hay testamento, ¿quién hereda?» (17-12-2026): requiere código civil local; no verificable en fuente federal oficial
 ("Garantía: cuánto debe durar", "LFPC", FED, "C"),
 ("Propinas: el patrón no puede quedarse con ellas", "LFT 346 y 350", FED, "B"),   # sustituye «Pensión alimenticia: quién debe darla» (18-12-2026): requiere código civil local; no verificable en fuente federal oficial
 ("Hoy es día de descanso obligatorio", "LFT 74", FED, "C"),
 ("¿Te pueden pedir prueba de no embarazo?", "LFT 133 XIV y XV", FED, "A"),   # sustituye «Divorcio sin causa» (19-12-2026): requiere código civil local; no verificable en fuente federal oficial
 ("Si te detienen, tienes derecho a un abogado", "CPEUM 20 B VIII", FED, "B"),
 ("¿Te pueden cobrar la herramienta de trabajo?", "LFT 132 III", FED, "A"),   # sustituye «Contrato de renta: qué debe decir» (19-12-2026): requiere código civil local; no verificable en fuente federal oficial
 ("5 de febrero: qué celebramos", "CPEUM (1917); LFT 74", FED, "C"),
 ("Salario mínimo 2027", "Resolución CONASAMI (DOF 21-12-2026) resolutivos 3o.-5o.; LFT 85", FED, "C"),   # 22-12-2026: resolución publicada y cotejada (p. 237 de la edición matutina)
 ("¿Te cobraron por darte el trabajo?", "LFT 133 III", FED, "A"),   # sustituye «El casero no te devuelve el depósito» (19-12-2026): requiere código civil local; no verificable en fuente federal oficial
 ("Hostigamiento y acoso en el trabajo", "LFT 3 Bis y 51", FED, "A"),
 ("Reparto de utilidades: quién y cuándo", "LFT 117 y 122", FED, "C"),
 ("Urgencias médicas: no te pueden negar la atención", "LGS 51 Bis 2, 55, 64 Bis 1 y 469", FED, "B"),
 ("¿La policía puede revisar tu celular?", "CPEUM 16 (comunicaciones privadas)", FED, "B"),
 ("Discriminación: lo que prohíbe la Constitución", "CPEUM 1", FED, "B"),
 ("¿Te obligan a comprar en la tienda del patrón?", "LFT 133 II y 103", FED, "A"),   # sustituye «Vivir juntos: qué derechos da el concubinato» (21-12-2026): requiere código civil local; no verificable en fuente federal oficial
 ("¿La cooperación del 14 de febrero es obligatoria?", "LFT 133 VI y 110", FED, "A"),   # sustituye «Te multaron: ¿puedes impugnar?» (21-12-2026): reglamento local; no verificable en fuente federal oficial
 ("Te presionan para renunciar", "LFT 47 y 48", FED, "A"),
 ("Finiquito y liquidación: no son lo mismo", "LFT 50 y 162", FED, "C"),
 ("Prima de antigüedad", "LFT 162", FED, "C"),
 ("Tus datos personales: puedes pedir que los borren", "LFPDPPP 24, 25, 31 y 34 (DOF 20-03-2025)", FED, "B"),   # 22-12-2026: verificada en el texto vigente (última reforma DOF 14-11-2025)
 ("Detenido: el plazo ante el Ministerio Público", "CPEUM 16", FED, "B"),
 ("Publicidad engañosa", "LFPC 32", FED, "A"),
 ("Firmaste un pagaré: qué implica", "LGTOC 170, 167 y 174", FED, "B"),
 ("Faltas al trabajo: cuántas son causa de despido", "LFT 47 X", FED, "C"),
 ("24 de febrero: la bandera y la ley", "Ley sobre el Escudo, la Bandera y el Himno Nacionales", FED, "C"),
 ("Semanas cotizadas: cuántas necesitas para pensionarte", "LSS 154 y 162; transitorio Cuarto DOF 16-12-2020", FED, "C"),   # 22-12-2026: verificada en el texto vigente (última reforma DOF 15-01-2026)
 ("Home office: qué te debe pagar tu patrón", "LFT 330-E", FED, "A"),
 ("Trabajadoras del hogar: sus derechos", "LFT 331 y siguientes", FED, "A"),
 ("Guardería del IMSS: también es para papás", "LSS 201, 205, 206 y 207", FED, "B"),   # sustituye «Patria potestad y custodia: la diferencia» (22-12-2026): código civil local; no verificable en fuente federal oficial
 ("Mitos legales: «si no firmo, no me pueden correr»", "LFT 47", FED, "C"),
]
DOCS = [
 ("¿Puede un juez obligar al Congreso? Publicidad oficial", "SCJN, AR 1359/2015 (Primera Sala, 2017); LGCS", "Verificado contra la sentencia íntegra; auditoría independiente"),   # sustituye «Caso Florence Cassez» (25-12-2026): repetía D20261206-T001; producido como D20270103-T001
 ("¿Por qué 8 horas? Historia de la jornada", "CPEUM 123 (1917); historia", FED),
 ("El amparo: el invento jurídico mexicano", "Historia constitucional; Ley de Amparo", FED),
 ("La reforma laboral de 2019: adiós a las Juntas", "DOF 24-02-2017; DOF 01-05-2019; LFT vigente", "Verificado contra textos oficiales; auditoría independiente"),   # 28-12-2026: intercambiado con el 03-02 (el engrose de ADR 992/2014 no es accesible); producido como D20270113-T001
 ("El caso Radilla y los derechos humanos", "SCJN expediente Varios 912/2010; CoIDH", VER),
 ("Pensión alimenticia: lo que ha dicho la Corte", "Criterios SCJN", VER),
 ("La reforma de derechos humanos de 2011", "DOF 10-06-2011; CPEUM 1", FED),
 ("Constitución de 1917: cómo nació", "Historia constitucional", FED),
 ("Seis agentes, dos acusadas y una Corte: presunción de inocencia", "SCJN, Primera Sala, apelación penal 2/2010 (acta y crónica oficiales); CPEUM 20; CNPP 13 y 359", "Verificado contra el acta y la crónica oficiales; auditoría independiente"),   # 29-12-2026: «el caso Jacinta» sin fuente oficial accesible sobre Jacinta; se cuenta el caso de sus coacusadas resuelto por la SCJN; producido como D20270131-T001
 ("Trabajo infantil: de los 12 a los 15 años", "CPEUM 123 A III (1917, 1962, 2014 y vigente); LFT 22, 22 Bis, 23, 173-180 y 995 Bis; INEGI, ENTI 2025", "Verificado contra textos oficiales; auditoría independiente"),   # 29-12-2026: intercambiado con el 24-02 (el engrose de ADR 992/2014 sigue sin poder leerse)
 ("Matrimonio igualitario: el camino en la Corte", "Jurisprudencia SCJN (por verificar registro)", VER),
 ("Campo Algodonero: la sentencia que obligó a México", "CoIDH, sentencia 16-11-2009", VER),
 ("El juicio de Núremberg y por qué importa", "Estatuto del Tribunal Militar Internacional; historia", VER),
 ("La Suprema Corte: cómo funciona hoy", "CPEUM 94–107 (vigentes); LOPJF", FED),
 ("La bandera y los símbolos patrios", "Ley sobre el Escudo, la Bandera y el Himno Nacionales", FED),
 ("«Menores de 35 años»: la edad en los anuncios de empleo", "SCJN, ADR 992/2014 (Primera Sala)", "Fuente oficial identificada; cotejo con el engrose pendiente"),   # 28-12-2026: pasa del 13-01 al 03-02 y, el 29-12-2026, del 03-02 al 24-02 (engrose en www2.scjn.gob.mx, no accesible desde la sesión); sustituyó «Divorcio sin causa» (25-12)
 ("Mitos legales: lo que crees que es ley", "Varios (verificación por mito)", VER),
]
ESTILO = {"A": "Reel caso cotidiano", "B": "Reel documento animado", "C": "Reel explicación"}


def generar():
    dias = [INI + timedelta(i) for i in range((FIN - INI).days + 1)]
    assert len(REELS) == len(dias) == 59
    filas, di = [], 0
    docs_fecha = [d for d in dias if d.weekday() in (2, 6)]; assert len(docs_fecha) == len(DOCS) == 17
    clips = {}
    for k, d in enumerate(docs_fecha):
        offs = (1, 2, 3) if k < len(docs_fecha) - 1 else (-3, -2, -1)       # el último documental: clips como avance
        for j, o in enumerate(offs): clips.setdefault(d + timedelta(o), []).append((k, j + 1))
    piloto = {"Me despidieron sin causa: ¿qué puedo pedir?": "A", "¿Pueden entrar a tu casa sin orden de un juez?": "B", "Prima vacacional: haz la cuenta": "C"}
    for i, d in enumerate(dias):
        tema, fund, jur, est = REELS[i]
        prod = "Producido (piloto v3)" if tema in piloto else "Por producir"
        filas.append([d.isoformat(), "19:00", ESTILO[est], tema, fund, "Facebook · Instagram · TikTok · YouTube Shorts", "61–90 s", "Alcance", prod, jur, "Pendiente", "No programado"])
        if d.weekday() in (1, 4):
            filas.append([d.isoformat(), "09:00", "Carrusel (6 tarjetas)", f"Guía: {tema}", fund, "Facebook · Instagram", "6 tarjetas", "Guardados y compartidos",
                          "Producido (piloto v3)" if tema.startswith("Me despidieron") else "Por producir", jur, "Pendiente", "No programado"])
        if d.weekday() in (2, 6):
            t, f, j = DOCS[di]; di += 1
            filas.append([d.isoformat(), "12:00", "Documental", t, f, "YouTube", "6–9 min", "Autoridad y horas de reproducción",
                          "Piloto v3 de 2 min (por ampliar)" if t.startswith("Caso Florence") else "Por producir", j, "Pendiente", "No programado"])
        for k, n in clips.get(d, []):
            filas.append([d.isoformat(), "14:00", f"Clip {n}/3 del documental", DOCS[k][0], DOCS[k][1], "Facebook · Instagram · TikTok · YouTube Shorts", "45–75 s", "Descubrimiento hacia el documental",
                          "Por producir (se deriva del documental)", "Hereda la revisión del documental", "Pendiente", "No programado"])
    filas.sort(key=lambda r: (r[0], r[1]))
    sal = RAIZ / "docs/fase2"; sal.mkdir(parents=True, exist_ok=True)
    with open(sal / "calendario_fase2.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["fecha", "hora_cdmx", "formato", "tema", "fundamento", "plataformas", "duracion", "objetivo", "produccion", "revision_juridica", "aprobacion", "programacion"]); w.writerows(filas)
    cuenta = {}
    for r in filas:
        k = "Reel" if r[2].startswith("Reel") else "Carrusel" if r[2].startswith("Carrusel") else "Documental" if r[2] == "Documental" else "Clip"
        cuenta[k] = cuenta.get(k, 0) + 1
    por_red = {"Facebook": sum(1 for r in filas if "Facebook" in r[5]), "Instagram": sum(1 for r in filas if "Instagram" in r[5]),
               "TikTok": sum(1 for r in filas if "TikTok" in r[5]), "YouTube": sum(1 for r in filas if "YouTube" in r[5])}
    res = {"dias": len(dias), "piezas": cuenta, "total": sum(cuenta.values()), "publicaciones_por_red": por_red,
           "estado_juridico": {k: sum(1 for r in filas if r[9] == k) for k in sorted({r[9] for r in filas})}}
    (sal / "calendario_fase2_resumen.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    return res


if __name__ == "__main__":
    print(json.dumps(generar(), ensure_ascii=False, indent=1))
