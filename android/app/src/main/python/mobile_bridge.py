"""Android bridge with incremental output streaming."""
import sys
from contextlib import redirect_stdout
from io import StringIO

from veyra import VeyraError
from veyra_plus import VeyraPlusInterpreter


class StreamingOutput(StringIO):
    def __init__(self, callback=None):
        super().__init__()
        self.callback = callback

    def write(self, value):
        if value and self.callback is not None:
            try:
                self.callback.accept(str(value))
            except Exception:
                pass
        return super().write(value)

    def flush(self):
        # Python print() calls flush after each line when requested. Writes are
        # forwarded immediately, so the Android console never waits for exit.
        return super().flush()


def run_code(source, on_output=None):
    output = StreamingOutput(on_output)
    try:
        with redirect_stdout(output):
            VeyraPlusInterpreter().run(source, "<android-editor>")
        return ["", ""]
    except VeyraError as exc:
        error = "Error: " + str(exc)
        if on_output is not None:
            on_output.accept(error + "\\n")
        return ["", error]
    except Exception as exc:
        error = "Runtime error: " + str(exc)
        if on_output is not None:
            on_output.accept(error + "\\n")
        return ["", error]
