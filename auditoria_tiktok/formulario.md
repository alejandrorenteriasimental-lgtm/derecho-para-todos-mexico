# TikTok for Developers · text to paste into the review forms (App Review + Content Posting API / Direct Post)

Prepared on 2026-12-03. **Nothing has been submitted.** The portal is in English, so the fields are in English; the
Spanish translation follows below. Field names may differ slightly in the portal: paste each text into the closest field.
Requirements, risks and sources: `docs/tiktok_auditoria.md`.

Before submitting (owner): enable GitHub Pages (Settings → Pages → `gh-pages` / root), check that the URLs below load,
re-record `demo.mp4` against the live site (Actions → demo-tiktok → Run), add `video.publish` + Direct Post to the app,
register the redirect URI, and attach the demo video(s).

---

## ENGLISH (paste these)

**App name**
```
Aquí Dice la Ley
```

**Category**
```
Education
```

**Description** (short; the portal may cap it at about 120 characters)
```
Publishing tool of Aquí Dice la Ley, a Mexican legal-literacy outlet: review, schedule and post our original videos.
```

**Description** (long version, if the field allows it)
```
Aquí Dice la Ley is a legal-literacy outlet for the general public in Mexico: each day it publishes one short, original
educational video that answers an everyday legal question and shows the exact article of the law. This web app is the
outlet's publishing tool. The creator connects their TikTok account with Login Kit, reviews the upcoming week's videos
(preview, editable caption and destination account), chooses for each video the privacy level (no default), whether
comments, Duet and Stitch are allowed, and the commercial-content disclosure, gives explicit consent per video, and the
video is posted at its scheduled time with the Content Posting API. Nothing is posted without that per-video consent.
```

**Website URL**
```
https://alejandrorenteriasimental-lgtm.github.io/derecho-para-todos-mexico/
```

**Terms of Service URL**
```
https://alejandrorenteriasimental-lgtm.github.io/derecho-para-todos-mexico/terminos.html
```

**Privacy Policy URL**
```
https://alejandrorenteriasimental-lgtm.github.io/derecho-para-todos-mexico/privacidad.html
```

**Platform** → Web. **Redirect URI** (Login Kit → Web)
```
https://alejandrorenteriasimental-lgtm.github.io/derecho-para-todos-mexico/conectar.html
```

**Products**: Login Kit · Content Posting API (Direct Post enabled; Upload kept).

**Scopes**: `user.info.basic` · `video.publish` · `video.upload`

**Explain how each product and scope works in your app**
```
Login Kit (user.info.basic): the creator logs in with TikTok on our "Connect TikTok" page and authorizes the app. We use
the open_id, display name and avatar only to identify the connected account and to show the creator which account each
video will be posted to.

Content Posting API – Direct Post (video.publish): on the "Schedule posts" page the creator sees, for each upcoming video,
the creator nickname and avatar returned by /v2/post/publish/creator_info/query/, a preview of the exact video, and an
editable caption. They must manually pick the privacy level from privacy_level_options (no default value), manually turn
on comments / Duet / Stitch (none pre-checked; options disabled in the creator's settings are greyed out), and set the
commercial content disclosure (off by default; "Your brand" / "Branded content" with the Promotional content / Paid
partnership labels; branded content cannot be private). The declaration "By posting, you agree to TikTok's Music Usage
Confirmation" (plus the Branded Content Policy when applicable) is shown right before the button, and the creator
confirms a summary. Only videos with this explicit consent are sent. At the scheduled time our backend queries
creator_info again, stops and asks to try later if the creator cannot post, checks the privacy option and
max_video_post_duration_sec, calls /v2/post/publish/video/init/ with the chosen post_info (privacy_level, disable_comment,
disable_duet, disable_stitch, brand_content_toggle, brand_organic_toggle, is_aigc), uploads the file and polls
/v2/post/publish/status/fetch/ until PUBLISH_COMPLETE; the status is shown on the page.

Content Posting API – Upload (video.upload): fallback only. If a video has no consent or cannot be posted directly (for
example, creator_info says the creator cannot post now), it is sent as a draft to the creator's TikTok inbox so the
creator decides in the TikTok app. No content is ever posted without the creator's action or consent.

Security: client_secret and tokens never reach the website; tokens are stored only encrypted (Fernet) and the key lives
in encrypted CI secrets. We only post our own original videos; no watermarks or promotional overlays are added.
```

**Use case / Who are your users?** (answer honestly; see risk R1)
```
The app is used by the creator of the Aquí Dice la Ley outlet to publish the outlet's own original educational videos
to its TikTok account (@aquidicelaley). It does not copy content from other platforms or from other people.
```

**Estimated number of creators posting per day (24 h)**
```
1
```

**Estimated posts per creator per day**
```
1 (at most 2)
```

**Estimated daily active users of the website**
```
Fewer than 10
```

**Content type / audience**
```
Original short educational videos (Spanish) about Mexican law for a general audience in Mexico. Not legal advice.
AI-generated narration and visuals are labeled (is_aigc).
```

