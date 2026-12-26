#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "$0")/.." && pwd)"
for script in "$ROOT/auto/config" "$ROOT/scripts/build-iso.sh" "$ROOT/scripts/verify-iso.sh" "$ROOT/scripts/qemu-smoke-test.sh" "$ROOT/config/hooks/live/0500-veyra-live-setup.hook.chroot"; do
    bash -n "$script"
done
python3 -m py_compile "$ROOT/scripts/patch-live-build-grub.py"
python3 - "$ROOT" <<'PY'
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
root = Path(sys.argv[1])
for path in root.rglob("*.xml"):
    ET.parse(path)
print("XML files parsed successfully.")
PY
echo "VEYRA OS source checks passed."
