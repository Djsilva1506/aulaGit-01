"""Efeitos sonoros sintetizados + voz, sincronizados com a animação.
Uso: python3 audio.py  -> audio/mix.wav (48 kHz, estéreo)"""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
import subprocess, os

SR = 48000
from falas import STARTS, DUR
rng = np.random.default_rng(7)
here = os.path.dirname(os.path.abspath(__file__))


def tt(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=None, curve=6.0):
    t = np.arange(n) / SR
    d = n / SR
    e = np.minimum(1, t / max(a, 1e-4))
    return e * np.exp(-curve * t / (r or d))


def filt(x, kind, f):
    sos = butter(2, f, btype=kind, fs=SR, output='sos')
    return sosfilt(sos, x)


def noise(d):
    return rng.standard_normal(int(d * SR))


def sweep(d, f0, f1):
    t = tt(d)
    f = f0 * (f1 / f0) ** (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def pop(pitch=1.0):
    d = .09
    return sweep(d, 420 * pitch, 1300 * pitch) * env(int(d * SR), .002, .05, 4) * .8


def bell(freqs, d=0.9, dec=5):
    t = tt(d)
    x = sum(np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2.76 * t) for f in freqs)
    return x / len(freqs) * env(len(t), .003, d, dec) * .6


def plim_plim():
    a = bell([1318.5], .5, 6)
    b = bell([1975.5], .7, 6)
    out = np.zeros(int(.9 * SR))
    out[:len(a)] += a
    o = int(.12 * SR)
    out[o:o + len(b)] += b
    return out


def thud(f=90, d=.18, g=.9):
    t = tt(d)
    return np.sin(2 * np.pi * f * t * (1 - .4 * t / d)) * env(len(t), .002, d, 7) * g + filt(noise(d), 'low', 400) * env(len(t), .001, d, 25) * .3


def tick():
    d = .025
    return filt(noise(d), 'high', 2500) * env(int(d * SR), .0005, d, 30) * .6


def click(g=.7):
    d = .04
    return (filt(noise(d), 'band', [1500, 5000]) * env(int(d * SR), .0005, d, 40) + sweep(d, 2400, 1800) * env(int(d * SR), .0005, d, 30) * .5) * g


def fsst(d=.7, g=.5):
    n = filt(noise(d), 'high', 1800)
    e = env(int(d * SR), .02, d, 4)
    return n * e * g


def whoosh(d=.45, g=.45):
    n = noise(d)
    t = tt(d)
    lo = filt(n, 'band', [300, 1500])
    hi = filt(n, 'band', [1500, 5000])
    mix = lo * (1 - t / d) + hi * (t / d)
    return mix * np.sin(np.pi * t / d) ** 2 * g


def rumble():
    d = .75
    t = tt(d)
    x = filt(noise(d), 'low', 140) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))
    x += np.sin(2 * np.pi * (70 + 25 * np.sin(2 * np.pi * 3 * t)) * t) * .5
    return x * np.sin(np.pi * t / d) * 1.4


def fridge():
    d = .45
    t = tt(d)
    suction = filt(noise(d), 'band', [200, 900]) * env(len(t), .005, .25, 5) * .6
    return suction + np.pad(thud(110, .15, .5), (0, len(t) - int(.15 * SR)))


def plop():
    d = .25
    return sweep(d, 900, 160) * env(int(d * SR), .002, d, 9) * .7 + filt(noise(d), 'band', [600, 3000]) * env(int(d * SR), .001, d, 18) * .35


def whoomp():
    d = .4
    t = tt(d)
    return filt(noise(d), 'low', 600) * np.sin(np.pi * np.minimum(1, t / .3)) * env(len(t), .05, d, 3) * .9


def sad():
    d = .6
    t = tt(d)
    f = 520 - 220 * (t / d)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return x * np.sin(np.pi * t / d) * .35


def door():
    d = .7
    t = tt(d)
    creak = np.sin(2 * np.pi * np.cumsum(320 + 120 * np.sin(2 * np.pi * 7 * t)) / SR) * (np.sin(2 * np.pi * 31 * t) > 0) * .15
    creak = filt(creak, 'band', [300, 2500]) * np.sin(np.pi * t / d)
    return creak + np.pad(thud(80, .2, .4), (0, len(t) - int(.2 * SR)))


def shimmer(d=1.2):
    t = tt(d)
    x = np.zeros(len(t))
    for i, f in enumerate([1568, 2093, 2637, 3136, 3951]):
        o = int(i * .07 * SR)
        x[o:] += np.sin(2 * np.pi * f * t[:len(t) - o]) * env(len(t) - o, .01, d, 4) * (1 + .5 * np.sin(2 * np.pi * 9 * t[:len(t) - o]))
    return x * .18


def paper():
    d = .35
    t = tt(d)
    return filt(noise(d), 'band', [1500, 7000]) * (np.abs(np.sin(2 * np.pi * 14 * t)) ** 3) * np.sin(np.pi * t / d) * .35


def clink():
    return bell([2600, 3700], .35, 9) * .7


