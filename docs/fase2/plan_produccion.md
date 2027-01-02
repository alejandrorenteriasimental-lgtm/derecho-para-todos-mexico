# Fase 2 · plan de producción (vivo) — actualizado 13-12-2026 20:10 CDMX

Periodo: 1-01 al 28-02-2027. Volumen: 144 piezas (59 Reels, 17 carruseles, 17 documentales y 51 clips). Calendario: `docs/fase2/calendario_fase2.csv`.

**Aprobación:** la da Claude, por decisión del responsable del 13-12 (`data/lanzamiento.json` → `aprobacion.fase2`). Se mantiene su veto de 72 h.
**Presupuesto:** $0.

## Controles obligatorios por pieza (antes de aprobar)
1. Cotejo literal de cada cita y cifra con el texto oficial vigente (`registro/textos`, `documento_vivo.py`, prueba `pruebas/test_citas_en_pantalla.py`).
2. Coherencia entre guion, narración (Whisper), subtítulos e imagen.
3. Copy: `sistema/copys.py` sin fallas, por plataforma.
4. Portada: control de `pilotos/motor2/portadas.py` (zona segura, tamaño, brevedad y diferenciación).
5. Revisión independiente (agente sin contexto) solo en documentales y en temas con jurisprudencia o ley local.

## Etapas
- [x] Verificación real de la automatización (`registro/automatizacion/`). Avisos de falla en 7 flujos.
- [x] Calendario de 144 piezas, portadas v1 (25), copys v1 (20) e informe de seguimiento 1.
- [ ] **Motor de plantillas:** unas 15 escenas parametrizables (caso con personajes, documento oficial, cifra, cálculo, línea de tiempo, comparación, lista, cierre…) y especificación del Reel desde un guion JSON. Render en GitHub Actions (gratuito en repositorio público).
- [ ] Portadas en el flujo de publicación: Instagram `cover_url`, miniatura de Facebook, portada como primer cuadro en TikTok. Prueba sin publicar.
- [ ] Primer lote representativo (1 al 7 de enero): 7 Reels, 2 carruseles, 2 documentales y 6 clips. Aprobación de Claude y prueba no pública de un Reel v3 largo en Instagram.
- [ ] Producción: 1 al 14 de enero antes del 23-12; resto antes del 27-12. Documentales de 6 a 9 min.
- [ ] Sustitución del formato anterior: el calendario apunta a las piezas nuevas. Cancelar las 19 programadas de Facebook y los 9 Shorts de enero **solo con confirmación del responsable**. `PUBLICAR_HASTA` → 2027-02-28.
- [ ] TikTok: solicitud de publicación directa (la envía el responsable). Mientras no se apruebe: TikTok Studio cada 10 días o borradores.

## Pendientes del responsable (solo estos)
1. Token de Meta con `instagram_manage_insights` → secreto `META_SYSTEM_TOKEN`.
2. Reautorizar YouTube: `youtube.upload`, `youtube.force-ssl` y `yt-analytics.readonly` → secreto `YT_REFRESH_TOKEN`.
3. Enviar la solicitud de TikTok.
4. Confirmar la cancelación de las programadas antiguas cuando sus sustitutas estén listas.


## Depuración de pendientes del responsable (16-12-2026)
- Lista inmediata: **vacía**. Meta (token sin caducidad), YouTube y TikTok (renovación hasta 11-2027) verificados el 14-12.
- Cuenta de prueba de TikTok: eliminada. La demostración puede hacerse con la cuenta de la marca en modo privado (SELF_ONLY, no es publicación pública); Claude evalúa la viabilidad de la auditoría antes de pedir nada.
- Publicar desde la bandeja de borradores de TikTok: solo aplicaría desde el 01-01 y solo si TikTok no aprueba la publicación automática; se reevaluará con alternativas antes de esa fecha.
- Reels completos en Instagram (vía video_url): opcional. Hoy Instagram publica versiones de hasta 45 s; no bloquea nada.

## Bitácora de producción (17-12-2026, sesión programada)
- Corregido en `normalizar.py`: «No.» al inicio de una respuesta se narraba «número» (afectaba los Reels del 07, 12, 13 y 14-01; re-narrados). El WER no lo detectaba porque normaliza igual la referencia; ahora hay prueba de regresión.
- Corregido en `escenas.js` (doc_cita): la cita tipografiada desbordaba el borde derecho de la tarjeta; ancho de línea 880 → 820 px. Aplica a todo render nuevo.
- `test_citas_en_pantalla.py` ahora también coteja `pilotos/specs_fase2`.
- Reels 15 a 18-01 producidos (LGE 7; LFPC 82 y 92 TER; CPEUM 16; LSS 96-98). 08-01 y 13-01 ya superan 61 s.
- **Pendiente técnico (no requiere al responsable):** los MP4 viven solo en el contenedor de trabajo; antes de programar, renderizar desde `specs_fase2` en GitHub Actions (o subirlos) para que el publicador los encuentre.

## Bitácora de producción (17-12-2026, 2.ª sesión programada)
- Reels 19 a 22-01 producidos: compra fuera del establecimiento (LFPC 51 y 56), constancia de trabajo (LFT 132 VII y VIII), presunción de inocencia (CPEUM 20 A-V y B-I) y licencia de maternidad (LFT 170). Duraciones 73–89 s; WER 0.0–1.4 %; citas cotejadas en página oficial (pagina.json) y `test_citas_en_pantalla` en verde.
- **Sustitución 20-01:** «Cobranza: lo que no pueden hacerte» → «Renunciaste: te deben dar constancia de trabajo» (LFT 132). La búsqueda en la LPDUSF vigente (DOF 14-11-2025) no regula la cobranza y las disposiciones de Condusef no se pudieron cotejar en fuente oficial desde el flujo. Calendario regenerado (`calendario_fase2.py`).
- Revisión de cuadros: `p_linea` recorta etiquetas largas en los extremos (≥ 9 caracteres o subtítulos de más de ~12); se sustituyó por `p_pasos`/`p_comparacion`. Títulos de `p_pasos` en dos líneas rozan el paso 1: usar una línea.
- Pendiente menor de plantilla: en `p_comparacion` el panel claro de la izquierda tapa parte del pie «Información general…».

## Bitácora de producción (17-12-2026, 3.ª sesión programada)
- 04-01 ya estaba en 64.0 s (≥ 61 s): sin cambios.
- Reels 23 a 26-01 producidos: licencia de paternidad (LFT 132 XXVII Bis), despido por embarazo (LFT 133 XV, 48 y 518), descanso semanal (LFT 69, 70 y 73) y prima dominical (LFT 71). Citas cotejadas en el PDF oficial vigente (última reforma DOF 14-05-2026), `test_citas_en_pantalla` en verde; duraciones 70–82 s.
- WER por escena: el ASR transcribe «ciento treinta y dos/tres» como «130 y 2/3»; se reformuló la narración para no depender de esas cifras. En 24-01 queda 5.7 % en la cita del art. 133 solo porque el ASR separa «coaccionarla» (cita literal, no se puede cambiar).
- `documento_vivo.py` usa ~1.8 GB por proceso: correr las extracciones una a una (en paralelo el contenedor se queda sin memoria).
- Los MP4 siguen solo en el contenedor (ver pendiente técnico de la 1.ª sesión).

## Bitácora de producción (17-12-2026, 4.ª sesión programada)
- Contenedor nuevo: se reinstalaron dependencias y modelos (Kokoro, Piper, Whisper small). Los MP4 de sesiones anteriores no están en este contenedor (ver pendiente técnico).
- Reels 27 a 30-01 producidos: descuentos al salario (LFT 107, 110 y 111), periodo de prueba (LFT 39-A a 39-E), pago con vales (LFT 88, 99-102) y garantía (LFPC 77, 78, 83 y 84). PDF oficiales descargados de diputados.gob.mx (LFT última reforma DOF 14-05-2026; LFPC DOF 12-12-2025); `documento_vivo.py` local, una extracción a la vez.
- **Sustitución 29-01:** «Si no hay testamento, ¿quién hereda?» → «¿Te pueden pagar con vales o mercancía?» (LFT 88 y 101). La sucesión legítima depende del código civil de cada entidad; no es verificable en fuente federal. Calendario regenerado (el carrusel del 29-01 hereda el tema).
- Revisión de cuadros: la tarjeta de `p_alerta` desborda el recuadro con ~165 caracteres o más; se acortaron a ≤ 135 y se re-renderizaron 27 y 28-01.
- Pendiente siguiente: 31-01 «Pensión alimenticia» también requiere código local → sustituir por tema federal o cotejar en fuente oficial local con revisión independiente.

## Bitácora de producción (18-12-2026, sesión programada)
- Contenedor nuevo: dependencias y modelos reinstalados (Kokoro, Piper, Whisper small vía sherpa-onnx, fpdf2 y parselmouth para pruebas). El repo local estaba en HEAD separado; se cambió a `main` al día con `origin/main`.
- **Sustitución 31-01:** «Pensión alimenticia: quién debe darla» (código civil local) → «Propinas: el patrón no puede quedarse con ellas» (LFT 344, 346, 347 y 350 fr. II; PDF oficial última reforma DOF 14-05-2026, p. 104). Calendario regenerado. Reel de 77.0 s; WER 0.0 % en las 8 escenas. El caso se ubicó en la barra de una cafetería para que coincida con el escenario «tienda» (no hay escenario de restaurante; los cafés están en el art. 344).
- **Reels de enero completos (31/31).** Siguiente prioridad: carruseles, portadas y copys.
- **Nuevo generador de carruseles desde JSON** (`pilotos/motor2/carruseles_f2.py` + `GEN` en `carrusel2.html`): 6 tarjetas (portada, cifra, lista, literal, alerta, cierre). Rechaza el carrusel si una cita no está en la página oficial o si algún texto se desborda (línea ancha o bloque fuera de su caja). `test_citas_en_pantalla.py` ahora también coteja `pilotos/carruseles_f2`.
- Carruseles 01-01 (LFT 74 y 75) y 05-01 (LFT 48, 79, 87 y 162) producidos y revisados cuadro por cuadro. Lecciones: el ícono «dinero» sobre círculo de color se ve como bloque (usar otro); la cita en Lora itálica se mide sin itálica, por eso el ancho útil es 860 px.
- Pendiente siguiente: carruseles 08, 12, 15, 19, 22, 26 y 29-01; después portadas y copys por pieza. Los PNG y MP4 siguen solo en el contenedor (pendiente técnico ya registrado).
- **18-12 (tarde):** carruseles 08-01 (aguinaldo no pagado: LFT 87 y 516), 12-01 (vacaciones: LFT 76-81), 15-01 (cuotas escolares: LGE 7 fr. IV) y 19-01 (compra fuera del establecimiento: LFPC 51 y 56) producidos y revisados cuadro por cuadro. El control de desbordes no medía el título de la tarjeta de cierre («Pide tu constancia» rozaba los bordes): ahora usa `lineaAncha` y lo rechaza. Pendiente siguiente: carruseles 22, 26 y 29-01; después portadas y copys por pieza.

## Bitácora de producción (18-12-2026, sesión programada nocturna)
- Carruseles 22-01 (maternidad: LFT 170 frs. II, II Bis, V, VI y VII), 26-01 (prima dominical: LFT 71) y 29-01 (pago con vales: LFT 88, 101 y 102) producidos; citas cotejadas en pagina.json, control de desbordes en verde y revisión cuadro por cuadro. **Carruseles de enero completos (9/9).**
- Lección: en tarjetas de alerta, títulos de más de ~23 caracteres desbordan (`lineaAncha`); en `cifra`, el número debe ser corto («12» + «semanas…» en el título).
- **Copys de la fase 2:** nuevo archivo `docs/fase2/copys_fase2.json` (clave = fecha|formato) y control `sistema/copys_fase2.py` (usa `copys.py` por copy y por lote, con fecha de publicación; rechaza copys idénticos entre plataformas) + prueba `pruebas/test_copys_fase2.py`. Copys FB/IG de los 9 carruseles de enero en verde; portada = tarjeta 1. Datos de cada copy cotejados con la página oficial (p. ej., LGE 7: «donaciones o aportaciones voluntarias»; LFPC 51: «fuera del local o establecimiento del proveedor»).
- Pendiente técnico: el publicador lee el copy de `piezas/<ID>/guion.json`; falta conectarlo a `copys_fase2.json` (y añadir soporte de carruseles) antes de programar. Siguiente: portadas y copys de los Reels de enero.
- Suite `pytest -m "not vivo"`: 471 en verde (tras instalar fpdf2, num2words y soundfile en el contenedor).

## Bitácora de producción (19-12-2026, sesión programada de madrugada)
- **Portadas de los Reels:** nuevo generador desde datos (`pilotos/motor2/portadas_f2.py` + `dibujarF2` en `portadas.html`; datos en `pilotos/portadas_f2/reels_*.json`). Una vertical 1080×1920 por Reel (cover de Instagram, miniatura de Facebook, primer cuadro sugerido en TikTok), en cuatro composiciones (cara, cifra, escena, documento) con variantes arriba/abajo, claro/oscuro y posición. Controles: zona segura del recorte 3:4, título ≥ 100 px y ≤ 7 palabras, subtítulo sin desborde y huella perceptual ≥ 12 contra todo el lote; si una falla, no se exporta. **33/33 en verde** (31 de enero + 01 y 02-02). La primera versión tenía 9 pares casi idénticos (misma composición): se corrigió variando composición y posición.
- **Copys de los Reels:** 4 por Reel (Facebook, Instagram, TikTok, descripción de YouTube) en `copys_fase2.json`; `copys_fase2.py` en verde con todo el lote (150 copys, 42 piezas). Cada dato sale del guion ya cotejado.
- **Corrección jurídica del Reel 06-01 (deudas):** afirmaba que «las reglas de la Condusef prohíben a los despachos de cobranza amenazar…», disposición que nunca se cotejó en fuente oficial (la misma razón de la sustitución del 20-01). Se sustituyó por el primer párrafo del art. 17 constitucional («Ninguna persona podrá hacerse justicia por sí misma, ni ejercer violencia para reclamar su derecho»), cotejado por `documento-vivo` (pilotos/doc_cpeum17a, p. 21), y el paso 3 ahora es «si te demandan, no lo ignores». 62.0 s; WER 0.0 %.
- **Reel 01-02** (descanso obligatorio del primer lunes de febrero: LFT 74 frs. II, III y VI y 75): 83.7 s, WER 0.0 %.
- **Sustitución 02-02:** «Divorcio sin causa» (código civil local) → «¿Te pueden pedir prueba de no embarazo?» (LFT 133 frs. XIV y XV, p. 38). Calendario regenerado (el carrusel del 02-02 hereda el tema).
- Pendientes de febrero que también dependen de ley local o de fuente por verificar: 04-02 (renta), 07-02 (depósito), 13-02 (concubinato), 14-02 (multa local), 27-02 (patria potestad); 06-02 (salario mínimo: resolución CONASAMI en el DOF), 10-02 (Ley General de Salud), 18-02 (LFPDPPP), 24-02 (LSS) requieren cotejo antes de producir.

