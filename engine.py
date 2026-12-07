"""Melodfy v3.0 Cross-Platform ONNX Piano-to-MIDI Engine (Zero PyTorch, Pure-NumPy Mel-dB, 50% Overlap-Add)."""
from __future__ import annotations

import math
import os
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import mido
import numpy as np
import onnxruntime as ort
import soundfile as sf

SR = 24000
HOP = 256
N_FFT = 2048
N_MELS = 229
F_MIN = 27.5
F_MAX = 11000.0
FPS = SR / HOP  # 93.75 Hz
N_KEYS = 88
CHUNK_SAMPLES = int(8.0 * SR)  # 192,000 samples (8.0s)
STRIDE_SAMPLES = int(4.0 * SR)  # 96,000 samples (4.0s, 50% overlap)
CHUNK_FRAMES = CHUNK_SAMPLES // HOP + 1  # 751 frames
STRIDE_FRAMES = STRIDE_SAMPLES // HOP  # 375 frames

SUPPORTED_EXTENSIONS = (".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aac", ".opus")

MODELS_DIR = Path(__file__).resolve().parent / "models"
DEFAULT_FRONTEND_ONNX: Path | None = None
DEFAULT_BACKBONE_ONNX = MODELS_DIR / "melodfy_v3_int8.onnx"

MODEL_PROFILES = {
    "Melodfy v3 Optimized (INT8 • 36 MB)": MODELS_DIR / "melodfy_v3_int8.onnx",
    "Melodfy v3 Full Precision (FP32 • 89 MB)": MODELS_DIR / "melodfy_v3_fp32.onnx",
}

PRESETS = {
    "Studio / Clean Grand": (0.35, 0.45),
    "Phone Mic / Noisy Room": (0.32, 0.40),
    "Virtuoso / Fast Passages": (0.30, 0.38),
}


