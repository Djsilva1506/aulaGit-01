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


events = []
def at(t, x, g=1.0):
    events.append((t, x * g))

at(.8, rumble(), .8)
at(1.5, whoosh(.3, .25))
at(1.85, plop()); at(1.9, plop(), .6)
for x in (3.05, 3.15, 3.25):
    at(x, tick())
at(3.35, whoomp())
at(3.92, fsst(.7, .45))
at(4.6, sad(), .7)
at(8.02, bell([1760], .6, 6), .5)
at(8.6, whoosh(.5, .35))
for i in range(15):
    at(9.2 + i * .035, key(), 1.6)
at(9.8, pop(), .8)
at(11.5, click())
at(11.75, plim_plim(), .8)
at(12.55, whoosh(.45, .4))
at(12.9, bell([1318.5], .6, 4), .7); at(13.2, bell([1046.5], .8, 4), .7)  # campainha
at(13.25, door())
for x in (13.35, 13.57, 13.79, 14.01):
    at(x, thud(130, .1, .35))
at(14.4, paper())
at(14.7, shimmer(1.3), .9); at(14.8, thud(100, .16, .5))
at(15.0, boing())
at(15.95, whoosh(.45, .45))
for i in range(7):
    at(16.25 + i * .12 + .2, pop(1 + i * .06), .55)
at(17.45, clink())
at(17.6, click()); at(17.65, chime(), .6)
at(17.75, steam_hiss(.6))
at(18.35, click(.9)); at(18.45, plim_plim(), .8)
at(18.5, shimmer(.9), .6)
at(18.55, whoosh(.5, .3))
at(22.15, whoosh(.4, .3))
for x in (22.7, 22.9, 23.5, 23.7, 26.2, 27.3):
    at(x, nham())
at(24.45, whoosh(.5, .3))
for i in range(23):
    at(25.0 + i * .045, key())
at(30.05, pop(1.2), .8)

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
