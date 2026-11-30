# -*- mode: python ; coding: utf-8 -*-
import os
import re
import sys

is_mac = sys.platform == 'darwin'
is_win = sys.platform == 'win32'
is_linux = sys.platform.startswith('linux')
app_icon = './assets/melodfy_logo_rounded.ico' if is_win else './assets/melodfy_logo_rounded.png'

def _resolve_version():
    env_ver = os.environ.get('MELODFY_VERSION', '').strip().lstrip('v')
    if env_ver:
        return env_ver
    text = open('pyproject.toml', 'r', encoding='utf-8').read()
    m = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    return m.group(1) if m else '2.0.3'

app_version = _resolve_version()

datas = [
    ('./LICENSE', '.'),
    ('./NOTICE', '.'),
    ('./assets/melodfy_logo_rounded.png', './assets'),
    ('./assets/melodfy_logo_rounded.ico', './assets'),
]
for model_name in ('melodfy_v2_frontend.onnx', 'melodfy_v2_int8.onnx'):
    model_path = os.path.join('.', 'models', model_name)
    if os.path.exists(model_path):
        datas.append((model_path, './models'))

a = Analysis(
    ['./main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'torch',
        'torchaudio',
        'torchvision',
        'matplotlib',
        'scipy',
        'librosa',
        'numba',
        'llvmlite',
        'sklearn',
        'PIL',
        'tkinter',
        '_tkinter',
        'unittest',
        'pydoc',
        'doctest',
        'onnxruntime.transformers',
        'onnxruntime.quantization',
        'onnxruntime.tools',
        'onnxruntime.datasets',
        'onnxruntime.backend',
        'PySide6.QtNetwork',
        'PySide6.QtQml',
        'PySide6.QtQuick',
        'PySide6.QtQuickWidgets',
        'PySide6.QtQuick3D',
        'PySide6.QtSql',
        'PySide6.QtTest',
        'PySide6.QtXml',
        'PySide6.QtOpenGL',
        'PySide6.QtOpenGLWidgets',
        'PySide6.QtPrintSupport',
        'PySide6.QtDBus',
        'PySide6.QtPdf',
        'PySide6.QtPdfWidgets',
        'PySide6.QtSvg',
        'PySide6.QtSvgWidgets',
        'PySide6.QtConcurrent',
        'PySide6.QtStateMachine',
        'PySide6.QtUiTools',
        'PySide6.QtDesigner',
        'PySide6.QtHelp',
    ],
    noarchive=False,
)

# Prune unused Qt6 translations, plugins, and bloat libraries pulled by PySide6 hooks
_DROP_SUBSTRINGS = (
    'qt/translations/',
    'qt\\translations\\',
    'qt/qml/',
    'qt\\qml\\',
    'plugins/sqldrivers',
    'plugins\\sqldrivers',
    'plugins/qmltooling',
    'plugins\\qmltooling',
    'plugins/networkinformation',
    'plugins\\networkinformation',
    'plugins/tls',
    'plugins\\tls',
    'plugins/generic',
    'plugins\\generic',
    'plugins/printsupport',
    'plugins\\printsupport',
    'plugins/platforminputcontexts',
    'plugins\\platforminputcontexts',
    'plugins/egldeviceintegrations',
    'plugins\\egldeviceintegrations',
    'qt6pdf',
    'qt6quick',
    'qt6qml',
    'qt6shadertools',
    'qt6virtualkeyboard',
    'qt6svg',
    'qt6sql',
    'qt6test',
    'qt6xml',
)

def _keep_entry(entry):
    dest = entry[0].lower().replace('\\', '/')
    if any(s.replace('\\', '/') in dest for s in _DROP_SUBSTRINGS):
        return False
    if 'plugins/imageformats/' in dest and 'qico' not in dest:
        return False
    return True

a.binaries = [b for b in a.binaries if _keep_entry(b)]
a.datas = [d for d in a.datas if _keep_entry(d)]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Melodfy',
    debug=False,
    bootloader_ignore_signals=False,
    strip=is_linux,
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
    a.binaries,
    a.datas,
    strip=is_linux,
    upx=not is_mac,
    upx_exclude=[],
    name='Melodfy',
)

if is_mac:
    app = BUNDLE(
        coll,
        name='Melodfy.app',
        icon=app_icon,
        bundle_identifier='org.bloomeex.melodfy',
        info_plist={
            'CFBundleDisplayName': 'Melodfy',
            'CFBundleShortVersionString': app_version,
            'CFBundleVersion': app_version,
            'NSHighResolutionCapable': True,
        },
    )
