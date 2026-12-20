# PyInstaller spec — execute no Windows com: pyinstaller MSM_MOBILE_REPAIR_TOOL.spec
from PyInstaller.utils.hooks import collect_submodules
hidden = collect_submodules("reportlab")
a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["server", "client"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name="MSM_MOBILE_REPAIR_TOOL",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    icon="assets/msm_icon.ico",
    version="installer/version_info.txt",
)
