#!/usr/bin/env python3
"""Black-box tests for the shipped VEYRA interpreter."""
from pathlib import Path
import subprocess
import sys
import tempfile

runtime = Path(sys.argv[1]).resolve()
program = '''let name = "VEYRA"
say("Welcome to " + name)
for i in 1..5
    say(i)
end
sleep(0)
say("Finished!")
'''
with tempfile.TemporaryDirectory() as directory:
    source = Path(directory) / "smoke.vy"
    source.write_text(program, encoding="utf-8")
    result = subprocess.run([sys.executable, str(runtime), str(source)], capture_output=True, text=True, timeout=10)
    expected = "Welcome to VEYRA\n1\n2\n3\n4\n5\nFinished!\n"
    if result.returncode != 0 or result.stdout != expected:
        print(result.stdout, file=sys.stderr)
        print(result.stderr, file=sys.stderr)
        raise SystemExit("VEYRA language smoke test failed")
    source.write_text("say(unknown_name)\n", encoding="utf-8")
    result = subprocess.run([sys.executable, str(runtime), str(source)], capture_output=True, text=True, timeout=10)
    if result.returncode != 1 or "не найдено" not in result.stderr:
        raise SystemExit("VEYRA error reporting test failed")
print("VEYRA interpreter smoke tests passed.")
