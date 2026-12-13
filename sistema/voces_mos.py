"""Naturalidad estimada (MOS predicho, escala 1–5) de cada voz de la comparativa con UTMOS22 (SpeechMOS, MIT; pesos en
GitHub Releases). Es un indicador automático, no sustituye la escucha humana. Uso: python sistema/voces_mos.py carpeta"""
import json, sys, subprocess
from pathlib import Path
import numpy as np, soundfile as sf, torch
carpeta = Path(sys.argv[1]); res = json.loads((carpeta / "resultados.json").read_text())
m = torch.hub.load("tarepan/SpeechMOS:v1.2.0", "utmos22_strong", trust_repo=True)
for mp3 in sorted(carpeta.glob("*.mp3")):
    wav = Path("/tmp") / (mp3.stem + ".wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-ac", "1", "-ar", "16000", str(wav)], check=True)
    a, sr = sf.read(wav, dtype="float32"); tramos = [a[i:i + sr * 10] for i in range(0, len(a) - sr * 3, sr * 10)]
    with torch.no_grad(): s = [float(m(torch.from_numpy(x).unsqueeze(0), sr)) for x in tramos]
    res["voces"].setdefault(mp3.stem, {})["mos_utmos"] = round(float(np.mean(s)), 2); print(mp3.stem, res["voces"][mp3.stem]["mos_utmos"], flush=True)
(carpeta / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
