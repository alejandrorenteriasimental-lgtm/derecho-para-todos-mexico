"""Diseño sonoro v2 (propio, generado por código; sin muestras ni licencias de terceros).
  musica(duracion, escenas, estilo) → pista estéreo 48 kHz: pad, piano pulsado, bajo y percusión suave, con
      intensidad por escena (gancho tenso, desarrollo, cierre que resuelve).
  efectos(escenas, palabras) → efectos sincronizados: barridos en transiciones, golpes en puerta, papel, sellos,
      «pop» en títulos, palomitas, latido, campana de caja, subidas de tensión.
Costo: 0 MXN."""
import numpy as np

SR = 48000
rng = np.random.default_rng(11)


def _env(n, a=.01, r=.3):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4)); return e.astype(np.float32)


def _lp(x, k):  # pasa bajas de un polo (k 0–1: mayor = más brillante)
    y = np.empty_like(x); acc = 0.0
    # vectorizado por bloques para velocidad aceptable
    from scipy.signal import lfilter
    return lfilter([k], [1, -(1 - k)], x).astype(np.float32)


def _hp(x, k):
    return (x - _lp(x, k)).astype(np.float32)


def nota(f, dur, timbre="piano", vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    if timbre == "piano":
        y = sum((1 / (h ** 1.6)) * np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * t) * np.exp(-t * (1.2 + h * .9)) for h in range(1, 7))
        y *= np.minimum(1, t / .004)
    elif timbre == "pad":
        y = sum(np.sin(2 * np.pi * f * d * t + d * 3) for d in (1, 1.003, .997, 2.001)) / 4
        y *= np.minimum(1, t / .6) * np.minimum(1, (dur - t) / .8).clip(0, 1)
    elif timbre == "bajo":
        y = np.sin(2 * np.pi * f * t) * .9 + .25 * np.sin(4 * np.pi * f * t); y *= np.exp(-t * 2.2) * np.minimum(1, t / .01)
    elif timbre == "campana":
        y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for a, r, d in ((1, 1, 1.4), (.5, 2.76, 2.5), (.3, 5.4, 4), (.2, 8.9, 6)))
    return (y * vel).astype(np.float32)


def _poner(pista, x, t, g=1.0):
    i = int(t * SR); j = min(len(pista), i + len(x))
    if 0 <= i < len(pista): pista[i:j] += x[: j - i] * g


