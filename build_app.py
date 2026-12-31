import os
from pathlib import Path

import PyInstaller.__main__


ROOT = Path(__file__).resolve().parent

PyInstaller.__main__.run([
    "--clean",
    "--noconfirm",
    "--onefile",
    "--windowed",
    "--name",
    "NEXUS AI",
    "--add-data",
    f"{ROOT / 'assets'}{os.pathsep}assets",
    str(ROOT / "desktop.py"),
])
