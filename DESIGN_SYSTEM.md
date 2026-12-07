# Melodfy Design System

## 1. Design Principles
- **Zero-Blocking Responsiveness:** Startup, recursive folder scanning (`FolderScanWorker`), ONNX session loading, and multi-file parallel transcription (`BatchWorker` + `ThreadPoolExecutor`) run off the Qt main thread with graceful cancellation and bounded log memory (`400` blocks max).
- **Melodfy Signature Palette:** Deep navy-slate surfaces (`#171923` / `#1f2232` / `#24283b`) paired with Emerald Green (`#10b981`) for primary transcription & progress, Teal/Cyan/Royal Blue for import actions, and Crimson (`#dc2626`) for Reset / Stop.
- **User-Centric Controls:** Model Quality selector (`melodfy_v3_int8` 36 MB vs. `melodfy_v3_fp32` 89 MB), Acoustic Presets, live Onset/Frame sensitivity sliders, CC64 sustain pedal toggle, and cross-platform GPU/CPU selector, paired with the original `Bahnschrift SemiLight Condensed` (`28pt`, Bold, `#e7e7e7`) app title typography.

## 2. Color Tokens
| Token | Hex | Usage |
| :--- | :--- | :--- |
| `bg.canvas` | `#171923` | Root window background |
| `bg.card` | `#1f2232` | Primary panel cards (`12px` radius) |
| `bg.inset` | `#24283b` | Queue list, dropdowns, log box |
| `border.subtle` | `#2c3147` | Card & control borders |
| `border.dropzone` | `#39405c` | Dashed drag-and-drop queue border |
| `accent.emerald` | `#10b981` | Primary CTA (`Start Transcription`), sliders, progress bar |
| `accent.teal_dark` | `#0e4f5c` | `Add Files` import button |
| `accent.cyan` | `#0891b2` | `Add Folder` import button |
| `accent.blue` | `#1d4ed8` | Secondary batch/action accent |
| `accent.crimson` | `#dc2626` | `Reset` / `Stop` destructive actions |
| `text.primary` | `#f8fafc` | Body & button labels |
| `text.secondary` | `#94a3b8` | Subtitles, section headers, telemetry |
| `status.done` | `#4ade80` / `#7ee787` | Completed file icon & text |
| `status.active` | `#ff8838` / `#ffb86c` | In-progress spinner & text |
| `status.error` | `#ff5f73` / `#ff7b89` | Error icon & text |

## 3. Keyboard Shortcuts
- `Ctrl+O`: Add Audio Files
- `Ctrl+Shift+O`: Add Folder (async background scan)
- `Delete`: Remove Selected Queue Items
- `Ctrl+Return`: Start Parallel Batch Transcription
- `Esc`: Stop / Cancel Active Jobs
