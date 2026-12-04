# TikTok · auditoría (App Review + Direct Post) — requisitos y cómo los cumplimos

Actualizado: 3-12-2026. Estado: **todo preparado, nada enviado**. El flujo vigente no cambia: cada noche el Reel aprobado
del día siguiente va como **borrador a la bandeja** de @aquidicelaley (`TIKTOK_MODO="bandeja"` en `data/lanzamiento.json`).

Fuentes oficiales leídas el 3-12-2026 (solo developers.tiktok.com):
- [Content Sharing Guidelines](https://developers.tiktok.com/docs/en/content-sharing-guidelines) (guía de Direct Post y UX obligatoria)
- [Content Posting API · Get started](https://developers.tiktok.com/docs/en/content-posting-api-get-started)
- [Content Posting API · Direct Post (referencia)](https://developers.tiktok.com/docs/en/content-posting-api-reference-direct-post)
- [Query Creator Info](https://developers.tiktok.com/docs/en/content-posting-api-reference-query-creator-info)
- [App Review Guidelines](https://developers.tiktok.com/docs/en/app-review-guidelines)

Las citas son textuales y breves (en inglés, como en el original). Donde la herramienta de lectura solo devolvió un
resumen, se indica «(paráfrasis)». Ninguna cita se inventó.

---

## 1. Riesgos de rechazo (leer primero)

| # | Riesgo | Qué dice TikTok | Nuestra situación | Probabilidad |
|---|---|---|---|---|
| R1 | **Herramienta de uso propio** | «Not acceptable: A utility tool to help upload contents to the account(s) you or your team manages.» · «should be intended for a wide audience, not limited to internal groups/private use.» · App Review: las apps «must not be for private or personal use» (paráfrasis de la guía) | La app publica **solo en @aquidicelaley** y solo contenido de Aquí Dice la Ley. Es exactamente el caso que TikTok pone como ejemplo de lo no aceptable. No lo disfrazamos: el formulario lo describe con honestidad. | **Alta**. Es el motivo de rechazo más probable. |
| R2 | Programación sin consentimiento en el momento de publicar | «API Clients must only start sending content materials to TikTok after the user has expressly consent to the upload.» · «The users of API Clients must have full awareness and control of what is being posted to their TikTok accounts.» | El consentimiento es **por pieza**, explícito, con vista previa, y se da antes de la hora (como cualquier programador de publicaciones). La guía no trata la programación; un revisor puede interpretar que el consentimiento debe darse justo antes de enviar. | Media |
| R3 | creator_info «al mostrar la página» | «Retrieve the latest creator info when rendering the post page» (paráfrasis) | La página estática no puede llamar a TikTok sin exponer secretos: muestra el creator_info que el sistema consultó (con fecha y hora, botón «Actualizar») y **el sistema lo vuelve a consultar justo antes de publicar**; si algo ya no cuadra, no publica y deja borrador. | Media |
| R4 | Video de demostración sin integración real | «If the app has not been approved before, demonstrate the integration in a sandbox environment on the Developer Portal» (paráfrasis) · el dominio del video debe coincidir con el sitio. | `auditoria_tiktok/demo.mp4` usa **datos simulados** (cuenta de ejemplo, nada se envía). Falta grabar el inicio de sesión real con Login Kit y una publicación real en Sandbox (ver §7). | Alta si se envía solo la demo simulada |
| R5 | Sandbox exige cuenta privada | «All user accounts using the API client to post must be set to private at the time of posting.» · «Unaudited API Clients can allow up to 5 users to post in a 24 hour window.» | @aquidicelaley es pública. Para grabar la prueba real en Sandbox hace falta una cuenta de prueba privada (o volver privada la cuenta de la marca un momento, lo que **no** recomendamos). | — (operativo) |
| R6 | Sitio en `github.io` | «The URL cannot be a landing page or login page. The site must be externally facing and fully developed.» (paráfrasis) | El sitio está completo (inicio, cómo funciona, privacidad, términos, programar, conectar). Un dominio propio daría más confianza, pero cuesta dinero (fuera del presupuesto 0). | Baja-media |
| R7 | Subida desde nuestros servidores | Guía técnica: si el contenido ya está en un servidor propio, usar PULL_FROM_URL con dominio verificado y no FILE_UPLOAD (paráfrasis) | Los videos están en *releases* de GitHub (dominio no verificable por nosotros); GitHub Actions los descarga y los sube con FILE_UPLOAD, igual que hoy con la bandeja. | Baja |
| R8 | Contacto en privacidad | La guía exige políticas «valid and visible». | La privacidad da como contacto los mensajes directos de TikTok y Facebook; **no hay correo de contacto**. Recomendado: un correo del proyecto. | Baja |

**Plan B (sin costo, si TikTok rechaza por R1):** seguir con borradores en la bandeja (funciona hoy y no requiere
auditoría). Alternativa por evaluar con autorización: un programador de terceros ya auditado con plan gratuito
(verificar condiciones y costo antes; no se ha contratado nada).

---

## 2. Requisitos de la UX de Direct Post y cómo los cumplimos

Página: `sitio/programar.html` + `sitio/programar.js` (GitHub Pages). Validación en el servidor: `sistema/tiktok.py`
(`info_post`, `publicar_directo`) y `sistema/tiktok_programar.py` (`validar`).

| Requisito (cita) | Cómo se cumple |
|---|---|
| «The upload page must display the creator's nickname» | Tarjeta de cuenta con avatar, apodo y @usuario tomados de `creator_info` (`estado/tiktok_programacion.json`). Sin creator_info vigente, el consentimiento queda deshabilitado. |
| «API Clients must stop the current publishing attempt and prompt users to try again later.» | Si `creator_info` responde `spam_risk_too_many_posts`, `spam_risk_user_banned_from_posting`, `reached_active_user_cap` u otro error, `publicar_directo` lanza `NoPublicable` **antes** de enviar nada; la pieza queda como borrador y el motivo en `registro/tiktok.jsonl` (`directo_omitido`). |
| «must check if the duration of the to-be-posted video follows the max_video_post_duration_sec» | La página mide la duración del video (metadatos) y bloquea si excede; el servidor mide el MP4 (átomo `mvhd`, `duracion_mp4`) y vuelve a comprobar con el creator_info consultado en ese momento. |
| «Users must manually select the privacy status from a dropdown and there should be no default value.» | `<option value="" disabled selected>` y solo las opciones de `privacy_level_options`. El botón no se habilita sin elegir. El servidor rechaza privacidades fuera de las opciones vigentes. |
| «Users must manually turn on these interaction settings and none should be checked by default.» | Comentarios, Dúo y Stitch sin marcar; los que la cuenta tiene apagados aparecen grises y deshabilitados con explicación; el servidor los fuerza a desactivados. |
| «Preset text, including any text in the title field or hashtags, should be allowed to be edited by the user» | El texto aprobado se precarga en un campo editable (contador de 2200). Se publica el texto consentido. |
| «Indicate whether this content promotes yourself, a brand, product or service, with this feature turned off by default.» | Interruptor apagado de inicio; al encenderlo, casillas «Tu marca» / «Contenido de marca» con los avisos «Contenido promocional» / «Colaboración pagada». Encendido sin elegir: botón deshabilitado con el texto de ayuda. Contenido de marca: no permite «Solo yo» (y viceversa). |
| «there should be a declaration asking for a user's consent before the publish button.» · «By posting, you agree to TikTok's Music Usage Confirmation» | Declaración junto al botón y en la confirmación, con enlace a la Music Usage Confirmation; con contenido de marca añade la Branded Content Policy. El servidor exige `musica_confirmada=true` (y la aceptación de la política de contenido de marca cuando aplica). |
| «API Clients should display a preview of the to-be-posted content.» | Reproductor con el MP4 aprobado exacto (asset del *release*; misma huella sha256 que se publicará). |
| «it may take a few minutes for the content to process and be visible on their profile.» | Aviso bajo el botón. El servidor consulta `/post/publish/status/fetch/` hasta `PUBLISH_COMPLETE` o `FAILED`, y la página muestra el estado de cada pieza (`registro/tiktok.jsonl`). |
| Sin marcas de agua ni promociones añadidas (paráfrasis) | Se publica el MP4 aprobado tal cual; no se superpone nada. |
| «Keep client_secret confidential» (paráfrasis) | El sitio no contiene secretos (prueba automática `test_sitio_cumple_lo_minimo_de_la_revision`). Secretos solo en GitHub Actions; tokens cifrados (Fernet) en `estado/tiktok_token.enc`. |

### Cómo viaja el consentimiento sin exponer secretos
1. `tiktok-programacion.yml` (09:23 y 17:23 CDMX) escribe `estado/tiktok_programacion.json`: piezas aprobadas de los
   próximos 7 días (versión, huella, texto, video) y, **solo con `TIKTOK_MODO=directo`**, el creator_info.
2. La página lo lee (raw.githubusercontent.com). El responsable revisa, elige y confirma.
3. La página abre un **issue prellenado** («[TikTok] Programar …») con un bloque JSON. El responsable lo envía con su
   sesión de GitHub. Nadie más puede consentir: `tiktok-consentimiento.yml` solo corre si el autor es el dueño del
   repositorio; el cuerpo se pasa por variable de entorno (sin inyección en el script).
4. `sistema/tiktok_programar.py consentir` valida contra la programación vigente (misma versión y huella, privacidad
   disponible, interacciones permitidas, reglas de contenido de marca, duración, texto) y guarda
   `estado/tiktok_consentimientos.json`. Responde en el issue y lo cierra. Revocar = issue «[TikTok] Revocar …».
5. `tiktok.yml`: a las 20:41 no manda a la bandeja lo ya consentido; a las 19:53 del día (fase «directo») consulta
   creator_info, valida y publica con `post_info`. Corte: 20:30 de la noche anterior.

---

## 3. Endpoints y campos usados (referencia oficial)

- `POST https://open.tiktokapis.com/v2/post/publish/creator_info/query/` — alcance `video.publish`; 20 solicitudes/min por token. Campos: `creator_avatar_url` (válido 2 h; por eso se guarda incrustado), `creator_username`, `creator_nickname`, `privacy_level_options`, `comment_disabled`, `duet_disabled`, `stitch_disabled`, `max_video_post_duration_sec`.
- `POST /v2/post/publish/video/init/` — alcance `video.publish`; 6 solicitudes/min. `post_info`: `privacy_level` (obligatorio), `title` (≤ 2200 runas UTF-16), `disable_duet`, `disable_stitch`, `disable_comment`, `brand_content_toggle`, `brand_organic_toggle`, `is_aigc` (lo marcamos: voz e imágenes con IA). `source_info`: `FILE_UPLOAD`, `video_size`, `chunk_size`, `total_chunk_count`. El `upload_url` vale 1 h.
- `PUT upload_url` con `Content-Range`; `POST /v2/post/publish/status/fetch/`.
- Errores relevantes: `unaudited_client_can_only_post_to_private_accounts`, `privacy_level_option_mismatch`, `scope_not_authorized`, `spam_risk_too_many_posts`, `reached_active_user_cap`.
- Sin auditoría: «All content posted by unaudited clients will be restricted to private viewing mode.»

## 4. Código (ya en `main`)

| Archivo | Qué hace |
|---|---|
| `sistema/tiktok.py` | `modo_publicacion` (por omisión «bandeja»), `consentimiento`, `consultar_creador`, `info_post` (reglas de UX en el servidor), `publicar_directo` (idempotente, marca `…-ttd`, tramos si > 64 MB, sondeo de estado), `duracion_mp4`. `ejecutar(fase=…)`: bandeja como siempre; directo solo con modo directo + consentimiento de la versión exacta; cualquier impedimento previo a la subida → borrador. Nunca bandeja y directo el mismo día. |
| `sistema/tiktok_programar.py` | `preparar` (programación + creator_info) y `consentir` (validación y registro). |
| `sistema/tiktok_conectar.py` | Informa si la autorización trae `video.publish` (aviso; no rompe la bandeja). |
| `sistema/publicador.py` | `TIKTOK_MODO` se lee de `data/lanzamiento.json`. |
| `.github/workflows/tiktok.yml` | Nueva corrida 19:53 CDMX (fase «directo»; con modo bandeja termina sin hacer nada) y entrada `fase`. |
| `.github/workflows/tiktok-programacion.yml`, `tiktok-consentimiento.yml`, `sitio.yml` | Programación, consentimientos, copia de `sitio/` a `gh-pages`. |
| `pruebas/test_tiktok_directo.py` | 20 pruebas sin red (UX en servidor, idempotencia, respaldo en bandeja, veto, consentimiento solo del dueño, sitio sin secretos). |

## 5. Alcances (scopes): qué falta

- Hoy la app (Sandbox «Publicador ADL») y la autorización de @aquidicelaley tienen `user.info.basic` y `video.upload`
  (docs/plataformas.md, 6-11-2026). **Direct Post exige `video.publish`** («Approval for the `video.publish` scope, and
  authorization from the target user for that scope», paráfrasis de Get started) y la configuración **Direct Post**
  activada en el producto Content Posting API.
- Por eso hacen falta, del responsable en el portal: agregar `video.publish` y activar Direct Post (en Sandbox para la
  prueba y en la app de producción para la auditoría).
- **Reconexión necesaria.** Un token existente no gana alcances nuevos: hay que autorizar de nuevo con
  `scope=user.info.basic,video.upload,video.publish` y correr `tiktok-conectar` (sin cambios en el flujo; ahora avisa si
  falta `video.publish`). URL (la Client key la pone el responsable; la URI debe estar registrada en la app):
  `https://www.tiktok.com/v2/auth/authorize/?client_key=<CLIENT_KEY>&scope=user.info.basic,video.upload,video.publish&response_type=code&redirect_uri=<URI_REGISTRADA>&state=adl`
- Si TikTok aprueba la app de **producción**, sus claves son distintas de las del Sandbox: actualizar
  `TIKTOK_CLIENT_KEY` y `TIKTOK_CLIENT_SECRET` y reconectar.
- Mantener `video.upload`: es el respaldo (borrador) cuando una pieza no tiene consentimiento o algo impide publicar.

## 6. Sitio (GitHub Pages)

- Fuente: `sitio/` en `main`; `sitio.yml` la copia a la rama `gh-pages` (ya creada). `docs/` no se publica.
- URL prevista: `https://alejandrorenteriasimental-lgtm.github.io/derecho-para-todos-mexico/`
  (privacidad: `privacidad.html`; términos: `terminos.html`; programar: `programar.html`; conectar: `conectar.html`).
- **Pages aún no está activo**: la API de Pages está bloqueada desde la sesión de Claude. Activarlo (1 vez, responsable):
  GitHub → Settings → Pages → Build and deployment → Source «Deploy from a branch» → Branch `gh-pages` / `(root)` → Save.
- `sitio/config.js` → `CLIENT_KEY` vacío: el botón «Continuar con TikTok» queda inactivo hasta que el responsable ponga
  la Client key (identificador público) y registre `…/conectar.html` como URI de redirección.

## 7. Video de demostración

- `auditoria_tiktok/demo.mp4` (1280×720, ~1 min 47 s, H.264): inicio → privacidad → términos → programar (demo) →
  privacidad sin valor predeterminado → interacciones → divulgación comercial → declaración → confirmación.
- **Limitación honesta:** se grabó con los mismos archivos de `gh-pages` servidos localmente bajo la URL de Pages,
  porque Pages no estaba activo y la sesión no puede abrir `github.io`. Los datos son simulados y lo dice en pantalla.
- Para la auditoría conviene: (1) activar Pages y regrabar con `demo-tiktok.yml` (Actions → demo-tiktok → Run);
  (2) añadir un segundo video, grabado por el responsable en pantalla, con el inicio de sesión real (Login Kit) y una
  publicación real en Sandbox con una cuenta de prueba **privada** (R5).

## 8. Pasos para activar el modo directo tras la aprobación (no antes)
1. Reconectar con `video.publish` (§5). 2. En `data/lanzamiento.json`, el responsable cambia `TIKTOK_MODO` a
`"directo"`. 3. Correr `tiktok-programacion` y revisar en `programar.html` que aparezcan apodo y avatar. 4. Programar
las piezas de la semana. 5. Revisar `registro/tiktok.jsonl` (`PUBLICADO` / `directo_omitido`). Revertir = volver a
`"bandeja"`.
