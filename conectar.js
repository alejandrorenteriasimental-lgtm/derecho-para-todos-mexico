// Conexión con TikTok (Login Kit, web). La página solo arma la URL de autorización y, al volver, muestra cómo entregar el
// código al sistema (flujo tiktok-conectar de GitHub Actions). El código no se envía a ningún servidor desde aquí.
(function () {
  var C = window.ADL_CONFIG || {};
  var t = {
    es: { falta: "La conexión desde esta página todavía no está configurada (falta la Client key pública de la app). Mientras tanto, el responsable conecta la cuenta con el procedimiento documentado.",
          codigo: "TikTok devolvió un código de autorización. Cópialo (o copia la dirección completa) y pégalo de inmediato en el flujo «tiktok-conectar» de GitHub Actions: caduca en minutos y solo sirve una vez.",
          copiar: "Copiar dirección", copiado: "Copiado", abrir: "Abrir tiktok-conectar", error: "TikTok no autorizó la conexión: ", estado: "La respuesta no corresponde a esta solicitud (state). Vuelve a intentarlo." },
    en: { falta: "Connecting from this page is not configured yet (the app’s public Client key is missing). Meanwhile, the owner connects the account with the documented procedure.",
          codigo: "TikTok returned an authorization code. Copy it (or copy the full address) and paste it right away into the “tiktok-conectar” GitHub Actions workflow: it expires within minutes and can be used only once.",
          copiar: "Copy address", copiado: "Copied", abrir: "Open tiktok-conectar", error: "TikTok did not authorize the connection: ", estado: "The response does not match this request (state). Please try again." }
  };
  function L() { return t[window.ADL_IDIOMA === "en" ? "en" : "es"]; }
  function pintar() {
    var q = new URLSearchParams(location.search), caja = document.getElementById("estado-conexion"), b = document.getElementById("boton-conectar");
    caja.innerHTML = "";
    var redirect = location.origin + location.pathname;
    if (C.CLIENT_KEY) {
      var st = sessionStorage.getItem("adl-state") || Math.random().toString(36).slice(2) + Date.now().toString(36);
      sessionStorage.setItem("adl-state", st);
      b.href = "https://www.tiktok.com/v2/auth/authorize/?" + new URLSearchParams({ client_key: C.CLIENT_KEY, scope: C.ALCANCES,
        response_type: "code", redirect_uri: redirect, state: st }).toString();
      b.removeAttribute("aria-disabled");
    } else {
      b.removeAttribute("href");
      var a = document.createElement("div"); a.className = "aviso info"; a.textContent = L().falta; caja.appendChild(a);
    }
    if (q.get("error")) {
      var e = document.createElement("div"); e.className = "aviso alerta"; e.textContent = L().error + (q.get("error_description") || q.get("error")); caja.appendChild(e);
    } else if (q.get("code")) {
      var ok = document.createElement("div"); ok.className = "aviso ok";
      if (q.get("state") && sessionStorage.getItem("adl-state") && q.get("state") !== sessionStorage.getItem("adl-state")) { ok.className = "aviso alerta"; ok.textContent = L().estado; caja.appendChild(ok); return; }
      ok.textContent = L().codigo; caja.appendChild(ok);
      var fila = document.createElement("div"); fila.className = "botones";
      var copiar = document.createElement("button"); copiar.className = "boton primario"; copiar.type = "button"; copiar.textContent = L().copiar;
      copiar.onclick = function () { navigator.clipboard.writeText(location.href).then(function () { copiar.textContent = L().copiado; }); };
      var ir = document.createElement("a"); ir.className = "boton claro"; ir.textContent = L().abrir;
      ir.href = "https://github.com/" + C.REPO + "/actions/workflows/tiktok-conectar.yml";
      fila.appendChild(copiar); fila.appendChild(ir); caja.appendChild(fila);
    }
  }
  document.addEventListener("idioma", pintar);
})();
