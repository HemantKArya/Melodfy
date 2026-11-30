![Melodfy banner](./assets/melodfy_banner.png)

## Melodfy✨: AI-Powered Piano Audio to MIDI Converter 🎶
![Melodfy ex b1](./assets/main4.png)
Melodfy is an python application that utilizes the power of artificial intelligence (developed by ByteDance) to seamlessly convert audio recordings of piano playing into playable MIDI files. 

**Features:**

* **Effortless Conversion:** Simply upload your piano audio file and Melodfy will handle the rest, transforming it into an accurate and editable MIDI file.
* **AI-Powered Accuracy:** Melodfy leverages advanced AI algorithms to ensure the highest level of precision in capturing notes, timing, and dynamics from your recordings.
* **Unleash Creativity:** Breathe new life into your piano recordings by editing and manipulating them in MIDI format using your favorite digital audio workstation (DAW).
* **Free and Open-Source:** Melodfy is released under a permissive license, allowing for free and unrestricted use, modification, and distribution for both personal and commercial purposes (with attribution).


![Daw](./assets/main3.png)

### **Download Prebuilt Binaries** (No need to install FFMPEG explicitly for prebuilt executables) ![Build-state](https://github.com/HemantKArya/Melodfy/actions/workflows/main.yml/badge.svg)
[![for Windows](https://img.shields.io/badge/Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/HemantKArya/Melodfy/releases/latest)
[![image](https://img.shields.io/badge/SourceForge-FF6600.svg?style=for-the-badge&logo=SourceForge&logoColor=white)](https://sourceforge.net/projects/melodfy/)

Working on ![Linux](https://img.shields.io/badge/Linux-FCC624.svg?style=for-the-badge&logo=Linux&logoColor=black) and ![Mac](https://img.shields.io/badge/macOS-000000.svg?style=for-the-badge&logo=macOS&logoColor=white) executables and will release them soon. Until then you can directly run from source code and follow 'Getting started' guide.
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

* This project is developed by Hemant Kumar which is a GUI Interface for [Piano Transcription](https://github.com/bytedance/piano_transcription)..
* Melodfy is heavely dependent on these projects -
    
    1. [Piano Transcription](https://github.com/bytedance/piano_transcription) by [ByteDance](https://github.com/bytedance)
    2. [Piano Transcription Inference](https://github.com/qiuqiangkong/piano_transcription_inference) by [qiuqiangkong](https://github.com/qiuqiangkong)
  

**Additional Information:**

* For more information, please refer to the documentation within the repository.(Uploading soon)
* Feel free to raise any issues or suggestions on the GitHub issue tracker.

### **Reach Me out at:**
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2.svg?style=for-the-badge&logo=LinkedIn&logoColor=white)](https://www.linkedin.com/in/iamhemantindia/)

or Mail me at :- iamhemantindia@protonmail.com

