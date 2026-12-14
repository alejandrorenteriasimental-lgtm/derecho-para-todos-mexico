// Idioma del sitio (español / English). Sin cookies: la preferencia se guarda solo en este navegador (localStorage).
(function () {
  var q = new URLSearchParams(location.search).get("lang");
  var guardado = null;
  try { guardado = localStorage.getItem("adl-idioma"); } catch (e) {}
  var idioma = q === "en" || q === "es" ? q : guardado || ((navigator.language || "es").slice(0, 2) === "en" ? "en" : "es");

  function aplicar(nuevo) {
    idioma = nuevo === "en" ? "en" : "es";
    document.documentElement.lang = idioma;
    document.querySelectorAll("body [lang]").forEach(function (el) {
      if (el.closest("[data-sin-idioma]")) return;
      el.hidden = el.getAttribute("lang") !== idioma;
    });
    document.querySelectorAll(".idioma button").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.idioma === idioma));
    });
    var t = document.querySelector('meta[name="titulo-' + idioma + '"]');
    if (t) document.title = t.content;
    try { localStorage.setItem("adl-idioma", idioma); } catch (e) {}
    window.ADL_IDIOMA = idioma;
    document.dispatchEvent(new CustomEvent("idioma", { detail: idioma }));
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".idioma button").forEach(function (b) {
      b.addEventListener("click", function () { aplicar(b.dataset.idioma); });
    });
    aplicar(idioma);
  });
  window.ADL_IDIOMA = idioma;
})();
