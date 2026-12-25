"""Exports Google's YAMNet (AudioSet, Apache 2.0) to Vial's compact INT8 binary format.

Usage:
    uv run --with h5py --with numpy python tools/yamnet.py [path/to/yamnet.h5] [out/yamnet.bin]

Without arguments, downloads `yamnet.h5` from Google Storage (if not cached in build/) and writes
`assets/yamnet.bin`. BatchNorm parameters are folded into each convolution's weights and biases,
weights are per-output-channel symmetric INT8 quantized, and the 521-class classifier head is
sliced down to the 16 AudioSet classes relevant to voice excitement and false-positive vetoes.

Binary format (`VYM1`, little-endian):
    Header (16 bytes):
        magic:       4 bytes  "VYM1"
        version:     u32      1
        num_classes: u32      16
        reserved:    u32      0
    Body (28 ops in exact YAMNet MobileNetV1 order):
        1x  layer1 conv (3x3, stride 2, 1 -> 32)       layout: [out_ch, 3, 3]
        13x (depthwise 3x3 + pointwise 1x1)             dw: [3, 3, ch], pw: [out_ch, in_ch]
        1x  classifier dense (1024 -> 16)               layout: [16, 1024]
    Each op stores:
        scales:  [f32; out_ch]
        biases:  [f32; out_ch]
        weights: [i8;  weight_count]
"""
import hashlib
import os
import struct
import sys
import urllib.request
import h5py
import numpy as np

YAMNET_URL = "https://storage.googleapis.com/audioset/yamnet.h5"
BN_EPSILON = 1e-4

# Exact MobileNetV1 layer definitions from tensorflow/models/research/audioset/yamnet/yamnet.py
LAYER_DEFS = [
    ("conv", 2, 1, 32),
    ("sep", 1, 32, 64),
    ("sep", 2, 64, 128),
    ("sep", 1, 128, 128),
    ("sep", 2, 128, 256),
    ("sep", 1, 256, 256),
    ("sep", 2, 256, 512),
    ("sep", 1, 512, 512),
    ("sep", 1, 512, 512),
    ("sep", 1, 512, 512),
    ("sep", 1, 512, 512),
    ("sep", 1, 512, 512),
    ("sep", 2, 512, 1024),
    ("sep", 1, 1024, 1024),
]

# 16 AudioSet class indices selected from yamnet_class_map.csv:
#   0..4   Laughter family
#   5..10  Shouting / cheering / excitement family
#   11..15 Context / negative veto classes
SELECTED_CLASSES = [
    (13, "Laughter"),
    (15, "Giggle"),
    (16, "Snicker"),
    (17, "Belly laugh"),
    (18, "Chuckle, chortle"),
    (6, "Shout"),
    (8, "Whoop"),
    (9, "Yell"),
    (11, "Screaming"),
    (61, "Cheering"),
    (39, "Gasp"),
    (0, "Speech"),
    (132, "Music"),
    (42, "Cough"),
    (44, "Sneeze"),
    (420, "Explosion"),
]


def load_ds(h5, path):
    return np.array(h5[path], dtype=np.float32)


def fold_bn(w, beta, mean, var):
    """Folds BatchNormalization(center=True, scale=False, eps=1e-4) into conv weights and bias."""
    inv_std = 1.0 / np.sqrt(var + BN_EPSILON)
    bias = beta - mean * inv_std
    return w, inv_std, bias


def quantize_per_channel(w_2d_or_nd, axis):
    """Symmetric per-output-channel INT8 quantization along `axis`."""
    axes = tuple(i for i in range(w_2d_or_nd.ndim) if i != axis)
    max_abs = np.max(np.abs(w_2d_or_nd), axis=axes)
    scales = np.where(max_abs > 0.0, max_abs / 127.0, 1.0).astype(np.float32)
    shape = [1] * w_2d_or_nd.ndim
    shape[axis] = -1
    q = np.clip(np.rint(w_2d_or_nd / scales.reshape(shape)), -127, 127).astype(np.int8)
    return scales, q


