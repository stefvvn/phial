"""Makes the sounds Phial plays from recordings: python tools/sound.py

Classic Vial sounds:
  assets/sounds/camera.wav  one shot of a digital SLR, by Smial (CC0)
      commons.wikimedia.org/wiki/File:Auslösegeräusch_SLR_Serienaufnahme_bis_Puffer_voll.oga
  assets/sounds/water.wav   one drop of water, by Joseph Sardin (CC0)
      bigsoundbank.com/drops-of-water-1-s1384.html

Astral Phial sounds (Starlight Chime + B1 Warm Velvet Bloom):
  synthesized celesta harmonics and a soft-damped camera shutter.
"""
import wave
import numpy as np

HERE = "assets/sounds/"
ASTRAL_RATE = 22050


def read(path):
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768, w.getframerate()


def write(path, x, rate):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def band(x, rate, low, high):
    """Keeps what is between two frequencies, with soft edges."""
    n = len(x) * 2
    f = np.fft.rfftfreq(n, 1 / rate)
    gain = 1 / np.sqrt(1 + (low / np.maximum(f, 1e-3)) ** 6) / np.sqrt(1 + (f / high) ** 4)
    return np.fft.irfft(np.fft.rfft(x, n) * gain, n)[:len(x)]


def fade(x, rate, start, end):
    a, b = int(start * rate), int(end * rate)
    x = x.copy()
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x


def soft_fade(x, rate, start, end):
    a, b = min(len(x), int(start * rate)), min(len(x), int(end * rate))
    x = x.copy()
    if a > 0:
        x[:a] *= 0.5 * (1 - np.cos(np.linspace(0, np.pi, a)))
    if b > 0:
        x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x


def resample(x, src_rate, dst_rate):
    if src_rate == dst_rate:
        return x
    n_out = max(1, int(round(len(x) * dst_rate / src_rate)))
    return np.interp(np.linspace(0, len(x) - 1, n_out), np.arange(len(x)), x)


def norm(x, peak=0.82):
    m = float(np.max(np.abs(x)))
    return (x / m * peak) if m > 1e-9 else x


def astral_reverb(x, rate, decay=9.0, wet=0.25, low=220, high=5200, seed=7):
    ir_len = int(0.45 * rate)
    t = np.arange(ir_len) / rate
    ir = band(np.random.default_rng(seed).normal(size=ir_len), rate, low, high) * np.exp(-t * decay) * np.minimum(1, t / 0.012)
    n = 1
    while n < len(x) + ir_len:
        n <<= 1
    y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)[:len(x)]
    mx, my = float(np.max(np.abs(x))), float(np.max(np.abs(y)))
    if mx > 1e-9 and my > 1e-9:
        y = y / my * mx
    return x + wet * y


# ---- Classic Vial sounds ------------------------------------------------------------------------

def shutter():
    x, rate = read(HERE + "camera.wav")
    x = fade(band(x, rate, 90, 15000), rate, 0.002, 0.03)
    return x / abs(x).max() * 0.9, rate


