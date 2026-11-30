#!/usr/bin/env bash
set -euo pipefail

VERSION="${1:-${MELODFY_VERSION:-}}"
if [[ -z "${VERSION}" ]]; then
  VERSION=$(python3 -c "import re; print(re.search(r'^version\s*=\s*\"([^\"]+)\"', open('pyproject.toml').read(), re.M).group(1))")
fi
VERSION="${VERSION#v}"
STAGE_DIR="build/deb_stage"
OUT_DEB="Melodfy-Linux-x64.deb"

rm -rf "${STAGE_DIR}" "${OUT_DEB}"
mkdir -p "${STAGE_DIR}/DEBIAN"
mkdir -p "${STAGE_DIR}/opt/melodfy"
mkdir -p "${STAGE_DIR}/usr/local/bin"
mkdir -p "${STAGE_DIR}/usr/share/applications"
mkdir -p "${STAGE_DIR}/usr/share/icons/hicolor/256x256/apps"

cp -a dist/Melodfy/. "${STAGE_DIR}/opt/melodfy/"
chmod 755 "${STAGE_DIR}/opt/melodfy/Melodfy"
ln -s /opt/melodfy/Melodfy "${STAGE_DIR}/usr/local/bin/melodfy"
cp -f assets/melodfy_logo_rounded.png "${STAGE_DIR}/usr/share/icons/hicolor/256x256/apps/melodfy.png"

cat > "${STAGE_DIR}/usr/share/applications/melodfy.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Melodfy
GenericName=Piano to MIDI Converter
Comment=Free AI Piano-to-MIDI Converter (On-Device)
Exec=/opt/melodfy/Melodfy %F
Icon=melodfy
Terminal=false
Categories=AudioVideo;Audio;Music;
StartupWMClass=Melodfy
EOF

INSTALLED_KB=$(du -sk "${STAGE_DIR}/opt/melodfy" | awk '{print $1}')

cat > "${STAGE_DIR}/DEBIAN/control" <<EOF
Package: melodfy
Version: ${VERSION}
Section: sound
Priority: optional
Architecture: amd64
Installed-Size: ${INSTALLED_KB}
Depends: libc6 (>= 2.31), libstdc++6, libgl1, libglib2.0-0, libxkbcommon-x11-0, libxcb-cursor0
Maintainer: Hemant Kumar <iamhemantindia@protonmail.com>
Homepage: https://melodfy.bloomeex.org/
Description: AI-Powered Piano Audio to MIDI Converter
 Melodfy converts piano audio recordings into expressive MIDI files
 completely on-device using the custom melodfy_v2 ONNX engine.
EOF

chmod 755 "${STAGE_DIR}/DEBIAN"
chmod 644 "${STAGE_DIR}/DEBIAN/control"
chmod 644 "${STAGE_DIR}/usr/share/applications/melodfy.desktop"
chmod 644 "${STAGE_DIR}/usr/share/icons/hicolor/256x256/apps/melodfy.png"

dpkg-deb --build --root-owner-group "${STAGE_DIR}" "${OUT_DEB}"
ls -lh "${OUT_DEB}"
