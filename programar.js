// «Programar publicaciones»: interfaz que cumple la UX obligatoria de las Content Sharing Guidelines de TikTok (Direct Post).
// Página estática: no tiene ni pide secretos. Lee lo que el sistema (GitHub Actions) publica en el repositorio:
//   estado/tiktok_programacion.json  → piezas de la semana + creator_info (apodo, avatar, privacidad, interacciones, duración)
//   estado/tiktok_consentimientos.json → consentimientos ya registrados
//   registro/tiktok.jsonl            → estado de cada envío
// El consentimiento viaja en un issue prellenado que el responsable envía desde su sesión de GitHub; el flujo
// tiktok-consentimiento.yml lo valida (solo el dueño del repositorio) y lo registra. ?demo=1 usa datos simulados.
(function () {
  "use strict";
  var C = window.ADL_CONFIG || {};
  var Q = new URLSearchParams(location.search);
  var DEMO = Q.get("demo") === "1";
  var RAW = "https://raw.githubusercontent.com/" + C.REPO + "/" + C.RAMA + "/";
  var MUSICA = "https://www.tiktok.com/legal/page/global/music-usage-confirmation/en";
  var MARCA = "https://www.tiktok.com/legal/page/global/bc-policy/en";
  var prog = null, consent = {}, registro = {}, estado = {}, enviados = {};
  try { enviados = JSON.parse(sessionStorage.getItem(DEMO ? "adl-demo" : "adl-enviados") || "{}"); } catch (e) {}

  var T = {
    es: {
      cargando: "Cargando la programación…", errorCarga: "No se pudo leer la programación. Vuelve a intentarlo en unos minutos.",
      cuenta: "Los videos se publicarán en esta cuenta de TikTok.", consultado: "Información de la cuenta consultada a TikTok: ",
      actualizar: "Actualizar", sinCreador: "La publicación directa todavía no está activa, así que no hay información vigente de la cuenta (creator_info). Puedes revisar los videos, pero el consentimiento se habilitará cuando la cuenta esté conectada con el permiso video.publish. Motivo: ",
      vacio: "No hay videos por programar en los próximos días.", revisar: "Revisar y programar", ver: "Ver",
      larga: "versión larga para TikTok", vista: "Vista previa del video que se publicará", duracion: "Duración: ",
      duracionMax: "La cuenta admite hasta ", seg: " s", demasiadoLargo: "Este video dura más de lo que tu cuenta permite publicar: no se puede programar.",
      texto: "Texto de la publicación", editable: "Puedes editar el texto y los hashtags antes de programar.",
      privacidad: "¿Quién puede ver este video?", elegir: "Elige una opción", privOpc: { PUBLIC_TO_EVERYONE: "Todos", MUTUAL_FOLLOW_FRIENDS: "Amigos (seguidores mutuos)", FOLLOWER_OF_CREATOR: "Seguidores", SELF_ONLY: "Solo yo" },
      interacciones: "Permitir a los usuarios", comentarios: "Comentarios", duo: "Dúo", stitch: "Stitch",
      apagadoCuenta: "Desactivado en la configuración de tu cuenta de TikTok", aigc: "Se marcará como contenido generado con IA.",
      comercial: "Divulgación de contenido comercial", comercialAyuda: "Indica si este video promociona a ti, a una marca, un producto o un servicio.",
      tuMarca: "Tu marca", tuMarcaAyuda: "Te promocionas a ti o a tu propio negocio. El video se etiquetará como «Contenido promocional» (Promotional content).",
      deMarca: "Contenido de marca", deMarcaAyuda: "Promocionas a otra marca o a un tercero. El video se etiquetará como «Colaboración pagada» (Paid partnership).",
      deMarcaPrivado: "La visibilidad del contenido de marca no puede ser privada. Elige otra opción de privacidad para marcarlo.",
      privadoNoMarca: "La visibilidad del contenido de marca no puede ser privada.",
      faltaComercial: "Debes indicar si el contenido te promociona a ti, a un tercero o a ambos.",
      faltaPriv: "Elige quién puede ver el video.", faltaTexto: "El texto no puede quedar vacío ni pasar de 2200 caracteres.",
      faltaCreador: "Falta la información vigente de la cuenta de TikTok.", tarde: "Ya pasó la hora de publicación.",
      despuesCorte: "Aviso: ya pasó el corte de la noche anterior; si el borrador ya está en tu bandeja, este video no se publicará en directo.",
      declMusica: "Al publicar, aceptas la {m} de TikTok.", declAmbas: "Al publicar, aceptas la {b} y la {m} de TikTok.",
      musica: "Music Usage Confirmation", politica: "Branded Content Policy",
      programar: "Programar publicación", proceso: "Después de publicarse, TikTok puede tardar unos minutos en procesar el video antes de que aparezca en tu perfil.",
      seProgramaPara: "Se publicará el {f} a las {h} (hora del centro de México).", corte: "Programa antes de las 20:30 de la noche anterior.",
      confirmarTitulo: "Confirma la publicación", confirmar: "Confirmar y dar mi consentimiento", cancelar: "Cancelar",
      rCuenta: "Cuenta", rCuando: "Cuándo", rPriv: "Privacidad", rInter: "Interacciones", rCom: "Contenido comercial", rNinguna: "Ninguna", rNo: "No",
      programada: "Programada", pendienteConf: "Consentimiento enviado · esperando confirmación", issueAbierto: "Se abrió GitHub con tu consentimiento prellenado. Toca «Submit new issue» (Crear) para registrarlo. El sistema lo valida y responde en ese mismo issue; luego aparecerá aquí como «Programada».",
      demoOk: "Programada (demostración). En la app real, tu consentimiento queda registrado y el video se publica solo a su hora con estas opciones.",
      revocar: "Revocar consentimiento", revocado: "Se abrió GitHub para revocar el consentimiento de este video.",
      estadoEnvio: "Estado del envío: ", estados: { PUBLICADO: "Publicado en TikTok", EN_BANDEJA: "Borrador en tu bandeja de TikTok", PROGRAMADA_DIRECTO: "Listo para publicarse a su hora", ERROR: "Error (ver registro)", SIMULADO: "Simulado" },
      dia: function (f) { return new Date(f + "T12:00:00").toLocaleDateString("es-MX", { weekday: "long", day: "numeric", month: "long" }); }
    },
    en: {
      cargando: "Loading the schedule…", errorCarga: "The schedule could not be loaded. Please try again in a few minutes.",
      cuenta: "Videos will be posted to this TikTok account.", consultado: "Account information retrieved from TikTok: ",
      actualizar: "Refresh", sinCreador: "Direct posting is not active yet, so there is no current account information (creator_info). You can review the videos, but consent will be enabled once the account is connected with the video.publish permission. Reason: ",
      vacio: "There are no videos to schedule in the coming days.", revisar: "Review and schedule", ver: "View",
      larga: "long version for TikTok", vista: "Preview of the video that will be posted", duracion: "Duration: ",
      duracionMax: "The account allows up to ", seg: " s", demasiadoLargo: "This video is longer than your account is allowed to post: it cannot be scheduled.",
      texto: "Caption", editable: "You can edit the caption and hashtags before scheduling.",
      privacidad: "Who can view this video", elegir: "Select an option", privOpc: { PUBLIC_TO_EVERYONE: "Everyone", MUTUAL_FOLLOW_FRIENDS: "Friends (mutual followers)", FOLLOWER_OF_CREATOR: "Followers", SELF_ONLY: "Only me" },
      interacciones: "Allow users to", comentarios: "Comment", duo: "Duet", stitch: "Stitch",
      apagadoCuenta: "Turned off in your TikTok account settings", aigc: "It will be labeled as AI-generated content.",
      comercial: "Disclose commercial content", comercialAyuda: "Indicate whether this content promotes yourself, a brand, product or service.",
      tuMarca: "Your brand", tuMarcaAyuda: "You are promoting yourself or your own business. This video will be labeled as “Promotional content”.",
      deMarca: "Branded content", deMarcaAyuda: "You are promoting another brand or a third party. This video will be labeled as “Paid partnership”.",
      deMarcaPrivado: "Branded content visibility cannot be set to private. Choose another privacy option to mark it.",
      privadoNoMarca: "Branded content visibility cannot be set to private.",
      faltaComercial: "You need to indicate if your content promotes yourself, a third party, or both.",
      faltaPriv: "Choose who can view the video.", faltaTexto: "The caption cannot be empty or longer than 2,200 characters.",
      faltaCreador: "Current TikTok account information is missing.", tarde: "The posting time has passed.",
      despuesCorte: "Note: the previous night’s cut-off has passed; if the draft is already in your inbox, this video will not be posted directly.",
      declMusica: "By posting, you agree to TikTok’s {m}.", declAmbas: "By posting, you agree to TikTok’s {b} and {m}.",
      musica: "Music Usage Confirmation", politica: "Branded Content Policy",
      programar: "Schedule post", proceso: "After posting, it may take a few minutes for TikTok to process the video before it is visible on your profile.",
      seProgramaPara: "It will be posted on {f} at {h} (Mexico City time).", corte: "Schedule before 8:30 p.m. the night before.",
      confirmarTitulo: "Confirm the post", confirmar: "Confirm and give my consent", cancelar: "Cancel",
      rCuenta: "Account", rCuando: "When", rPriv: "Privacy", rInter: "Interactions", rCom: "Commercial content", rNinguna: "None", rNo: "No",
      programada: "Scheduled", pendienteConf: "Consent sent · awaiting confirmation", issueAbierto: "GitHub opened with your consent pre-filled. Tap “Submit new issue” (Create) to record it. The system validates it and replies in that same issue; then it will show here as “Scheduled”.",
      demoOk: "Scheduled (demo). In the real app, your consent is recorded and the video is posted automatically at its time with these options.",
      revocar: "Revoke consent", revocado: "GitHub opened to revoke the consent for this video.",
      estadoEnvio: "Upload status: ", estados: { PUBLICADO: "Posted to TikTok", EN_BANDEJA: "Draft in your TikTok inbox", PROGRAMADA_DIRECTO: "Ready to be posted on time", ERROR: "Error (see log)", SIMULADO: "Simulated" },
      dia: function (f) { return new Date(f + "T12:00:00").toLocaleDateString("en-US", { weekday: "long", day: "numeric", month: "long" }); }
    }
  };
  function L() { return T[window.ADL_IDIOMA === "en" ? "en" : "es"]; }
  function $(s, r) { return (r || document).querySelector(s); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function enlace(u, t) { return '<a href="' + u + '" target="_blank" rel="noopener">' + esc(t) + "</a>"; }

  function cargarJSON(url) { return fetch(url, { cache: "no-store" }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); }
  function cargar() {
    $("#lista").innerHTML = '<p class="nota">' + esc(L().cargando) + "</p>";
    if (DEMO) { $("#banda-demo").hidden = false; document.querySelectorAll('a[href^="programar.html?demo"]').forEach(function (a) { a.parentNode.style.display = "none"; }); }
    var base = DEMO ? cargarJSON("demo/programacion.json") : cargarJSON(RAW + "estado/tiktok_programacion.json");
    base.then(function (p) {
      prog = p;
      if (DEMO) { consent = p.consentimientos_demo || {}; return; }
      return Promise.all([
        cargarJSON(RAW + "estado/tiktok_consentimientos.json").then(function (c) { consent = c.piezas || {}; }).catch(function () {}),
        fetch(RAW + "registro/tiktok.jsonl", { cache: "no-store" }).then(function (r) { return r.ok ? r.text() : ""; }).then(function (t) {
          t.split("\n").forEach(function (l) { try { var e = JSON.parse(l); if (e.pieza) registro[e.pieza] = e; } catch (x) {} });
        }).catch(function () {})
      ]);
    }).then(pintar).catch(function () { $("#lista").innerHTML = '<div class="aviso alerta">' + esc(L().errorCarga) + "</div>"; });
  }

  function st(p) {
    if (!estado[p.pieza]) estado[p.pieza] = { titulo: p.titulo, privacidad: "", comentarios: false, duo: false, stitch: false,
      comercial: false, tuMarca: false, deMarca: false, duracion: p.duracion_s || null };
    return estado[p.pieza];
  }

  function validar(p, s) {
    var t = L(), cr = prog.creador;
    if (!cr) return t.faltaCreador;
    if (!DEMO && Date.parse(p.publica_utc) <= Date.now()) return t.tarde;
    if (cr.max_video_post_duration_sec && s.duracion && s.duracion > cr.max_video_post_duration_sec) return t.demasiadoLargo;
    if (!s.privacidad) return t.faltaPriv;
    if (s.comercial && !s.tuMarca && !s.deMarca) return t.faltaComercial;
    if (s.deMarca && s.privacidad === "SELF_ONLY") return t.privadoNoMarca;
    if (!s.titulo.trim() || s.titulo.length > 2200) return t.faltaTexto;
    return "";
  }

  function declaracion(s) {
    var t = L();
    return s.comercial && s.deMarca ? t.declAmbas.replace("{b}", enlace(MARCA, t.politica)).replace("{m}", enlace(MUSICA, t.musica))
                                    : t.declMusica.replace("{m}", enlace(MUSICA, t.musica));
  }

  function pintarCuenta() {
    var t = L(), cr = prog && prog.creador;
    var av = $("#creador-avatar"), nota = $("#creador-nota");
    $("#avisos").innerHTML = "";
    if (!cr) {
      $("#creador-apodo").textContent = "—"; $("#creador-usuario").textContent = ""; nota.textContent = "";
      $("#avisos").innerHTML = '<div class="aviso alerta">' + esc(t.sinCreador + (prog ? prog.creador_motivo || "" : "")) + "</div>";
      return;
    }
    av.src = cr.avatar || "img/perfil.png"; av.alt = cr.nickname || "";
    $("#creador-apodo").textContent = cr.nickname || "";
    $("#creador-usuario").textContent = cr.username ? "@" + cr.username : "";
    nota.innerHTML = esc(t.cuenta) + "<br>" + esc(t.consultado) + esc(new Date(cr.consultado || prog.generado).toLocaleString(window.ADL_IDIOMA === "en" ? "en-US" : "es-MX")) +
      (DEMO ? "" : ' · <a href="https://github.com/' + C.REPO + '/actions/workflows/tiktok-programacion.yml" target="_blank" rel="noopener">' + esc(t.actualizar) + "</a>");
  }

  function etiquetaEstado(p) {
    var t = L(), c = consent[p.pieza], r = registro[p.pieza];
    if (r && r.fecha === p.fecha && t.estados[r.estado]) return '<span class="etiqueta ' + (r.estado === "PUBLICADO" ? "ok" : "") + '">' + esc(t.estados[r.estado]) + "</span>";
    if (c && !c.revocado && c.version === p.version) return '<span class="etiqueta ok">✓ ' + esc(t.programada) + "</span>";
    if (enviados[p.pieza]) return '<span class="etiqueta pendiente">' + esc(DEMO ? t.programada : t.pendienteConf) + "</span>";
    return "";
  }

  function pintar() {
    if (!prog) return;
    pintarCuenta();
    var t = L(), lista = $("#lista"), abiertos = {};
    lista.querySelectorAll("details[open]").forEach(function (d) { abiertos[d.dataset.pieza] = true; });
    lista.innerHTML = "";
    if (!prog.piezas || !prog.piezas.length) { lista.innerHTML = '<p class="nota">' + esc(t.vacio) + "</p>"; return; }
    prog.piezas.forEach(function (p, i) {
      var d = document.createElement("details");
      d.className = "pieza"; d.dataset.pieza = p.pieza; d.open = !!abiertos[p.pieza];
      d.innerHTML = '<summary><span class="cuando">' + esc(t.dia(p.fecha)) + " · " + esc(p.hora) + '</span><span class="tema">' + esc(p.tema || p.pieza) +
        (p.variante === "larga" ? ' <span class="etiqueta">' + esc(t.larga) + "</span>" : "") + '</span><span class="estado">' + etiquetaEstado(p) +
        '</span><span class="abrir">' + esc(t.revisar) + " ›</span></summary>";
      d.addEventListener("toggle", function () { if (d.open && !d.querySelector(".formulario")) formulario(d, p, i); });
      lista.appendChild(d);
      if (d.open) formulario(d, p, i);
    });
  }

  function formulario(d, p, i) {
    var t = L(), s = st(p), cr = prog.creador || {}, sinCr = !prog.creador;
    var c = consent[p.pieza], yaProgramada = c && !c.revocado && c.version === p.version;
    var opciones = (cr.privacy_level_options || []).map(function (o) { return '<option value="' + esc(o) + '">' + esc(t.privOpc[o] || o) + "</option>"; }).join("");
    var f = document.createElement("div"); f.className = "formulario";
    f.innerHTML =
      '<div class="vista">' +
        '<video controls playsinline preload="metadata" aria-label="' + esc(t.vista) + '"' + (p.video_url ? ' src="' + esc(p.video_url) + '"' : "") + "></video>" +
        '<p class="nota"><span data-dur></span></p>' +
      "</div>" +
      "<div>" +
        '<p class="nota">' + esc(t.seProgramaPara.replace("{f}", t.dia(p.fecha)).replace("{h}", p.hora)) + " " + esc(t.corte) + "</p>" +
        '<div class="campo"><label for="tx' + i + '">' + esc(t.texto) + '</label><textarea id="tx' + i + '" maxlength="2200" data-k="titulo"></textarea>' +
          '<div class="contador"><span data-cuenta></span> / 2200 · ' + esc(t.editable) + "</div></div>" +
        '<div class="campo"><label for="pv' + i + '">' + esc(t.privacidad) + '</label><select id="pv' + i + '" data-k="privacidad" required>' +
          '<option value="" disabled selected>' + esc(t.elegir) + "</option>" + opciones + "</select></div>" +
        '<div class="campo"><span class="rotulo">' + esc(t.interacciones) + '</span><div class="casillas">' +
          casilla("comentarios", t.comentarios, cr.comment_disabled) + casilla("duo", t.duo, cr.duet_disabled) + casilla("stitch", t.stitch, cr.stitch_disabled) +
          '</div><p class="nota">' + esc(t.aigc) + "</p></div>" +
        '<div class="campo"><div class="interruptor"><div><span class="rotulo"><strong>' + esc(t.comercial) + '</strong></span><div class="nota">' + esc(t.comercialAyuda) +
          '</div></div><input type="checkbox" role="switch" data-k="comercial" aria-label="' + esc(t.comercial) + '"></div>' +
          '<div class="subopciones" data-sub hidden>' +
            '<label class="casilla"><input type="checkbox" data-k="tuMarca"> ' + esc(t.tuMarca) + '</label><p class="ayuda" data-ayuda="tuMarca" hidden>' + esc(t.tuMarcaAyuda) + "</p>" +
            '<label class="casilla" data-casilla="deMarca"><input type="checkbox" data-k="deMarca"> ' + esc(t.deMarca) + '</label><p class="ayuda" data-ayuda="deMarca" hidden>' + esc(t.deMarcaAyuda) + "</p>" +
            '<p class="ayuda" data-ayuda="privado" hidden>' + esc(t.deMarcaPrivado) + "</p>" +
          "</div></div>" +
        '<p class="declaracion" data-decl></p>' +
        '<div class="acciones"><span data-envolver><button type="button" class="boton oscuro" data-programar>' + esc(t.programar) + "</button></span>" +
          (yaProgramada && !DEMO ? '<button type="button" class="boton claro" data-revocar>' + esc(t.revocar) + "</button>" : "") +
          '<span class="motivo" data-motivo></span></div>' +
        '<p class="nota">' + esc(t.proceso) + "</p>" +
        '<div data-resultado></div>' +
      "</div>";
    d.appendChild(f);

    function casilla(k, texto, apagada) {
      return '<label class="casilla' + (apagada ? " apagada" : "") + '"' + (apagada ? ' title="' + esc(t.apagadoCuenta) + '"' : "") + '><input type="checkbox" data-k="' + k + '"' +
        (apagada || sinCr ? " disabled" : "") + "> " + esc(texto) + (apagada ? ' <span class="nota">(' + esc(t.apagadoCuenta) + ")</span>" : "") + "</label>";
    }

    var tx = f.querySelector("textarea"), sel = f.querySelector("select"), video = f.querySelector("video");
    tx.value = s.titulo; sel.value = s.privacidad || "";
    f.querySelectorAll("input[type=checkbox]").forEach(function (x) { x.checked = !!s[x.dataset.k]; });
    if (sinCr) { tx.disabled = true; sel.disabled = true; f.querySelectorAll("input").forEach(function (x) { x.disabled = true; }); }
    video.addEventListener("loadedmetadata", function () { if (isFinite(video.duration)) { s.duracion = video.duration; actualizar(); } });

    f.addEventListener("input", function (ev) {
      var k = ev.target.dataset.k; if (!k) return;
      s[k] = ev.target.type === "checkbox" ? ev.target.checked : ev.target.value;
      if (k === "comercial" && !s.comercial) { s.tuMarca = false; s.deMarca = false; f.querySelector('[data-k=tuMarca]').checked = false; f.querySelector('[data-k=deMarca]').checked = false; }
      actualizar();
    });
    f.addEventListener("change", function (ev) { if (ev.target.tagName === "SELECT") { s.privacidad = ev.target.value; actualizar(); } });
    f.querySelector("[data-programar]").addEventListener("click", function () { if (!validar(p, s)) confirmar(p, s, f); });
    var rv = f.querySelector("[data-revocar]");
    if (rv) rv.addEventListener("click", function () { abrirIssue(p, s, "revocar"); f.querySelector("[data-resultado]").innerHTML = '<div class="aviso info">' + esc(t.revocado) + "</div>"; });

    function actualizar() {
      var cuenta = f.querySelector("[data-cuenta]"); cuenta.textContent = s.titulo.length;
      var dur = f.querySelector("[data-dur]"), max = cr.max_video_post_duration_sec;
      dur.textContent = (s.duracion ? t.duracion + s.duracion.toFixed(1) + t.seg : "") + (max ? " · " + t.duracionMax + max + t.seg : "");
      // divulgación comercial
      f.querySelector("[data-sub]").hidden = !s.comercial;
      f.querySelector('[data-ayuda="tuMarca"]').hidden = !(s.comercial && s.tuMarca && !s.deMarca);
      f.querySelector('[data-ayuda="deMarca"]').hidden = !(s.comercial && s.deMarca);
      var priv = s.privacidad === "SELF_ONLY", cbMarca = f.querySelector("[data-k=deMarca]");
      cbMarca.disabled = priv || sinCr; f.querySelector('[data-casilla="deMarca"]').classList.toggle("apagada", priv);
      f.querySelector('[data-casilla="deMarca"]').title = priv ? t.deMarcaPrivado : "";
      f.querySelector('[data-ayuda="privado"]').hidden = !(s.comercial && priv);
      var opPriv = sel.querySelector('option[value="SELF_ONLY"]');
      if (opPriv) { opPriv.disabled = s.comercial && s.deMarca; opPriv.title = opPriv.disabled ? t.privadoNoMarca : ""; }
      f.querySelector("[data-decl]").innerHTML = declaracion(s);
      var m = validar(p, s), b = f.querySelector("[data-programar]");
      b.disabled = !!m; f.querySelector("[data-envolver]").title = m; f.querySelector("[data-motivo]").textContent = m;
      if (!m && !DEMO && Date.parse(p.limite_consentimiento_utc) <= Date.now()) f.querySelector("[data-motivo]").textContent = t.despuesCorte;
    }
    actualizar();
  }

  function datos(p, s, accion) {
    return { tipo: "adl-tiktok-consentimiento", accion: accion, pieza: p.pieza, version: p.version, sha256: p.sha256, fecha: p.fecha,
      creador_username: (prog.creador || {}).username || null, privacy_level: s.privacidad || null,
      permitir_comentarios: !!s.comentarios, permitir_duo: !!s.duo, permitir_stitch: !!s.stitch,
      divulgacion_comercial: !!s.comercial, tu_marca: !!(s.comercial && s.tuMarca), contenido_de_marca: !!(s.comercial && s.deMarca),
      is_aigc: true, musica_confirmada: accion === "programar", politica_contenido_de_marca_confirmada: !!(s.comercial && s.deMarca),
      titulo: s.titulo, idioma: window.ADL_IDIOMA, generado: new Date().toISOString() };
  }

  function abrirIssue(p, s, accion) {
    var d = datos(p, s, accion), cr = prog.creador || {};
    var titulo = "[TikTok] " + (accion === "revocar" ? "Revocar " : "Programar ") + p.pieza + " · " + p.fecha + " " + p.hora;
    var cuerpo = (accion === "revocar" ? "Revoco el consentimiento para publicar este video en TikTok.\n\n"
      : "Doy mi consentimiento para publicar este video en TikTok con estas opciones. Al publicar, acepto la Music Usage Confirmation de TikTok" +
        (d.contenido_de_marca ? " y la Branded Content Policy" : "") + ".\n\n") +
      "- Cuenta: " + (cr.nickname || "") + " (@" + (cr.username || "") + ")\n- Video: " + p.pieza + " (versión " + p.version + ")\n- Cuándo: " + p.fecha + " " + p.hora + " (CDMX)\n" +
      (accion === "programar" ? "- Privacidad: " + d.privacy_level + "\n- Comentarios/Dúo/Stitch: " + [d.permitir_comentarios, d.permitir_duo, d.permitir_stitch].join("/") +
        "\n- Contenido comercial: " + (d.divulgacion_comercial ? (d.tu_marca ? "Tu marca " : "") + (d.contenido_de_marca ? "Contenido de marca" : "") : "no") + "\n" : "") +
      "\nNo edites el bloque JSON: el sistema lo valida (tiktok-consentimiento.yml).\n\n```json\n" + JSON.stringify(d, null, 1) + "\n```\n";
    var url = "https://github.com/" + C.REPO + "/issues/new?" + new URLSearchParams({ title: titulo, body: cuerpo }).toString();
    window.open(url, "_blank", "noopener");
  }

  function confirmar(p, s, f) {
    var t = L(), cr = prog.creador, dlg = $("#dialogo");
    $("#dialogo-titulo").textContent = t.confirmarTitulo;
    var inter = [s.comentarios && t.comentarios, s.duo && t.duo, s.stitch && t.stitch].filter(Boolean).join(", ") || t.rNinguna;
    var com = s.comercial ? [s.tuMarca && t.tuMarca, s.deMarca && t.deMarca].filter(Boolean).join(" + ") : t.rNo;
    $("#dialogo-resumen").innerHTML = "<dt>" + esc(t.rCuenta) + "</dt><dd>" + esc(cr.nickname) + " (@" + esc(cr.username) + ")</dd>" +
      "<dt>" + esc(t.rCuando) + "</dt><dd>" + esc(t.dia(p.fecha)) + " · " + esc(p.hora) + "</dd>" +
      "<dt>" + esc(t.rPriv) + "</dt><dd>" + esc(t.privOpc[s.privacidad] || s.privacidad) + "</dd>" +
      "<dt>" + esc(t.rInter) + "</dt><dd>" + esc(inter) + "</dd>" + "<dt>" + esc(t.rCom) + "</dt><dd>" + esc(com) + "</dd>";
    $("#dialogo-declaracion").innerHTML = declaracion(s);
    $("#dialogo-confirmar").textContent = t.confirmar; $("#dialogo-cancelar").textContent = t.cancelar;
    $("#dialogo-confirmar").onclick = function () {
      dlg.close();
      if (!DEMO) abrirIssue(p, s, "programar");
      enviados[p.pieza] = true;
      try { sessionStorage.setItem(DEMO ? "adl-demo" : "adl-enviados", JSON.stringify(enviados)); } catch (e) {}
      f.querySelector("[data-resultado]").innerHTML = '<div class="aviso ok">' + esc(DEMO ? t.demoOk : t.issueAbierto) + "</div>";
      var et = f.closest("details").querySelector(".estado"); et.innerHTML = etiquetaEstado(p);
    };
    $("#dialogo-cancelar").onclick = function () { dlg.close(); };
    dlg.showModal();
  }

  document.addEventListener("idioma", function () { if (prog) pintar(); else cargar(); });
})();
