"""Exports Florian Schmid's EfficientAT `mn04_as` (AudioSet MobileNetV3, MIT License) to Phial's
compact INT8 binary format (`VEAT1`, ~751 KB).

Usage:
    uv run --with torch --with numpy python tools/efficientat.py [path/to/mn04_as_mAP_432.pt] [out/efficientat.bin]

Without arguments, downloads `mn04_as_mAP_432.pt` from EfficientAT GitHub Releases (if not cached
in `out/`) and writes `out/efficientat.bin`. BatchNorm layers (`eps=1e-3`) are folded into conv
weights and biases, every Conv2d/Linear op is per-output-channel symmetric INT8 quantized, and the
527-class AudioSet head is sliced down to the 16 classes used by Phial's Auto Clips detector.

Binary format (`VEAT1`, little-endian):
    Header (28 bytes):
        magic:       4 bytes  "VEAT"
        version:     u32      1
        num_classes: u32      16
        c0_ch:       u32      8
        last_ch:     u32      384
        fc1_ch:      u32      512
        num_blocks:  u32      15
    Block descriptors (`num_blocks * 12` bytes, each `<HHHHBBBB`):
        in_ch, exp_ch, out_ch, sq_ch (0 if no SE), kernel (3|5), stride (1|2), act (0=ReLU, 1=HS), res (0|1)
    Body (quantized ops in forward order):
        conv0:       [c0_ch, 3, 3]
        per block:   [expand PW if exp_ch != in_ch], dw [k, k, exp_ch], [se_fc1, se_fc2 if sq_ch > 0], proj PW
        conv_last:   PW [last_ch, final_block_out_ch]
        fc1:         Dense [fc1_ch, last_ch]
        fc2:         Dense [num_classes, fc1_ch]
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

import numpy as np
import torch

MODEL_URL = "https://github.com/fschmid56/EfficientAT/releases/download/v0.0.1/mn04_as_mAP_432.pt"
BN_EPSILON = 1e-3  # PyTorch nn.BatchNorm2d default (used by MobileNetV3 / EfficientAT)

# 16 AudioSet-527 class indices (from EfficientAT metadata/class_labels_indices.csv):
#   0..4   Laughter family
#   5..10  Shouting / cheering / excitement family
#   11..15 Context / negative veto classes
SELECTED_CLASSES = [
    (16, "Laughter"),
    (18, "Giggle"),
    (19, "Snicker"),
    (20, "Belly laugh"),
    (21, "Chuckle, chortle"),
    (8, "Shout"),
    (10, "Whoop"),
    (11, "Yell"),
    (14, "Screaming"),
    (66, "Cheering"),
    (44, "Gasp"),
    (0, "Speech"),
    (137, "Music"),
    (47, "Cough"),
    (49, "Sneeze"),
    (426, "Explosion"),
]

# Exact MobileNetV3-Large block specs for EfficientAT (stride, kernel, act: 0=ReLU / 1=Hardswish, has_se)
BLOCK_SPECS = [
    (1, 3, 0, False),  # features.1
    (2, 3, 0, False),  # features.2
    (1, 3, 0, False),  # features.3
    (2, 5, 0, True),   # features.4
    (1, 5, 0, True),   # features.5
    (1, 5, 0, True),   # features.6
    (2, 3, 1, False),  # features.7
    (1, 3, 1, False),  # features.8
    (1, 3, 1, False),  # features.9
    (1, 3, 1, False),  # features.10
    (1, 3, 1, True),   # features.11
    (1, 3, 1, True),   # features.12
    (2, 5, 1, True),   # features.13
    (1, 5, 1, True),   # features.14
    (1, 5, 1, True),   # features.15
]


def fold_conv_bn(sd, conv_prefix, bn_prefix):
    """Folds PyTorch Conv2d (bias=False) + BatchNorm2d(eps=1e-3, affine=True) into (w, bias)."""
    w = sd[f"{conv_prefix}.weight"].detach().float().numpy()
    gamma = sd[f"{bn_prefix}.weight"].detach().float().numpy()
    beta = sd[f"{bn_prefix}.bias"].detach().float().numpy()
    mean = sd[f"{bn_prefix}.running_mean"].detach().float().numpy()
    var = sd[f"{bn_prefix}.running_var"].detach().float().numpy()
    inv_std = gamma / np.sqrt(var + BN_EPSILON)
    w_folded = w * inv_std.reshape((-1,) + (1,) * (w.ndim - 1))
    b_folded = beta - mean * inv_std
    return w_folded.astype(np.float32), b_folded.astype(np.float32)


def quantize_per_channel(w, axis):
    """Symmetric per-output-channel INT8 quantization along `axis`."""
    axes = tuple(i for i in range(w.ndim) if i != axis)
    max_abs = np.max(np.abs(w), axis=axes)
    scales = np.where(max_abs > 0.0, max_abs / 127.0, 1.0).astype(np.float32)
    shape = [1] * w.ndim
    shape[axis] = -1
    q = np.clip(np.rint(w / scales.reshape(shape)), -127, 127).astype(np.int8)
    return scales, q


def extract_model(pt_path):
    """Extracts header metadata, block descriptors, and quantized ops from an EfficientAT `.pt`."""
    sd = torch.load(pt_path, map_location="cpu", weights_only=True)
    ops = []

    # features.0: Conv2d(1 -> c0_ch, k=3, s=2, p=1) + BN + Hardswish
    w0, b0 = fold_conv_bn(sd, "features.0.0", "features.0.1")
    c0_ch = int(w0.shape[0])
    w0_v = w0[:, 0, :, :].copy()  # [c0_ch, 3, 3]
    sc, q = quantize_per_channel(w0_v, axis=0)
    ops.append(("conv0", w0_v, b0, sc, q))

    blocks = []
    in_ch = c0_ch
    for idx, (stride, kernel, act, has_se) in enumerate(BLOCK_SPECS, start=1):
        prefix = f"features.{idx}.block"
        sub = 0
        # Optional expand 1x1 PW (present when block.0 is a 1x1 conv, absent on features.1)
        w_first = sd[f"{prefix}.0.0.weight"]
        if w_first.shape[2] == 1 and w_first.shape[3] == 1:
            ew, eb = fold_conv_bn(sd, f"{prefix}.{sub}.0", f"{prefix}.{sub}.1")
            exp_ch = int(ew.shape[0])
            ew_v = ew[:, :, 0, 0].copy()  # [exp_ch, in_ch]
            esc, eq = quantize_per_channel(ew_v, axis=0)
            ops.append((f"b{idx}_exp", ew_v, eb, esc, eq))
            sub += 1
        else:
            exp_ch = in_ch

        # Depthwise k x k
        dw, db = fold_conv_bn(sd, f"{prefix}.{sub}.0", f"{prefix}.{sub}.1")
        assert dw.shape[0] == exp_ch and dw.shape[2] == kernel
        dw_v = np.transpose(dw[:, 0, :, :], (1, 2, 0)).copy()  # [k, k, exp_ch]
        dsc, dq = quantize_per_channel(dw_v, axis=2)
        ops.append((f"b{idx}_dw", dw_v, db, dsc, dq))
        sub += 1

        # Optional Squeeze-and-Excitation
        sq_ch = 0
        if has_se:
            se_pre = f"{prefix}.{sub}.conc_se_layers.0"
            sw1 = sd[f"{se_pre}.fc1.weight"].detach().float().numpy().copy()  # [sq_ch, exp_ch]
            sb1 = sd[f"{se_pre}.fc1.bias"].detach().float().numpy().copy()
            sq_ch = int(sw1.shape[0])
            s1sc, s1q = quantize_per_channel(sw1, axis=0)
            ops.append((f"b{idx}_se1", sw1, sb1, s1sc, s1q))

            sw2 = sd[f"{se_pre}.fc2.weight"].detach().float().numpy().copy()  # [exp_ch, sq_ch]
            sb2 = sd[f"{se_pre}.fc2.bias"].detach().float().numpy().copy()
            s2sc, s2q = quantize_per_channel(sw2, axis=0)
            ops.append((f"b{idx}_se2", sw2, sb2, s2sc, s2q))
            sub += 1

        # Project 1x1 PW (linear, no activation)
        pw, pb = fold_conv_bn(sd, f"{prefix}.{sub}.0", f"{prefix}.{sub}.1")
        out_ch = int(pw.shape[0])
        pw_v = pw[:, :, 0, 0].copy()  # [out_ch, exp_ch]
        psc, pq = quantize_per_channel(pw_v, axis=0)
        ops.append((f"b{idx}_proj", pw_v, pb, psc, pq))

        res = 1 if (stride == 1 and in_ch == out_ch) else 0
        blocks.append((in_ch, exp_ch, out_ch, sq_ch, kernel, stride, act, res))
        in_ch = out_ch

    # features.16: Conv2d(in_ch -> last_ch, k=1, s=1) + BN + Hardswish
    lw, lb = fold_conv_bn(sd, "features.16.0", "features.16.1")
    last_ch = int(lw.shape[0])
    lw_v = lw[:, :, 0, 0].copy()  # [last_ch, in_ch]
    lsc, lq = quantize_per_channel(lw_v, axis=0)
    ops.append(("conv_last", lw_v, lb, lsc, lq))

    # classifier.2: Linear(last_ch -> fc1_ch) + Hardswish
    fw1 = sd["classifier.2.weight"].detach().float().numpy().copy()
    fb1 = sd["classifier.2.bias"].detach().float().numpy().copy()
    fc1_ch = int(fw1.shape[0])
    f1sc, f1q = quantize_per_channel(fw1, axis=0)
    ops.append(("fc1", fw1, fb1, f1sc, f1q))

    # classifier.5: Linear(fc1_ch -> 527) -> slice to SELECTED_CLASSES
    indices = [c[0] for c in SELECTED_CLASSES]
    fw2 = sd["classifier.5.weight"].detach().float().numpy()[indices].copy()
    fb2 = sd["classifier.5.bias"].detach().float().numpy()[indices].copy()
    f2sc, f2q = quantize_per_channel(fw2, axis=0)
    ops.append(("fc2", fw2, fb2, f2sc, f2q))

    meta = (c0_ch, last_ch, fc1_ch, len(blocks))
    return meta, blocks, ops


def write_veat1(meta, blocks, ops, out_path):
    c0_ch, last_ch, fc1_ch, num_blocks = meta
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(struct.pack("<4sIIIIII", b"VEAT", 1, len(SELECTED_CLASSES), c0_ch, last_ch, fc1_ch, num_blocks))
        for b in blocks:
            f.write(struct.pack("<HHHHBBBB", *b))
        for _name, _w, bias, scales, q in ops:
            f.write(scales.astype("<f4").tobytes())
            f.write(bias.astype("<f4").tobytes())
            f.write(q.astype("i1").tobytes())
    return os.path.getsize(out_path)


# ---- Pure-NumPy Reference (Matches EfficientAT AugmentMelSTFT + MobileNetV3) ------------------

def kaldi_mel_banks(num_bins=128, n_fft=1024, sr=32000, low_freq=0.0, high_freq=15000.0):
    mel = lambda f: 1127.0 * np.log(1.0 + f / 700.0)
    num_fft_bins = n_fft // 2
    fft_bin_width = sr / n_fft
    mel_low = mel(low_freq)
    mel_high = mel(high_freq)
    mel_delta = (mel_high - mel_low) / (num_bins + 1)
    bins = np.zeros((num_bins, num_fft_bins + 1), dtype=np.float32)
    freqs = np.arange(num_fft_bins, dtype=np.float32) * fft_bin_width
    mels = mel(freqs)
    for b in range(num_bins):
        left = mel_low + b * mel_delta
        center = mel_low + (b + 1) * mel_delta
        right = mel_low + (b + 2) * mel_delta
        up = (mels - left) / (center - left)
        dn = (right - mels) / (right - center)
        bins[b, :num_fft_bins] = np.maximum(0.0, np.minimum(up, dn))
    return bins


def log_mel_patch_32k(samples_32k):
    """Exact AugmentMelSTFT for a 32 kHz mono signal -> `(128, T)` float32."""
    # Pre-emphasis: conv1d with [-0.97, 1.0], no padding -> len = N - 1
    pre = (samples_32k[1:] - 0.97 * samples_32k[:-1]).astype(np.float32)
    # torch.stft(..., n_fft=1024, hop_length=320, win_length=800, center=True, window=hann(800, periodic=False))
    padded = np.pad(pre, (512, 512), mode="reflect")
    win = (0.5 - 0.5 * np.cos(2.0 * np.pi * np.arange(800) / 799.0)).astype(np.float32)
    full_win = np.zeros(1024, dtype=np.float32)
    full_win[112:912] = win  # (1024 - 800) // 2 = 112

    num_frames = 1 + (len(padded) - 1024) // 320
    stride = padded.strides[0]
    frames = np.lib.stride_tricks.as_strided(
        padded, shape=(num_frames, 1024), strides=(stride * 320, stride)
    )
    spec = np.fft.rfft(frames * full_win[None, :], n=1024, axis=1)
    power = (spec.real ** 2 + spec.imag ** 2).astype(np.float32)  # (T, 513)
    mel_basis = kaldi_mel_banks()  # (128, 513)
    mel = mel_basis @ power.T  # (128, T)
    return ((np.log(mel + 1e-5) + 4.5) / 5.0).astype(np.float32)


def hardswish(x):
    return x * np.clip(x + 3.0, 0.0, 6.0) / 6.0


def apply_act(x, act):
    if act == 0:
        return np.maximum(x, 0.0)
    if act == 1:
        return hardswish(x)
    return x


def run_forward(patch_ft, blocks, ops, quantized=False):
    """Runs MobileNetV3 forward pass on `(H=128, W=T)` normalized log-mel patch."""
    op_idx = 0

    def next_op():
        nonlocal op_idx
        name, w_f32, bias, scales, q = ops[op_idx]
        op_idx += 1
        if quantized:
            if w_f32.ndim == 3 and name.endswith("_dw"):
                w = q.astype(np.float32) * scales[None, None, :]
            elif w_f32.ndim == 3:
                w = q.astype(np.float32) * scales[:, None, None]
            else:
                w = q.astype(np.float32) * scales[:, None]
        else:
            w = w_f32
        return w, bias

    # conv0: k=3, s=2, p=1, Hardswish
    w0, b0 = next_op()
    h, wd = patch_ft.shape
    oh, ow = (h + 2 - 3) // 2 + 1, (wd + 2 - 3) // 2 + 1
    x = np.zeros((oh, ow, len(b0)), dtype=np.float32)
    for r in range(oh):
        for c in range(ow):
            acc = b0.copy()
            for kh in range(3):
                ir = r * 2 + kh - 1
                if ir < 0 or ir >= h:
                    continue
                for kw in range(3):
                    ic = c * 2 + kw - 1
                    if ic < 0 or ic >= wd:
                        continue
                    acc += patch_ft[ir, ic] * w0[:, kh, kw]
            x[r, c] = hardswish(acc)

    for in_ch, exp_ch, out_ch, sq_ch, kernel, stride, act, res in blocks:
        shortcut = x
        if exp_ch != in_ch:
            ew, eb = next_op()
            hh, ww, _ = x.shape
            x = apply_act(x.reshape(-1, in_ch) @ ew.T + eb[None, :], act).reshape(hh, ww, exp_ch)

        dw, db = next_op()
        hh, ww, ch = x.shape
        pad = kernel // 2
        oh, ow = (hh + 2 * pad - kernel) // stride + 1, (ww + 2 * pad - kernel) // stride + 1
        out = np.zeros((oh, ow, ch), dtype=np.float32)
        for r in range(oh):
            for c in range(ow):
                acc = db.copy()
                for kh in range(kernel):
                    ir = r * stride + kh - pad
                    if ir < 0 or ir >= hh:
                        continue
                    for kw in range(kernel):
                        ic = c * stride + kw - pad
                        if ic < 0 or ic >= ww:
                            continue
                        acc += x[ir, ic] * dw[kh, kw]
                out[r, c] = apply_act(acc, act)
        x = out

        if sq_ch > 0:
            sw1, sb1 = next_op()
            sw2, sb2 = next_op()
            s = x.mean(axis=(0, 1))
            s = np.maximum(s @ sw1.T + sb1, 0.0)
            s = 1.0 / (1.0 + np.exp(-(s @ sw2.T + sb2)))
            x = x * s[None, None, :]

        pw, pb = next_op()
        hh, ww, _ = x.shape
        x = (x.reshape(-1, exp_ch) @ pw.T + pb[None, :]).reshape(hh, ww, out_ch)
        if res:
            x = x + shortcut

    lw, lb = next_op()
    hh, ww, c_last_in = x.shape
    x = hardswish(x.reshape(-1, c_last_in) @ lw.T + lb[None, :]).reshape(hh, ww, len(lb))

    emb = x.mean(axis=(0, 1))
    fw1, fb1 = next_op()
    emb = hardswish(emb @ fw1.T + fb1)
    fw2, fb2 = next_op()
    logits = emb @ fw2.T + fb2
    return 1.0 / (1.0 + np.exp(-logits))


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pt_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, "out", "mn04_as_mAP_432.pt")
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, "out", "efficientat.bin")
    if not os.path.exists(pt_path):
        os.makedirs(os.path.dirname(os.path.abspath(pt_path)), exist_ok=True)
        print(f"Downloading {MODEL_URL} -> {pt_path} ...")
        urllib.request.urlretrieve(MODEL_URL, pt_path)

    meta, blocks, ops = extract_model(pt_path)
    size = write_veat1(meta, blocks, ops, out_path)
    sha = hashlib.sha256(open(out_path, "rb").read()).hexdigest()
    print(f"Wrote {out_path} ({size:,} bytes = {size/1024:.1f} KB, {len(ops)} ops, sha256={sha})")

    # Verify FP32 vs INT8 on a deterministic 2.0-second synthetic voice-like waveform (64,000 samples @ 32 kHz)
    n = 64_000
    t = np.arange(n, dtype=np.float32) / 32_000.0
    env = np.maximum(0.0, np.sin(2.0 * np.pi * 5.0 * t)) ** 2
    sig = (0.35 * env * (
        np.sin(2.0 * np.pi * 440.0 * t)
        + 0.5 * np.sin(2.0 * np.pi * 880.0 * t)
        + 0.25 * np.sin(2.0 * np.pi * 1320.0 * t)
    )).astype(np.float32)
    patch = log_mel_patch_32k(sig)
    p_f32 = run_forward(patch, blocks, ops, quantized=False)
    p_i8 = run_forward(patch, blocks, ops, quantized=True)
    max_diff = float(np.max(np.abs(p_f32 - p_i8)))
    print(f"Patch shape={patch.shape} mean={patch.mean():.6f} [0,0]={patch[0,0]:.6f} [64,100]={patch[64,100]:.6f}")
    print(f"Max f32 vs INT8 probability diff: {max_diff:.6f}")
    for i, (_idx, name) in enumerate(SELECTED_CLASSES):
        print(f"  [{i:2d}] {name:18s}: f32={p_f32[i]:.6f}  i8={p_i8[i]:.6f}")


if __name__ == "__main__":
    main()
