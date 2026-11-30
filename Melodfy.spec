# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['./main.py'],
    pathex=[],
    binaries=[],
    datas=[('./assets', './assets'), ('./models', './models')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['torch', 'torchaudio', 'torchvision', 'matplotlib', 'tkinter'],
    noarchive=False,
)
pyz = PYZ(a.pure)
splash = Splash(
    './assets/melodfy_banner_cropped.png',
    binaries=a.binaries,
    datas=a.datas,
    text_pos=None,
    text_size=12,
    minify_script=True,
    always_on_top=False,
)

exe = EXE(
    pyz,
    a.scripts,
    splash,
    [],
    exclude_binaries=True,
    name='Melodfy',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['./assets/melodfy_logo_rounded.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    splash.binaries,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Melodfy',
)