def _build_mel_fb_htk() -> np.ndarray:
    """Exact HTK mel filterbank matching torchaudio.transforms.MelSpectrogram(24k, n_fft=2048, n_mels=229)."""
    def hz_to_mel(f):
        return 2595.0 * np.log10(1.0 + f / 700.0)

    def mel_to_hz(m):
        return 700.0 * (10.0 ** (m / 2595.0) - 1.0)

    all_freqs = np.linspace(0.0, SR / 2.0, N_FFT // 2 + 1, dtype=np.float64)
    m_pts = np.linspace(hz_to_mel(F_MIN), hz_to_mel(F_MAX), N_MELS + 2, dtype=np.float64)
    f_pts = mel_to_hz(m_pts)
    f_diff = f_pts[1:] - f_pts[:-1]
    slopes = f_pts[None, :] - all_freqs[:, None]
    down_slopes = (-slopes[:, :-2]) / f_diff[:-1][None, :]
    up_slopes = slopes[:, 2:] / f_diff[1:][None, :]
    return np.maximum(0.0, np.minimum(down_slopes, up_slopes)).T.astype(np.float32)


_MEL_FB_T = _build_mel_fb_htk()
_HANN_WIN = np.hanning(N_FFT + 1)[:-1].astype(np.float32)


def extract_mel_db_numpy(audio: np.ndarray) -> np.ndarray:
    """Compute (1, 229, T) 10*log10 Mel spectrogram matching Stage 13.8 MelDeltaFrontend."""
    pad = N_FFT // 2
    x = np.pad(audio.astype(np.float32, copy=False), (pad, pad), mode="reflect")
    frames = np.lib.stride_tricks.sliding_window_view(x, N_FFT)[::HOP]
    spec = np.fft.rfft(frames * _HANN_WIN[None, :], axis=-1)
    pwr = (spec.real ** 2 + spec.imag ** 2).astype(np.float32)
    mel = _MEL_FB_T @ pwr.T
    return (10.0 * np.log10(np.maximum(mel, 1e-10))).astype(np.float32)[None, :, :]


@dataclass
class TranscriptionResult:
    input_path: str
    output_path: str
    audio_s: float
    elapsed_s: float
    rtf: float
    n_notes: int
    n_cc64: int
    provider: str


def detect_available_devices() -> list[tuple[str, str]]:
    """Return user-friendly (label, provider_key) options available on this host."""
    avail = set(ort.get_available_providers())
    devices: list[tuple[str, str]] = [("Auto (Best GPU -> CPU)", "auto")]
    provider_map = [
        ("TensorrtExecutionProvider", "NVIDIA TensorRT GPU"),
        ("CUDAExecutionProvider", "NVIDIA CUDA GPU"),
        ("CoreMLExecutionProvider", "Apple CoreML (Metal / ANE)"),
        ("DmlExecutionProvider", "DirectML GPU (Windows DX12)"),
        ("ROCMExecutionProvider", "AMD ROCm GPU"),
        ("WebGpuExecutionProvider", "WebGPU (Cross-Platform GPU)"),
    ]
    for key, label in provider_map:
        if key in avail:
            devices.append((label, key))
    devices.append(("CPU (Multi-Core)", "CPUExecutionProvider"))
    return devices


def resolve_providers(device_key: str) -> list[str]:
    avail = set(ort.get_available_providers())
    if device_key == "auto":
        order = [
            "CUDAExecutionProvider",
            "CoreMLExecutionProvider",
            "DmlExecutionProvider",
            "ROCMExecutionProvider",
            "WebGpuExecutionProvider",
            "CPUExecutionProvider",
        ]
        chosen = [p for p in order if p in avail]
        return chosen or ["CPUExecutionProvider"]
    if device_key in avail and device_key != "CPUExecutionProvider":
        return [device_key, "CPUExecutionProvider"]
    return ["CPUExecutionProvider"]


def _resample_poly_numpy(x: np.ndarray, up: int, down: int, beta: float = 5.0) -> np.ndarray:
    """Pure-NumPy Kaiser-windowed polyphase FIR resampler (eliminates SciPy dependency)."""
    if up == down:
        return x.astype(np.float32, copy=False)
    x = np.asarray(x, dtype=np.float32)
    n_in = x.shape[0]
    if n_in == 0:
        return x

    # Guard against extreme prime ratios (e.g. non-standard sample rates)
    if max(up, down) > 2000:
        n_out = max(1, int(round(n_in * up / down)))
        xp = np.linspace(0.0, 1.0, n_in, dtype=np.float64)
        xq = np.linspace(0.0, 1.0, n_out, dtype=np.float64)
        return np.interp(xq, xp, x).astype(np.float32)

    max_rate = max(up, down)
    f_c = 1.0 / max_rate
    half_len = 10 * max_rate
    t = np.arange(-half_len, half_len + 1, dtype=np.float64)
    h = up * f_c * np.sinc(f_c * t) * np.kaiser(t.size, beta)
    h = (h / (np.sum(h) / up)).astype(np.float32)

    n_out = (n_in * up + down - 1) // down
    m = np.arange(n_out, dtype=np.int64)
    phase = (m * down) % up
    k_base = (m * down - phase) // up

    r_min = -(half_len // up) - 1
    r_max = (half_len // up) + 1
    out = np.zeros(n_out, dtype=np.float32)
    h_len = h.size
    for r in range(r_min, r_max + 1):
        i_h = half_len + phase + r * up
        k = k_base - r
        valid = (i_h >= 0) & (i_h < h_len) & (k >= 0) & (k < n_in)
        if np.any(valid):
            out[valid] += h[i_h[valid]] * x[k[valid]]
    return out


def _decode_via_pedalboard(path: str) -> tuple[np.ndarray, int]:
    """Self-contained C++ fallback (CoreAudio on macOS, Media Foundation on Windows, JUCE codecs) for .m4a/.aac."""
    from pedalboard.io import AudioFile

    with AudioFile(path).resampled_to(SR) as f:
        audio = f.read(f.frames)  # shape: (channels, frames), float32
    if audio.ndim == 2:
        arr = audio.mean(axis=0).astype(np.float32, copy=False)
    else:
        arr = audio.astype(np.float32, copy=False)
    return arr, SR


def load_audio_mono_24k(audio_path: str | Path) -> np.ndarray:
    """Load any supported audio file as mono float32 @ 24 kHz, track-normalized to 0.85 peak."""
    path = str(audio_path)
    try:
        arr, sr = sf.read(path, dtype="float32")
        if arr.ndim == 2:
            arr = arr.mean(axis=1)
    except Exception:
        arr, sr = _decode_via_pedalboard(path)

    if sr != SR:
        g = math.gcd(int(sr), SR)
        arr = _resample_poly_numpy(arr, SR // g, int(sr) // g)

    pk = float(np.max(np.abs(arr))) if arr.size else 0.0
    if pk > 1e-4:
        arr = arr / pk * 0.85
    return arr


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def _parabolic_shift(p: np.ndarray, t: int) -> float:
    T = len(p)
    if 0 < t < T - 1:
        denom = float(2.0 * p[t] - p[t - 1] - p[t + 1])
        if denom > 1e-6:
            return float(np.clip(0.5 * (p[t + 1] - p[t - 1]) / denom, -0.5, 0.5))
    return 0.0


def decode_notes_triangular(
    reg_onset_prob: np.ndarray,
    reg_offset_prob: np.ndarray,
    frame_prob: np.ndarray,
    vel_pred: np.ndarray,
    audio_dur_s: float,
    onset_th: float = 0.35,
    offset_th: float = 0.15,
    frame_th: float = 0.45,
) -> list[tuple[float, float, int, int]]:
    """Decode J=5 triangular onset/offset probabilities with parabolic sub-frame interpolation."""
    T, K = reg_onset_prob.shape
    exit_th = frame_th * 0.5
    notes: list[tuple[float, float, int, int]] = []

    for k in range(K):
        p_on = reg_onset_prob[:, k]
        p_off = reg_offset_prob[:, k]
        p_fr = frame_prob[:, k]
        t = 0
        while t < T:
            prev_ok = (t == 0) or (p_on[t] >= p_on[t - 1])
            next_ok = (t + 1 >= T) or (p_on[t] > p_on[t + 1])
            if p_on[t] >= onset_th and prev_ok and next_ok:
                t_on_sec = max(0.0, (t + _parabolic_shift(p_on, t)) / FPS)

                t_end = t + 1
                active = p_fr[t] >= frame_th or (t + 1 < T and p_fr[t + 1] >= frame_th)
                reattack = False
                while t_end < T:
                    re_prev = p_on[t_end] >= p_on[t_end - 1]
                    re_next = (t_end + 1 >= T) or (p_on[t_end] > p_on[t_end + 1])
                    if t_end > t + 2 and p_on[t_end] >= onset_th and re_prev and re_next:
                        reattack = True
                        break
                    off_prev = p_off[t_end] >= p_off[t_end - 1]
                    off_next = (t_end + 1 >= T) or (p_off[t_end] > p_off[t_end + 1])
                    if p_off[t_end] >= offset_th and off_prev and off_next and p_fr[min(T - 1, t_end + 1)] < frame_th:
                        break
                    if p_fr[t_end] >= frame_th:
                        active = True
                    elif active:
                        if p_fr[t_end] < exit_th or (p_fr[t_end] < frame_th and p_off[t_end] >= offset_th * 0.6):
                            break
                    elif t_end > t + 3 and p_fr[t_end] < frame_th:
                        break
                    t_end += 1

                t_off_clamped = min(T - 1, t_end)
                off_shift = _parabolic_shift(p_off, t_off_clamped) if p_off[t_off_clamped] >= offset_th else 0.0
                t_off_sec = min(audio_dur_s, max(t_on_sec + 0.04, (t_off_clamped + off_shift) / FPS))
                if t_on_sec < audio_dur_s:
                    midi_pitch = 21 + k
                    midi_vel = int(np.clip(round(float(np.clip(vel_pred[t, k], 0.05, 1.0)) * 127.0), 1, 127))
                    notes.append((t_on_sec, max(t_on_sec + 0.02, t_off_sec), midi_pitch, midi_vel))
                t = max(t + 3, min(t_end, t + 10) if t_end > t + 2 else t + 3)
                if t_end < T and not reattack:
                    t = max(t, t_end)
                elif t_end < T:
                    t = t_end
                else:
                    t = T
            else:
                t += 1

    notes.sort(key=lambda n: (n[0], n[2]))
    return notes


def write_midi_mido(
    out_path: str | Path,
    notes: list[tuple[float, float, int, int]],
    pedal_prob: np.ndarray | None = None,
    emit_cc64: bool = True,
) -> int:
    """Write notes and optional CC64 sustain pedal events to a standard MIDI file via mido."""
    tpqn = 480
    ticks_per_sec = 960.0  # 120 BPM (500,000 us/beat)
    events: list[tuple[int, int, mido.Message]] = []

    for start_s, end_s, pitch, vel in notes:
        t_on = max(0, int(round(start_s * ticks_per_sec)))
        t_off = max(t_on + 1, int(round(end_s * ticks_per_sec)))
        events.append((t_on, 1, mido.Message("note_on", note=pitch, velocity=vel, time=0)))
        events.append((t_off, 0, mido.Message("note_off", note=pitch, velocity=0, time=0)))

    n_cc64 = 0
    if emit_cc64 and pedal_prob is not None and len(pedal_prob) > 0:
        down = False
        for t_idx in range(len(pedal_prob)):
            is_down = bool(pedal_prob[t_idx, 0] >= 0.5)
            if is_down != down:
                t_tick = max(0, int(round((t_idx / FPS) * ticks_per_sec)))
                events.append((t_tick, 2, mido.Message("control_change", control=64, value=127 if is_down else 0, time=0)))
                down = is_down
                n_cc64 += 1

    events.sort(key=lambda e: (e[0], e[1]))

    mid = mido.MidiFile(ticks_per_beat=tpqn)
    track = mido.MidiTrack()
    mid.tracks.append(track)
    track.append(mido.MetaMessage("set_tempo", tempo=500000, time=0))
    track.append(mido.Message("program_change", program=0, time=0))

    prev_tick = 0
    for tick, _, msg in events:
        msg.time = max(0, tick - prev_tick)
        prev_tick = tick
        track.append(msg)

    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    mid.save(str(out_p))
    return n_cc64


class MelodfyEngine:
    """Thread-safe ONNX Runtime Piano-to-MIDI engine supporting parallel batch workers."""

    def __init__(
        self,
        device_key: str = "auto",
        num_threads: int | None = None,
        frontend_onnx: Path | None = DEFAULT_FRONTEND_ONNX,
        backbone_onnx: Path = DEFAULT_BACKBONE_ONNX,
    ):
        self.providers = resolve_providers(device_key)
        self.threads = num_threads or max(1, min(8, (os.cpu_count() or 4)))

        opts = ort.SessionOptions()
        opts.intra_op_num_threads = self.threads
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL

        self.bb_sess = ort.InferenceSession(str(backbone_onnx), sess_options=opts, providers=self.providers)
        self.active_provider = self.bb_sess.get_providers()[0]

    def transcribe_file(
        self,
        input_path: str | Path,
        output_path: str | Path,
        onset_th: float = 0.35,
        frame_th: float = 0.45,
        offset_th: float = 0.15,
        emit_cc64: bool = True,
        progress_cb: Callable[[int, int], None] | None = None,
        cancel_event: threading.Event | None = None,
    ) -> TranscriptionResult:
        t0 = time.perf_counter()
        if cancel_event is not None and cancel_event.is_set():
            raise RuntimeError("Cancelled by user")
        audio = load_audio_mono_24k(input_path)
        orig_len = len(audio)
        audio_dur_s = orig_len / SR

        if orig_len <= CHUNK_SAMPLES:
            padded = np.pad(audio, (0, CHUNK_SAMPLES - orig_len))
            starts = [0]
        else:
            n_chunks = math.ceil((orig_len - CHUNK_SAMPLES) / STRIDE_SAMPLES) + 1
            total_samples = (n_chunks - 1) * STRIDE_SAMPLES + CHUNK_SAMPLES
            padded = np.pad(audio, (0, total_samples - orig_len))
            starts = [i * STRIDE_SAMPLES for i in range(n_chunks)]

        total_frames = len(padded) // HOP + 1
        acc = [
            np.zeros((total_frames, 88), dtype=np.float32) if i < 4 else np.zeros((total_frames, 1), dtype=np.float32)
            for i in range(5)
        ]
        weight_sum = np.zeros((total_frames, 1), dtype=np.float32)

        win = np.maximum(np.hanning(CHUNK_FRAMES).astype(np.float32)[:, None], 1e-3)
        total_chunks = len(starts)

        for idx, s0 in enumerate(starts):
            if cancel_event is not None and cancel_event.is_set():
                raise RuntimeError("Cancelled by user")

            chunk = padded[s0 : s0 + CHUNK_SAMPLES]
            mel_db = extract_mel_db_numpy(chunk)
            outs = self.bb_sess.run(None, {"mel_db": mel_db})

            preds = (
                _sigmoid(outs[0][0]),
                _sigmoid(outs[1][0]),
                _sigmoid(outs[2][0]),
                np.clip(outs[3][0], 0.0, 1.0),
                _sigmoid(outs[4][0]),
            )

            f0 = s0 // HOP
            f1 = f0 + CHUNK_FRAMES
            w = win.copy()
            if idx == 0:
                w[:STRIDE_FRAMES] = 1.0
            if idx == total_chunks - 1:
                w[-STRIDE_FRAMES:] = 1.0
            for k in range(5):
                acc[k][f0:f1] += preds[k] * w
            weight_sum[f0:f1] += w

            if progress_cb is not None:
                progress_cb(idx + 1, total_chunks)

        valid_frames = min(total_frames, int(math.ceil(audio_dur_s * FPS)) + 1)
        w_inv = 1.0 / np.maximum(weight_sum[:valid_frames], 1e-6)
        on_p, off_p, frm_p, vel_p, ped_p = [a[:valid_frames] * w_inv for a in acc]

        notes = decode_notes_triangular(
            on_p, off_p, frm_p, vel_p, audio_dur_s, onset_th=onset_th, offset_th=offset_th, frame_th=frame_th
        )
        n_cc64 = write_midi_mido(output_path, notes, pedal_prob=ped_p, emit_cc64=emit_cc64)

        elapsed = time.perf_counter() - t0
        return TranscriptionResult(
            input_path=str(input_path),
            output_path=str(output_path),
            audio_s=audio_dur_s,
            elapsed_s=elapsed,
            rtf=audio_dur_s / max(elapsed, 1e-6),
            n_notes=len(notes),
            n_cc64=n_cc64,
            provider=self.active_provider,
        )