def drop():
    """Blood is thicker than water: the drop falls at half speed, into a dark stone room."""
    x, rate = read(HERE + "water.wav")
    x = fade(band(x, rate, 500, 9000), rate, 0.004, 0.12)
    slow = 0.52
    x = np.interp(np.arange(0, len(x) - 1, slow), np.arange(len(x)), x)
    x = np.concatenate([x, np.zeros(int(0.45 * rate))])
    t = np.arange(int(0.6 * rate)) / rate
    room = band(np.random.default_rng(3).normal(size=len(t)), rate, 150, 1500) * np.exp(-t * 9) * np.minimum(1, t / 0.012)
    n = len(x) + len(room)
    wet = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(room, n), n)[:len(x)]
    x = band(x / abs(x).max() + 0.22 * wet / abs(wet).max(), rate, 120, 4500)
    x = fade(x[::2], rate // 2, 0.002, 0.3)
    return x / abs(x).max() * 0.9, rate // 2


def drops(first, second):
    """Two drops, each as high as `first` and `second` say: rising for a start, falling for an end."""
    x, rate = drop()
    x = fade(x[:int(0.5 * rate)], rate, 0.002, 0.35)
    out = np.zeros(int(0.75 * rate))
    for pitch, at in ((first, 0), (second, int(0.17 * rate))):
        y = np.interp(np.arange(0, len(x) - 1, pitch), np.arange(len(x)), x)[:len(out) - at]
        out[at:at + len(y)] += y
    out = fade(out, rate, 0.002, 0.1)
    return out / abs(out).max() * 0.9, rate


def tick():
    """One small, high drop, for a mark: it must not be taken for a clip."""
    x, rate = drop()
    x = np.interp(np.arange(0, len(x) - 1, 2.1), np.arange(len(x)), x)
    x = fade(x[:int(0.3 * rate)], rate, 0.002, 0.2)
    return x / abs(x).max() * 0.8, rate


# ---- Astral Phial sounds (Starlight Chime + B1 Warm Velvet Bloom) -------------------------------

def celesta_note(freq, dur, rate=ASTRAL_RATE, decay=5.8):
    t = np.arange(int(dur * rate)) / rate
    y = (
        0.55 * np.sin(2 * np.pi * freq * t) * np.exp(-t * decay)
        + 0.45 * np.sin(2 * np.pi * (freq * 1.0025) * t + 0.4) * np.exp(-t * (decay * 1.05))
        + 0.26 * np.sin(2 * np.pi * (freq * 2.0) * t) * np.exp(-t * (decay * 1.7))
        + 0.09 * np.sin(2 * np.pi * (freq * 3.0) * t) * np.exp(-t * (decay * 2.6))
    )
    return fade(y, rate, 0.007, min(0.12, dur * 0.30))


def velvet_note(freq, dur, rate=ASTRAL_RATE, attack=0.014, decay=6.0, overtone2=0.12, overtone3=0.015):
    t = np.arange(int(dur * rate)) / rate
    y = (
        0.56 * np.sin(2 * np.pi * freq * t) * np.exp(-t * decay)
        + 0.44 * np.sin(2 * np.pi * (freq * 1.0022) * t + 0.5) * np.exp(-t * (decay * 1.06))
        + overtone2 * np.sin(2 * np.pi * (freq * 2.0) * t) * np.exp(-t * (decay * 1.9))
        + overtone3 * np.sin(2 * np.pi * (freq * 3.0) * t) * np.exp(-t * (decay * 3.0))
    )
    return soft_fade(y, rate, attack, min(0.14, dur * 0.30))


def astral_clip():
    """B1 Warm Velvet Bloom: B4 + soft F#5 fifth with gentle swell and warm low-pass rolloff."""
    dur = 0.54
    out = np.zeros(int(dur * ASTRAL_RATE))
    n1 = velvet_note(493.88, dur, attack=0.014, decay=6.0, overtone2=0.12, overtone3=0.015)
    n2 = velvet_note(739.99, dur - 0.024, attack=0.018, decay=7.2, overtone2=0.08, overtone3=0.0)
    out[:len(n1)] += 0.90 * n1
    at2 = int(0.024 * ASTRAL_RATE)
    out[at2:at2 + len(n2)] += 0.50 * n2[:len(out) - at2]
    out = band(astral_reverb(out, ASTRAL_RATE, decay=8.8, wet=0.26, low=180, high=3200, seed=101), ASTRAL_RATE, 120, 3400)
    return norm(soft_fade(out, ASTRAL_RATE, 0.008, 0.16), 0.78), ASTRAL_RATE


def astral_start():
    """Ascending Starlight celesta: B4 -> E5 -> F#5."""
    dur = 0.56
    out = np.zeros(int(dur * ASTRAL_RATE))
    for freq, at, amp in ((493.88, 0.0, 0.72), (659.25, 0.075, 0.85), (739.99, 0.15, 0.95)):
        n = celesta_note(freq, dur - at, decay=7.5)
        idx = int(at * ASTRAL_RATE)
        out[idx:idx + len(n)] += amp * n[:len(out) - idx]
    out = astral_reverb(out, ASTRAL_RATE, decay=9.5, wet=0.25, low=260, high=6000, seed=22)
    return norm(fade(out, ASTRAL_RATE, 0.004, 0.14), 0.82), ASTRAL_RATE


def astral_stop():
    """Settling Starlight celesta: F#5 -> B4."""
    dur = 0.54
    out = np.zeros(int(dur * ASTRAL_RATE))
    for freq, at, amp in ((739.99, 0.0, 0.82), (493.88, 0.11, 0.92)):
        n = celesta_note(freq, dur - at, decay=7.2)
        idx = int(at * ASTRAL_RATE)
        out[idx:idx + len(n)] += amp * n[:len(out) - idx]
    out = astral_reverb(out, ASTRAL_RATE, decay=9.5, wet=0.25, low=240, high=5200, seed=23)
    return norm(fade(out, ASTRAL_RATE, 0.004, 0.14), 0.82), ASTRAL_RATE


def astral_mark():
    """Delicate stardust pluck: B5."""
    y = celesta_note(987.77, 0.24, decay=15.5)
    hi = celesta_note(1975.53, 0.24, decay=24.0)
    y = y + 0.22 * hi[:len(y)]
    y = astral_reverb(y, ASTRAL_RATE, decay=14.0, wet=0.18, low=500, high=6500, seed=24)
    return norm(fade(y, ASTRAL_RATE, 0.003, 0.07), 0.72), ASTRAL_RATE


def astral_shutter():
    """Soft damped camera shutter kissed with a faint celesta sparkle."""
    cam, cam_rate = read(HERE + "camera.wav")
    cam_22 = resample(cam, cam_rate, ASTRAL_RATE)
    click = norm(fade(band(cam_22[:int(0.11 * ASTRAL_RATE)], ASTRAL_RATE, 200, 6800), ASTRAL_RATE, 0.002, 0.04), 0.68)
    shimmer = celesta_note(1318.51, 0.24, decay=18.0)
    out = np.zeros(max(len(click), len(shimmer)))
    out[:len(click)] += click
    out[:len(shimmer)] += 0.26 * norm(shimmer, 1.0)
    return norm(fade(out, ASTRAL_RATE, 0.002, 0.06), 0.80), ASTRAL_RATE


def lead(x, rate):
    """Starts with a moment of silence, 0.03 s in all. Windows leaves out the first hundredth of a second
    when it tells Phial what Phial plays, and what is missing there would stay in clips."""
    onset = np.argmax(abs(x) > 0.01 * abs(x).max())
    return np.concatenate([np.zeros(max(0, int(0.03 * rate) - onset)), x]), rate


SOUNDS = (
    ("SHUTTER", shutter),
    ("DROP", drop),
    ("START", lambda: drops(1.0, 1.5)),
    ("STOP", lambda: drops(1.5, 1.0)),
    ("MARK", tick),
    ("ASTRAL_SHUTTER", astral_shutter),
    ("ASTRAL_DROP", astral_clip),
    ("ASTRAL_START", astral_start),
    ("ASTRAL_STOP", astral_stop),
    ("ASTRAL_MARK", astral_mark),
)

with open("recorder/sounds.blood", "w", newline="\n") as f:
    f.write("// Generated by tools/sound.py. Do not edit.\nnamespace recorder\n\n")
    for name, make in SOUNDS:
        path = f"{HERE}{name.lower().replace('_', '-')}.wav"
        write(path, *lead(*make()))
        data = open(path, "rb").read()
        text = "".join("\\x%02x" % b for b in data)
        f.write(f'pub const {name}: [u8; {len(data)}] = b"{text}"\n')
        print(name, len(data), "bytes")
