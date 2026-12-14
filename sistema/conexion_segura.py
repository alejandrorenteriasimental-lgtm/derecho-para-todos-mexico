"""Conexión segura de cuentas (14-12-2026): el código de autorización de un solo uso nunca viaja en claro.

Flujo: la plataforma (TikTok o Google) redirige a sitio/autorizar.html; esa página cifra el código en el navegador con la
clave PÚBLICA RSA del proyecto (sitio/clave_publica.json) y abre un issue prellenado «[Conexión] …» con el texto cifrado.
El flujo conexion.yml (solo si el issue lo abre el dueño del repositorio) lo descifra con la clave privada, que vive cifrada
en estado/clave_conexion.enc con el secreto TIKTOK_CLAVE, canjea el código y guarda los tokens cifrados. Nadie ve el código
en claro: ni el chat, ni el repositorio, ni los registros.
Uso: python sistema/conexion_segura.py claves | canjear"""
import base64, hashlib, json, os, sys, urllib.parse, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = Path(__file__).resolve().parent.parent
PRIV = RAIZ / "estado/clave_conexion.enc"; PUB = RAIZ / "sitio/clave_publica.json"
SITIO = "https://alejandrorenteriasimental-lgtm.github.io/derecho-para-todos-mexico/autorizar.html"


def _fernet(clave):
    from cryptography.fernet import Fernet
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(("aquidicelaley-conexion:" + clave).encode()).digest()))


def claves(env):
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.primitives import serialization
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    PRIV.write_bytes(_fernet(env["TIKTOK_CLAVE"]).encrypt(pem))
    spki = k.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    PUB.write_text(json.dumps({"algoritmo": "RSA-OAEP-256", "spki_b64": base64.b64encode(spki).decode()}))
    print("claves generadas")


def descifrar(env, cifrado_b64, llave_b64=None, iv_b64=None):
    """Híbrido: RSA-OAEP envuelve una llave AES-GCM de un solo uso (los códigos de TikTok exceden lo que RSA cifra directo)."""
    from cryptography.hazmat.primitives import serialization, hashes
    from cryptography.hazmat.primitives.asymmetric import padding
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    k = serialization.load_pem_private_key(_fernet(env["TIKTOK_CLAVE"]).decrypt(PRIV.read_bytes()), password=None)
    oaep = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
    if not llave_b64: return k.decrypt(base64.b64decode(cifrado_b64), oaep).decode()
    aes = k.decrypt(base64.b64decode(llave_b64), oaep)
    return AESGCM(aes).decrypt(base64.b64decode(iv_b64), base64.b64decode(cifrado_b64), None).decode()


def canjear_youtube(env, codigo, redirect):
    import youtube
    datos = urllib.parse.urlencode({"code": codigo, "client_id": env["YT_CLIENT_ID"], "client_secret": env["YT_CLIENT_SECRET"],
                                    "redirect_uri": redirect, "grant_type": "authorization_code"}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(youtube.TOKEN_URL, data=datos, method="POST"), timeout=30) as r: d = json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"ok": False, "error": json.loads(e.read() or b"{}").get("error_description") or str(e.code)}
    if not d.get("refresh_token"): return {"ok": False, "error": "Google no entregó token de actualización"}
    youtube.guardar_refresh(env["TIKTOK_CLAVE"], d["refresh_token"], d.get("scope", ""))
    req = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true", headers={"Authorization": "Bearer " + d["access_token"]})
    with urllib.request.urlopen(req, timeout=30) as r: canal = (json.loads(r.read()).get("items") or [{}])[0].get("snippet", {}).get("title")
    return {"ok": True, "plataforma": "youtube", "canal": canal, "permisos": d.get("scope", "").split()}


def canjear_tiktok(env, codigo, redirect):
    import tiktok
    try: r = tiktok.canjear_codigo(env, codigo, redirect)
    except Exception as e: return {"ok": False, "error": str(e)[:200]}
    return {"ok": True, "plataforma": "tiktok", "permisos": (r.get("alcances") or "").split(",")}


def canjear(env):
    import re
    m = re.search(r"\{[^{}]*\"plataforma\"[^{}]*\}", env.get("ISSUE_BODY", ""))
    try: d = json.loads(m.group(0))
    except (ValueError, AttributeError): return {"ok": False, "error": "el cuerpo del issue no es el bloque esperado"}
    plataforma, codigo = d.get("plataforma"), descifrar(env, d["cifrado"], d.get("llave"), d.get("iv"))
    redirect = SITIO
    return canjear_tiktok(env, codigo, redirect) if plataforma == "tiktok" else canjear_youtube(env, codigo, redirect) if plataforma == "youtube" else {"ok": False, "error": "plataforma desconocida"}


if __name__ == "__main__":
    env = os.environ
    if sys.argv[1] == "claves": claves(env)
    else:
        res = canjear(env); Path(env.get("RESULTADO", "/tmp/conexion.json")).write_text(json.dumps(res, ensure_ascii=False)); print(json.dumps(res, ensure_ascii=False))
        sys.exit(0 if res.get("ok") else 1)
