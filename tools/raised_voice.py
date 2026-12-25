"""Reference for the raised-voice detector in clip/raised.blood, for tuning it on recordings.

    python tools/raised_voice.py <recording>...

Prints when each recording's first audio track would trigger at Low, Medium and High. The speech
check done by the classifier is left out, so music and game audio trigger more here than in Phial.
Needs numpy and ffmpeg.
"""
import subprocess
import sys

import numpy as np

FFT, HOP, BLOCK, WINDOW = 1024, 320, 25, 250
LAG_LO, LAG_HI = 26, 213
BASE_FRAMES, BASE_NEEDED = 3000, 250
LEVEL_FLOOR, RAISED_DB, RAISED_PITCH, HZ_MIN, HZ_MAX = -15.0, 2.0, 1.5, 220.0, 320.0
THRESHOLDS = {"Low": 0.26, "Medium": 0.18, "High": 0.13}
COOLDOWN = 21.0

HANN = np.hanning(FFT).astype(np.float32)
HANN_AC = np.fft.irfft(np.abs(np.fft.rfft(HANN)) ** 2)[: LAG_HI + 1]


def load(path):
    """32 kHz mono, averaged in pairs down to 16 kHz as the recorder does."""
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-ac", "1", "-ar", "32000", "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout, dtype="<f4")
    return x[: len(x) // 2 * 2].reshape(-1, 2).mean(1)


def frames(x):
    """Per 20 ms: 1-4 kHz level in dB and pitch lag (0 when unvoiced)."""
    windows = np.lib.stride_tricks.sliding_window_view(x, FFT)[::HOP]
    levels, lags = [], []
    for start in range(0, len(windows), 4096):
        power = np.abs(np.fft.rfft(windows[start : start + 4096] * HANN)) ** 2
        level = 10 * np.log10(power[:, 64:256].sum(1) + 1e-9)
        power[:, :5] = 0
        power[:, 116:] = 0
        ac = np.fft.irfft(power)[:, : LAG_HI + 1] / HANN_AC
        mid = ac[:, LAG_LO:LAG_HI]
        near = (mid >= 0.9 * mid.max(1, keepdims=True)) & (mid >= ac[:, LAG_LO - 1 : LAG_HI - 1]) & (mid >= ac[:, LAG_LO + 1 : LAG_HI + 1])
        lag = near.argmax(1) + LAG_LO
        voiced = near.any(1) & (np.take_along_axis(ac, lag[:, None], 1)[:, 0] > 0.5 * ac[:, 0]) & (level > LEVEL_FLOOR)
        levels.append(level)
        lags.append(np.where(voiced, lag, 0))
    return np.concatenate(levels), np.concatenate(lags)


def shares(x):
    """Raised share of the last 5 s, updated every 0.5 s."""
    level, lag = frames(x)
    voiced = np.flatnonzero(lag)
    base_level, base_lag = level[voiced], lag[voiced]
    raised = np.zeros(len(lag), bool)
    for start in range(0, len(lag), BLOCK):
        known = np.searchsorted(voiced, start)
        if known < BASE_NEEDED:
            continue
        past = slice(max(0, known - BASE_FRAMES), known)
        hz = np.clip(16000 / np.median(base_lag[past]) * RAISED_PITCH, HZ_MIN, HZ_MAX)
        now = slice(start, start + BLOCK)
        raised[now] = (lag[now] > 0) & (16000 / np.maximum(lag[now], 1) > hz) & (level[now] > np.median(base_level[past]) + RAISED_DB)
    total = np.concatenate([[0], np.cumsum(raised)])
    ends = np.arange(BLOCK, len(lag) + 1, BLOCK)
    return (ends * HOP + FFT - HOP) / 16000, (total[ends] - total[np.maximum(0, ends - WINDOW)]) / WINDOW


def triggers(times, values, threshold):
    out, ready = [], 0.0
    for t, v in zip(times, values):
        if v >= threshold and t >= ready:
            out.append(t)
            ready = t + COOLDOWN
    return out


if __name__ == "__main__":
    for path in sys.argv[1:]:
        times, values = shares(load(path))
        print(path)
        for name, threshold in THRESHOLDS.items():
            print(f"  {name:7s}", " ".join(f"{int(t) // 60}:{t % 60:04.1f}" for t in triggers(times, values, threshold)) or "-")