NOTAS = {"A2": 110, "C3": 130.81, "D3": 146.83, "E3": 164.81, "F3": 174.61, "G3": 196, "A3": 220, "Bb3": 233.08, "C4": 261.63, "D4": 293.66,
         "E4": 329.63, "F4": 349.23, "G4": 392, "A4": 440, "Bb4": 466.16, "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46, "G5": 783.99}
ACORDES = {
    "menor": [("A2", ["A3", "C4", "E4"]), ("F3", ["F3", "A3", "C4"]), ("C3", ["G3", "C4", "E4"]), ("G3", ["G3", "Bb3", "D4"])],
    "documental": [("D3", ["D4", "F4", "A4"]), ("Bb3", ["Bb3", "D4", "F4"]), ("G3", ["G3", "Bb3", "D4"]), ("A2", ["A3", "C4", "E4"])],
    "claro": [("C3", ["C4", "E4", "G4"]), ("A2", ["A3", "C4", "E4"]), ("F3", ["F3", "A3", "C4"]), ("G3", ["G3", "Bb3", "D4"])],
}


def musica(dur, escenas, estilo="menor", bpm=84):
    n = int((dur + 2) * SR); L = np.zeros(n, np.float32); R = np.zeros(n, np.float32)
    beat = 60 / bpm; compas = beat * 4; prog = ACORDES.get(estilo, ACORDES["menor"])
    def intensidad(t):
        for e in escenas:
            if e["ini"] <= t < e["fin"]:
                tp = e["tipo"]
                if tp.endswith("gancho") or tp in ("d_tv",): return .55
                if tp == "cierre" or tp.endswith("pregunta"): return .8
                return 1.0
        return .8
    k = 0; t = 0.0
    while t < dur + 1:
        raiz, ac = prog[k % len(prog)]; it = intensidad(t)
        pad = sum(nota(NOTAS[x], compas + .9, "pad") for x in ac) * .06 * (.7 + .3 * it)
        _poner(L, pad, t); _poner(R, pad * .9, t + .012)
        if it > .6:
            _poner(L, nota(NOTAS[raiz] / 2 if NOTAS[raiz] > 140 else NOTAS[raiz], beat * 1.8, "bajo") * .16 * it, t)
            _poner(R, nota(NOTAS[raiz] / 2 if NOTAS[raiz] > 140 else NOTAS[raiz], beat * 1.8, "bajo") * .16 * it, t)
            _poner(L, nota(NOTAS[raiz] / 2 if NOTAS[raiz] > 140 else NOTAS[raiz], beat * 1.8, "bajo") * .1 * it, t + beat * 2)
            _poner(R, nota(NOTAS[raiz] / 2 if NOTAS[raiz] > 140 else NOTAS[raiz], beat * 1.8, "bajo") * .1 * it, t + beat * 2)
        # arpegio de piano en corcheas (patrón 1-3-2-3) con variación de velocidad
        if it > .5:
            for i in range(8):
                x = ac[[0, 2, 1, 2, 0, 2, 1, 2][i]]; f = NOTAS[x] * (2 if i % 4 == 1 else 1)
                v = (.07 if i % 2 == 0 else .045) * it * (.85 + .3 * rng.random())
                p = nota(f, beat * 1.6, "piano", v); _poner(L, p * (1.0 if i % 2 else .7), t + i * beat / 2); _poner(R, p * (.7 if i % 2 else 1.0), t + i * beat / 2 + .004)
        # percusión suave: bombo en 1 y 3, platillo cerrado en corcheas
        if it >= 1:
            for b in (0, 2):
                tt = np.arange(int(.25 * SR)) / SR; kick = np.sin(2 * np.pi * (55 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12) * .12
                _poner(L, kick.astype(np.float32), t + b * beat); _poner(R, kick.astype(np.float32), t + b * beat)
            for i in range(8):
                hh = _hp(rng.standard_normal(int(.05 * SR)).astype(np.float32), .6) * _env(int(.05 * SR), .001, .012) * (.018 if i % 2 else .028)
                _poner(L, hh, t + i * beat / 2); _poner(R, hh * .8, t + i * beat / 2 + .003)
        t += compas; k += 1
    # resolución final con campana
    _poner(L, nota(NOTAS["C5"], 3, "campana") * .05, max(0, dur - 2.4)); _poner(R, nota(NOTAS["C5"], 3, "campana") * .05, max(0, dur - 2.4))
    fade = np.ones(n, np.float32); m = int(1.5 * SR); fade[-m:] = np.linspace(1, 0, m); fade[: int(.6 * SR)] = np.linspace(0, 1, int(.6 * SR))
    return np.stack([L * fade, R * fade], 1)


# ── efectos ──────────────────────────────────────────────────────────────
def sfx(tipo):
    if tipo == "barrido":
        n = int(.5 * SR); x = rng.standard_normal(n).astype(np.float32); t = np.arange(n) / n
        y = np.zeros(n, np.float32); from scipy.signal import lfilter
        for i in range(0, n, 2400):  # barrido de filtro por bloques
            k = .02 + .5 * np.sin(np.pi * i / n) ** 2; y[i:i + 2400] = lfilter([k], [1, -(1 - k)], x[i:i + 2400])
        return y * np.sin(np.pi * t) ** 2 * .5
    if tipo == "pop":
        tt = np.arange(int(.09 * SR)) / SR; return (np.sin(2 * np.pi * (700 - 3500 * tt) * tt) * np.exp(-tt * 50) * .25).astype(np.float32)
    if tipo == "golpe_puerta":
        tt = np.arange(int(.25 * SR)) / SR; y = np.sin(2 * np.pi * 95 * tt) * np.exp(-tt * 26) + _lp(rng.standard_normal(len(tt)).astype(np.float32), .08) * np.exp(-tt * 40) * 1.2
        return (y * .55).astype(np.float32)
    if tipo == "papel":
        n = int(.6 * SR); x = _hp(rng.standard_normal(n).astype(np.float32), .3); m = np.abs(np.sin(np.linspace(0, 14, n))) ** 3 * np.sin(np.linspace(0, np.pi, n))
        return (x * m * .12).astype(np.float32)
    if tipo == "sello":
        tt = np.arange(int(.3 * SR)) / SR; y = np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 20) + _lp(rng.standard_normal(len(tt)).astype(np.float32), .2) * np.exp(-tt * 60)
        return (y * .6).astype(np.float32)
    if tipo == "palomita":
        return nota(1318.5, .35, "campana", .12)
    if tipo == "caja":
        return (nota(1567.98, .8, "campana", .14) + nota(2093, .8, "campana", .08))
    if tipo == "latido":
        tt = np.arange(int(.6 * SR)) / SR; b = lambda d: np.sin(2 * np.pi * 50 * (tt - d).clip(0)) * np.exp(-(tt - d).clip(0) * 18) * (tt >= d)
        return ((b(0) + .7 * b(.22)) * .45).astype(np.float32)
    if tipo == "subida":
        n = int(1.6 * SR); tt = np.arange(n) / SR; y = np.sin(2 * np.pi * (200 + 500 * (tt / 1.6) ** 2) * tt) * (tt / 1.6) ** 2 * .06 + _hp(rng.standard_normal(n).astype(np.float32), .4) * (tt / 1.6) ** 3 * .05
        return y.astype(np.float32)
    if tipo == "tic":
        tt = np.arange(int(.03 * SR)) / SR; return (np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 200) * .15).astype(np.float32)
    if tipo == "maquina":
        tt = np.arange(int(.04 * SR)) / SR; return (_hp(rng.standard_normal(len(tt)).astype(np.float32), .5) * np.exp(-tt * 140) * .18).astype(np.float32)
    if tipo == "tv":
        n = int(1.2 * SR); return (_hp(rng.standard_normal(n).astype(np.float32), .5) * .02 * np.linspace(1, .2, n)).astype(np.float32)
    return np.zeros(10, np.float32)


def efectos(dur, eventos):
    n = int((dur + 2) * SR); p = np.zeros(n, np.float32)
    for t, tipo, gan in eventos:
        _poner(p, sfx(tipo), max(0, t), gan)
    return p
