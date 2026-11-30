# -*- mode: python ; coding: utf-8 -*-
import sys

is_mac = sys.platform == 'darwin'
is_win = sys.platform == 'win32'
app_icon = './assets/melodfy_logo_rounded.ico' if is_win else './assets/melodfy_logo_rounded.png'

a = Analysis(
    ['./main.py'],
    pathex=[],
    binaries=[],
    datas=[('./assets', './assets'), ('./models', './models')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
<<<<<<< HEAD
    excludes=['torch', 'torchaudio', 'torchvision', 'matplotlib'],
=======
    excludes=['torch', 'torchaudio', 'torchvision', 'matplotlib', 'tkinter'],
>>>>>>> ca7832a13b881f9897ac6b84d8fdcd59c3ddbdae
    noarchive=False,
)
pyz = PYZ(a.pure)

exe_args = [pyz, a.scripts]
collect_args = [a.binaries, a.datas]

if not is_mac:
    splash = Splash(
        './assets/melodfy_banner_cropped.png',
        binaries=a.binaries,
        datas=a.datas,
        text_pos=None,
        text_size=12,
        minify_script=True,
        always_on_top=False,
    )
    exe_args.append(splash)
    collect_args.append(splash.binaries)

exe = EXE(
    *exe_args,
    [],
    exclude_binaries=True,
    name='Melodfy',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=not is_mac,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=[app_icon],
)
coll = COLLECT(
    exe,
    *collect_args,
    strip=False,
    upx=not is_mac,
    upx_exclude=[],
    name='Melodfy',
)
