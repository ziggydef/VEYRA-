# VEYRA desktop prototype

The first desktop editor is written with Python's Tkinter so it can run on Linux and Windows without a large framework.

Run from the repository root:

    python desktop/veyra_ide.py

It opens a simple editor with syntax coloring, file open/save, a Run button and an output/diagnostics panel. Programs are executed by runtime/veyra.py.

## Package locally

Install Python 3.10+ and Tkinter, then:

    python -m pip install -r desktop/requirements-build.txt
    pyinstaller --onefile --windowed --name VeyraStudio desktop/veyra_ide.py

PyInstaller packages the UI. For a fully standalone release, the runtime and example files must also be bundled; the current prototype resolves the runtime from the repository layout.
