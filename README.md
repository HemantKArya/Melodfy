![Melodfy banner](./assets/melodfy_banner.png)

## Melodfy✨: AI-Powered Piano Audio to MIDI Converter 🎶
![Melodfy ex b1](./assets/main4.png)
Melodfy✨ is a cross-platform Python desktop application powered by the custom **`melodfy_v2`** (`PhaseConformerRoPE` + `OffsetRefinementHead` + `HCQTPhaseFrontend`) ONNX engine to convert piano audio recordings into expressive, editable MIDI files.

**Features:**

* **Custom `melodfy_v2` Engine (Zero PyTorch Runtime):** Runs natively via ONNX Runtime with your choice of **25 MB INT8** (`melodfy_v2_int8.onnx`) or **61 MB FP32** (`melodfy_v2_fp32.onnx`) models hosted on [Hugging Face (`hmntkmr/melodfy`)](https://huggingface.co/hmntkmr/melodfy).
* **Parallel Batch & Cross-Platform GPU/CPU:** Drag & drop `.wav`, `.mp3`, `.flac`, `.ogg`, `.m4a`, `.aac`, or `.opus` files/folders and transcribe in parallel across available GPU (`CUDA`, `DirectML`, `CoreML`, `ROCm`, `WebGPU`) or multi-core CPU backends.
* **Expressive MIDI & Pedal Control:** Acoustic presets, live Onset/Sustain sensitivity sliders, 50% overlap-add chunking, and optional `CC64` sustain pedal export.
* **Free and Open-Source:** Melodfy is released under the MIT License for personal and commercial use.


![Daw](./assets/main3.png)

### **Download Prebuilt Binaries** ![Build-state](https://github.com/HemantKArya/Melodfy/actions/workflows/main.yml/badge.svg)
[![for Windows](https://img.shields.io/badge/Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/HemantKArya/Melodfy/releases/latest)
[![for Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=Linux&logoColor=black)](https://github.com/HemantKArya/Melodfy/releases/latest)
[![for macOS](https://img.shields.io/badge/macOS-000000?style=for-the-badge&logo=macOS&logoColor=white)](https://github.com/HemantKArya/Melodfy/releases/latest)
[![image](https://img.shields.io/badge/SourceForge-FF6600.svg?style=for-the-badge&logo=SourceForge&logoColor=white)](https://sourceforge.net/projects/melodfy/)
### **Getting Started:**

1. **Clone the repository:**

```bash
git clone https://github.com/HemantKArya/Melodfy.git
cd Melodfy
```

2. **Install dependencies:**

```bash
pip install -r requirements.txt
```

3. **Download models (or let Melodfy auto-download on first export):**

```bash
python download_models.py        # Downloads frontend (117 KB) + INT8 model (25 MB)
python download_models.py --all  # Also downloads FP32 full-precision model (61 MB)
```

4. **Run or Package:**

```bash
python main.py                   # Launch Melodfy
pyinstaller Melodfy.spec         # Bundle standalone executable with models/
```

For full architecture & benchmark details, see [docs/ARCHITECTURE_AND_RESEARCH_REPORT.md](docs/ARCHITECTURE_AND_RESEARCH_REPORT.md) and [DESIGN_SYSTEM.md](DESIGN_SYSTEM.md).

**License:**

This project is licensed under the MIT License: [https://opensource.org/licenses/MIT](https://opensource.org/licenses/MIT).

**Contributing:** (Coming Soon)

We welcome contributions from the community! Please refer to the CONTRIBUTING.md: CONTRIBUTING.md file for guidelines on how to contribute to the project.

**Credits:**

* Developed by Hemant Kumar (`@iamhemantin`).
* **Original Inspiration:** Melodfy was originally inspired by [ByteDance Piano Transcription](https://github.com/bytedance/piano_transcription) and [qiuqiangkong/piano_transcription_inference](https://github.com/qiuqiangkong/piano_transcription_inference), though it now uses a completely independent, custom-trained architecture and ONNX inference engine (`melodfy_v2`).

**Additional Information:**

* Full architecture, training, and benchmark details are documented in [docs/ARCHITECTURE_AND_RESEARCH_REPORT.md](docs/ARCHITECTURE_AND_RESEARCH_REPORT.md) and [DESIGN_SYSTEM.md](DESIGN_SYSTEM.md).
* Feel free to raise any issues or suggestions on the GitHub issue tracker.

### **Reach Me out at:**
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2.svg?style=for-the-badge&logo=LinkedIn&logoColor=white)](https://www.linkedin.com/in/iamhemantindia/)

or Mail me at :- iamhemantindia@protonmail.com

