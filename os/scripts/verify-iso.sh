#!/usr/bin/env bash
set -Eeuo pipefail

ISO="$1"
[ -f "$ISO" ] && [ -s "$ISO" ] || {
    echo "Missing or empty ISO: $ISO" >&2
    exit 1
}

for tool in file xorriso unsquashfs sha256sum; do
    command -v "$tool" >/dev/null 2>&1 || {
        echo "Missing verifier command: $tool" >&2
        exit 1
    }
done

echo "=== Verify ISO9660 image and volume label ==="
file "$ISO"
TOC="$(xorriso -indev "$ISO" -toc 2>&1)"
printf '%s\n' "$TOC"
printf '%s\n' "$TOC" | grep -Fq "VEYRA_OS_1.0" || {
    echo "Unexpected or missing ISO volume label." >&2
    exit 1
}

echo "=== Verify BIOS and UEFI El Torito boot images ==="
ELTORITO="$(xorriso -indev "$ISO" -report_el_torito plain 2>&1)"
printf '%s\n' "$ELTORITO"
printf '%s\n' "$ELTORITO" | grep -Eq 'El Torito boot img[[:space:]]*:[[:space:]]*[0-9]+[[:space:]]+BIOS' || {
    echo "BIOS El Torito boot image not found." >&2
    exit 1
}
printf '%s\n' "$ELTORITO" | grep -Eq 'El Torito boot img[[:space:]]*:[[:space:]]*[0-9]+[[:space:]]+UEFI' || {
    echo "UEFI El Torito boot image not found." >&2
    exit 1
}
printf '%s\n' "$ELTORITO" | grep -Fq "/boot/grub/grub_eltorito" || {
    echo "GRUB BIOS boot image missing." >&2
    exit 1
}
printf '%s\n' "$ELTORITO" | grep -Fq "/boot/grub/efi.img" || {
    echo "GRUB UEFI boot image missing." >&2
    exit 1
}

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
mkdir -p "$TMP_DIR/live"

echo "=== Extract SquashFS payload from the ISO ==="
xorriso -osirrox on -indev "$ISO" \
    -extract /live/filesystem.squashfs "$TMP_DIR/live/filesystem.squashfs"
SQUASHFS="$TMP_DIR/live/filesystem.squashfs"
[ -s "$SQUASHFS" ] || {
    echo "filesystem.squashfs missing from ISO." >&2
    exit 1
}

echo "=== Inspect SquashFS superblock ==="
unsquashfs -s "$SQUASHFS"

echo "=== Read and decompress every SquashFS entry ==="
# squashfs-tools 4.6.1 (Debian 13) has no '-t' test option.
# Full extraction reads every compressed data block and validates the filesystem.
ROOT="$TMP_DIR/squashfs-root"
mkdir -p "$ROOT"
unsquashfs -no-progress -d "$ROOT" "$SQUASHFS"

echo "=== Verify critical VEYRA system files ==="
for path in \
    etc/os-release \
    usr/lib/os-release \
    usr/bin/calamares \
    usr/sbin/lightdm \
    usr/bin/xfce4-session \
    usr/bin/firefox-esr \
    usr/share/backgrounds/veyra/veyra-wallpaper.svg \
    usr/share/icons/hicolor/scalable/apps/veyra-os.svg \
    etc/calamares/branding/debian/branding.desc; do
    [ -e "$ROOT/$path" ] || {
        echo "Missing expected live-system file: /$path" >&2
        exit 1
    }
done

echo "=== Verify VEYRA distribution identity ==="
grep -Fq 'VEYRA OS 1.0' "$ROOT/usr/lib/os-release" || {
    echo "VEYRA identity missing from /usr/lib/os-release." >&2
    exit 1
}
grep -Fq 'ID=veyra' "$ROOT/usr/lib/os-release" || {
    echo "Incorrect distribution ID." >&2
    exit 1
}

echo "=== Verify package database ==="
[ -s "$ROOT/var/lib/dpkg/status" ] || {
    echo "dpkg status database is missing." >&2
    exit 1
}
for package in calamares lightdm xfce4 firefox-esr live-boot; do
    grep -Fqx "Package: $package" "$ROOT/var/lib/dpkg/status" || {
        echo "Expected package absent from dpkg status: $package" >&2
        exit 1
    }
done

echo "=== SHA256 ==="
sha256sum "$ISO"
echo "ISO static verification passed."
