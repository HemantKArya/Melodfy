# Melodfy v3 (`melodfy_v3`)

Melodfy v3 replaces the old ByteDance (`Kong CRNN`) and `melodfy_v2` models with a single, PyTorch-free ONNX model (`MelodfyNetV3`, Stage 13.8) paired with a pure-NumPy 24 kHz Log-Mel dB frontend.

## Model Files
- **`melodfy_v3_int8.onnx` (35.84 MB, Default):** INT8-MatMul quantized weights, `78.12x` CPU RTF, bundled for offline use.
- **`melodfy_v3_fp32.onnx` (88.76 MB, Optional):** Full-precision weights, `75.79x` CPU RTF, auto-downloaded when selected.

## 177-Track MAESTRO Benchmark (Clean & Noisy/OOD)

| Model | Size | CPU RTF | Clean Onset | Clean Offset | Clean Vel | OOD Onset | OOD Offset | OOD Vel |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Original (`Kong CRNN`) | ~172 MB | — | 96.65% | 80.17% | 75.44% | 76.20% | 43.39% | 36.04% |
| `melodfy_v3_fp32.onnx` | 88.76 MB | 75.79x | **95.65%** | **78.82%** | **70.91%** | **87.84%** | 61.70% | **51.17%** |
| **`melodfy_v3_int8.onnx`** | **35.84 MB** | **78.12x** | **95.65%** | 78.80% | 70.83% | 87.81% | **61.74%** | 51.15% |

## How It Runs
- **Frontend:** 24 kHz Log-Mel dB (`229` bins, `n_fft=2048`, `hop=256`, `93.75 FPS`) computed in NumPy (`engine.py`) — no separate frontend ONNX file needed.
- **Inference:** 8.0s chunks with 50% overlap-add Hann blending across `CUDA`, `DirectML`, `CoreML`, `ROCm`, `WebGPU`, or multi-core `CPU`.
- **Decoding:** Triangular peak detection with parabolic sub-frame timing (`onset=0.35`, `offset=0.15`, `frame=0.45`) and `CC64` sustain pedal export.
