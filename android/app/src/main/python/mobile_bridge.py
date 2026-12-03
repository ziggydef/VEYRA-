"""Thin bridge used by the Android UI to call the extended VEYRA runtime."""
from contextlib import redirect_stdout
from io import StringIO

from veyra import VeyraError
from veyra_plus import VeyraPlusInterpreter


def run_code(source):
    output = StringIO()
    try:
        with redirect_stdout(output):
            VeyraPlusInterpreter().run(source, "<android-editor>")
        return [output.getvalue(), ""]
    except VeyraError as exc:
        return [output.getvalue(), "Error: " + str(exc)]
    except Exception as exc:
        return [output.getvalue(), "Runtime error: " + str(exc)]
