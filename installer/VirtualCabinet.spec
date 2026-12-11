# PyInstaller tarifi - build.bat tarafindan calistirilir
from pathlib import Path

ROOT = Path(SPECPATH).parent

a = Analysis(
    [str(ROOT / "backend" / "windows_service.py")],
    pathex=[str(ROOT / "backend")],
    datas=[
        (str(ROOT / "frontend" / "*.*"), "frontend"),
        (str(ROOT / "frontend" / "assets" / "Luna_Group_Logo.png"), "frontend/assets"),
    ],
    hiddenimports=["win32timezone"],
    excludes=["tkinter", "watchfiles"],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    exclude_binaries=True,
    name="VirtualCabinet",
    console=True,
    upx=False,
)
coll = COLLECT(exe, a.binaries, a.datas, upx=False, name="VirtualCabinet")