## Bitácora de producción (19-12-2026, sesión programada de la tarde)
- Contenedor nuevo: dependencias y modelos reinstalados (requirements, `descargar_modelos.sh`, Whisper small, imagehash). PDF oficiales vigentes descargados de diputados.gob.mx: CPEUM (última reforma DOF 07-10-2026) y LFT (DOF 14-05-2026).
- **Reel 03-02** (derecho a un abogado: CPEUM 20 B VIII y IX, p. 26): 73.6 s, WER 0.0 %.
- **Sustitución 04-02:** «Contrato de renta: qué debe decir» (código civil local) → «¿Te pueden cobrar la herramienta de trabajo?» (LFT 132 fr. III, p. 33; incluye la excepción de herramienta propia). 72.6 s, WER 0.0 %. Calendario regenerado. En revisión se corrigió la concordancia («darlos/reponerlos»: el antecedente es «útiles, instrumentos y materiales»).
- **Reel 05-02** (5 de febrero: publicación DOF 05-02-1917, expedición en Querétaro el 31-01-1917, inicio de vigencia el 1-05-1917 según el Primero transitorio, art. 136 original y LFT 74 fr. II): 89.1 s, WER 0.4 %. Sin afirmaciones fuera del texto oficial.
- Lecciones: en `p_comparacion` los subtítulos sobre el panel claro son ilegibles (se usó `p_lista`); en portadas el resaltado se marca solo con `*` inicial (un `*` de cierre se dibuja). `documento_vivo.py` deja `texto.txt` y no encuentra rectángulos si los primeros 60 caracteres de la cita cruzan salto de línea: anclar con una cita que empiece en una sola línea.
- Siguiente: 06-02 (salario mínimo 2027: requiere la resolución de la CONASAMI en el DOF), 07-02 (depósito, ley local → sustituir) y carruseles de febrero.

## Bitácora de producción (19-12-2026, sesión programada nocturna)
- Contenedor nuevo: dependencias y modelos reinstalados. PDF oficiales vigentes de diputados.gob.mx: LFT (última reforma DOF 14-05-2026) y LISR (DOF 13-11-2026).
- **06-02 «Salario mínimo 2027» aplazado, no sustituido:** la resolución de la CONASAMI para 2027 aún no aparece en el DOF (revisadas las compilaciones diarias del 1 al 18-12-2026 en diputados.gob.mx; el 07-12 solo hay una nota aclaratoria de su Programa Institucional; dof.gob.mx rechaza la conexión desde el contenedor por certificado). Se producirá cuando se publique (suele ser antes del 1-01); si al 28-12 no puede cotejarse, se sustituye por un tema federal.
- **Sustitución 07-02:** «El casero no te devuelve el depósito» (código civil local) → «¿Te cobraron por darte el trabajo?» (LFT 133 fr. III, p. 37). 68.4 s; WER máx. 2.9 %. Calendario regenerado.
- **Reel 08-02** (hostigamiento y acoso: LFT 3o. Bis, 51 fr. II, 52 y 133 frs. XII-XIII): 87.2 s; WER máx. 2.9 %. **Reel 09-02** (reparto de utilidades: LFT 122, 123 y 127; plazo del impuesto anual en LISR 9 y 150): 88.8 s; WER 0.0 %. Portadas (39/39 en verde con todo el lote) y copys (174, 0 fallas).
- Lecciones: `p_calendario` con valor 30 dibuja 6 filas que tapan los subtítulos (usar ≤ 15 o `p_respuesta`); «y/o» se narraba «y barra o» → `pronunciacion.json` lo lee «y o»; si la narración parafrasea una cita, el resaltado de `doc_cita` deja la cita atenuada: acortar la cita a la parte que sí se lee literal; el ASR une «deba pagarse» en «debe apagarse» (5–6 % por escena).
- Siguiente: 06-02 (si ya está la resolución en el DOF), 10-02 (Ley General de Salud: cotejo), 11-02 (CPEUM 16), 12-02 (CPEUM 1) y carruseles de febrero.

## Bitácora de producción (20-12-2026, sesión programada de madrugada)
- Contenedor nuevo: dependencias y modelos reinstalados (requirements, `descargar_modelos.sh`, Whisper small de sherpa-onnx). PDF oficial vigente de la CPEUM (última reforma DOF 07-10-2026) y LFT (DOF 14-05-2026) de diputados.gob.mx.
- **06-02 sigue aplazado:** la única resolución de la CONASAMI localizada en dof.gob.mx es la de 2026 (vigente desde el 1-01-2026; publicada tras la sesión del 3-12-2025). La prensa reporta el acuerdo de un 10.5 % para 2027, pero no se encontró su publicación en el DOF; no se produce con cifras de prensa. Fecha límite: 28-12 (después se sustituye por un tema federal).
- **Reel 11-02** (¿la policía puede revisar tu celular?: CPEUM 16, comunicaciones privadas, pp. 20-21; documento-vivo → `doc_cpeum16c`): 85.2 s; WER 0.0 % en todas las escenas. Se evitó afirmar que toda revisión del celular equivale a una «intervención» (eso lo valoran los jueces; jurisprudencia de la SCJN sobre celulares no cotejada todavía en el Semanario: pendiente para un carrusel).
- **Reel 12-02** (discriminación: CPEUM 1o., párrafos tercero y quinto, p. 1, documento-vivo → `doc_cpeum1d`; LFT 133 fr. I, p. 37): 77.7 s; WER 0.0 %.
- **Reel 19-02** adelantado (plazos de detención: CPEUM 16, 48 horas, p. 20; CPEUM 19, 72 horas, p. 23, documento-vivo → `doc_cpeum19`): 82.5 s; WER 0.0 %.
- Portadas (42/42 en verde) y copys (186, 0 fallas) de las tres piezas.
- Lecciones: el personaje `GERENTE` no existe en el motor (cae en el aspecto de MARTA; dos personajes idénticos en escena) → usar `JEFE`. Lo usan 0131 y 0207 (sin MARTA en la misma escena; en 0207 ya se ajustó «la encargada»), así que no hay personajes duplicados ahí. El ASR pierde la primera sílaba si la narración abre con «Al…» o «Detuvieron…»: abrir con un nombre propio. «pregunta si» se transcribe «preguntas si». El layout `escena` de portadas solo dibuja oficina o pasillo (el escenario `calle` se ignora). La primera regla de párrafo del art. 1o. («que atente contra la dignidad humana y tenga por objeto…») puede modificar solo a «cualquier otra»: no presentarla como requisito general.
- Siguiente: 10-02 (Ley General de Salud, urgencias: cotejo), 13-02 y 14-02 (ley local → sustituir por tema federal), 15 a 18-02, y carruseles de febrero.

## Bitácora de producción (20-12-2026, sesión programada nocturna)
- Contenedor nuevo: dependencias reinstaladas (requirements, imagehash, fpdf2, num2words, soundfile). PDF oficiales vigentes de diputados.gob.mx: LFT (última reforma DOF 14-05-2026) y Ley sobre el Escudo, la Bandera y el Himno Nacionales (DOF 21-07-2025).
- **Carrusel 16-02** (finiquito y liquidación: LFT 33, 48, 79, 80, 87, 162 y 486; documento-vivo local → `doc_lft33`). Se aclara que la LFT no usa la palabra «finiquito»; no se presenta la indemnización de 20 días por año (art. 50) como regla general del despido (aplica a los supuestos de los arts. 49 y 52).
- **Carrusel 23-02** (Día de la Bandera: LEBHN 10, 11, 32, 32 Bis, 33, 56 y 56 Quintus; `doc_lebhn10`). Los honores obligatorios del art. 11 son en inmuebles de las autoridades.
- **Carrusel 26-02** (trabajadoras del hogar: LFT 331 Ter, 333, 334 Bis, 336 y 337 fr. IV; `doc_lft331ter`).
- **Carruseles de febrero completos (8/8).** Copys FB/IG en verde (202 copys, 0 fallas). Lección: «tarjeta por tarjeta» y «en seis tarjetas» ya se usaron como cierre: el control rechaza las dos últimas palabras repetidas.
- **Reel 16-02** (finiquito y liquidación: LFT 33, 48, 79, 80, 87, 162 y 486): 89.9 s; WER 0.0 % en las 9 escenas; portada (43/43 en verde) y 4 copys (206, 0 fallas). Lecciones: el ASR parte «devengados» en «de vengados» y «reinstalación» en «re-installación»: acortar la cita a lo que se lee literal y parafrasear; al medir WER por escena, el margen final de 0.3 s mete la primera palabra de la escena siguiente (usar 0.15 s).
- Siguiente: 06-02 (salario mínimo: cotejar resolución CONASAMI en el DOF; límite 28-12), 10-02 (Ley General de Salud, urgencias), 13-02 y 14-02 (ley local → sustituir por tema federal), 15, 17 y 18-02.

## Bitácora de producción (21-12-2026, sesión programada de madrugada)
- Contenedor nuevo: dependencias y modelos reinstalados (requirements, `descargar_modelos.sh`, Whisper small de sherpa-onnx). El repo local estaba en HEAD separado; se cambió a `main` al día con `origin/main`. PDF oficiales vigentes de diputados.gob.mx: LFT (última reforma DOF 14-05-2026) y Ley General de Salud (últimas reformas DOF 15-01-2026).
- **06-02 sigue aplazado:** la CONASAMI anuncia en gob.mx el incremento para 2027, pero la resolución no aparece todavía en el DOF. Fecha límite: 28-12 (después se sustituye por un tema federal).
- **Reel 10-02** (urgencias médicas: LGS 469, p. 199 → `doc_lgs469`; 51 Bis 2, p. 25 → `doc_lgs51bis2`; 55, 64 Bis 1, 34 y 1o.): 88.6 s; WER 0.0 %. No se afirma que la atención sea gratuita en servicios privados ni se cita el Reglamento de atención médica (no cotejado).
- **Sustitución 13-02:** «Vivir juntos: qué derechos da el concubinato» (código civil local) → «¿Te obligan a comprar en la tienda del patrón?» (LFT 133 fr. II, p. 37; 103 frs. I y II, p. 28). 72.9 s; WER 0.0 %.
- **Sustitución 14-02:** «Te multaron: ¿puedes impugnar?» (reglamento local) → «¿La cooperación del 14 de febrero es obligatoria?» (LFT 133 fr. VI, p. 38; 110, p. 28). 80.2 s; WER 0.0 %.
- **Reel 15-02** (presión para renunciar: LFT 47 párrafos finales, p. 16 → `doc_lft47`; 48, 50, 51 fr. II y 52): 69.6 s; WER 0.0 %. No se afirma la nulidad de una renuncia firmada bajo presión (depende de prueba y criterio judicial no cotejado).
- Calendario regenerado (`calendario_fase2.py`; el 10-02 pasa de «fuente por verificar» a fundamento federal). Portadas 47/47 en verde; copys 222, 0 fallas.
- Lecciones: el ASR escribe «911» cuando se narra «nueve uno uno» (equivalencia de notación al medir WER); separa «ejercerse coacción» y «enfrente», y elide la «a» en «despida a un»: acortar citas a la parte que se oye limpia; «participar es» → «participares». En portadas, `cara` y `escena` con fondo oscuro chocan fácilmente con enero (huella < 12): alternar `documento` claro. El título de `p_alerta` con «*Y LOS PRECIOS*» resalta palabras sueltas: usar una sola palabra marcada.
- Siguiente: 06-02 (si se publica la resolución), 17-02 (prima de antigüedad, LFT 162), 18-02 (LFPDPPP vigente: cotejo), 20 a 28-02 (27-02 patria potestad es ley local → sustituir).

## Avance 21-12-2026 (ejecución programada, noche)
- **Reel 17-02** (prima de antigüedad: LFT 162 frs. I y III, p. 52 → `doc_lft162`, `doc_lft162b`; II, V y VI; tope del art. 486, p. 142 → `doc_lft486`): 81.4 s; WER 0.0 % en las 8 escenas.
- **Reel 22-02** (faltas como causa de despido: LFT 47 fr. X, p. 15 → `doc_lft47x`; aviso escrito y presunción, p. 16 → `doc_lft47`): 66.2 s; WER 0.0 %.
- **Reel 25-02** (home office: LFT 330-A, más del 40 % del tiempo, p. 95 → `doc_lft330a`; 330-E frs. I, III, VI y VII, p. 96 → `doc_lft330e`): 69.3 s; WER 0.0 %.
- Portadas 50/50 en verde y copys (234, 0 fallas).
- **06-02 (salario mínimo 2027) sigue sin producir:** la prensa reporta el aumento (10.5 % general, 5 % frontera norte), pero no se pudo cotejar la resolución en el DOF desde aquí (SIDOF devolvió error). Límite: 28-12; si para entonces no está cotejada, se sustituye por un tema federal verificable.
- Lecciones: en `p_calculo`, `signo: ""` cae en `$` (cadena vacía es falsa): usar `" "` para filas que no son pesos; la etiqueta del total larga se encima con la cifra (≤ 12 caracteres). Si la narración abre con «Qué hacer: cuenta…», el ASR pierde «cuenta». Las portadas `escena` con fondo oscuro chocan con 0212 (huella 4): usar `claro`.
- Siguiente: 06-02 (DOF), 18-02 (LFPDPPP vigente), 20-02 (LFPC 32), 21-02 (LGTOC), 23-02 (bandera, `doc_lebhn10`), 24-02 (LSS), 26-02 (trabajadoras del hogar, `doc_lft331ter`), 27-02 (ley local → sustituir) y 28-02.

## Avance 21-12-2026 (ejecución programada, noche 2)
- Contenedor nuevo: dependencias y modelos reinstalados (requirements, `descargar_modelos.sh`, Whisper small de sherpa-onnx). PDF oficiales vigentes de diputados.gob.mx: LFT (DOF 14-05-2026), LEBHN (DOF 21-07-2025) y LFPC (DOF 12-12-2025). Documento-vivo local → `doc_lft47t`, `doc_lft47p`, `doc_lft333`, `doc_lebhn32`, `doc_lfpc32`, `doc_lfpc42`.
- **Reel 20-02** (publicidad engañosa: LFPC 42, 32, 7 Bis, 35 y 99): 72.5 s; WER 0.0 %.
- **Reel 23-02** (Día de la Bandera: LEBHN 10, 32, 11, 32 Bis, 33, 56, 56 Ter y 56 Quintus): 77.2 s; WER 0.0 % salvo notación («10.000»).
- **Reel 26-02** (trabajadoras del hogar: LFT 331 Ter, 333, 334 Bis, 336 y 337 fr. IV): 81.5 s; WER 0.0 %.
- **Reel 28-02** (mito «si no firmo, no me pueden correr»: LFT 47 párrafos finales): 65.4 s; WER 0.0 %. No se afirma el efecto de firmar de recibido ni de negarse a recibir el aviso.
- Portadas 54/54 en verde; copys 250, 0 fallas; `pytest -m "not vivo"`: 473 en verde.
- Lecciones: `p_cifra` cuenta desde 0 hasta que se dice la frase de `en`: dispararla al inicio de la escena (si no, muestra «0 h» varios segundos); en `p_lista` la última tarjeta aparece tarde si su frase cierra la narración: poner las fechas al principio; el ASR escribe «a guinaldo», «de preferencia a», «lo paga a quien», «Leí» por «Ley» al inicio de oración y parte «comprobables» si la cita termina ahí; medir WER por escena con margen 0 (con 0.15 s entra la primera palabra de la siguiente). En portadas, `cara` clara choca con 0211 y `documento` oscuro con 0216.
- Siguiente: 06-02 (salario mínimo: cotejar resolución CONASAMI en el DOF; límite 28-12), 18-02 (LFPDPPP vigente), 21-02 (LGTOC, pagaré), 24-02 (LSS, semanas cotizadas) y 27-02 (patria potestad, ley local → sustituir por tema federal).