def steam_hiss(d=1.1):
    t = tt(d)
    return filt(noise(d), 'band', [2500, 8000]) * np.sin(np.pi * t / d) ** .5 * .12


def boing():
    d = .45
    t = tt(d)
    f = 180 + 520 * (t / d) + 40 * np.sin(2 * np.pi * 18 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), .005, d, 3) * .4


def chime():
    return bell([1046.5, 1318.5, 1568], 1.0, 4) * .8


def nham():
    d = .12
    return filt(noise(d), 'band', [300, 1500]) * env(int(d * SR), .005, d, 10) * .5


def key():
    d = .02
    return filt(noise(d), 'high', 3000) * env(int(d * SR), .0005, d, 30) * .18


def swish():
    d = .28
    t = tt(d)
    return filt(noise(d), 'band', [1200, 6000]) * np.sin(np.pi * t / d) ** 2 * .35


def motor(d):
    t = tt(d)
    f = 150 + 25 * np.minimum(1, t / .3)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    x = filt(saw, 'low', 1200) * .25 + filt(noise(d), 'band', [800, 4000]) * .35
    e = np.minimum(1, t / .2) * np.minimum(1, (d - t) / .25)
    return x * e * (1 + .15 * np.sin(2 * np.pi * 6 * t))


# mesmos tempos da animação
def eio(p):
    return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2


def track(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * eio(min(1, max(0, (t - t0) / (t1 - t0))))
    return keys[-1][1]


V0, V1 = 16.3, 18.9
def nozzle(t):
    return track(t, [[V0, 1250], [17.5, 230], [17.65, 230], [18.85, 1180]]) + (-1 if t < 17.57 else 1) * 165


def h(n):
    s = np.sin(n * 127.1 + 311.7) * 43758.5453
    return s - np.floor(s)


dirt_x = [190 + i * 60 + (h(i) - .5) * 36 for i in range(19)]
clean = []
for x in dirt_x:
    for t in np.arange(V0, V1, 1 / 96):
        if abs(nozzle(t) - x) < 42:
            clean.append(t); break

events = []
def at(t, x, g=1.0):
    events.append((t, x * g))

dust = [(k + .5) * np.pi / 6 for k in range(30) if (k + .5) * np.pi / 6 < 3.9]
dust += [3.9 + (k + .5) * np.pi / 3.4 for k in range(12) if 3.9 + (k + .5) * np.pi / 3.4 < 7.6]
for x in dust:
    at(x, swish())
at(1.8, thud(260, .08, .35))  # bloquinho
at(2.75, whoosh(.35, .3))
at(7.3, sad(), .5)
at(8.02, bell([1760], .6, 6), .5)
at(8.6, whoosh(.5, .35))
for i in range(15):
    at(8.9 + i * .035, key(), 1.6)
at(9.55, pop(), .8)
at(10.05, pop(1.4), .7)
at(10.95, click())
at(11.2, plim_plim(), .8)
at(12.55, whoosh(.45, .4))
at(12.9, bell([1318.5], .6, 4), .7); at(13.2, bell([1046.5], .8, 4), .7)
at(13.25, door())
for x in (13.35, 13.57, 13.79, 14.01):
    at(x, thud(130, .1, .35))
at(14.4, paper())
at(14.7, shimmer(1.3), .9); at(14.8, thud(100, .16, .5))
at(15.0, boing())
at(16.0, whoosh(.45, .4))
at(16.2, click(.8))
at(16.3, motor(V1 - V0), 1.1)
at(17.5, whoosh(.3, .3))
for x in clean:
    at(x, pop(1.6 + h(x) * .4), .45)
at(18.85, plim_plim(), .9)
at(18.95, shimmer(1.0), .7)
at(22.3, boing(), .8); at(22.8, boing(), .8)
at(23.9, whoosh(.5, .3))
for i in range(15):
    at(24.0 + i * .045, key())
at(27.2, pop(1.2), .8)

N = int(DUR * SR)
sfx = np.zeros(N)
for t0, x in events:
    o = int(t0 * SR); m = min(len(x), N - o)
    sfx[o:o + m] += x[:m]
sfx *= 0.32

vtrack = np.zeros(N)
duck = np.ones(N)
for nome, st in STARTS.items():
    sr, v = wavfile.read(os.path.join(here, 'audio', nome + '.wav'))
    v = v.astype(np.float64) / 32768
    v = v / (np.sqrt(np.mean(v[np.abs(v) > .02] ** 2)) + 1e-9) * .22  # mesmo volume para as três vozes
    o = int(st * SR); m = min(len(v), N - o)
    vtrack[o:o + m] += v[:m]
    duck[max(0, o - int(.1 * SR)):o + m] = .45
mix = vtrack + sfx * duck
mix = mix / np.max(np.abs(mix)) * .8
wavfile.write(os.path.join(here, 'audio/mix_raw.wav'), SR, (np.stack([mix, mix], 1) * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', os.path.join(here, 'audio/mix_raw.wav'),
                '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', os.path.join(here, 'audio/mix.wav')], check=True)
print('ok', len(events), 'efeitos')
