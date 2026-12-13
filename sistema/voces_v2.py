"""Comparativa de voces v2 (etapa de optimización, 13-12-2026). Mismo texto para todas las voces; solo motores y modelos con
licencia de uso comercial verificada (ver docs/voces_v2.md). Se ejecuta en GitHub Actions (voces.yml): cada motor en su
propio trabajo, porque los modelos se descargan de Hugging Face / GitHub y algunos requieren PyTorch.

  python sistema/voces_v2.py sintetizar <motor> <carpeta>   → <carpeta>/<voz>.wav + <carpeta>/<motor>.json (tiempos)
  python sistema/voces_v2.py evaluar <carpeta_con_wavs> <salida>  → postproceso común, WER con Whisper, prosodia, MP3, resumen
Costo: 0 MXN.
"""
import json, subprocess, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "sistema"))

TEXTO = ("¿Te pueden correr sin pagarte nada? El artículo 48 de la Ley Federal del Trabajo dice que, si te despiden sin "
         "causa justificada, puedes pedir que te reinstalen o que te indemnicen con el importe de tres meses de salario. "
         "La Suprema Corte de Justicia de la Nación, la SCJN, no es lo mismo que la Profeco ni que el IMSS. "
         "En 2019, el Diario Oficial de la Federación publicó la reforma laboral, y desde entonces primero vas al centro de conciliación. "
         "Era la madrugada de un jueves cuando alguien tocó la puerta. Nadie tenía una orden por escrito. "
         "Y la pregunta es sencilla: ¿pueden entrar así a tu casa?")

def _guardar(carpeta, nombre, audio, sr):
    import soundfile as sf, numpy as np
    a = np.asarray(audio, dtype="float32").reshape(-1)
    sf.write(str(Path(carpeta) / f"{nombre}.wav"), a, int(sr))
    return len(a) / float(sr)

def _medir(carpeta, motor, nombre, fn):
    t = time.time(); dur = fn(); seg = time.time() - t
    reg = Path(carpeta) / f"{motor}.json"
    d = json.loads(reg.read_text()) if reg.exists() else {}
    d[nombre] = {"duracion_s": round(dur, 2), "computo_s": round(seg, 1), "rtf": round(seg / max(dur, 0.01), 2)}
    reg.write_text(json.dumps(d, ensure_ascii=False, indent=1)); print(nombre, d[nombre], flush=True)

def kokoro(carpeta):
    import voces
    from kokoro_onnx import Kokoro
    modelos = {"int8": RAIZ / "models/kokoro-v1.0.int8.onnx", "fp32": RAIZ / "models/kokoro-v1.0.onnx"}
    for etiqueta, ruta in modelos.items():
        if not ruta.exists(): continue
        voces._cache["k"] = Kokoro(str(ruta), str(RAIZ / "models/voices-v1.0.bin"))
        for v in (["em_santa", "em_alex", "ef_dora"] if etiqueta == "fp32" else ["em_santa"]):
            voz = {"motor": "kokoro", "id": v, "lang": "es-419", "velocidad": 0.95}
            _medir(carpeta, "kokoro", f"kokoro_{etiqueta}_{v}", lambda v=voz, n=f"kokoro_{etiqueta}_{v}": _guardar(carpeta, n, *voces.sintetizar(TEXTO, v, pausa=0.36)))

def piper(carpeta):
    import voces
    for nombre in ["es_MX-claude-high", "es_MX-ald-medium"]:
        if not (RAIZ / f"models/piper/vits-piper-{nombre}").exists(): continue
        voz = {"motor": "piper", "id": nombre, "velocidad": 0.97}
        _medir(carpeta, "piper", f"piper_{nombre}", lambda v=voz, n=f"piper_{nombre}": _guardar(carpeta, n, *voces.sintetizar(TEXTO, v, pausa=0.36)))

def supertonic(carpeta):
    from supertonic import TTS
    tts = TTS(auto_download=True)
    for v in ["M1", "M2", "M3", "M4", "M5", "F1", "F2", "F3", "F4", "F5"]:
        def f(v=v):
            st = tts.get_voice_style(voice_name=v)
            try: wav, dur = tts.synthesize(TEXTO, voice_style=st, lang="es")
            except TypeError: wav, dur = tts.synthesize(TEXTO, voice_style=st, language="es")
            return _guardar(carpeta, f"supertonic3_{v}", wav, tts.sample_rate)
        try: _medir(carpeta, "supertonic", f"supertonic3_{v}", f)
        except Exception as e: print("falla", v, repr(e)[:300], flush=True)