## Avance 22-12-2026 (ejecución programada, madrugada)
- Contenedor nuevo: dependencias y modelos reinstalados (requirements, `descargar_modelos.sh`, Whisper small de sherpa-onnx). El repo estaba en HEAD separado; se cambió a `main` al día con `origin/main`. PDF oficiales vigentes de diputados.gob.mx: LFPDPPP (nueva ley DOF 20-03-2025; última reforma DOF 14-11-2025), LGTOC (DOF 26-03-2024) y LSS (DOF 15-01-2026). Documento-vivo local → `doc_lfpdppp24`, `doc_lfpdppp31`, `doc_lfpdppp34`, `doc_lgtoc170`, `doc_lgtoc167`, `doc_lss162`, `doc_lss_t2020`.
- **06-02 sigue aplazado:** dof.gob.mx ya responde desde el contenedor, pero la única resolución de la CONASAMI localizada es la de 2026 (nota 5775534). Límite: 28-12; después se sustituye por un tema federal verificable.
- **Reel 18-02** (derecho de cancelación de datos personales: LFPDPPP 24, 25 frs. I-II, 28, 29, 31, 34 y 40; la autoridad ahora es la Secretaría Anticorrupción y Buen Gobierno, art. 2 fr. XV): 74.1 s; WER 0.0 % en las 8 escenas.
- **Reel 21-02** (pagaré: LGTOC 170, 167 por remisión del 174, intereses moratorios del 174, prescripción del 165, arts. 16 y 17). No se cita el tipo de interés legal ni el procedimiento del Código de Comercio (no cotejados).
- **Reel 24-02** (semanas cotizadas: LSS 162 y 154; transitorio Cuarto del decreto DOF 16-12-2020 → 750 en 2021 + 25 por año = 900 en 2027, mil en 2031; transitorios Primero y Tercero de la ley para la opción del régimen de 1973): 86.8 s; WER 0.0 % con equivalencia de notación. No se dan requisitos de la ley de 1973 (no cotejada).
- **Sustitución 27-02:** «Patria potestad y custodia: la diferencia» (código civil local) → «Guardería del IMSS: también es para papás» (LSS 205, p. 62 → `doc_lss205`; 206, p. 62 → `doc_lss206`; 201, 203 y 207). 66.7 s; WER 0.0 % con equivalencia de notación. No se afirma cómo era el art. 201 antes de la reforma DOF 21-10-2020 ni se describe el trámite (reglamento no cotejado).
- Calendario regenerado (18-02 y 24-02 pasan de «fuente por verificar» a fundamento federal; 27-02 sustituido). Portadas 58/58 en verde; copys 266, 0 fallas. **Reels: 58 de 59; solo falta el 06-02.**
- Lecciones: el WER bruto castiga las cifras que el ASR escribe en número («160 y 2», «1.000», «850»): medir también con equivalencia de notación (num2words y sin distinguir «-ientas/-ientos»). El ASR une «si no» en «sino», cambia «en número y en letra» por «el número y el letra» y escribe «pagaré's» por «pagarés»: evitar esas construcciones. En `p_linea` con 4 puntos y años narrados la escena se alarga: con 3 puntos el Reel bajó de 90.6 s a 86.8 s. En `p_alerta`, más de ~28 palabras en la tarjeta desbordan el recuadro. El último paso de `p_pasos` aparece tarde si su `en` es la última palabra: usar la primera palabra de la frase.
- Siguiente: 06-02 (DOF; límite 28-12), después documentales y clips (prioridad 2: soporte de carruseles y clips en el publicador con pruebas).
- En `p_cifra`, valor + sufijo largo («4 semanas») desborda el ancho: dejar el sufijo vacío y mover la unidad a la etiqueta.

## Avance 22-12-2026 (ejecución programada, tarde)
- Contenedor nuevo: dependencias, modelos de voz y Whisper small reinstalados (más `imagehash`, que no está en requirements y lo usan las portadas).
- **06-02 desbloqueado y producido:** la resolución de la CONASAMI para 2027 se publicó en el DOF del 21-12-2026 (edición matutina, pp. 233-238; nota 5808309). Cotejo literal con el workflow `documento-vivo` sobre el PDF de la edición (`dof.gob.mx/abrirPDF.php?archivo=21122026-MAT.pdf`; `www.dof.gob.mx` falla por certificado, `dof.gob.mx` responde) → `doc_conasami2027` (p. 237); LFT art. 85 local → `doc_lft85` (p. 25). Reel «¿Te pagan el mínimo?» (caso hipotético, Puebla): $348.12 en la ZSMG (+10.5 %), $462.91 en la ZLFN (+5 %), $10,588.65 al mes según el resolutivo Cuarto, resolutivo Quinto (no se fracciona por hora) y LFT 85. 86.7 s; WER 0.0 % por escena con equivalencia de notación. Portada y copys en verde. **Reels: 59 de 59.**
- **Publicador con carruseles y clips** (`sistema/publicador.py`, `publicar.py`, `instagram.py`; pruebas en `pruebas/test_publicador_carrusel.py`): un día del calendario puede llevar `carrusel` (lista `tarjetas` con archivo, sha256 y asset_id; la huella aprobada es `huella_conjunto` de las tarjetas en orden) y `clip` (igual que un Reel en Facebook, YouTube e Instagram). Facebook: tarjetas como fotos no publicadas (`temporary=true` si se programa) + un solo `/feed` con `attached_media`, con libro de operaciones y sin duplicar tras respuesta ambigua. Instagram: un contenedor `is_carousel_item` por tarjeta + uno `CAROUSEL`, publicado a la hora. El copy puede venir por red (`clave_copy` → `copys_fase2.json`, o `copy` como diccionario). No se hizo ninguna prueba real en Meta. `pytest -m "not vivo"`: 481 en verde (antes de añadir las 8 nuevas, que también pasan).
- Lecciones: `p_comparacion` dibuja palomita contra advertencia; no sirve para dos valores neutros (la frontera norte no es «mala»): usar `p_respuesta`. El ASR une «es clara» en «Esclara»: evitarlo. Re-render solo visual con `--narracion <dir>` exige editar también `spec_resuelto.json` de ese directorio (las escenas se toman de ahí). Correr `portadas_f2.py` con ambos JSON (enero y febrero): con uno solo, el control y la hoja de contacto quedan parciales.
- Siguiente: documentales y sus clips (17 + 51; varios requieren criterios SCJN o resoluciones por localizar), y llenar en `data/calendario_lanzamiento.json` las entradas de fase 2 (carruseles con `tarjetas`, Reels/clips con su `clave_copy`) cuando existan aprobaciones y los archivos estén en las versiones del repositorio.

## Avance 22-12-2026 (ejecución programada, noche)
- Revisión del alcance de esta tarea programada: Reels 59/59 (04-01 en 64.0 s), carruseles 17/17, portadas y copys de las 76 piezas en verde (`copys_fase2.py`: 270 copys, 0 fallas) y publicador con carruseles y clips (`pytest -m "not vivo"`: 480 en verde, 1 omitida). No quedan piezas de las prioridades 1 y 2.
- Lo que falta de la fase 2 queda fuera de esta tarea: 17 documentales y 51 clips (los documentales se producen con `sistema/documental.py` y su propio registro en `registro/documentales_decisiones.md`), aprobación de las 76 piezas y subida de los MP4/PNG al release antes de llenar `data/calendario_lanzamiento.json`.
- Choque de calendario detectado: el documental del 03-01-2027 («Caso Florence Cassez») repite el tema de D20261206-T001, ya programado en YouTube para el 06-12-2026; el del 13-01 (divorcio) se cruza con D20261223-T001 (compensación en el divorcio). Decisión del responsable: sustituir o reenfocar.

### 23-12-2026 (madrugada)
- Re-verificación tras los commits de operación diaria: estado 76/76 sin cambios (59 Reels, 17 carruseles; 04-01 en 64.0 s), `copys_fase2.py` 270 copys sin fallas y `pytest -m "not vivo"` 480 en verde, 1 omitida (en contenedor nuevo se instalaron `fpdf2`, `num2words` y `soundfile`, ya declarados en los requirements). Sin piezas nuevas: no quedan pendientes de las prioridades 1 y 2.

### 23-12-2026 (tarde)
- Re-verificación: estado 76/76 sin cambios (59 Reels, 17 carruseles; 04-01 en 64.0 s), `copys_fase2.py` 270 copys sin fallas y `pytest -m "not vivo"` 480 en verde, 1 omitida (contenedor nuevo: requirements reinstalados). Sin piezas nuevas: no quedan pendientes de las prioridades 1 y 2.

### 23-12-2026 (noche)
- Re-verificación: estado 76/76 sin cambios (59 Reels, 17 carruseles; 04-01 en 64.0 s), `copys_fase2.py` 270 copys sin fallas y `pytest -m "not vivo"` 480 en verde, 1 omitida (contenedor nuevo: `fpdf2`, `num2words`, `soundfile` e `imagehash` instalados aparte). Sin piezas nuevas: no quedan pendientes de las prioridades 1 y 2.

### 24-12-2026 (madrugada)
- Re-verificación: estado 76/76 sin cambios (59 Reels, 17 carruseles; 04-01 en 64.0 s), `copys_fase2.py` 270 copys sin fallas y `pytest -m "not vivo"` 480 en verde, 1 omitida. Vigilancia de reformas del 23-12: 208 normas revisadas, ninguna retenida nueva (no afecta citas de las piezas). Sin piezas nuevas: no quedan pendientes de las prioridades 1 y 2.

### 24-12-2026 (tarde)
- Re-verificación: estado 76/76 sin cambios (59 Reels, 17 carruseles; 04-01 en 64.0 s), `copys_fase2.py` 270 copys sin fallas y `pytest -m "not vivo"` 480 en verde, 1 omitida (contenedor nuevo: requirements e `imagehash` reinstalados; el repo estaba en HEAD separado y se pasó a `main`). Los commits de operación diaria del 24-12 (T184-TT del formato anterior, documental D20261230-T001) no tocan piezas de la fase 2. Sin piezas nuevas: no quedan pendientes de las prioridades 1 y 2.

### 24-12-2026 (noche)
- Re-verificación: estado 76/76 sin cambios (59 Reels, 17 carruseles; 04-01 en 64.0 s), `copys_fase2.py` 270 copys sin fallas y `pytest -m "not vivo"` 480 en verde, 1 omitida. Vigilancia de reformas del 24-12: 206 normas revisadas, ninguna retenida nueva. Sin piezas nuevas: no quedan pendientes de las prioridades 1 y 2.

### 25-12-2026 (madrugada)
- Re-verificación: estado 76/76 sin cambios (59 Reels, 17 carruseles; 04-01 en 64.0 s), `copys_fase2.py` 270 copys sin fallas y `pytest -m "not vivo"` 480 en verde, 1 omitida (contenedor nuevo: requirements, `fpdf2`, `num2words`, `soundfile` e `imagehash` reinstalados; el repo estaba en HEAD separado y se pasó a `main`). Los commits de operación diaria del 25-12 (T184-TT del formato anterior, TikTok) no tocan piezas de la fase 2. Sin piezas nuevas: no quedan pendientes de las prioridades 1 y 2.