def extract_ops(h5_path):
    """Returns a list of (kind, stride, in_ch, out_ch, w_f32, bias_f32, scales_f32, q_i8)."""
    ops = []
    with h5py.File(h5_path, "r") as h5:
        for idx, (kind, stride, in_ch, out_ch) in enumerate(LAYER_DEFS, start=1):
            name = f"layer{idx}"
            if kind == "conv":
                k = load_ds(h5, f"{name}/conv/{name}/conv/kernel:0")  # (3, 3, 1, 32)
                beta = load_ds(h5, f"{name}/conv/bn/{name}/conv/bn/beta:0")
                mean = load_ds(h5, f"{name}/conv/bn/{name}/conv/bn/moving_mean:0")
                var = load_ds(h5, f"{name}/conv/bn/{name}/conv/bn/moving_variance:0")
                _, inv_std, bias = fold_bn(k, beta, mean, var)
                # Layout: [out_ch, 3, 3]
                w = np.transpose(k[:, :, 0, :] * inv_std.reshape(1, 1, -1), (2, 0, 1)).copy()
                scales, q = quantize_per_channel(w, axis=0)
                ops.append(("conv", stride, in_ch, out_ch, w, bias.astype(np.float32), scales, q))
            else:
                # Depthwise 3x3
                dk = load_ds(h5, f"{name}/depthwise_conv/{name}/depthwise_conv/depthwise_kernel:0")  # (3, 3, C, 1)
                dbeta = load_ds(h5, f"{name}/depthwise_conv/bn/{name}/depthwise_conv/bn/beta:0")
                dmean = load_ds(h5, f"{name}/depthwise_conv/bn/{name}/depthwise_conv/bn/moving_mean:0")
                dvar = load_ds(h5, f"{name}/depthwise_conv/bn/{name}/depthwise_conv/bn/moving_variance:0")
                _, dinv, dbias = fold_bn(dk, dbeta, dmean, dvar)
                # Layout: [3, 3, C]
                dw = (dk[:, :, :, 0] * dinv.reshape(1, 1, -1)).copy()
                dscales, dq = quantize_per_channel(dw, axis=2)
                ops.append(("dw", stride, in_ch, in_ch, dw, dbias.astype(np.float32), dscales, dq))

                # Pointwise 1x1
                pk = load_ds(h5, f"{name}/pointwise_conv/{name}/pointwise_conv/kernel:0")  # (1, 1, Cin, Cout)
                pbeta = load_ds(h5, f"{name}/pointwise_conv/bn/{name}/pointwise_conv/bn/beta:0")
                pmean = load_ds(h5, f"{name}/pointwise_conv/bn/{name}/pointwise_conv/bn/moving_mean:0")
                pvar = load_ds(h5, f"{name}/pointwise_conv/bn/{name}/pointwise_conv/bn/moving_variance:0")
                _, pinv, pbias = fold_bn(pk, pbeta, pmean, pvar)
                # Layout: [Cout, Cin]
                pw = np.transpose(pk[0, 0, :, :] * pinv.reshape(1, -1), (1, 0)).copy()
                pscales, pq = quantize_per_channel(pw, axis=0)
                ops.append(("pw", 1, in_ch, out_ch, pw, pbias.astype(np.float32), pscales, pq))

        # Classifier dense (1024, 521) -> slice to SELECTED_CLASSES
        ck = load_ds(h5, "logits/logits/kernel:0")
        cb = load_ds(h5, "logits/logits/bias:0")
        indices = [c[0] for c in SELECTED_CLASSES]
        cw = np.transpose(ck[:, indices], (1, 0)).copy()  # [16, 1024]
        cb_sel = cb[indices].astype(np.float32).copy()
        cscales, cq = quantize_per_channel(cw, axis=0)
        ops.append(("dense", 1, 1024, len(SELECTED_CLASSES), cw, cb_sel, cscales, cq))
    return ops


def write_vym1(ops, out_path):
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(struct.pack("<4sIII", b"VYM1", 1, len(SELECTED_CLASSES), 0))
        for _kind, _stride, _in_ch, _out_ch, _w, bias, scales, q in ops:
            f.write(scales.astype("<f4").tobytes())
            f.write(bias.astype("<f4").tobytes())
            f.write(q.astype("i1").tobytes())
    return os.path.getsize(out_path)


# ---- Pure-NumPy reference implementation for verification -------------------------------------

def mel_matrix():
    num_mel = 64
    num_spec = 257
    freqs = np.linspace(0.0, 8000.0, num_spec, dtype=np.float32)[1:]
    to_mel = lambda f: 1127.0 * np.log(1.0 + f / 700.0)
    spec_mel = to_mel(freqs)[:, None]
    edges = np.linspace(to_mel(125.0), to_mel(7500.0), num_mel + 2, dtype=np.float32)
    lo = edges[:-2][None, :]
    mid = edges[1:-1][None, :]
    hi = edges[2:][None, :]
    w = np.maximum(0.0, np.minimum((spec_mel - lo) / (mid - lo), (hi - spec_mel) / (hi - mid)))
    return np.vstack([np.zeros((1, num_mel), dtype=np.float32), w]).astype(np.float32)