def chatterbox(carpeta):
    import torch, torchaudio
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(4)
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    # Por oraciones (el modelo degrada en textos largos). Referencia: voz por defecto del modelo, y una referencia sintética
    # (Kokoro em_santa, Apache-2.0) para un timbre latinoamericano. No se clona a ninguna persona real.
    import re, numpy as np
    oraciones = [o for o in re.split(r"(?<=[.?!])\s+", TEXTO) if o]
    for nombre, ref in [("chatterbox_mtl_default", None), ("chatterbox_mtl_ref_kokoro", str(RAIZ / "ref_kokoro.wav"))]:
        if ref and not Path(ref).exists(): continue
        def f(ref=ref, nombre=nombre):
            partes = []
            for o in oraciones:
                w = m.generate(o, language_id="es", **({"audio_prompt_path": ref} if ref else {}), exaggeration=0.4, cfg_weight=0.5)
                partes.append(w.squeeze().numpy()); partes.append(np.zeros(int(m.sr * 0.3), "float32"))
            return _guardar(carpeta, nombre, np.concatenate(partes), m.sr)
        try: _medir(carpeta, "chatterbox", nombre, f)
        except Exception as e: print("falla", nombre, repr(e)[:500], flush=True)

def melo(carpeta):
    from melo.api import TTS
    m = TTS(language="ES", device="cpu"); spk = m.hps.data.spk2id
    for s in spk:
        def f(s=s):
            out = Path(carpeta) / f"melotts_{s}.wav"; m.tts_to_file(TEXTO, spk[s], str(out), speed=1.0)
            import soundfile as sf; a, sr = sf.read(out); return len(a) / sr
        _medir(carpeta, "melo", f"melotts_{s}", f)

def cosyvoice(carpeta):
    sys.path.insert(0, str(RAIZ / "CosyVoice")); sys.path.insert(0, str(RAIZ / "CosyVoice/third_party/Matcha-TTS"))
    from cosyvoice.cli.cosyvoice import AutoModel
    import torch, numpy as np
    m = AutoModel(model_dir=str(RAIZ / "pretrained_models/Fun-CosyVoice3-0.5B"))
    ref = str(RAIZ / "ref_kokoro.wav"); ref_txt = "You are a helpful assistant.<|endofprompt|>" + REF_TEXTO
    def f():
        partes = [o["tts_speech"].squeeze().numpy() for o in m.inference_zero_shot(TEXTO, ref_txt, ref, stream=False)]
        return _guardar(carpeta, "cosyvoice3_ref_kokoro", np.concatenate(partes), m.sample_rate)
    _medir(carpeta, "cosyvoice", "cosyvoice3_ref_kokoro", f)

REF_TEXTO = "Esta es una voz de referencia generada por computadora para pruebas de narración en español."

def referencia():
    """Referencia sintética de 6 s para los motores de clonación (Kokoro em_santa, Apache-2.0)."""
    import voces
    a, sr = voces.sintetizar(REF_TEXTO, {"motor": "kokoro", "id": "em_santa", "lang": "es-419", "velocidad": 0.95}, pausa=0.3)
    _guardar(RAIZ, "ref_kokoro", a, sr)

def evaluar(carpeta, salida):
    import voces, numpy as np
    carpeta, salida = Path(carpeta), Path(salida); salida.mkdir(parents=True, exist_ok=True)
    tiempos = {}
    for j in carpeta.rglob("*.json"): tiempos.update(json.loads(j.read_text()))
    res = {}
    for w in sorted(carpeta.rglob("*.wav")):
        n = w.stem; post = salida / f"{n}.wav"
        voces.postproceso(w, post)
        hyp = voces.transcribir(post); e = voces.wer(TEXTO, hyp)
        try: pros = voces.prosodia(post)
        except Exception: pros = {}
        res[n] = {**tiempos.get(n, {}), "wer": round(e, 3), "transcripcion": hyp, **pros}
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(post), "-c:a", "libmp3lame", "-b:a", "128k", str(salida / f"{n}.mp3")], check=True)
        post.unlink(); print(n, res[n]["wer"], flush=True)
    (salida / "resultados.json").write_text(json.dumps({"texto": TEXTO, "voces": res}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    acc = sys.argv[1]
    if acc == "sintetizar":
        Path(sys.argv[3]).mkdir(parents=True, exist_ok=True); globals()[sys.argv[2]](sys.argv[3])
    elif acc == "referencia": referencia()
    elif acc == "evaluar": evaluar(sys.argv[2], sys.argv[3])
