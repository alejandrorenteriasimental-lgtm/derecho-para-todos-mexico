"""¿Seseo (español de México/Latinoamérica) o distinción (español de España)? Prueba con pares mínimos: en seseo,
«cinco» y «sinco» suenan igual (/s/); en distinción, la «c» de «cinco» es /θ/, con mucha menos energía aguda.
Se mide la relación de energía 4–9 kHz en los primeros 110 ms de cada palabra. Controles: Kokoro es-419 (seseo) y
Kokoro es (distinción). Uso: python sistema/voces_acento.py salida.json"""
import json, sys
import numpy as np
sys.path.insert(0, "sistema")
import voces
PARES = [("cinco", "sinco"), ("cena", "sena"), ("zona", "sona"), ("cielo", "sielo"), ("cierto", "sierto")]
VOCES = {"control_seseo_kokoro_es419": {"motor": "kokoro", "id": "em_santa", "lang": "es-419"},
         "control_distincion_kokoro_es": {"motor": "kokoro", "id": "em_santa", "lang": "es"},
         **{f"supertonic3_{v}": {"motor": "supertonic", "id": v} for v in ["M1", "M4", "F1", "F3", "F2"]}}
def agudos(a, sr):
    i = np.where(np.abs(a) > .02 * np.abs(a).max())[0]; a = a[i[0]: i[0] + int(.11 * sr)] if len(i) else a[: int(.11 * sr)]
    f = np.abs(np.fft.rfft(a * np.hanning(len(a)))) ** 2; fr = np.fft.rfftfreq(len(a), 1 / sr)
    return float(f[(fr > 4000) & (fr < 9000)].sum() / (f[(fr > 100) & (fr < 9000)].sum() + 1e-9))
res = {}
for nombre, voz in VOCES.items():
    r = []
    for c, s in PARES:
        ac, sr = voces.sintetizar_frase(c + ".", voz); as_, _ = voces.sintetizar_frase(s + ".", voz)
        r.append(agudos(ac, sr) / max(agudos(as_, sr), 1e-6))
    res[nombre] = {"razon_c_vs_s": round(float(np.median(r)), 3), "pares": [round(x, 3) for x in r]}
    print(nombre, res[nombre], flush=True)
json.dump(res, open(sys.argv[1], "w"), indent=1)
