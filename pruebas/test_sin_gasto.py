"""Guardia técnica de gasto 0 MXN: falla la suite (y por tanto el ciclo) si alguien agrega un servicio de pago."""
import json, re, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "sistema"))
import modelos

HOSTS_DE_PAGO = ["api.openai.com", "api.elevenlabs.io", "api.anthropic.com", "api.replicate.com", "api.runwayml.com",
                 "api.stability.ai", "api.heygen.com", "api.synthesia.io", "texttospeech.googleapis.com", "aiplatform.googleapis.com",
                 "api.pexels.com/videos/premium", "cloudbilling.googleapis.com"]


def test_config_solo_modelos_gratuitos():
    cfg = json.loads((RAIZ / "sistema/config_ia.json").read_text())
    for rol, r in cfg["roles"].items():
        for entrada in r.get("modelos", []):
            prov, m = entrada.split(":", 1) if ":" in entrada else (cfg.get("proveedor"), entrada)
            assert modelos.modelo_gratuito(prov, m), f"{rol}: {entrada} no es un modelo gratuito autorizado"


def test_guardia_rechaza_modelos_de_pago():
    for m in ["gemini-3-pro", "gemini-2.5-pro-preview", "imagen-4", "gemini-2.5-flash-image", "gemini-2.5-flash-preview-tts", "veo-3"]:
        assert not modelos.modelo_gratuito("gemini", m), m
    assert modelos.modelo_gratuito("gemini", "gemini-3.5-flash-lite")


def test_codigo_sin_servicios_de_pago():
    hallazgos = []
    for f in list((RAIZ / "sistema").glob("*.py")) + list((RAIZ / ".github/workflows").glob("*.yml")) + list((RAIZ / "pilotos/motor2").glob("*.py")):
        t = f.read_text(errors="ignore")
        for h in HOSTS_DE_PAGO:
            if h in t: hallazgos.append(f"{f.name}: {h}")
    assert not hallazgos, hallazgos
