"""Build the VEYRA desktop app with its interpreter bundled."""
import os
import pathlib
import PyInstaller.__main__

ROOT = pathlib.Path(__file__).resolve().parents[1]
PyInstaller.__main__.run([
    "--onefile",
    "--windowed",
    "--clean",
    "--noconfirm",
    "--name", "VeyraStudio",
    "--add-data", f"{ROOT / 'runtime' / 'veyra.py'}{os.pathsep}runtime",
    str(ROOT / "desktop" / "veyra_ide.py"),
])
