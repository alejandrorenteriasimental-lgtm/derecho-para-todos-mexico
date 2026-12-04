// Graba el video de demostración para la auditoría de TikTok (1280x720): inicio → privacidad → términos → programar
// (modo demo, datos simulados) → privacidad elegida → interacciones → divulgación comercial → consentimiento → confirmación.
// Uso:  node auditoria_tiktok/grabar_demo.js [salida.webm]
//   BASE      URL del sitio publicado (por omisión, GitHub Pages del proyecto).
//   LOCAL_DIR si se da (p. ej. «sitio»), las peticiones a BASE se responden con esos archivos locales, idénticos a la rama
//             gh-pages; sirve solo cuando GitHub Pages aún no está activo. Para la auditoría, grabar sin LOCAL_DIR.
// Después: ffmpeg -i salida.webm -c:v libx264 -pix_fmt yuv420p -vf scale=1280:720 -movflags +faststart demo.mp4
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path");
const BASE = process.env.BASE || "https://alejandrorenteriasimental-lgtm.github.io/derecho-para-todos-mexico/";
const LOCAL = process.env.LOCAL_DIR;
const SALIDA = process.argv[2] || "demo.webm";
const TIPOS = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".png": "image/png", ".json": "application/json" };

(async () => {
  const proxy = process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY } : undefined;
  const nav = await chromium.launch({ proxy });
  const dir = fs.mkdtempSync("/tmp/demo-");
  const ctx = await nav.newContext({ viewport: { width: 1280, height: 720 }, recordVideo: { dir, size: { width: 1280, height: 720 } }, locale: "en-US" });
  if (LOCAL) await ctx.route(BASE + "**", (r) => {
    let rel = decodeURIComponent(new URL(r.request().url()).pathname).replace(new URL(BASE).pathname, "") || "index.html";
    const f = path.join(LOCAL, rel);
    if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: "no encontrado" });
    r.fulfill({ status: 200, body: fs.readFileSync(f), headers: { "content-type": TIPOS[path.extname(f)] || "application/octet-stream" } });
  });
  const p = await ctx.newPage();
  const pausa = (ms) => p.waitForTimeout(ms);
  // capa de la grabación: barra con la URL real, cursor visible y subtítulo del paso
  await ctx.addInitScript(() => {
    window.addEventListener("DOMContentLoaded", () => {
      const s = document.createElement("style");
      s.textContent = `#rec-url{position:fixed;left:0;right:0;top:0;height:30px;background:#202124;color:#e8eaed;font:13px/30px system-ui;padding:0 14px;z-index:99999}
        #rec-url b{color:#9aa0a6;font-weight:400} body{padding-top:30px}
        #rec-cur{position:fixed;width:18px;height:18px;border-radius:50%;background:rgba(242,181,68,.85);border:2px solid #0B1626;z-index:100000;pointer-events:none;transform:translate(-50%,-50%);transition:width .1s,height .1s}
        #rec-sub{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);background:rgba(11,22,38,.92);color:#F6F1E6;font:600 17px/1.35 system-ui;padding:10px 18px;border-radius:10px;z-index:99998;max-width:1000px;text-align:center}`;
      document.head.appendChild(s);
      const u = document.createElement("div"); u.id = "rec-url"; u.innerHTML = "<b>🔒</b> " + location.href; document.body.appendChild(u);
      const c = document.createElement("div"); c.id = "rec-cur"; c.style.left = "640px"; c.style.top = "360px"; document.body.appendChild(c);
      document.addEventListener("mousemove", (e) => { c.style.left = e.clientX + "px"; c.style.top = e.clientY + "px"; });
      document.addEventListener("mousedown", () => { c.style.width = c.style.height = "26px"; });
      document.addEventListener("mouseup", () => { c.style.width = c.style.height = "18px"; });
      const t = sessionStorage.getItem("rec-sub"); if (t) window.__sub(t);
    });
    window.__sub = (t) => {
      sessionStorage.setItem("rec-sub", t);
      let el = document.getElementById("rec-sub");
      if (!el) { el = document.createElement("div"); el.id = "rec-sub"; document.body && document.body.appendChild(el); }
      el.textContent = t;
    };
  });
  const sub = (t) => p.evaluate((x) => window.__sub(x), t);
  let raton = { x: 640, y: 360 };
  async function ir(sel, opciones) {
    const el = p.locator(sel).first(); await el.scrollIntoViewIfNeeded(); const b = await el.boundingBox();
    const x = b.x + b.width / 2, y = b.y + b.height / 2;
    await p.mouse.move(x, y, { steps: 25 }); raton = { x, y }; await pausa(250);
    return el;
  }
  async function clic(sel) { const el = await ir(sel); await p.mouse.down(); await p.mouse.up(); await pausa(700); return el; }
  async function rueda(px, pasos = 8) { for (let i = 0; i < pasos; i++) { await p.mouse.wheel(0, px / pasos); await pausa(140); } }

  // 1. Inicio
  await p.goto(BASE + "index.html?lang=en"); await sub("1 · Website of the “Aquí Dice la Ley” app — what it does and how it works"); await pausa(3500);
  await rueda(560); await pausa(2500); await rueda(600); await pausa(2500); await rueda(700); await pausa(2000);
  await sub("Privacy Policy and Terms of Service are linked on every page, without opening a menu");
  await ir("footer a[href='privacidad.html']"); await pausa(1500);
  // 2. Privacidad
  await clic("footer a[href='privacidad.html']"); await sub("2 · Privacy Policy (English and Spanish): data used, encrypted token storage, revocation"); await pausa(3000);
  await rueda(600); await pausa(2200); await rueda(700); await pausa(2200);
  // 3. Términos
  await clic("header a[href='terminos.html']"); await sub("3 · Terms of Service: only original, approved content; nothing is posted without per-video consent"); await pausa(3000);
  await rueda(600); await pausa(2500);
  // 4. Programar (demo)
  await p.goto(BASE + "programar.html?demo=1&lang=en"); await sub("4 · Schedule posts (DEMO with simulated data): the creator’s nickname and avatar come from creator_info"); await pausa(4000);
  await clic("details.pieza >> nth=0 >> summary"); await sub("Each video shows its preview, the posting time and its caption"); await pausa(1500);
  const v = await ir("details.pieza >> nth=0 >> video"); await p.evaluate(() => { const x = document.querySelector("details[open] video"); x.muted = true; x.play(); });
  await pausa(4000); await p.evaluate(() => document.querySelector("details[open] video").pause());
  await sub("The caption is editable before scheduling");
  await clic("details[open] textarea"); await p.keyboard.press("Control+End"); await p.keyboard.type(" #DerechoMexicano #AquiDiceLaLey", { delay: 45 }); await pausa(1200);
  await sub("Privacy has NO default: the user must pick one of the account’s privacy_level_options"); await rueda(260, 4);
  await ir("details[open] select"); await pausa(1200);
  await p.locator("details[open] select").selectOption("PUBLIC_TO_EVERYONE"); await pausa(1500);
  await sub("Interactions start unchecked; Stitch is greyed out because it is turned off in the creator’s TikTok settings");
  await clic("details[open] [data-k=comentarios]"); await clic("details[open] [data-k=duo]"); await ir("details[open] [data-k=stitch]"); await pausa(2200);
  await sub("Commercial content disclosure is off by default; when on, the user must say what it promotes"); await rueda(200, 4);
  await clic("details[open] [data-k=comercial]"); await pausa(1200); await ir("details[open] [data-programar]"); await pausa(2200);
  await clic("details[open] [data-k=tuMarca]"); await sub("“Your brand” → labeled as Promotional content; consent covers the Music Usage Confirmation"); await pausa(2600);
  await clic("details[open] [data-k=deMarca]"); await sub("“Branded content” → Paid partnership; the declaration adds the Branded Content Policy and “Only me” is disabled"); await pausa(3200);
  await clic("details[open] [data-k=deMarca]"); await clic("details[open] [data-k=tuMarca]"); await clic("details[open] [data-k=comercial]");
  await sub("This is our own original educational content, so the disclosure stays off"); await pausa(2000);
  await ir("details[open] [data-decl]"); await sub("Consent declaration shown right before the button: “By posting, you agree to TikTok’s Music Usage Confirmation.”"); await pausa(3000);
  await clic("details[open] [data-programar]"); await sub("5 · The user reviews a summary and explicitly confirms"); await pausa(3000);
  await clic("#dialogo-confirmar"); await sub("6 · Confirmed: only this consented video will be posted at its time; the status is shown on the page"); await pausa(3500);
  await rueda(-300, 4); await pausa(2500);
  await sub("Real mode: the consent is recorded by the backend; creator_info is queried again right before posting, and the status is polled until PUBLISH_COMPLETE"); await pausa(4500);
  await ctx.close(); await nav.close();
  const f = fs.readdirSync(dir).find((x) => x.endsWith(".webm"));
  fs.copyFileSync(path.join(dir, f), SALIDA); console.log("video:", SALIDA);
})();
