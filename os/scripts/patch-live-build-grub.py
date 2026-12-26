#!/usr/bin/env python3
"""Patch Live-Build's generated Trixie GRUB entries; fail closed on upstream changes."""
from pathlib import Path

candidates = [
    Path("/usr/lib/live/build/scripts/build/binary_grub_cfg"),
    Path("/usr/lib/live/build/binary_grub_cfg"),
]
target = next((p for p in candidates if p.is_file()), None)
if target is None:
    for root in (Path("/usr/lib/live/build"), Path("/usr/lib")):
        if root.exists():
            matches = list(root.rglob("binary_grub_cfg"))
            if matches:
                target = matches[0]
                break
if target is None:
    raise SystemExit("ERROR: live-build binary_grub_cfg script was not found")

source = target.read_text(encoding="utf-8")
bs = chr(92)
flavour = "$" + "{_FLAVOUR}"
initfs = "$" + "{INITFS}"
kernel = "$" + "{DEFAULT_KERNEL}"
initrd = "$" + "{DEFAULT_INITRD}"
append = "$" + "{APPEND_LIVE}"
normal = 'Grub_live_menu_entry "Live system (' + flavour + ')" ' + bs
failsafe = 'Grub_live_menu_entry "Live system (' + flavour + ' fail-safe mode)" ' + bs

if 'Grub_live_menu_entry "VEYRA OS Live"' in source:
    print("GRUB labels already patched:", target)
    raise SystemExit(0)
if normal not in source or failsafe not in source:
    raise SystemExit("ERROR: Live-Build GRUB generator differs from verified Trixie layout.")

source = source.replace(normal, 'Grub_live_menu_entry "VEYRA OS Live" ' + bs, 1)
safe = (
    '\t\tGrub_live_menu_entry "VEYRA OS Live (Safe Graphics)" ' + bs + '\n'
    '\t\t\t"/' + initfs + '/' + kernel + '" ' + bs + '\n'
    '\t\t\t"/' + initfs + '/' + initrd + '" ' + bs + '\n'
    '\t\t\t"' + append + ' nomodeset" ' + bs + '\n'
    '\t\t\t"s"\n'
)
source = source.replace(failsafe, safe + failsafe, 1)
source = source.replace(failsafe, 'Grub_live_menu_entry "VEYRA OS Failsafe" ' + bs, 1)
target.write_text(source, encoding="utf-8")
print("Patched GRUB menu generator:", target)
