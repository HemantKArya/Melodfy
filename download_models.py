"""Download Melodfy ONNX models from Hugging Face at build/packaging time or runtime."""
from __future__ import annotations

import argparse
import os
import urllib.request
from pathlib import Path
from typing import Callable

MODELS_DIR = Path(__file__).resolve().parent / "models"
DEFAULT_HF_REPO = os.environ.get("MELODFY_HF_REPO", "hmntkmr/melodfy")
BASE_URL = os.environ.get(
    "MELODFY_MODEL_BASE_URL",
    f"https://huggingface.co/{DEFAULT_HF_REPO}/resolve/main",
).rstrip("/")

DEFAULT_FILES = [
    "melodfy_v2_frontend.onnx",
    "melodfy_v2_int8.onnx",
]
ALL_FILES = DEFAULT_FILES + ["melodfy_v2_fp32.onnx"]


def ensure_model_file(path: Path, log_fn: Callable[[str], None] | None = None) -> Path:
    """Ensure an ONNX model exists locally (>1 KB); download from Hugging Face if missing."""
    path = Path(path)
    if path.exists() and path.stat().st_size > 1024:
        return path

    path.parent.mkdir(parents=True, exist_ok=True)
    url = f"{BASE_URL}/{path.name}"
    if log_fn:
        log_fn(f"Downloading {path.name} from Hugging Face...")
    else:
        print(f"Downloading {path.name} from {url} ...")

    tmp_path = path.with_suffix(path.suffix + ".tmp")
    urllib.request.urlretrieve(url, tmp_path)
    tmp_path.replace(path)

    if log_fn:
        log_fn(f"Downloaded {path.name} ({path.stat().st_size / 1e6:.1f} MB).")
    return path


def main():
    parser = argparse.ArgumentParser(description="Download Melodfy v2 ONNX models from Hugging Face")
    parser.add_argument("--all", action="store_true", help="Also download the 61 MB FP32 full-precision model")
    args = parser.parse_args()

    targets = ALL_FILES if args.all else DEFAULT_FILES
    for fname in targets:
        ensure_model_file(MODELS_DIR / fname)
    print(f"All requested models ready in {MODELS_DIR}")


if __name__ == "__main__":
    main()
