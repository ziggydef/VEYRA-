#!/usr/bin/env bash
set -Eeuo pipefail
OS_DIR="$(cd -- "$(dirname -- "$0")/.." && pwd)"
REPO_DIR="$(cd -- "$OS_DIR/.." && pwd)"
DIST_DIR="$REPO_DIR/dist"
LOG_DIR="$REPO_DIR/logs"
mkdir -p "$DIST_DIR" "$LOG_DIR"
exec > >(tee -a "$LOG_DIR/veyra-os-build.log") 2>&1
fail() { echo "::error::$*" >&2; exit 1; }
need() { command -v "$1" >/dev/null 2>&1 || fail "Missing host command: $1"; }

echo "=== VEYRA OS 1.0 preflight ==="
echo "OS source: $OS_DIR"
echo "Repository: $REPO_DIR"
for tool in lb debootstrap xorriso mksquashfs unsquashfs isohybrid grub-mkrescue grub-mkstandalone mcopy mkfs.vfat python3 sha256sum; do
    need "$tool"
done
lb --version
dpkg-query -W live-build xorriso squashfs-tools syslinux-utils
apt-get check
for package in calamares calamares-settings-debian firefox-esr linux-image-amd64; do
    apt-cache policy "$package" | sed -n '1,8p'
done
AVAILABLE_KB="$(df -Pk "$REPO_DIR" | awk 'NR==2 {print $4}')"
MINIMUM_KB=$((10 * 1024 * 1024))
[ "$AVAILABLE_KB" -ge "$MINIMUM_KB" ] || fail "At least 10 GiB of free space is required."

echo "=== Source checks ==="
bash "$OS_DIR/tests/test-source.sh"

echo "=== Clean generated Live-Build state only ==="
cd "$OS_DIR"
lb clean --purge || true
rm -f "$OS_DIR"/live-image-*.iso "$OS_DIR"/*.hybrid.iso

echo "=== Patch GRUB menu generator ==="
python3 "$OS_DIR/scripts/patch-live-build-grub.py"
echo "=== Configure Debian Trixie amd64 ==="
chmod +x "$OS_DIR/auto/config"
"$OS_DIR/auto/config"

echo "=== Build ISO ==="
SOURCE_DATE_EPOCH="$(git -C "$REPO_DIR" log -1 --format=%ct 2>/dev/null || date +%s)"
export SOURCE_DATE_EPOCH
lb build --verbose

ISO_CANDIDATES="$(find "$OS_DIR" -maxdepth 1 -type f -name 'live-image-*.iso' -size +0c -print)"
ISO_COUNT="$(printf '%s\n' "$ISO_CANDIDATES" | sed '/^$/d' | wc -l)"
[ "$ISO_COUNT" -eq 1 ] || fail "Expected one non-empty ISO, found $ISO_COUNT."
FINAL_ISO="$DIST_DIR/VEYRA-OS-1.0-amd64.iso"
mv -f "$ISO_CANDIDATES" "$FINAL_ISO"

GRUB_CFG="$OS_DIR/binary/boot/grub/grub.cfg"
[ -s "$GRUB_CFG" ] || fail "Generated GRUB configuration is missing."
for label in "VEYRA OS Live" "VEYRA OS Live (Safe Graphics)" "VEYRA OS Failsafe"; do
    grep -Fq "$label" "$GRUB_CFG" || fail "GRUB entry missing: $label"
done

echo "=== Verify final ISO and embedded SquashFS ==="
bash "$OS_DIR/scripts/verify-iso.sh" "$FINAL_ISO"
sha256sum "$FINAL_ISO" | tee "$FINAL_ISO.sha256"
printf '\nISO: %s\n' "$FINAL_ISO"
du -h "$FINAL_ISO"
echo "Build and static verification completed."