**Demo video(s)** (max 5, ≤ 50 MB each)
1. `auditoria_tiktok/demo.mp4` – website, Privacy Policy, Terms, Schedule posts UX (simulated data, labeled DEMO).
2. *(to record, owner)* Real Sandbox flow on the same domain: "Connect TikTok" → TikTok authorization screen →
   Schedule posts with real creator_info → consent → post completed (private, with a private sandbox test account).

**Notes to reviewer** (optional)
```
The demo video uses simulated data on the published website and is labeled DEMO. A second video shows the real Sandbox
authorization and a private test post. The website is static; TikTok API calls are made only by our backend.
```

---

## ESPAÑOL (traducción; no pegar)

**Nombre de la app:** Aquí Dice la Ley · **Categoría:** Educación

**Descripción (corta):** Herramienta de publicación de Aquí Dice la Ley, medio mexicano de divulgación jurídica: revisar,
programar y publicar nuestros videos originales.

**Descripción (larga):** Aquí Dice la Ley es un medio de divulgación jurídica para el público general de México: cada
día publica un video corto, original y educativo que responde una pregunta legal cotidiana y muestra el artículo exacto
de la ley. Esta app web es la herramienta de publicación del medio. El creador conecta su cuenta de TikTok con Login Kit,
revisa los videos de la semana (vista previa, texto editable y cuenta de destino), elige para cada video la privacidad
(sin valor predeterminado), si se permiten comentarios, dúo y stitch, y la divulgación de contenido comercial, da su
consentimiento expreso por video, y el video se publica a su hora con la Content Posting API. Nada se publica sin ese
consentimiento por video.

**URL del sitio / términos / privacidad / URI de redirección:** las mismas de arriba.

**Productos:** Login Kit · Content Posting API (Direct Post activado; se conserva Upload). **Alcances:**
`user.info.basic`, `video.publish`, `video.upload`.

**Cómo funciona cada producto y alcance:**
Login Kit (user.info.basic): el creador inicia sesión con TikTok en la página «Conectar TikTok» y autoriza la app. Usamos
open_id, nombre visible y avatar solo para identificar la cuenta y mostrarle en qué cuenta se publicará cada video.
Direct Post (video.publish): en «Programar publicaciones» el creador ve, por cada video, su apodo y avatar (creator_info),
la vista previa del video exacto y un texto editable. Debe elegir manualmente la privacidad entre privacy_level_options
(sin valor predeterminado), activar manualmente comentarios/dúo/stitch (ninguno marcado; los desactivados en su cuenta
aparecen en gris) e indicar la divulgación comercial (apagada por defecto; «Tu marca» / «Contenido de marca» con las
etiquetas Contenido promocional / Colaboración pagada; el contenido de marca no puede ser privado). Antes del botón se
muestra «Al publicar, aceptas la Music Usage Confirmation de TikTok» (y la Branded Content Policy cuando aplica), y el
creador confirma un resumen. Solo se envían los videos con ese consentimiento. A la hora programada, el sistema vuelve a
consultar creator_info, se detiene y pide intentar después si el creador no puede publicar, comprueba la privacidad y
max_video_post_duration_sec, llama a video/init con el post_info elegido, sube el archivo y consulta el estado hasta
PUBLISH_COMPLETE; el estado se muestra en la página.
Upload (video.upload): solo respaldo. Si un video no tiene consentimiento o no se puede publicar directo, se envía como
borrador a la bandeja de TikTok del creador, que decide en la app. Nada se publica sin acción o consentimiento del creador.
Seguridad: el client_secret y los tokens nunca llegan al sitio; los tokens se guardan solo cifrados (Fernet) y la llave
vive en secretos cifrados de CI. Solo publicamos nuestros videos originales, sin marcas de agua ni superposiciones.

**Caso de uso / usuarios:** la usa el creador de Aquí Dice la Ley para publicar los videos originales del medio en su
cuenta de TikTok (@aquidicelaley). No copia contenido de otras plataformas ni de otras personas.

**Creadores que publican por día:** 1 · **Publicaciones por creador al día:** 1 (máximo 2) · **Usuarios activos diarios
del sitio:** menos de 10.

**Tipo de contenido:** videos cortos originales y educativos (en español) sobre Derecho mexicano para público general.
No es asesoría legal. La narración y las imágenes generadas con IA se etiquetan (is_aigc).

**Videos de demostración:** 1) `auditoria_tiktok/demo.mp4` (datos simulados, marcado DEMO); 2) por grabar, el
responsable: flujo real en Sandbox en el mismo dominio (conectar → autorización de TikTok → programar con creator_info
real → consentimiento → publicación privada con una cuenta de prueba privada).

**Nota al revisor:** el video usa datos simulados en el sitio publicado y está marcado DEMO; un segundo video muestra la
autorización real en Sandbox y una publicación de prueba privada. El sitio es estático; solo nuestro backend llama a la
API de TikTok.
