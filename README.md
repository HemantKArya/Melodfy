<div align="center">

![Melodfy Banner](./assets/melodfy_banner.png)

# Melodfy✨

**Free AI Piano-to-MIDI Converter — On-Device & Cross-Platform**

[melodfy.bloomeex.org](https://melodfy.bloomeex.org/)

[![Release](https://img.shields.io/github/v/release/HemantKArya/Melodfy?style=for-the-badge&color=10b981&label=Release)](https://github.com/HemantKArya/Melodfy/releases/latest)
[![Build Status](https://img.shields.io/github/actions/workflow/status/HemantKArya/Melodfy/main.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=Build)](https://github.com/HemantKArya/Melodfy/actions/workflows/main.yml)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-hmntkmr%2Fmelodfy-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black)](https://huggingface.co/hmntkmr/melodfy)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-0ea5e9?style=for-the-badge)](./LICENSE)

</div>

---

**Melodfy✨** is a lightweight, cross-platform desktop application powered by the custom **`melodfy_v3`** ONNX engine (`MelodfyNetV3` — Log-Mel dB + Attack Delta + Per-Task Conformer-RoPE, Stage 13.8). It transcribes solo and real-world piano recordings into expressive, DAW-ready MIDI files completely on-device — with **zero PyTorch** and **no external FFmpeg** required.

![Melodfy App Preview](./assets/main_v3.png)

## Features

- **Custom `melodfy_v3` ONNX Engine:** Pure-NumPy `24 kHz` Log-Mel dB frontend (`~493x` RTF) paired with ONNX Runtime (`CUDA`, `DirectML`, `CoreML`, `ROCm`, `WebGPU`, or multi-core `CPU`), 50% overlap-add chunk blending, and parabolic triangular note decoding (**95.65%** Clean / **87.84%** OOD Onset F1 on 177 MAESTRO test tracks).
- **Self-Contained Audio Pipeline:** Decodes `.wav`, `.mp3`, `.flac`, `.ogg`, `.opus`, `.m4a`, `.aac`, and `.aiff` out of the box via `libsndfile` and `pedalboard` with pure-NumPy polyphase resampling.
- **Parallel Batch Queue:** Drag and drop files or entire folders and transcribe multiple tracks concurrently with live progress and responsive cancellation.
- **Expressive MIDI & Pedal Control:** Choose between acoustic presets (*Studio / Clean Grand*, *Phone Mic / Noisy Room*, *Virtuoso / Fast Passages*), fine-tune Onset & Sustain thresholds, and toggle `CC64` sustain pedal export.
- **On-Demand Model Profiles:** Ships with the compact **36 MB INT8** model (`melodfy_v3_int8.onnx`) and lets you switch to the **89 MB FP32** model (`melodfy_v3_fp32.onnx`) with automatic download from [Hugging Face](https://huggingface.co/hmntkmr/melodfy).

![Melodfy MIDI in DAW](./assets/main3.png)

## Model Variants

| Model File | Precision | Size | Purpose |
| :--- | :---: | :---: | :--- |
| `melodfy_v3_int8.onnx` | INT8 | 36 MB | **Default** — `80.85x` CPU backbone RTF, bundled in releases |
| `melodfy_v3_fp32.onnx` | FP32 | 89 MB | Full-precision weights (`78.19x` CPU RTF, auto-downloaded when selected) |

Model weights are hosted on **[hmntkmr/melodfy](https://huggingface.co/hmntkmr/melodfy)** and are not stored in Git or Git LFS.

## Download Installers & Portable Builds

Native installers and portable standalone packages (with the 36 MB INT8 engine bundled for offline use) are published on [**GitHub Releases**](https://github.com/HemantKArya/Melodfy/releases/latest) and on [melodfy.bloomeex.org](https://melodfy.bloomeex.org/):

| Platform | Installer | Portable |
| :--- | :--- | :--- |
| **Windows (x64)** | `Melodfy-Windows-x64-Setup.exe` | `Melodfy-Windows-x64.zip` |
| **Linux (x64)** | `Melodfy-Linux-x64.deb` (Ubuntu / Debian) | `Melodfy-Linux-x64.tar.xz` (Any distro) |
| **macOS (Apple Silicon)** | `Melodfy-macOS-arm64.dmg` | `Melodfy-macOS-arm64.zip` |

[![Windows](https://img.shields.io/badge/Windows-Installer%20%2F%20Portable-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/HemantKArya/Melodfy/releases/latest)
[![Linux](https://img.shields.io/badge/Linux-.deb%20%2F%20.tar.xz-FCC624?style=for-the-badge&logo=linux&logoColor=black)](https://github.com/HemantKArya/Melodfy/releases/latest)
[![macOS](https://img.shields.io/badge/macOS-.dmg%20%2F%20.zip-000000?style=for-the-badge&logo=apple&logoColor=white)](https://github.com/HemantKArya/Melodfy/releases/latest)

## Running from Source

1. **Clone the repository**
   ```bash
   git clone https://github.com/HemantKArya/Melodfy.git
   cd Melodfy
   ```

2. **Install dependencies** (Python 3.11+)
   ```bash
   pip install -r requirements.txt
   ```

3. **Download models** *(optional — Melodfy also auto-downloads missing weights on first use)*
   ```bash
   python download_models.py        # INT8 model (36 MB)
   python download_models.py --all  # Also include FP32 model (89 MB)
   ```

4. **Launch or package**
   ```bash
   python main.py                        # Start Melodfy desktop app
   pyinstaller --noconfirm Melodfy.spec  # Build standalone package
   ```

## Documentation

- [Melodfy v3 Model Summary](docs/MODEL_V3.md) — Model variants, 177-track benchmarks, and inference overview.
- [Design System](DESIGN_SYSTEM.md) — UI palette, typography, and component layout tokens.

## Contributing & License

- Bug reports, feature requests, and pull requests are welcome via [GitHub Issues](https://github.com/HemantKArya/Melodfy/issues).
- Licensed under the [GNU General Public License v3.0 (GPL-3.0)](./LICENSE) with mandatory attribution in [NOTICE](./NOTICE).
- You may use Melodfy freely for personal or commercial music/MIDI production, while any modified, forked, or redistributed version of the app or model must preserve credit to Hemant Kumar (`@iamhemantin`), document changes, and remain open-source under GPL-3.0 (no closed-source proprietary forks).

## Credits & Contact

- Developed by **Hemant Kumar** (`@iamhemantin`).
- **Original Inspiration:** Melodfy was originally inspired by [ByteDance Piano Transcription](https://github.com/bytedance/piano_transcription) and [qiuqiangkong/piano_transcription_inference](https://github.com/qiuqiangkong/piano_transcription_inference), and now uses a completely independent, custom-trained architecture and ONNX inference engine (`melodfy_v3`).
- Website: [melodfy.bloomeex.org](https://melodfy.bloomeex.org/)
- More projects: [bloomeex.org](https://bloomeex.org/)
- LinkedIn: [linkedin.com/in/iamhemantindia](https://www.linkedin.com/in/iamhemantindia/)
- Email: `iamhemantindia@protonmail.com`