## Avance 25-12-2026 (ejecución programada, tarde)
- **Aprobación: 76/76** (59 Reels y 17 carruseles) con aprobación delegada registrada (veto de 72 h, hasta el 28/29-12). Control final por pieza (`sistema/control_fase2.py`): cuadros muestreados cada 2 s sin vacíos ni congelados (hojas en `pilotos/salida2/control_f2/`, revisadas por muestreo), narración con Whisper WER ≤ 2.8 % (por escena cuando el corte de ventana de 28 s perdía una frase: 01-08 y 02-10), portada, copy en verde y cita literal del carrusel. Reels de 62.0 a 89.3 s.
- **Respaldo:** esta sesión no puede crear releases ni subir binarios (el proxy solo acepta JSON); nuevo flujo `fase2.yml` (matriz de 8 trabajos en Actions) renderiza, controla y sube MP4, portada y tarjetas al release `fase2-2027`. 01-17 falló una vez por tiempo de espera y se repitió.
- **Calendario:** 48 lugares sustituidos (22-01 Reel al 28-02; 38 dentro de `PUBLICAR_HASTA` 20-02); la pieza anterior queda en `respaldo_formato_anterior`. **28 en `fase2_en_espera`** (todo del 01 al 21-01 y la imagen del 22-01): Facebook ya tiene programada la pieza anterior; la cancelación requiere la confirmación del responsable (aviso enviado). Programadas por red: 0 hasta que termine el veto (el publicador las programa después).
- Publicador: copy y título de la fase 2, miniatura del Reel con su huella, reserva con carrusel; `ciclo._en_calendario` reconoce las piezas sustituidas. `pytest -m "not vivo"`: 492 en verde.
- **TikTok:** `sistema/tiktok_entrega.py` → `sitio/tiktok/index.html` (móvil, noindex), integrado a `tiktok-programacion.yml` con publicación a gh-pages; comprobada en línea (https://alejandrorenteriasimental-lgtm.github.io/derecho-para-todos-mexico/tiktok/, 8 días).
- **Documentales:** choques resueltos y registrados: 03-01 → AR 1359/2015 (constitucional/administrativo), 13-01 → ADR 992/2014 (laboral/no discriminación). 0 de 17 documentales y 0 de 51 clips producidos en esta ejecución.
- Siguiente: con la confirmación del responsable, cancelar una por una las programadas del 01 al 21-01 y pasar las de `fase2_en_espera` a su lugar; documental del 03-01 (AR 1359/2015) y sus clips.

## Avance 25-12-2026 (ejecución programada, noche)
- **Sustitución completa del 01-01 al 28-02 (59 días):** con la cancelación confirmada por el responsable (`data/lanzamiento.json` → `aprobacion.fase2.cancelacion_confirmada`), `python sistema/fase2.py reubicar` pasó a su lugar las 28 piezas que estaban en `fase2_en_espera` (01 al 22-01) y movió a respaldo las 42 imágenes del formato anterior de los días sin carrusel (la fase 2 no lleva pieza de las 09:00 esos días). Resultado: 59 días con Reel de la fase 2, 17 con carrusel, 0 piezas del formato anterior en lugares activos, 0 en espera. Nada se borró: todo queda en `respaldo_formato_anterior`.
- **Retiro red por red (64 pendientes):** 22 imágenes y 21 Reels del formato anterior programados en Facebook y 21 en YouTube quedan con `retirar: {red: "pendiente"}`. `fase2.retirar_anteriores` (llamado por `publicador.py` al inicio y al final de cada corrida) los retira SOLO cuando la pieza nueva de esa fecha está CONFIRMADA en esa red y faltan más de 15 min para su hora: Facebook → DELETE del programado; YouTube → privado sin `publishAt`. Constancia: fase `RETIRADA` en `estado/operaciones.jsonl` e informe `retiros` en `registro/publicacion.jsonl`. `revisar_choques` ya no restituye lo anterior: agrega la red a la lista de retiro. Instagram y TikTok no tienen cola del formato anterior para enero (Instagram publica a la hora lo que está en el calendario; los borradores de TikTok salen de `dia["reel"]`, que ya es la fase 2: comprobado del 01 al 07-01).
- Esto también detiene la programación diaria de imágenes antiguas en Facebook (el 25-12 se había programado I20270131-T156 para el 22-01; queda por retirar).
- Programadas por red: 0 (el veto de 72 h vence el 28-12 ~21:10 UTC; la primera corrida posterior programa las nuevas y retira las anteriores). `pytest -m "not vivo"`: 495 en verde, 1 omitida (4 pruebas nuevas de sustitución confirmada y retiro).
- Documentales y clips: 0 de 17 y 0 de 51 en esta ejecución (choques del 03-01 y 13-01 ya resueltos). Siguiente: documental del 03-01 (AR 1359/2015) y sus clips; vigilar el 29-12 que los 64 retiros se ejecuten.

## Avance 26-12-2026 (ejecución programada, madrugada)
- Prioridades 1 y 2 sin trabajo nuevo: 76/76 aprobadas, calendario sustituido del 01-01 al 28-02 y página de TikTok en línea; la programación por red espera el fin del veto (28-12 ≈21:10 UTC) y los 64 retiros del formato anterior se ejecutan solo con la nueva confirmada en cada red.
- **Documental 03-01 producido y aprobado: D20270103-T001** «¿Puede un juez obligar al Congreso a hacer una ley? El caso de la publicidad oficial» (AR 1359/2015, Primera Sala, 15-11-2017; sustituye a Cassez). Fuentes cotejadas: sentencia íntegra (65 pp.) y textos vigentes de CPEUM (7o, 107, 134), LGCS (DOF 11-05-2018; AI 29/2023 invalidó la reforma de 2022) y Ley de Amparo (art. 5o, DOF 16-10-2025). Auditoría independiente: 0 datos falsos, 7 citas literales confirmadas, 2 errores de atribución y 7 precisiones corregidas. 696.5 s, 7 capítulos, auditoría técnica sin fallas, huellas verificadas desde el release, 26 cuadros revisados. Aprobado (delegada) versión 52ea545b0bbf18c1; veto hasta 29-12 07:43 UTC; `documental.yml` lo programa en YouTube (publishAt 03-01 12:00). Registro en `registro/documentales_decisiones.md`; banco #2 en producción.
- **Clips 04, 05 y 06-01** (14:00): 3 clips verticales elegidos a mano para que se entiendan solos (63.5, 54.7 y 54.4 s) en `documentales/D20270103-T001/clips/`, sin publicar.
- Calendario: `calendario_fase2.py` y el CSV con los temas sustituidos (03-01 → AR 1359/2015; 13-01 → ADR 992/2014). Como esta tarea produce hoy D20270103-T001, la tarea de documentales del lunes 28-12 encontrará el ID ya hecho y no lo repetirá.
- Cifras: documentales 1/17, clips 3/51 producidos (0 aprobados como pieza). Tablero: 77 de 144 aprobadas. `pytest -m "not vivo"`: 495 en verde, 1 omitida.
- **Siguiente (antes del 31-12):** integrar los clips a la fase 2 como tipo de pieza propio (`F2-AAAAMMDD-K` en `fase2.py`: portada, copys por red en `copys_fase2.json`, aprobación, respaldo en `fase2-2027` vía `fase2.yml` y entrada `clip` en `calendario_lanzamiento.json`; el publicador ya admite `dia["clip"]`). Mejorar antes el formato vertical (hoy el video 16:9 queda al centro y el texto se ve pequeño en móvil). Después: documental del 06-01 («¿Por qué 8 horas?», CPEUM 123) y sus clips.

## Avance 26-12-2026 (ejecución programada, tarde)
- Prioridades 1 y 2 sin trabajo nuevo: calendario sustituido del 01-01 al 28-02; 64 retiros del formato anterior en espera de que la pieza nueva se confirme en cada red (`retiros_en_espera`: 64 en la corrida de las 19:19 UTC); la programación por red empieza al terminar el veto (28-12 ≈21:10 UTC). Todas las corridas de hoy en verde.
- **Clips integrados como pieza propia `F2-AAAAMMDD-K`** (`fase2.py`, `control_fase2.clip`, `fase2.producir_clip`): spec por clip en `documentales/<D>/clips_f2/clip<n>.json` con las huellas del MP4/SRT del documental aprobado; `fase2.yml` los arma, controla (1080×1920, 30–75 s, cuadros, Whisper contra sus subtítulos ≤ 5 %, portada, copy) y respalda en `fase2-2027`.
- **Formato vertical v2** (`clips_documental.clip_v2`): subtítulos grandes, cuadro recortado al contenido, título fijo, silencios recortados.
- **Clips 04, 05 y 06-01 aprobados (delegada) y en el calendario** (14:00): 58.6, 54.5 y 54.1 s; WER 1.8 / 1.3 / 1.3 %. Copys por red (282 copys, 0 fallas). TikTok: la página de entrega diaria ya incluye los clips. Instagram: no aplica (>45.5 s).
- Cifras: documentales 1/17; clips 3/51 aprobados y en calendario. Piezas de la fase 2 aprobadas: 79 (59 Reels, 17 carruseles, 3 clips) + 1 documental. Programadas por red: 0 (veto). `pytest -m "not vivo"`: 500 en verde, 1 omitida (incluye 5 pruebas nuevas de clips).
- Siguiente: documental del 06-01 («¿Por qué 8 horas?», CPEUM 123; aprobarlo antes del 03-01 12:00 por el veto) y sus clips 07–09-01; el 28/29-12 verificar contra la API la programación y los retiros.

### 26-12-2026 (noche)
- Revisión de estado sin novedades: publicador en modo real y sin errores (8 corridas del día; R20270104-T129 programado en Facebook y YouTube para hoy 19:00; del 27 al 31-12 todo PROGRAMADO), 64 retiros del formato anterior en espera del fin del veto (28-12 ≈21:10 UTC), TikTok con la versión larga en bandeja hasta el 29-12, documentales del 06, 20, 23 y 27-12 PROGRAMADOS con miniatura PUESTA; 30-12 y 03-01 APROBADOS. Sin pausa de emergencia.
- `documental.yml` (producir D20270106-T001, «¿Por qué 8 horas?») en curso, lanzado a las 03:30 UTC por la tarea de documentales; su revisión y aprobación quedan a esa tarea (plazo: antes del 03-01 12:00). Esta ejecución no aprobó ni modificó piezas.
- Pendientes sin acción: R20261228-T122-TT y R20261229-T123-TT (503 transitorio de Gemini; reintento automático); 4 piezas del formato anterior en REVISION_HUMANA desde el 14-12 fuera de los lugares activos (sustituidas por la fase 2), sin aprobar.

## Avance 27-12-2026 (ejecución programada, madrugada; 26-12 noche CDMX)
- Prioridades 1 y 2 sin trabajo nuevo: calendario sustituido del 01-01 al 28-02; los 64 retiros del formato anterior siguen en espera de que la pieza nueva se confirme en cada red (`retiros_en_espera`: 64 en la corrida de las 23:57 UTC del 26-12); la programación por red empieza al terminar el veto (28-12 ≈21:10 UTC). Programadas por red (fase 2): 0.
- **Documental 06-01 producido y aprobado: D20270106-T001** «¿Por qué trabajamos 8 horas? La historia de la jornada, de 1917 a las 46 horas de 2027». Fuentes cotejadas: CPEUM de 1917 (DOF 05-02-1917) y vigente, decretos DOF 03-03-2026 (40 horas: 48/46/44/42/40) y DOF 06-09-1929, LFT vigente con el decreto DOF 01-05-2026 (horas extra 9/9/10/11/12; registro electrónico), Programa del PLM (1906) y crónicas oficiales del Constituyente (Rouaix; compilación del debate). Auditoría independiente: 0 datos falsos, 2 errores y 10 precisiones corregidos. 660.5 s, 8 capítulos, auditoría técnica sin fallas, huellas verificadas desde el release, cuadros y miniatura revisados. Aprobado (delegada) versión f92d976c9da9e89c; veto hasta 30-12 ≈03:48 UTC; `documental.yml` lo programa en YouTube (publishAt 06-01 12:00).
- **Clips 07, 08 y 09-01 aprobados (delegada) y en el calendario** (14:00): F2-20270107-K «¿Dónde dice «48 horas»?» (51.2 s, WER 0.0 %), F2-20270108-K «De 48 a 40 horas: la escalera» (52.6 s, 0.7 %), F2-20270109-K «De 1906 a 1917: las 8 horas» (62.1 s, 2.5 %); hojas de cuadros revisadas; copys por red (294 copys, 0 fallas). Instagram: no aplica (>45.5 s).
- Cifras: documentales 2/17; clips 6/51 aprobados y en calendario. Piezas de la fase 2 aprobadas: 84 de 144 (59 Reels, 17 carruseles, 6 clips, 2 documentales). `pytest -m "not vivo"`: 500 en verde, 1 omitida.
- Siguiente: documental del 10-01 («El amparo: el invento jurídico mexicano») y sus clips 11–13-01 (aprobar antes del 07-01 12:00 por el veto); el 28/29-12, verificar contra la API la programación y los retiros.

## Avance 27-12-2026 (ejecución programada, mañana UTC; madrugada CDMX)
- Prioridades 1 y 2 sin trabajo nuevo: calendario sustituido del 01-01 al 28-02; 64 retiros del formato anterior en espera de que la pieza nueva se confirme en cada red (corrida de las 07:01 UTC en verde, `retiros_en_espera`: 64); la programación por red empieza al terminar el veto (28-12 ≈21:10 UTC). Programadas por red (fase 2): 0.
- **Documental 10-01 producido y aprobado: D20270110-T001** «El amparo: ¿el invento jurídico mexicano? De Yucatán 1841 a las reformas de 2025». Fuentes: CPEUM vigente (103, 107) y original de 1917, Constitución de 1857 (101-102), Acta de Reformas de 1847 (22-25), Ley de Amparo vigente (DOF 16-10-2025), DOF 06-06-2011, resolución CI 18/2010-J de la SCJN (el expediente de Verástegui no existe en sus archivos), publicaciones de la SCJN (Narváez 2007; ficha Arizpe Narro 2006) y González Oropeza (2011). Auditoría independiente: 0 datos inventados, 10/10 citas literales, 4 errores y 20 precisiones corregidos. 699.4 s, 7 capítulos, auditoría técnica sin fallas, huellas verificadas desde el release, 29 cuadros y miniatura revisados. Aprobado (delegada) versión 9cdb425de3510499; veto hasta 30-12 ≈07:47 UTC; `documental.yml` lo programa en YouTube (publishAt 10-01 12:00).
- **Clips 11, 12 y 13-01 aprobados (delegada) y en el calendario** (14:00): F2-20270111-K «El primer amparo: un expediente perdido» (57.8 s, WER 1.7 %), F2-20270112-K «La «fórmula Otero» de 1847» (53.0 s, 0.7 %), F2-20270113-K «Destierro: el amparo que otro puede pedir por ti» (54.0 s, 2.6 %); hojas de cuadros revisadas; copys por red (306 copys, 0 fallas). Instagram: no aplica (>45.5 s).
- Cifras: documentales 3/17; clips 9/51 aprobados y en calendario. Piezas de la fase 2 aprobadas: 88 de 144 (59 Reels, 17 carruseles, 9 clips, 3 documentales). `pytest -m "not vivo"`: 500 en verde, 1 omitida.
- Siguiente: documental del 13-01 (ADR 992/2014, edad en anuncios de empleo; aprobar antes del 10-01 12:00 por el veto) y sus clips 14–16-01; el 28/29-12, verificar contra la API la programación y los retiros.

### 27-12-2026 (mañana, operación diaria)
- Sin novedades: publicador en modo real sin errores ni pausa (última corrida 11:24 UTC); del 27 al 31-12 imagen y Reel PROGRAMADOS en Facebook y Reels en YouTube; R20270104-T129 publicado en Instagram el 26-12. Fase 2 (01-01 en adelante) en espera del fin del veto (28-12 21:09 UTC); 64 retiros del formato anterior en espera.
- TikTok: versión larga EN_BANDEJA hasta el 30-12. Documentales 06, 20, 23 y 27-12 PROGRAMADOS con miniatura PUESTA; 30-12, 03-01, 06-01 y 10-01 APROBADOS (los dos últimos, por la tarea de documentales en la madrugada).
- Todos los flujos de las últimas 24 h terminaron con éxito. Sin acción: R20261228-T122-TT y R20261229-T123-TT (503 de Gemini; ya sin margen de veto, ese día va el Reel normal); 4 piezas del formato anterior en REVISION_HUMANA, sustituidas, sin aprobar. Esta ejecución no aprobó ni modificó piezas.

### 27-12-2026 (mediodía, operación diaria)
- Sin novedades: publicador en modo real sin errores ni pausa (corrida 19:29 UTC); I20270105-T130 publicada hoy en Instagram; Reel R20270107-T132 PROGRAMADO en Facebook y YouTube (hoy 19:00); del 28 al 31-12 todo PROGRAMADO. Fase 2 en espera del fin del veto (28-12 21:09 UTC); 64 retiros en espera. Vigilancia de reformas: 35 revisadas, 0 retenidas. Todos los flujos del día en verde. Esta ejecución no aprobó ni modificó piezas.

## Avance 27-12-2026 (ejecución programada, tarde)
- Prioridades 1 y 2 sin trabajo nuevo: la programación por red y los retiros del formato anterior empiezan al terminar el veto (28-12 ≈21:09 UTC). Programadas por red (fase 2): 0.
- **Documental 13-01 (ADR 992/2014) en espera:** el engrose oficial (www2.scjn.gob.mx) no es accesible desde la sesión y el flujo para descargarlo desde Actions fue bloqueado; sin la sentencia íntegra no se produce. Si no se obtiene antes del 07-01, en esa fecha va un clip o pieza aprobada o se cambia el tema (se registrará).
- **Documental 17-01 producido y aprobado: D20270117-T001** «El caso Radilla: de un retén militar en 1974 al control de convencionalidad». Fuentes íntegras: sentencia CoIDH (23-11-2009), SCJN Varios 912/2010 (14-07-2011; DOF 04-10-2011), CT 293/2011 (03-09-2013), supervisión CoIDH (24-06-2022), CPEUM y Código de Justicia Militar vigentes. Auditoría independiente: 14/14 citas literales, 6 errores y 10 precisiones corregidos. 709.3 s (la 1a. versión de 733.7 s se recortó), 7 capítulos, auditoría técnica sin fallas. Veto hasta 30-12 ≈21:07 UTC.
- **Clips 18, 19 y 20-01 aprobados (delegada) y en el calendario** (14:00): 57.5, 62.9 y 44.1 s; WER 1.3 / 1.2 / 0.0 %. Copys por red: 318, 0 fallas.
- Cifras: documentales 4/17 (06, 10 y 17-01 aprobados además del 03-01; 13-01 en espera); clips 12/51 aprobados y en calendario. Piezas de la fase 2 aprobadas: 92 de 144 (59 Reels, 17 carruseles, 12 clips, 4 documentales). `pytest -m "not vivo"`: 500 en verde, 1 omitida.
- Siguiente: fuente del 13-01; documental del 20-01 («Pensión alimenticia: lo que ha dicho la Corte», fuente por verificar) y sus clips 21–23-01; el 28/29-12, verificar contra la API la programación y los retiros.

### 27-12-2026 (noche, operación diaria)
- Sin novedades: publicador en modo real sin errores ni pausa (corrida 00:12 UTC del 28-12); del 28 al 31-12 imagen y Reel PROGRAMADOS en Facebook y Reels en YouTube; I20270105-T130 publicada en Instagram. Fase 2 (01-01 en adelante) en espera del fin del veto (28-12 21:09 UTC).
- Documental D20261230-T001 ya PROGRAMADO con miniatura PUESTA; 03, 06, 10 y 17-01 APROBADOS. TikTok: versión larga EN_BANDEJA hasta el 30-12. Todos los flujos de las últimas 24 h en verde (un `documental` en curso). Esta ejecución no aprobó ni modificó piezas.

## Avance 28-12-2026 (ejecución programada, madrugada UTC; 27-12 noche CDMX)
- Prioridades 1 y 2 sin trabajo nuevo: la programación por red y los 64 retiros del formato anterior empiezan al terminar el veto (28-12 ≈21:09 UTC). Programadas por red (fase 2): 0. Todas las corridas de Actions de las últimas horas en verde.
- **Documental 20-01 producido y aprobado: D20270120-T001** «¿Se pueden cobrar de adulta los alimentos que no te dieron de niña? Lo que resolvió la Corte» (tema del calendario «Pensión alimenticia: lo que ha dicho la Corte»; ADR 1388/2016, Primera Sala, 01-02-2017, mayoría de 3). Fuentes: engrose íntegro (leído en línea), reseña, sinopsis y versión taquigráfica oficiales de la SCJN; CPEUM 4o, CCF y LGDNNA vigentes (Registro Nacional de Obligaciones Alimentarias, DOF 08-05-2023). Auditoría independiente: 9/9 citas literales; 4 errores y 13 precisiones corregidos. En la revisión de cuadros se detectaron 3 paráfrasis con la plantilla de cita (comillas) → reproducido. 661.5 s, 7 capítulos, auditoría técnica sin fallas. Aprobado (delegada) versión 4e14b20156561d5f; veto hasta 31-12 ≈04:17 UTC; `documental.yml` lo programa en YouTube (publishAt 20-01 12:00).
- **Clips 21, 22 y 23-01 aprobados (delegada) y en el calendario** (14:00): F2-20270121-K «¿Se cobran de adulta los alimentos de la infancia?» (53.5 s, WER 1.3 %), F2-20270122-K «Alimentos atrasados: cómo se calcula la deuda» (51.1 s, 0.7 %), F2-20270123-K «Deudores alimentarios: el registro nacional» (54.9 s, 3.9 %; tres intentos: el corte metía un subtítulo previo en la referencia y Whisper segmentaba mal «del adeudo»; se quitó esa frase). Copys por red: 330, 0 fallas.
- Cifras reales: documentales 5/17 (03, 06, 10, 17 y 20-01; 13-01 en espera del engrose de ADR 992/2014, .doc en www2.scjn.gob.mx no accesible desde la sesión ni con el lector web sin aprobación); clips 15/51 aprobados y en calendario. Piezas de la fase 2 aprobadas: 96 (59 Reels, 17 carruseles, 15 clips, 5 documentales). `pytest -m "not vivo"`: 500 en verde, 1 omitida.
- Siguiente: 13-01 (si para el 07-01 no hay engrose, clip/pieza aprobada o cambio de tema del banco, registrado); documental del 24-01 («La reforma de derechos humanos de 2011», DOF 10-06-2011) y sus clips 25–27-01; el 28/29-12, verificar contra la API la programación y los retiros.

## Avance 28-12-2026 (ejecución programada, mañana UTC; madrugada CDMX)
- Prioridades 1 y 2 sin trabajo nuevo: la programación por red y los retiros del formato anterior empiezan al terminar el veto (28-12 ≈21:09 UTC). Programadas por red (fase 2): 0 en las cuatro redes. Todas las corridas de Actions de la mañana en verde.
- 13-01 (ADR 992/2014) sigue en espera: el PDF firmado hallado resultó ser otro asunto (ADR 405/2014) y la ficha oficial no se pudo abrir (permiso del lector web sin respuesta). Decisión a más tardar el 07-01.
- **Documental 24-01 producido y aprobado: D20270124-T001** «10 de junio de 2011: la reforma de derechos humanos que reescribió la Constitución». Enfoque en el texto (antes/decreto/hoy) para no repetir Radilla: art. 1o., art. 33 (expulsión «sin necesidad de juicio previo» de 1917 a 2011 → «previa audiencia»), art. 11 (asilo; reformado en 2016), art. 29 (derechos no suspendibles; decreto de 1942) y CNDH (arts. 97, 102-B, 105). Fuentes: decreto DOF 10-06-2011, CPEUM original y vigente, historial oficial de reformas y 6 decretos previos (diputados.gob.mx), LGV, ley de refugiados y asilo, índice de leyes vigentes, índice del DOF 02-06-1942. Auditoría independiente: 48/48 citas literales; 3 errores y 20 precisiones corregidos; segunda revisión sin errores. Tres versiones: 745 s (recortada), 709.5 s con una flecha ilegible en cursiva (corregida), final 709.5 s sin fallas técnicas. Aprobado (delegada) versión c9511d307f5aa35f; veto hasta 31-12 ≈08:19 UTC; `documental.yml` lo programa en YouTube (publishAt 24-01 12:00).
- **Clips 25, 26 y 27-01 aprobados (delegada) y en el calendario** (14:00): F2-20270125-K «Expulsados «sin juicio previo»: el artículo 33» (52.2 s, WER 0.7 %), F2-20270126-K «Lo que no se suspende ni en una emergencia» (61.6 s, 1.8 %), F2-20270127-K «De «todo individuo» a «todas las personas»» (51.1 s, 0.0 %). Clips 1 y 3 rehechos tras la revisión de cuadros (arranque fuera de contexto; texto cortado en el recorte vertical). Copys por red: 342, 0 fallas.
- Cifras reales (estado/fase2.json y estado/documentales.json): documentales 6/17 (03, 06, 10, 17, 20 y 24-01); clips 18/51 aprobados y en calendario. Piezas de la fase 2 aprobadas: 100 (59 Reels, 17 carruseles, 18 clips, 6 documentales). `pytest -m "not vivo"`: 500 en verde, 1 omitida.
- Siguiente: verificar contra la API la programación y los retiros tras el veto (28-12 ≈21:09 UTC); 13-01 (engrose o sustitución antes del 07-01); documental del 27-01 («Constitución de 1917: cómo nació») y sus clips 28–30-01.

### 28-12-2026 (madrugada, operación diaria)
- Sin novedades: publicador en modo real sin errores ni pausa (corrida 10:15 UTC); del 28 al 31-12 imagen y Reel PROGRAMADOS en Facebook y Reels en YouTube; R20270107-T132 publicado en Instagram el 27-12; sin código 368. Fase 2 (01-01 en adelante) en espera del fin del veto (28-12 21:09 UTC); 64 retiros del formato anterior en espera.
- Documentales 06, 20, 23, 27 y 30-12 PROGRAMADOS con miniatura PUESTA; 03, 06, 10, 17, 20 y 24-01 APROBADOS. TikTok: EN_BANDEJA hasta el 31-12. Todos los flujos de las últimas 24 h en verde. Sin acción: 4 piezas del formato anterior en REVISION_HUMANA, sustituidas. Esta ejecución no aprobó ni modificó piezas.

### 28-12-2026 (tarde, operación diaria)
- Sin novedades: publicador en modo real sin errores ni pausa (corrida 17:10 UTC); del 28 al 31-12 imagen y Reel PROGRAMADOS en Facebook y Reels en YouTube; I20270104-T129 publicado en Instagram el 28-12; sin código 368. Fase 2 (01-01 en adelante) en espera del fin del veto (28-12 21:09/21:38 UTC; clips hasta el 31-12); 64 retiros en espera.
- Documentales 06, 20, 23, 27 y 30-12 PROGRAMADOS con miniatura PUESTA; 03, 06, 10, 17, 20 y 24-01 APROBADOS. TikTok: EN_BANDEJA hasta el 31-12. Flujos de las últimas horas en verde. Commit de auditoría semanal (10:49) de su tarea habitual. Esta ejecución no aprobó ni modificó piezas.

## Avance 28-12-2026 (ejecución programada, tarde-noche UTC)
- **Fin del veto y programación real (prioridades 1 y 2).** Corridas manuales de `publicacion.yml` tras el veto (52391131516, 21:39 UTC, y 52395006975, 22:03 UTC), modo real. Fase 2, 01 al 25-01: Facebook 24 Reels y 7 carruseles PROGRAMADOS (confirmados por la API); YouTube 10 Reels PROGRAMADOS (01 al 10-01) y 14 con «HTTP 400: The user has exceeded the number of videos they may upload» (límite diario de subidas de YouTube; el publicador los reintenta en sus corridas diarias, antes de sus fechas). Clips: 16 en espera de su veto.
- **Retiros del formato anterior:** Facebook 14 RETIRADOS (DELETE del programado) y 22 en error transitorio «(#4) Application request limit reached» (límite de la app de Meta; se reintentan en la siguiente corrida). YouTube: en la 1a. corrida los 10 retiros fallaron porque omitir `publishAt` NO lo borra (los videos seguían programados a la misma hora que la pieza nueva). **Corregido** en `fase2.retirar_anteriores`: `publishAt: null` explícito y, si persistiera, privado→no listado→privado (nunca público; siempre termina privado), con prueba nueva. 2a. corrida: los 10 anteriores de YouTube RETIRADOS («privado sin publishAt (publishAt: null)», respuesta de la API verificada). En espera: 11 retiros (su pieza nueva aún no está confirmada en esa red). No se corrió el verificador de listados (`verificar_automatizacion.py`) para no agravar el límite de Meta; cada estado viene de la respuesta de la API registrada en `estado/operaciones.jsonl`.
- **Documental 27-01 producido y aprobado: D20270127-T001** «¿Reforma o Constitución nueva? Cómo nació la Constitución de 1917, con sus documentos». Fuentes: DOF 05-02-1917 (título, promulgación, transitorios, firmas), Constitución de 1857 (arts. 127-128), CPEUM vigente (135-136), decretos de 14-09, 19-09 y 27-10-1916 y Diario de los Debates del 04-12-1916 (INEHRM). Auditoría independiente: 6 errores y 16 precisiones corregidos; 2a. revisión 13/13 citas literales. 676.7 s, 7 capítulos, sin fallas técnicas; 1 reproducción por comillas anidadas en la escena 10. Aprobado (delegada) versión 43cb417b311c1275; veto hasta 31-12 ≈21:15 UTC.
- **Clips 28, 29 y 30-01 aprobados (delegada) y en el calendario** (14:00): F2-20270128-K (68.2 s, WER 0.0 %), F2-20270129-K (60.0 s, 1.9 %), F2-20270130-K «Artículo 136: la regla de 1857 que sigue intacta» (44.1 s, 3.3 %; cabe en Instagram). El clip de los transitorios no pasó el control dos veces (WER 5.0 y 9.5 % porque el control no equipara «décimo tercero» con «13º»; la voz era correcta) y se cambió de tramo. Copys por red: 354, 0 fallas.
- Cifras reales: documentales 7/17 (03, 06, 10, 17, 20, 24 y 27-01; 13-01 en espera del engrose de ADR 992/2014); clips 21/51. Piezas de la fase 2 aprobadas: 104 (59 Reels, 17 carruseles, 21 clips, 7 documentales). `pytest -m "not vivo"`: 501 en verde, 1 omitida.
- Siguiente: corrida de las 01:03 UTC (retiros de Facebook pendientes y subidas a YouTube restantes); comprobar listados reales por red cuando baje el límite de Meta; 13-01 (decidir antes del 07-01); documental del 31-01 y sus clips.

### 29-12-2026 (madrugada, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 03:11 UTC). Del 29 al 31-12, imagen y Reel PROGRAMADOS en Facebook y Reels en YouTube. Fase 2 (del 01-01 en adelante): Reels y carruseles PROGRAMADOS en Facebook; los clips del 04 al 06-01 esperan a que termine su veto (29-12 20:36 UTC). Quedan 11 retiros en espera.
- Instagram: el Reel del 28-12 (R20270105-T130) falló dos veces con el error intermitente 2207076 (02:04 y 03:11 UTC). Facebook y YouTube ya estaban programados. El sistema lo reintenta solo mientras la ventana siga abierta. I20270104-T129 sí se publicó en Instagram el 28-12.
- YouTube: los Shorts F2 del 11 al 25-01 no se subieron por el límite de subidas del canal (HTTP 400 y 429). La conversación de trabajo lo atendió el 28-12 por la noche (commits 330e4a6 y 6276d91, cupo de 8 Shorts en 24 h). Esta ejecución no lo tocó.
- Documentales del 06, 20, 23, 27 y 30-12 PROGRAMADOS, con miniatura PUESTA. Los del 03, 06, 10, 17, 20, 24 y 27-01 están APROBADOS. TikTok: EN_BANDEJA hasta el 31-12. Producción del formato anterior en pausa (lote 13 inactivo). Siguen 4 piezas antiguas en REVISION_HUMANA, ya sustituidas. Esta ejecución no aprobó ni modificó piezas.

## Avance 29-12-2026 (ejecución programada, madrugada UTC; 28-12 noche CDMX)
- **Comprobación contra la API (verificar-automatizacion, corrida 52440373596, solo lectura).** Facebook: 38 programadas del 29-12 al 25-01, cada una cruzada con el libro de operaciones: del 29 al 31-12, las 6 del formato anterior (como debe ser); del 01 al 25-01, 25 Reels y 7 carruseles de la fase 2; **ninguna pieza anterior en enero y ningún lugar con dos publicaciones**. Retiros en Facebook: 43/43 hechos. YouTube: 22 programados: el documental del 30-12, los Reels de la fase 2 del 01 al 10-01 y 11 Reels del formato anterior del 11 al 21-01 (un video por lugar, sin choques). Esos 11 se retiran solos en cuanto suba el Reel nuevo de su fecha; las subidas están frenadas por el límite del canal («exceeded the number of videos they may upload», ≈10 cada 24 h; la ventana se reabre ≈21:40 UTC del 29-12, con margen de 12 días antes del 11-01). Instagram: cuota 2/100; publica a la hora de cada pieza (sin programación por API). TikTok: modo bandeja; la cola ya incluye F2-20270101-R al 04-01 y el borrador del 01-01 se envía el 31-12 a las 20:41.
- **YouTube, dos ajustes con pruebas:** (1) tras el primer error de límite de subidas, el publicador no intenta más cargas en esa corrida (antes, 15 intentos fallidos por corrida); (2) cupo de 8 cargas de Shorts cada 24 h, para que el documental del 03-01 (que `documental.yml` sube a las 11:07 CDMX) no se quede sin lugar ante las tandas de Shorts. Con 8 al día, las fechas pendientes se cubren con días de margen.
- **13-01: cambio de tema registrado.** El engrose de ADR 992/2014 no se pudo leer (www2.scjn.gob.mx fuera de la red; el lector web devuelve el .doc como binario). Se intercambiaron los temas del 13-01 y del 03-02. **Documental D20270113-T001 producido y aprobado** («Adiós a las Juntas: cómo cambió la justicia laboral en México, de 1917 a hoy»), con fuentes oficiales: CPEUM de 1917 y vigente, DOF 24-02-2017, DOF 01-05-2019, LFT vigente y Programa Institucional del CFCRL 2026-2030. Auditoría independiente: 27/27 citas literales; 8 errores y 13 precisiones corregidos; 2a. revisión con 2 atribuciones menores corregidas. 691.1 s, sin fallas técnicas, 31 cuadros y miniatura revisados. Veto hasta el 01-01 ≈04:00 UTC.
- **Clips del 14, 15 y 16-01 aprobados (delegada) y en el calendario** (14:00): F2-20270114-K «Antes de demandar: la conciliación obligatoria» (58.9 s, WER 1.7 %), F2-20270115-K «De la Junta de tres a los tribunales laborales» (44.9 s, 4.0 %; cabe en Instagram), F2-20270116-K «Contratos colectivos: el voto que los puso a prueba» (64.8 s, 1.7 %). Copys por red: 366, 0 fallas.
- Cifras reales: documentales 8/17 (03, 06, 10, 13, 17, 20, 24 y 27-01); clips 24/51. Piezas de la fase 2 aprobadas: 108 (59 Reels, 17 carruseles, 24 clips, 8 documentales). Programadas por red (confirmadas por la API): Facebook 32, YouTube 10, Instagram 0 (publica a la hora), TikTok 0 (bandeja desde el 31-12). `pytest -m "not vivo"`: 503 en verde, 1 omitida.
- Aparte (formato anterior, tarea diaria): R20270105-T130 falló en Instagram a las 03:12 UTC (contenedor en ERROR).
- Siguiente: el 30-12, comprobar que subieron los Reels de YouTube del 11 al 18-01 y que se retiraron los anteriores; documental del 31-01 («Presunción de inocencia: el caso Jacinta», resolución por localizar; si no hay fuente oficial accesible, cambiar de tema) y sus clips del 01 al 03-02.

## Avance 29-12-2026 (ejecución programada, mañana UTC; madrugada CDMX)
- Prioridades 1 y 2 sin trabajo nuevo en esta ejecución: la programación y los retiros siguen como los dejó la comprobación de las 03:22 UTC (Facebook 32 programadas de la fase 2, sin choques ni piezas anteriores en enero; YouTube 10 programados y 11 retiros en espera de que el límite de subidas del canal se reabra ≈21:40 UTC; Instagram publica a la hora; TikTok en bandeja desde el 31-12). Sin re-verificaciones; todas las corridas de Actions desde entonces en verde.
- **31-01: tema ajustado y documental producido y aprobado: D20270131-T001** «Seis agentes, dos acusadas y una Corte: la presunción de inocencia en un caso real». No se encontró fuente oficial accesible sobre Jacinta Francisco Marcial (no se afirma nada sobre ella); sí sobre sus coacusadas: acta de la sesión pública de la Primera Sala del 28-04-2010 y crónica oficial de la SCJN de la **apelación penal 2/2010** (absolución por unanimidad), más CPEUM 20 y 105-III vigentes, DOF 18-06-2008 y CNPP 1o., 13 y 359. Sin nombres de las acusadas. Auditoría independiente: 10 errores y 15 precisiones corregidos; 2a. revisión: 4 menores corregidos; 23/23 citas literales. Revisión de cuadros: 2 correcciones de pantalla (flecha sin glifo; cierre encimado), reproducido. Final 709.1 s, sin fallas técnicas. Aprobado (delegada) versión d9b1bfdea127d8d7; veto hasta el 01-01 ≈08:10 UTC; `documental.yml` lo programa en YouTube (publishAt 31-01 12:00).
- **Clips 01, 02 y 03-02 aprobados (delegada) y en el calendario** (14:00): F2-20270201-K «¿Basta la palabra de quien acusa?» (60.2 s, WER 3.1 %), F2-20270202-K «70,000 pesos en tres horas: ¿creíble?» (49.3 s, 0.0 %), F2-20270203-K «Había droga, pero ¿era suya?» (52.9 s, 3.4 %). Copys por red: 378, 0 fallas.
- Cifras reales: documentales 9/17 (03, 06, 10, 13, 17, 20, 24, 27 y 31-01); clips 27/51. Piezas de la fase 2 aprobadas: 112 (59 Reels, 17 carruseles, 27 clips, 9 documentales). Programadas por red (confirmadas por la API): Facebook 32, YouTube 10, Instagram 0 (publica a la hora), TikTok 0 (bandeja desde el 31-12). `pytest -m "not vivo"`: 503 en verde, 1 omitida.
- Siguiente: 30-12, comprobar contra la API que subieron los Reels de YouTube del 11 al 18-01 y que se retiraron los anteriores; documental del 03-02 (ADR 992/2014: si no hay engrose legible, cambiar de tema del banco, registrado) y sus clips del 04 al 06-02.

### 29-12-2026 (05:41 CDMX, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 09:56 UTC); 38 publicaciones PROGRAMADAS en Facebook dentro de la ventana. Instagram: el Reel del 28-12 (R20270105-T130) quedó PUBLICADO en el reintento de las 08:08 UTC (se resolvió el 2207076).
- YouTube: 13 Shorts PROGRAMADOS y 15 (F2 del 11 al 25-01) EN_ESPERA por el cupo de 8 cargas en 24 h que se puso el 28-12; lo esperado, se reintentan solos. Quedan 11 retiros en espera.
- Documentales del 06 al 30-12 PROGRAMADOS con miniatura PUESTA; del 03 al 31-01, 9 APROBADOS. Fase 2: 103 piezas APROBADAS en `estado/fase2.json`, ninguna en revisión. TikTok: EN_BANDEJA hasta el 01-01 (el 29-12 con la versión larga).
- Sin flujos fallidos en las últimas 40 corridas. Producción del formato anterior en pausa (lote inactivo); siguen 4 piezas antiguas en REVISION_HUMANA, ya sustituidas. `pytest -m "not vivo"`: 503 en verde, 1 omitida. Esta ejecución no aprobó ni modificó piezas.

### 29-12-2026 (13:41 CDMX, operación diaria)
- Sin cambios desde las 05:41: publicador en modo real sin pausa ni código 368 (corrida 15:22 UTC), 38 PROGRAMADAS en Facebook, imagen del 29-12 (I20270110-T135) PUBLICADA en Instagram; YouTube 13 PROGRAMADOS y 15 EN_ESPERA por cupo; TikTok EN_BANDEJA hasta el 01-01. Flujos de hoy en verde; pruebas vivas 31 en verde. Nada en revisión salvo las 4 piezas antiguas ya sustituidas. Esta ejecución no aprobó ni modificó piezas.

## Avance 29-12-2026 (ejecución programada, tarde UTC)
- Prioridades 1 y 2 sin trabajo nuevo: sin re-verificaciones; los retiros de YouTube del 11 al 18-01 siguen en espera del cupo de subidas (≈21:40 UTC); comprobación contra la API el 30-12.
- **03-02: cambio de tema registrado.** El engrose de ADR 992/2014 sigue sin poder leerse; se intercambió con el 24-02 (`calendario_fase2.py` y CSV regenerados). **Documental D20270203-T001 producido y aprobado** («Trabajo infantil en México: de los 12 a los 15 años, lo que dice la ley»), con fuentes oficiales: CPEUM de 1917, DOF 21-11-1962 (OCR cotejado con la imagen), DOF 17-06-2014, CPEUM vigente, LFT de 1970 (OCR), DOF 12-06-2015 y LFT vigente, e INEGI ENTI 2025 (comunicado 100/26). Auditoría independiente: 12 errores y 19 precisiones corregidos; 2a. revisión: 2 errores menores corregidos; 12/12 citas literales. Revisión de cuadros: cierre encimado y dos saltos de línea corregidos, reproducido. Final 752.9 s, sin fallas técnicas. Aprobado (delegada) versión f3000073de46aaba; veto hasta el 01-01 ≈21:13 UTC.
- **Clips 04, 05 y 06-02 aprobados (delegada) y en el calendario** (14:00): F2-20270204-K «12, 14 y 15: la edad para trabajar» (52.2 s, WER 0.7 %), F2-20270205-K «Tengo 15: ¿cuántas horas puedo trabajar?» (42.4 s, 0.8 %), F2-20270206-K «¿Y si ayudo a mi familia?» (57.6 s, 3.8 %). Copys por red: 390, 0 fallas.
- Cifras reales: documentales 10/17 (03, 06, 10, 13, 17, 20, 24, 27 y 31-01; 03-02); clips 30/51. Piezas de la fase 2 aprobadas: 116 (59 Reels, 17 carruseles, 30 clips, 10 documentales). Programadas por red (tablero, según el libro de operaciones): Facebook 33, YouTube 10, Instagram 0 (publica a la hora), TikTok 1. `pytest -m "not vivo"`: 503 en verde, 1 omitida.
- Siguiente: 30-12, comprobar contra la API los Reels de YouTube del 11 al 18-01 y los retiros; documental del 07-02 («Matrimonio igualitario: el camino en la Corte»: registros de jurisprudencia por verificar en el Semanario; si no son accesibles, otro tema del banco) y sus clips del 08 al 10-02.

### 29-12-2026 (21:41 CDMX, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 01:31 UTC del 30-12): 40 PROGRAMADAS en Facebook; Instagram publicó la imagen (I20270110-T135) y el Reel (R20270106-T131) del 29-12. YouTube: 20 PROGRAMADOS y 11 EN_ESPERA por el cupo de 8 cargas en 24 h (lo esperado); retiros en espera bajaron de 11 a 6.
- Documental D20270103-T001 PROGRAMADO (03-01 12:00) con miniatura PUESTA; del 06-01 al 03-02, 9 APROBADOS en plazo de veto o en espera. Fase 2: 106 piezas APROBADAS en `estado/fase2.json`, ninguna en revisión. TikTok: EN_BANDEJA hasta el 01-01.
- Flujos de las últimas 40 corridas en verde. Nada nuevo en revisión salvo las 4 piezas antiguas ya sustituidas. `pytest -m "not vivo"`: 503 en verde, 1 omitida. Esta ejecución no aprobó ni modificó piezas.

## Avance 30-12-2026 (ejecución programada, madrugada UTC)
- Prioridades 1 y 2, sin acción nueva de esta ejecución. El publicador siguió solo con el cupo de YouTube: el 29-12 a las 21:47 UTC subió y confirmó los Reels de YouTube del 11 al 15-01 (privados con publishAt) y retiró 5 anteriores (privados sin publishAt). Quedan 6 retiros y los Reels del 16 al 22-01 EN_ESPERA hasta que se reabra el cupo (≈21:47 UTC del 30-12). Todas las corridas de Actions están en verde.
- **07-02: documental D20270207-T001 producido y aprobado** («Matrimonio igualitario: el camino en la Corte»). El registro de jurisprudencia no se pudo verificar porque el Semanario no es accesible desde la sesión: no se cita ninguna tesis. Se usaron fuentes oficiales: la crónica de la AI 2/2010, las actas del Pleno del 09-08-2010, del 16-08-2010 y del 26-01-2016 (AI 28/2015, Jalisco), la CPEUM vigente y los decretos del DOF de 2006 y 2011.
  - Auditoría independiente: 8 errores y 22 precisiones corregidos. 2a. revisión: 2 errores y 5 precisiones corregidos.
  - Versión final de 712.1 s, sin fallas técnicas, con 36 cuadros revisados.
  - Aprobado (delegada) en la versión e2bb5bb5108ed715. Veto hasta el 02-01 ≈03:50 UTC.
- **Clips del 08, 09 y 10-02 aprobados (delegada) y en el calendario** (14:00):
  - F2-20270208-K «¿Quién decide qué es un matrimonio?» (57.9 s, WER 0.0 %). El primer intento falló el control (WER 7.5 %) y se rehízo con otros tramos.
  - F2-20270209-K «Me casé en un estado: ¿vale en otro?» (47.1 s, 0.0 %).
  - F2-20270210-K «¿Adoptar es automático?» (60.6 s, 4.4 %).
  - Copys por red: 402, 0 fallas.
- Cifras reales:
  - Documentales: 11/17.
  - Clips: 33/51.
  - Piezas de la fase 2 aprobadas: 120 (59 Reels, 17 carruseles, 33 clips, 11 documentales).
  - Programadas por red (tablero, según el libro de operaciones): Facebook 36, YouTube 18, Instagram 0 (publica a la hora), TikTok 1.
  - `pytest -m "not vivo"`: 503 en verde, 1 omitida.
- Siguiente: el 30-12 después de ≈21:47 UTC, comprobar contra la API los Reels de YouTube del 16 al 22-01 y los 6 retiros pendientes. Después, el documental del 10-02 («Campo Algodonero», sentencia de la CoIDH del 16-11-2009) y sus clips del 11 al 13-02.

## Avance 30-12-2026 (ejecución programada, mañana UTC)
- Prioridades 1 y 2 sin trabajo nuevo en esta ejecución: los Reels de YouTube del 16 al 22-01 y los 6 retiros pendientes siguen EN_ESPERA del cupo de subidas (≈21:47 UTC); el publicador los toma solo. Sin re-verificaciones.
- **10-02: documental D20270210-T001 producido y aprobado** («Campo Algodonero: la sentencia que obligó a México»), con la sentencia oficial de la CoIDH (16-11-2009, Serie C No. 205), el Código Penal Federal vigente (art. 325) y la Ley General en Materia de Desaparición vigente (arts. 1, 5, 80 y 81). Sin detalles de la violencia ni imágenes de las víctimas; no se afirma nada sobre el cumplimiento de la sentencia (las resoluciones de supervisión no fueron accesibles).
  - Auditoría independiente: 2 errores y 11 precisiones corregidos. 2a. revisión: 2 precisiones corregidas. 13/13 citas literales.
  - Revisión de cuadros: jerarquía visual desigual entre las víctimas (escena 4) y 4 saltos de línea corregidos; reproducido. Final 742.1 s, sin fallas técnicas.
  - Aprobado (delegada) versión 47e9653fd7bbaf7b; veto 72 h; `documental.yml` lo programa en YouTube (publishAt 10-02 12:00).
- **Clips del 11, 12 y 13-02 aprobados (delegada) y en el calendario** (14:00):
  - F2-20270211-K «¿Por qué condenaron a México?» (56.3 s, WER 1.9 %).
  - F2-20270212-K «¿Hay que esperar 72 horas?» (66.2 s, 1.1 %).
  - F2-20270213-K «Reparar no es solo pagar» (52.0 s, 4.5 %).
  - Copys por red: 414, 0 fallas.
- Cifras reales:
  - Documentales: 12/17.
  - Clips: 36/51.
  - Piezas de la fase 2 aprobadas: 124 (59 Reels, 17 carruseles, 36 clips, 12 documentales).
  - Programadas por red (tablero, según el libro de operaciones): Facebook 37, YouTube 18, Instagram 0 (publica a la hora), TikTok 1.
  - `pytest -m "not vivo"`: 503 en verde, 1 omitida.
- Siguiente: el 30-12 después de ≈21:47 UTC, comprobar contra la API los Reels de YouTube del 16 al 22-01 y los 6 retiros pendientes. Después, el documental del 14-02 y sus clips del 15 al 17-02.

### 30-12-2026 (05:41 CDMX, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 09:47 UTC): Facebook con todo lo de la ventana PROGRAMADO (clips 11, 12 y 13-01 en PUBLICANDO, recién aprobados, a confirmar en la siguiente corrida); Instagram publicó el Reel del 29-12 (R20270106-T131). YouTube: PROGRAMADOS y EN_ESPERA por el cupo de 8 cargas en 24 h (lo esperado); retiros en espera: 6. Clips 14 al 26-01 esperando su plazo de veto.
- Documentales: 6 PROGRAMADOS con miniatura PUESTA (hasta el 03-01) y 11 APROBADOS (06-01 al 10-02). Fase 2: 112 piezas APROBADAS, ninguna en revisión. TikTok: EN_BANDEJA (versión larga del 30-12 y Reel del 02-01).
- Últimas 40 corridas de Actions en verde. En revisión solo las 4 piezas antiguas ya sustituidas. `pytest -m "not vivo"`: 503 en verde, 1 omitida. Esta ejecución no aprobó ni modificó piezas.

### 30-12-2026 (13:41 CDMX, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 14:40 UTC): Facebook con todo lo de la ventana PROGRAMADO (los clips del 11, 12 y 13-01 ya confirmados); YouTube 20 PROGRAMADOS y 17 EN_ESPERA por el cupo de 8 cargas en 24 h (lo esperado); retiros en espera: 6. Clips del 14 al 26-01 esperando su plazo de veto.
- Documentales: 6 PROGRAMADOS con miniatura PUESTA (hasta el 03-01) y 11 APROBADOS (06-01 al 10-02). Fase 2: ninguna pieza en revisión. TikTok: EN_BANDEJA (versión larga del 30-12 y Reel del 02-01).
- Últimas 40 corridas de Actions en verde. En revisión solo las 4 piezas antiguas ya sustituidas. `pytest -m "not vivo"`: 503 en verde, 1 omitida. Esta ejecución no aprobó ni modificó piezas.

## Avance 30-12-2026 (ejecución programada, tarde UTC)
- Prioridades 1 y 2 sin trabajo nuevo en esta ejecución: los Reels de YouTube del 16 al 22-01 y los 6 retiros pendientes esperan la reapertura del cupo de subidas (≈21:47 UTC); el publicador los toma en su siguiente corrida (01:03 UTC). Sin re-verificaciones.
- **14-02: documental D20270214-T001 producido y aprobado** («El juicio de Núremberg y por qué importa»), con el volumen oficial del tribunal (1947: Acuerdo de Londres, Estatuto, acusación, sentencia, penas y voto disidente), la nota de la ONU sobre la resolución 95 (I), la ficha de México del Estatuto de Roma, la CPEUM vigente (arts. 14 y 21), el DOF del 20-06-2005 y el CPF vigente (art. 149 Bis). Citas del tribunal traducidas y rotuladas como tales.
  - Auditoría independiente: 4 errores y 14 precisiones corregidos. 2a. revisión: 1 error y 6 precisiones corregidos.
  - Revisión de cuadros: 9 pantallas con saltos de línea feos o comillas dobles y luego 1 palabra huérfana; reproducido dos veces. Final 741.6 s, sin fallas técnicas.
  - Aprobado (delegada) versión 89156d0ce7511494; veto 72 h; `documental.yml` lo programa en YouTube (publishAt 14-02 12:00).
- **Clips del 15, 16 y 17-02 aprobados (delegada) y en el calendario** (14:00):
  - F2-20270215-K «¿Solo obedecía órdenes?» (56.8 s, WER 0.7 %).
  - F2-20270216-K «Un juicio con reglas, incluso para ellos» (48.2 s, 0.8 %).
  - F2-20270217-K «¿Castigar con reglas posteriores?» (55.5 s, 2.1 %).
  - Copys por red: 426, 0 fallas.
- Cifras reales:
  - Documentales: 13/17.
  - Clips: 39/51.
  - Piezas de la fase 2 aprobadas: 128 (59 Reels, 17 carruseles, 39 clips, 13 documentales).
  - Programadas por red (tablero, según el libro de operaciones): Facebook 43, YouTube 18, Instagram 0 (publica a la hora), TikTok 2.
  - `pytest -m "not vivo"`: 503 en verde, 1 omitida.
- Siguiente: comprobar contra la API los Reels de YouTube del 16 al 22-01 y los 6 retiros después de la corrida de las 01:03 UTC. Después, el documental del 17-02 («La Suprema Corte: cómo funciona hoy», CPEUM 94-107 y LOPJF vigentes) y sus clips del 18 al 20-02.

### 30-12-2026 (21:41 CDMX, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 01:16 UTC del 31-12): Facebook con todo lo de la ventana PROGRAMADO (48) y F2-20270127-R en PUBLICANDO (recién entrado en la ventana de 28 días, a confirmar en la siguiente corrida); Instagram publicó la imagen y el Reel del 30-12; YouTube 26 PROGRAMADOS y 14 EN_ESPERA por el cupo de 8 cargas en 24 h (lo esperado); retiros en espera: 5.
- Documentales: 7 PROGRAMADOS con miniatura PUESTA (hasta el 06-01) y 11 APROBADOS (10-01 al 14-02); D20270217-T001 en producción (corrida en curso de otra sesión). Fase 2: 88 piezas del tablero aprobadas, ninguna en revisión. TikTok: EN_BANDEJA (versión larga del 30-12 y Reels del 01 y 02-01).
- Últimas 39 corridas de Actions en verde (1 en curso). En revisión solo las 4 piezas antiguas ya sustituidas. `pytest -m "not vivo"`: 503 en verde, 1 omitida. Esta ejecución no aprobó ni modificó piezas.

## Avance 31-12-2026 (ejecución programada, madrugada UTC)
- Prioridades 1 y 2 sin trabajo nuevo: Facebook con toda la ventana PROGRAMADA y sin retiros pendientes; YouTube con lo del 01 al 16-01 PROGRAMADO y 5 retiros en espera (17 al 21-01) que el publicador hace solo cuando el cupo de 8 cargas en 24 h deje subir la pieza nueva de cada fecha (faltan ≥17 días; sin riesgo de choque). Sin re-verificaciones.
- **17-02: documental D20270217-T001 producido y aprobado** («La Suprema Corte: cómo funciona hoy»), con la CPEUM vigente (arts. 94-107), la LOPJF vigente, los decretos DOF de 1994, 2019, 2021, 15-09-2024, 31-10-2024 y 02-06-2026, y la página oficial de la SCJN. Explica las reglas sin evaluar la reforma.
  - Auditoría independiente: 11 errores y 18 precisiones corregidos; 2a. revisión: 2 errores y 6 precisiones; revisión de recortes: 1 error y 3 precisiones. 7/7 citas literales.
  - 1a. producción de 13.7 min → guion recortado; revisión de cuadros: cierre con salto feo → reproducido. Final 757.8 s (12.6 min), sin fallas técnicas.
  - Aprobado (delegada) versión 034c3fbf9835edad; veto 72 h; `documental.yml` lo programa en YouTube (publishAt 17-02 12:00).
  - Pendiente antes del 17-02: confirmar que la LOPJF no se haya reformado para regular las secciones de la Corte.
- **Clips del 18, 19 y 20-02 aprobados (delegada) y en el calendario** (14:00):
  - F2-20270218-K «¿Quién propone a quién votamos?» (57.0 s, WER 4.5 %).
  - F2-20270219-K «De 8 a 6 votos para tumbar una ley» (57.1 s, 0.0 %).
  - F2-20270220-K «¿Un amparo tumba una ley para todos?» (47.4 s, 0.0 %).
  - Copys por red: 438, 0 fallas.
- Cifras reales:
  - Documentales: 14/17.
  - Clips: 42/51.
  - Piezas de la fase 2 aprobadas: 132 (59 Reels, 17 carruseles, 42 clips, 14 documentales).
  - Programadas por red (tablero, según el libro de operaciones): Facebook 43, YouTube 25, Instagram 0 (publica a la hora), TikTok 2.
  - `pytest -m "not vivo"`: 503 en verde, 1 omitida.
- Siguiente: el documental del 21-02 («La bandera y los símbolos patrios», Ley sobre el Escudo, la Bandera y el Himno Nacionales) y sus clips del 22 al 24-02.

## Avance 31-12-2026 (ejecución programada, mañana UTC)
- Prioridades 1 y 2 sin trabajo nuevo: el publicador (corrida 07:52 UTC, en verde) sigue programando Facebook dentro de su ventana de 28 días; YouTube con 5 retiros en espera (17 al 21-01) que hace solo cuando el cupo de subidas deje entrar la pieza nueva de cada fecha. Sin re-verificaciones.
- **21-02: documental D20270221-T001 producido y aprobado** («¿Se puede ofender a la bandera? Lo que dice la ley sobre los símbolos patrios»). Fuentes: la LEBHN vigente (DOF 08-02-1984, en vigor el 24-02-1984; última reforma DOF 21-07-2025), la CPEUM vigente (arts. 6o., 7o., 73, 94, 116 y 130), el CPF vigente (arts. 191 y 192) y la crónica oficial de la SCJN del AR 2676/2003 (sesión del 5-10-2005, 3 votos contra 2). No se nombra a las personas involucradas.
  - Auditoría independiente: 7 errores y 12 precisiones corregidos. 2a. revisión: 1 respaldo faltante y 4 precisiones. 8/8 citas literales.
  - Revisión de cuadros: el rótulo «ART. 1O.» se leía «artículo 10» y había 4 saltos de línea feos; reproducido. Final 721.5 s (12.0 min), sin fallas técnicas.
  - Aprobado (delegada) versión 325f2ef6cbe698cf; veto 72 h; `documental.yml` lo programa en YouTube (publishAt 21-02 12:00).
- **Clips del 22, 23 y 24-02 aprobados (delegada) y en el calendario** (14:00):
  - F2-20270222-K «¿Quién decide cómo son los símbolos patrios?» (52.0 s, WER 0.7 %; 2a. versión: la 1a., sobre el delito de ultraje, falló el control de WER con 6.3 % porque el control transcribió números de otro modo; la voz era correcta).
  - F2-20270223-K «Así describe la ley la bandera y el escudo» (59.6 s, 2.3 %).
  - F2-20270224-K «¿Se puede remezclar el Himno Nacional?» (51.4 s, 0.8 %).
  - Copys por red: 450, 0 fallas.
- Cifras reales:
  - Documentales: 15/17.
  - Clips: 45/51.
  - Piezas de la fase 2 aprobadas: 136 (59 Reels, 17 carruseles, 45 clips, 15 documentales).
  - Programadas por red (tablero, según el libro de operaciones): Facebook 44, YouTube 25, Instagram 0 (publica a la hora), TikTok 2.
  - `pytest -m "not vivo"`: 503 en verde, 1 omitida.
- Siguiente: el documental del 24-02 («Menores de 35 años»: la edad en los anuncios de empleo, ADR 992/2014; cotejo con el engrose pendiente) y sus clips del 25 al 27-02.

### 31-12-2026 (05:41 CDMX, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 09:47 UTC): Facebook 52 PROGRAMADOS y los clips F2-20270125/26/27-K en PUBLICANDO (recién entrados en la ventana de 28 días; F2-20270127-R ya quedó PROGRAMADO, como los clips del 18 al 23-01); Instagram publicó la pieza del día; YouTube 26 PROGRAMADOS y 20 EN_ESPERA por el cupo de 8 cargas en 24 h (lo esperado); retiros en espera: 5. TikTok: EN_BANDEJA (Reels del 31-12 y del 03-01).
- Documentales: 7 PROGRAMADOS y 13 APROBADOS (hasta el 21-02). Fase 2: 121 piezas aprobadas, ninguna en revisión. La corrida fallida de `documental` de las 03:26 UTC (paso «Guardar estado») quedó superada por la de las 04:09 UTC; el resto de las corridas recientes, en verde.
- En revisión solo las 4 piezas antiguas ya sustituidas. `pytest -m "not vivo"`: 503 en verde, 1 omitida. Esta ejecución no aprobó ni modificó piezas.

### 31-12-2026 (13:41 CDMX, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 14:51 UTC): Facebook 54 PROGRAMADOS; Instagram publicó el Reel del 30-12; YouTube 26 PROGRAMADOS y 20 EN_ESPERA por el cupo de 8 cargas en 24 h (lo esperado); retiros en espera: 5. TikTok: EN_BANDEJA (Reels del 31-12 y del 03-01).
- Documentales: 7 PROGRAMADOS y 13 APROBADOS. Fase 2: 121 piezas aprobadas, ninguna en revisión. Corridas recientes de Actions en verde (la falla de `documental` de las 03:26 UTC ya estaba superada).
- En revisión solo las 4 piezas antiguas ya sustituidas. `pytest -m "not vivo"`: 503 en verde, 1 omitida. Esta ejecución no aprobó ni modificó piezas.

## Avance 31-12-2026 (ejecución programada, tarde UTC)
- Prioridades 1 y 2 sin trabajo nuevo (sin re-verificaciones): el publicador sigue programando dentro de sus ventanas; retiros de YouTube en espera por el cupo de subidas, como en la ejecución anterior.
- **24-02 (ADR 992/2014) sigue sin engrose:** www2.scjn.gob.mx fuera de la red y bj.scjn.gob.mx con bloqueo Incapsula (probado hoy). Plazo para decidir: 21-02.
- **28-02: documental D20270228-T001 producido y aprobado** («Mitos legales: lo que crees que es ley (y no lo es)»): cinco mitos verificados con la LFT, la Ley Monetaria, la CPEUM (vigente, texto de 1917 y decreto DOF 09-12-2005), el CPF y la LGMDFP vigentes.
  - Auditoría independiente: 3 errores y 28 precisiones; 2a. revisión: 0 errores y 9 precisiones, atendidas.
  - Revisión de cuadros: cierre con 5 líneas encimado → 4 líneas; reproducido. Final 611.4 s (10.2 min), sin fallas técnicas.
  - Aprobado (delegada) versión 2b499b1ab5314436; veto 72 h; `documental.yml` lo programa en YouTube (publishAt 28-02 12:00).
- **Clips del 25, 26 y 27-02 aprobados (delegada) y en el calendario** (14:00; avance del documental):
  - F2-20270225-K «¿Hay que esperar 72 horas para reportar una desaparición?» (59.8 s, WER 0.6 %).
  - F2-20270226-K «¿Te pueden rechazar mil monedas de un peso?» (66.6 s, 1.0 %).
  - F2-20270227-K «¿La Constitución aún permite la pena de muerte?» (53.6 s, 1.4 %).
  - Copys por red: 462, 0 fallas. Nota: el campo interno «fundamento» de estos clips en `estado/fase2.json` hereda «ADR 992/2014» de la fila del calendario; no se publica.
- Cifras reales:
  - Documentales: 16/17 (falta el del 24-02).
  - Clips: 48/51 (faltan los 3 del 24-02, que además chocarían con los del 25 al 27-02: si se produce, irán en otras fechas).
  - Piezas de la fase 2 aprobadas: 140 (59 Reels, 17 carruseles, 48 clips, 16 documentales).
  - Programadas por red (tablero, según el libro de operaciones): Facebook 44, YouTube 25, Instagram 0 (publica a la hora), TikTok 3.
  - `pytest -m "not vivo"`: 503 en verde, 1 omitida.
- Siguiente: el 24-02 (ADR 992/2014) si aparece una vía al engrose; si no, a más tardar el 21-02 se pone otro tema del banco o una pieza aprobada, y se registra.

### 31-12-2026 (21:13 CDMX, víspera del arranque)
- Arranque del 01-01 listo en todas las redes, con la misma pieza nueva (corrida del publicador de las 01:35 UTC del 01-01): F2-20270101-R PROGRAMADO en Facebook y YouTube; F2-20270101-C PROGRAMADO en Facebook; Instagram publica a la hora; TikTok con F2-20270101-R en la bandeja (y del 02 al 07-01 también piezas nuevas).
- Instagram: el Reel del 31-12 (R20270109-T134, formato anterior) falló a las 01:00 UTC con el error intermitente 2207076; el publicador lo reintenta solo mientras la ventana siga abierta (como el 28-12).
- Corridas recientes de Actions en verde. Sin cambios de código ni de piezas; cifras sin cambio (documentales 16/17, clips 48/51; 140 piezas de la fase 2 aprobadas). Pendiente: el 24-02 (ADR 992/2014), a decidir a más tardar el 21-02.

### 31-12-2026 (21:41 CDMX, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 01:35 UTC del 01-01): Facebook 54 PROGRAMADOS y 1 PUBLICANDO (recién entrado en la ventana); YouTube 33 PROGRAMADOS y 14 EN_ESPERA por el cupo de 8 cargas en 24 h (lo esperado). Arranque del 01-01 (F2-20270101-C 09:00 y F2-20270101-R 19:00) sigue PROGRAMADO en Facebook y YouTube.
- Instagram: el Reel del 31-12 (R20270109-T134) sigue con el error intermitente 2207076; dentro de la ventana de 12 h el publicador lo reintenta solo (el 28-12 se resolvió así).
- Documentales: 7 PROGRAMADOS y 14 APROBADOS. TikTok: EN_BANDEJA (Reels del 31-12, 02 y 03-01). En revisión solo las 4 piezas antiguas ya sustituidas.
- Últimas 25 corridas de Actions en verde. `pytest -m "not vivo"`: 503 en verde, 1 omitida. Esta ejecución no aprobó ni modificó piezas.

### 01-01-2027 (01:13 CDMX, día de arranque)
- **Salvaguarda nueva en el publicador (regla del 25-12):** el Reel del 31-12 en Instagram (R20270109-T134, formato anterior) siguió fallando (contenedor en ERROR a las 01:37 UTC) y su ventana de 12 h lo reintentaría ya en el 01-01 (CDMX). Desde ahora, ninguna pieza anterior al 01-01 se publica en Instagram una vez que en CDMX es 01-01 o después (`OMITIDA_INICIO_FASE2`). Así Instagram no mezcla formatos el día del arranque; esa pieza queda solo en respaldo (ya salió en Facebook y YouTube el 31-12).
- Arranque del 01-01 sin cambios: F2-20270101-C (09:00) y F2-20270101-R (19:00) programados en Facebook y YouTube; Instagram los publica a la hora; TikTok con F2-20270101-R en la bandeja.
- Corridas recientes de Actions en verde (la última del publicador, 01:35 UTC). Cifras del tablero (libro de operaciones): Facebook 44, YouTube 30, Instagram 0 (publica a la hora), TikTok 3. Documentales 16/17, clips 48/51.
- `pytest -m "not vivo"`: 504 en verde, 1 omitida (prueba nueva de la salvaguarda). Pendiente: el 24-02 (ADR 992/2014), a decidir a más tardar el 21-02.

### 01-01-2027 (05:41 CDMX, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 10:06 UTC): Facebook 58 PROGRAMADOS; YouTube 33 PROGRAMADOS y 17 EN_ESPERA por el cupo de 8 cargas en 24 h (lo esperado). Arranque del día: F2-20270101-C (09:00) y F2-20270101-R (19:00) PROGRAMADOS en Facebook (y el Reel en YouTube); Instagram los publica a la hora. R20270109-T134 quedó `OMITIDA_INICIO_FASE2` en Instagram, como prevé la salvaguarda.
- TikTok: EN_BANDEJA (F2-20270101-R, 03 y 04-01). Documentales: 7 PROGRAMADOS y 14 APROBADOS. En revisión solo las 4 piezas antiguas ya sustituidas.
- Últimas 25 corridas de Actions en verde; sin commits ajenos a las sesiones autorizadas. `pytest -m "not vivo"`: 504 en verde, 1 omitida. Esta ejecución no aprobó ni modificó piezas. Pendiente: el 24-02 (ADR 992/2014), a decidir a más tardar el 21-02.

### 01-01-2027 (13:41 CDMX, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 15:18 UTC): Facebook 58 PROGRAMADOS; YouTube 33 PROGRAMADOS y 17 EN_ESPERA por el cupo de 8 cargas en 24 h (lo esperado). F2-20270101-C quedó PUBLICADO en Instagram a las 09:00; F2-20270101-R (19:00) sigue PROGRAMADO.
- TikTok: EN_BANDEJA (F2-20270101-R, 03 y 04-01). Fase 2: 124 piezas APROBADAS. Documentales: 7 PROGRAMADOS y 14 APROBADOS. En revisión solo las 4 piezas antiguas ya sustituidas. Redacción en pausa (lote piloto inactivo), como se esperaba.
- Últimas 15 corridas de Actions en verde; 30 min usados en enero. Sin commits ajenos a las sesiones autorizadas. `pytest -m "not vivo"`: 504 en verde, 1 omitida. Tesis 2026355 sigue SIN_ACCESO (403 del SJF), solo citada en investigación, no en piezas. Esta ejecución no aprobó ni modificó piezas. Pendiente: el 24-02 (ADR 992/2014), a decidir a más tardar el 21-02.

### 01-01-2027 (14:13 CDMX, ejecución programada)
- Sin trabajo nuevo en las prioridades 1 a 3 (sin re-verificaciones): desde la revisión de las 13:41 CDMX solo corrió `ciclo-produccion` (17:26 UTC, en verde); la próxima corrida del publicador atiende F2-20270101-R (19:00).
- Cifras sin cambio: documentales 16/17, clips 48/51. `pytest -m "not vivo"`: 504 en verde, 1 omitida. Esta ejecución no aprobó ni modificó piezas. Pendiente: el 24-02 (ADR 992/2014), a decidir a más tardar el 21-02.

### 01-01-2027 (21:13 CDMX, ejecución programada)
- **Hallazgo: Instagram no recibe los videos de la fase 2.** El Reel del 01-01 (F2-20270101-R, 71.9 s) quedó `REEL_IG_EN_ESPERA` en la corrida de las 01:31 UTC del 02-01: sigue vigente la regla del 2-11 (`IG_REELS="corto"`, `IG_REEL_MAX_S="45.5"`: la API rechazaba con 2207076 los Reels de más de ~45 s). Los 107 videos de la fase 2 (Reels y clips) duran de 51 a 85 s y ninguno tiene versión corta `-IG`, así que en Instagram solo saldrían los 17 carruseles: 42 de los 59 días quedarían sin la pieza nueva. Esto choca con la regla del 25-12 (la misma pieza nueva en todas las redes); no hay mezcla de formatos porque la salvaguarda del 01-01 ya impide la pieza anterior.
- Vías: (a) el dueño cambia la variable `IG_REELS` a `1` para probar los videos completos (la sesión no puede cambiar variables ni hacer pruebas en Instagram; riesgo: fallas 2207076 repetidas); (b) versiones cortas ≤45 s solo para Instagram de cada video de la fase 2, con aprobación delegada y veto de 72 h (requiere adaptar `fase2.py` y el registro `estado/versiones_ig.json`; las primeras saldrían hacia el 06-01). Se avisó al dueño.
- Resto sin cambio: corridas de Actions en verde; F2-20270101-C PUBLICADO en Instagram; F2-20270102-R y F2-20270103-R PROGRAMADOS en Facebook y YouTube. Documentales 16/17, clips 48/51. `pytest -m "not vivo"`: 504 en verde, 1 omitida. Esta ejecución no aprobó ni modificó piezas.

### 01-01-2027 (21:41 CDMX, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 01:31 UTC del 02-01): Facebook 58 PROGRAMADOS y 1 PUBLICANDO; YouTube 40 PROGRAMADOS y 11 EN_ESPERA por el cupo de 8 cargas en 24 h (lo esperado). F2-20270101-R sigue `REEL_IG_EN_ESPERA` en Instagram (hallazgo de las 21:13, ya avisado; decisión pendiente del dueño).
- TikTok: EN_BANDEJA (01, 03 y 04-01); `tiktok-programacion` 03:32 UTC en verde. Documentales: 7 PROGRAMADOS (miniatura PUESTA; D20270103-T001 listo para el domingo) y 7 APROBADOS por delante. En revisión solo las 4 piezas antiguas ya sustituidas.
- Últimas 12 corridas de Actions en verde; sin commits ajenos a las sesiones autorizadas. `pytest -m "not vivo"`: 504 en verde, 1 omitida. Esta ejecución no aprobó ni modificó piezas.

### 02-01-2027 (01:13 CDMX, ejecución programada) — versiones cortas de Instagram
- **Resuelto el hueco de Instagram del 01-01 (opción b, sin pedir nada al dueño):** Instagram rechaza por API los Reels de más de ~45 s y los de la fase 2 duran 62–89 s. Se aplicó la misma solución que el dueño eligió el 3-11 (opción c): una versión corta SOLO para Instagram de cada Reel, con el mismo tema, las mismas fuentes y las mismas citas literales del Reel aprobado; solo se quitan escenas y se condensa la narración. Facebook, YouTube y TikTok siguen con el Reel completo.
  - Código: `sistema/fase2.py` acepta `F2-AAAAMMDD-R-IG` (especificación en `pilotos/specs_fase2_ig/`, registro en `estado/versiones_ig.json`, respaldo en el release `fase2-2027`, aprobación con `fase2.py aprobar-ig`: solo si el Reel de origen sigue APROBADO y la especificación no cambió). El publicador exige además que la pieza de origen siga aprobada, y una retención por reforma de la pieza de origen retiene su versión -IG. Control: tope de 45 s; el cotejo de narración ahora lee «911» como «nueve uno uno». `fase2.yml` guarda también `estado/versiones_ig.json`.
  - Producción (fase2.yml, 4 corridas, 0 MXN): 55 versiones cortas (05-01 al 28-02), de 34.9 a 41.8 s, WER ≤ 2.9 %, sin cuadros vacíos; hojas de contacto revisadas una por una. 5 fallaron el cotejo de narración en la 1.ª pasada (05-01, 15-01, 24-01, 08-02, 10-02); se reescribió la frase y todas pasaron en el reintento (el 08-02, en el segundo).
  - **Aprobadas (delegada, veto 72 h): 55 de 55** (05-01 al 28-02). Las primeras terminan el veto el 05-01 07:38 UTC: el Reel del 05-01 (19:00) ya puede salir en Instagram.
  - Sin versión corta: los Reels del 01 al 04-01 (ya no daba tiempo por el veto; en esas fechas Instagram tuvo solo el carrusel o nada, nunca el formato anterior). Los clips de documental (-K, 14:00) tampoco tienen versión corta todavía: en Instagram no salen; queda como siguiente trabajo (recortar tramos ≤45 s).
  - Aviso técnico: las hojas de contacto de los reintentos no se actualizan en `pilotos/salida2/control_f2/` (se revisaron descargando el MP4 respaldado).
- Prioridades 1 y 2 sin trabajo nuevo; corridas de Actions en verde (publicación 07:39 UTC). `pytest -m "not vivo"`: 515 en verde, 1 omitida. Documentales 16/17, clips 48/51 (pendiente el 24-02, a decidir a más tardar el 21-02).

### 02-01-2027 (05:41 CDMX, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 09:31 UTC): Facebook 59 PROGRAMADOS; YouTube 40 PROGRAMADOS y 11 EN_ESPERA por el cupo de 8 cargas en 24 h (lo esperado). F2-20270102-R (19:00) PROGRAMADO en Facebook y YouTube. F2-20270101-R sigue `REEL_IG_EN_ESPERA` (sin versión corta; las -IG empiezan el 05-01).
- Versiones cortas de Instagram: 69 registros APROBADOS en `estado/versiones_ig.json`; el primer veto termina el 05-01 07:38 UTC. Se envió al dueño el aviso del lote (una vez).
- TikTok: EN_BANDEJA (02 y 05-01). Documentales: 7 PROGRAMADOS y 14 APROBADOS. En revisión solo las 4 piezas antiguas ya sustituidas. Redacción en pausa (lote piloto inactivo), como se esperaba.
- Últimas 15 corridas de Actions en verde; sin commits ajenos a las sesiones autorizadas. `pytest -m "not vivo"`: 514 en verde, 1 omitida (el contenedor necesitó `fpdf2`, que no está en `requirements.txt`; los flujos lo instalan aparte). Esta ejecución no aprobó ni modificó piezas.

### 02-01-2027 (13:41 CDMX, operación diaria)
- Publicador en modo real, sin pausa ni código 368 (corrida 13:59 UTC): Facebook 59 PROGRAMADOS; YouTube 40 PROGRAMADOS y 11 EN_ESPERA por el cupo de 8 cargas en 24 h (lo esperado). F2-20270102-R (19:00) y F2-20270103-R PROGRAMADOS en Facebook y YouTube. F2-20270101-R sigue `REEL_IG_EN_ESPERA` (sin versión corta; las -IG empiezan el 05-01).
- TikTok: EN_BANDEJA (02 y 05-01). Documentales: 7 PROGRAMADOS y 14 APROBADOS. En revisión solo las 4 piezas antiguas ya sustituidas. Vigilancia de reformas (18:40 UTC): 21 revisadas, 0 retenidas nuevas. Redacción en pausa (lote piloto inactivo), como se esperaba.
- Últimas 15 corridas de Actions en verde; sin commits ajenos a las sesiones autorizadas. `pytest -m "not vivo"`: 514 en verde, 1 omitida. Esta ejecución no aprobó ni modificó piezas.

### 02-01-2027 (14:13 CDMX, ejecución programada) — versiones cortas de Instagram de los clips
- **Cerrado el hueco de Instagram en los clips de documental (14:00):** 44 de los 48 clips duran 47–69 s y la API de Instagram no acepta más de ~45 s. Se hizo una versión corta SOLO para Instagram de cada clip (`F2-AAAAMMDD-K-IG`), armada únicamente con oraciones completas del clip ya aprobado: mismo documental y mismos archivos con huella, sin narración nueva. El código rechaza cualquier tramo fuera de los del clip aprobado (`fase2.comprobar_tramos_ig`). Criterios de corte en `registro/documentales_decisiones.md`.
  - Producción (fase2.yml, 2 corridas, 0 MXN): 42 versiones de 31.5 a 43.6 s, WER ≤ 5 %, sin cuadros vacíos ni congelados; hojas de contacto revisadas. 1.ª pasada: 37 en verde, 2 con corte de red al descargar (01-22, 12-02) y 3 con cotejo fallido (28-01: Whisper se saltó una frase cortada al inicio; 18-02: un subtítulo de 4 ms del tramo anterior en la referencia; 20-02: «tribunales colegiados» transcrito como «tributos»). Se corrigieron los cortes y las 5 pasaron en el reintento.
  - **Aprobadas (delegada, veto 72 h): 42 de 42** (06-01 al 27-02); el veto termina el 05-01 ~21:00 UTC, antes del clip del 06-01 (20:00 UTC).
  - Sin versión corta: 04 y 05-01 (el veto no termina a tiempo: esos dos días Instagram no lleva el clip, nunca el formato anterior) y 15-01, 20-01, 30-01 y 05-02 (ya duran ≤ 45 s y salen completos).
- Prioridades 1 y 2 sin trabajo nuevo; corridas de Actions en verde. `pytest -m "not vivo"`: 520 en verde, 1 omitida. Documentales 16/17, clips 48/51 (pendiente el 24-02, a decidir a más tardar el 21-02).
