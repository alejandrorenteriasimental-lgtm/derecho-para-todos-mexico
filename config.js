// Configuración PÚBLICA del sitio. Aquí no va nada secreto: ni client_secret, ni tokens, ni la llave de cifrado.
// CLIENT_KEY: la «Client key» de la app de TikTok (identificador público que TikTok muestra en cada URL de autorización).
// La escribe el responsable cuando decida usar esta página como URI de redirección (docs/tiktok_auditoria.md §6).
window.ADL_CONFIG = {
  REPO: "alejandrorenteriasimental-lgtm/derecho-para-todos-mexico",
  RAMA: "main",
  CLIENT_KEY: "",
  ALCANCES: "user.info.basic,video.upload,video.publish"
};
