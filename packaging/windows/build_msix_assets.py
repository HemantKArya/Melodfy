"""Stage Windows MSIX directory and generate required Store tile PNG assets."""
from __future__ import annotations

import os
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "build" / "msix_stage"
ASSETS_OUT = STAGE / "Assets"
SRC_LOGO = ROOT / "assets" / "melodfy_logo_rounded.png"
MANIFEST_TPL = ROOT / "packaging" / "windows" / "AppxManifest.xml"

TILE_SIZES = {
    "StoreLogo.png": (50, 50),
    "Square44x44Logo.png": (44, 44),
    "Square150x150Logo.png": (150, 150),
    "Wide310x150Logo.png": (310, 150),
    "Square310x310Logo.png": (310, 310),
}


def _resolve_version() -> str:
    if len(sys.argv) > 1 and sys.argv[1].strip():
        return sys.argv[1].strip()
    if os.environ.get("MELODFY_VERSION", "").strip():
        return os.environ["MELODFY_VERSION"].strip()
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    m = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    return m.group(1) if m else "2.0.3"


def main() -> None:
    raw_ver = _resolve_version()
    version = raw_ver.lstrip("v").split("-")[0]
    parts = version.split(".")
    while len(parts) < 3:
        parts.append("0")
    version_3 = ".".join(parts[:3])

    if STAGE.exists():
        shutil.rmtree(STAGE)
    ASSETS_OUT.mkdir(parents=True, exist_ok=True)

    shutil.copytree(ROOT / "dist" / "Melodfy", STAGE / "Melodfy")

    manifest_text = MANIFEST_TPL.read_text(encoding="utf-8").replace("__VERSION__", version_3)
    (STAGE / "AppxManifest.xml").write_text(manifest_text, encoding="utf-8")

    logo = Image.open(SRC_LOGO).convert("RGBA")
    for fname, (w, h) in TILE_SIZES.items():
        canvas = Image.new("RGBA", (w, h), (15, 23, 42, 0))
        side = int(min(w, h) * 0.82)
        resized = logo.resize((side, side), Image.Resampling.LANCZOS)
        canvas.paste(resized, ((w - side) // 2, (h - side) // 2), resized)
        canvas.save(ASSETS_OUT / fname, "PNG")

    print(f"Staged MSIX package at {STAGE} (Version {version_3}.0)")


if __name__ == "__main__":
    main()
