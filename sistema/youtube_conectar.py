"""Reautorización de YouTube sin manejar secretos en el chat (14-12-2026).
El responsable autoriza en Google con el enlace de docs/youtube_reautorizar.md; el código de un solo uso se canjea AQUÍ,
en GitHub Actions, con YT_CLIENT_ID/YT_CLIENT_SECRET, y el token de actualización se guarda cifrado en estado/youtube_token.enc.
Nunca imprime tokens. Uso (solo en Actions): CODIGO=... python sistema/youtube_conectar.py"""
import json, os, sys, urllib.parse, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import youtube

REDIRECCION = "https://developers.google.com/oauthplayground"
env = os.environ
codigo = urllib.parse.unquote(env["CODIGO"].strip())
datos = urllib.parse.urlencode({"code": codigo, "client_id": env["YT_CLIENT_ID"], "client_secret": env["YT_CLIENT_SECRET"],
                                "redirect_uri": REDIRECCION, "grant_type": "authorization_code"}).encode()
try:
    with urllib.request.urlopen(urllib.request.Request(youtube.TOKEN_URL, data=datos, method="POST"), timeout=30) as r: d = json.loads(r.read())
except urllib.error.HTTPError as e:
    print("FALLA al canjear el código:", json.loads(e.read() or b"{}").get("error_description") or e.code); sys.exit(1)
if not d.get("refresh_token"): print("FALLA: Google no entregó token de actualización (¿faltó prompt=consent?)"); sys.exit(1)
youtube.guardar_refresh(env["TIKTOK_CLAVE"], d["refresh_token"], d.get("scope", ""))
req = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true", headers={"Authorization": "Bearer " + d["access_token"]})
with urllib.request.urlopen(req, timeout=30) as r: canal = (json.loads(r.read()).get("items") or [{}])[0].get("snippet", {}).get("title")
print(json.dumps({"ok": True, "canal": canal, "permisos": d.get("scope", "").split()}, ensure_ascii=False))