def log_mel_patch(samples_16k):
    """Computes a (96, 64) YAMNet log-mel spectrogram patch from >= 15,600 16 kHz samples."""
    hann = (0.5 - 0.5 * np.cos(2.0 * np.pi * np.arange(400) / 400.0)).astype(np.float32)
    mm = mel_matrix()
    patch = np.zeros((96, 64), dtype=np.float32)
    for t in range(96):
        frame = np.zeros(512, dtype=np.float32)
        frame[:400] = samples_16k[t * 160 : t * 160 + 400] * hann
        mag = np.abs(np.fft.rfft(frame)).astype(np.float32)
        patch[t] = np.log(mag @ mm + 0.001)
    return patch


def run_forward(patch, ops, quantized=False):
    x = patch.astype(np.float32)  # (96, 64)
    for kind, stride, in_ch, out_ch, w_f32, bias, scales, q in ops:
        if kind == "conv":
            w = (q.astype(np.float32) * scales[:, None, None]) if quantized else w_f32
            h, wd = x.shape
            oh, ow = h // stride, wd // stride
            out = np.zeros((oh, ow, out_ch), dtype=np.float32)
            # TF 'same' padding with k=3, s=2 on even dims: pad_top=0, pad_bottom=1
            for r in range(oh):
                for c in range(ow):
                    acc = bias.copy()
                    for kh in range(3):
                        ir = r * stride + kh
                        if ir >= h:
                            continue
                        for kw in range(3):
                            ic = c * stride + kw
                            if ic >= wd:
                                continue
                            acc += x[ir, ic] * w[:, kh, kw]
                    out[r, c] = np.maximum(acc, 0.0)
            x = out
        elif kind == "dw":
            w = (q.astype(np.float32) * scales[None, None, :]) if quantized else w_f32
            h, wd, ch = x.shape
            oh, ow = h // stride, wd // stride
            pad = 0 if stride == 2 else 1
            out = np.zeros((oh, ow, ch), dtype=np.float32)
            for r in range(oh):
                for c in range(ow):
                    acc = bias.copy()
                    for kh in range(3):
                        ir = r * stride + kh - pad
                        if ir < 0 or ir >= h:
                            continue
                        for kw in range(3):
                            ic = c * stride + kw - pad
                            if ic < 0 or ic >= wd:
                                continue
                            acc += x[ir, ic] * w[kh, kw]
                    out[r, c] = np.maximum(acc, 0.0)
            x = out
        elif kind == "pw":
            w = (q.astype(np.float32) * scales[:, None]) if quantized else w_f32
            h, wd, _ = x.shape
            flat = x.reshape(-1, in_ch)
            out = np.maximum(flat @ w.T + bias[None, :], 0.0)
            x = out.reshape(h, wd, out_ch)
        elif kind == "dense":
            w = (q.astype(np.float32) * scales[:, None]) if quantized else w_f32
            emb = x.mean(axis=(0, 1))
            logits = emb @ w.T + bias
            return 1.0 / (1.0 + np.exp(-logits))
    raise RuntimeError("No dense layer found")


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    h5_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, "out", "yamnet.h5")
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, "assets", "yamnet.bin")
    if not os.path.exists(h5_path):
        os.makedirs(os.path.dirname(os.path.abspath(h5_path)), exist_ok=True)
        print(f"Downloading {YAMNET_URL} -> {h5_path} ...")
        urllib.request.urlretrieve(YAMNET_URL, h5_path)
    ops = extract_ops(h5_path)
    size = write_vym1(ops, out_path)
    sha = hashlib.sha256(open(out_path, "rb").read()).hexdigest()
    print(f"Wrote {out_path} ({size:,} bytes, {len(ops)} ops, sha256={sha})")

    # Verify float32 vs INT8 accuracy on deterministic test waveforms
    n = 15600
    t = np.arange(n, dtype=np.float32) / 16000.0
    # Synthetic modulated laughter-like harmonic bursts (5 Hz envelope over 450 Hz + harmonics)
    env = np.maximum(0.0, np.sin(2.0 * np.pi * 5.0 * t)) ** 2
    sig = (0.35 * env * (np.sin(2.0 * np.pi * 440.0 * t) + 0.5 * np.sin(2.0 * np.pi * 880.0 * t) + 0.25 * np.sin(2.0 * np.pi * 1320.0 * t))).astype(np.float32)
    patch = log_mel_patch(sig)
    p_f32 = run_forward(patch, ops, quantized=False)
    p_i8 = run_forward(patch, ops, quantized=True)
    max_diff = float(np.max(np.abs(p_f32 - p_i8)))
    print(f"Patch mean={patch.mean():.6f} [0,0]={patch[0,0]:.6f} [48,32]={patch[48,32]:.6f}")
    print(f"Max f32 vs INT8 probability diff: {max_diff:.6f}")
    for i, (_idx, name) in enumerate(SELECTED_CLASSES):
        print(f"  [{i:2d}] {name:18s}: f32={p_f32[i]:.6f}  i8={p_i8[i]:.6f}")


if __name__ == "__main__":
    main()
