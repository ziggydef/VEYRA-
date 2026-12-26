#!/usr/bin/env bash
set -Eeuo pipefail
ISO="$1"
[ -n "$ISO" ] && [ -f "$ISO" ] && [ -s "$ISO" ] || { echo "Missing or empty ISO: $ISO" >&2; exit 1; }
for tool in file xorriso unsquashfs sha256sum; do command -v "$tool" >/dev/null || exit 1; done
file "$ISO"
xorriso -indev "$ISO" -toc
xorriso -indev "$ISO" -report_el_torito plain | tee /tmp/veyra-eltorito.txt
grep -Eqi 'BIOS|platform.*0x00|0x00' /tmp/veyra-eltorito.txt || { echo "BIOS boot record not found" >&2; exit 1; }
grep -Eqi 'UEFI|platform.*0xef|0xef' /tmp/veyra-eltorito.txt || { echo "UEFI boot record not found" >&2; exit 1; }
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
mkdir -p "$TMP_DIR/live"
xorriso -osirrox on -indev "$ISO" -extract /live/filesystem.squashfs "$TMP_DIR/live/filesystem.squashfs"
[ -s "$TMP_DIR/live/filesystem.squashfs" ] || { echo "filesystem.squashfs missing from ISO" >&2; exit 1; }
unsquashfs -s "$TMP_DIR/live/filesystem.squashfs"
unsquashfs -t "$TMP_DIR/live/filesystem.squashfs"
unsquashfs -ll "$TMP_DIR/live/filesystem.squashfs" > "$TMP_DIR/files.txt"
for path in etc/os-release usr/bin/calamares usr/sbin/lightdm usr/bin/xfce4-session usr/bin/firefox-esr usr/share/backgrounds/veyra/veyra-wallpaper.svg; do
    grep -Fq "$path" "$TMP_DIR/files.txt" || { echo "Missing live-system file: $path" >&2; exit 1; }
done
unsquashfs -cat "$TMP_DIR/live/filesystem.squashfs" usr/lib/os-release | tee "$TMP_DIR/os-release.txt"
grep -Fq 'VEYRA OS 1.0' "$TMP_DIR/os-release.txt" || { echo "VEYRA identity missing from os-release" >&2; exit 1; }
sha256sum "$ISO"
echo "ISO static verification passed."
