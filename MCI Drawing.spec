# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['C:/Users/mateos/Desktop/mic drawing/src/mci_drawing/main.py'],
    pathex=[],
    binaries=[],
    datas=[('C:/Users/mateos/Desktop/mic drawing/MCI Drawing/boardfiles', 'boardfiles'), ('C:/Users/mateos/Desktop/mic drawing/_bundle/cache', 'cache'), ('C:/Users/mateos/Desktop/mic drawing/MCI Drawing/icons', 'icons'), ('C:/Users/mateos/Desktop/mic drawing/MCI Drawing/voice', 'voice'), ('C:/Users/mateos/Desktop/mic drawing/MCI Drawing/reference', 'reference'), ('C:/Users/mateos/Desktop/mic drawing/MCI Drawing/schematics', 'schematics'), ('C:/Users/mateos/Desktop/mic drawing/MCI Drawing/downdata', 'downdata'), ('C:/Users/mateos/Desktop/mic drawing/MCI Drawing/jcf', 'jcf'), ('C:/Users/mateos/Desktop/mic drawing/MCI Drawing/lan', 'lan'), ('C:/Users/mateos/Desktop/mic drawing/MCI Drawing/temporary', 'temporary')],
    hiddenimports=['PySide6.QtPdf', 'PySide6.QtPdfWidgets', 'PySide6.QtSerialPort', 'PySide6.QtTextToSpeech'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='MCI Drawing',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['C:/Users/mateos/Desktop/mic drawing/MCI Drawing/MCI Drawing.ico'],
)
