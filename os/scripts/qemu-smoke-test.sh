#!/usr/bin/env bash
set -Eeuo pipefail
OS_DIR="$(cd -- "$(dirname -- "$0")/.." && pwd)"
REPO_DIR="$(cd -- "$OS_DIR/.." && pwd)"
ISO="$REPO_DIR/dist/VEYRA-OS-1.0-amd64.iso"
[ -s "$ISO" ] || { echo "ISO missing; QEMU test cannot run." >&2; exit 1; }
command -v qemu-system-x86_64 >/dev/null || { echo "::warning::QEMU unavailable; skipping virtual boot test."; exit 0; }
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

BIOS_LOG="$TMP/bios.log"
echo "=== QEMU BIOS smoke test ==="
set +e
timeout 180s qemu-system-x86_64 -machine pc,accel=tcg -m 3072 -smp 2 -cpu max -cdrom "$ISO" -boot order=d -display none -serial "file:$BIOS_LOG" -monitor none -no-reboot
STATUS=$?
set -e
if [ "$STATUS" -ne 0 ] && [ "$STATUS" -ne 124 ]; then cat "$BIOS_LOG" 2>/dev/null || true; exit 1; fi
grep -Eqi 'Linux version|Run /init as init process|live-boot' "$BIOS_LOG" || { echo "BIOS did not reach Linux kernel." >&2; cat "$BIOS_LOG" || true; exit 1; }
echo "BIOS reached Linux kernel."

OVMF_CODE="$(find /usr/share/OVMF -maxdepth 1 -type f \( -name 'OVMF_CODE.fd' -o -name 'OVMF_CODE_4M.fd' \) | head -n1)"
OVMF_VARS="$(find /usr/share/OVMF -maxdepth 1 -type f \( -name 'OVMF_VARS.fd' -o -name 'OVMF_VARS_4M.fd' \) | head -n1)"
if [ -z "$OVMF_CODE" ] || [ -z "$OVMF_VARS" ]; then echo "::warning::OVMF unavailable; UEFI QEMU test skipped."; exit 0; fi
cp "$OVMF_VARS" "$TMP/OVMF_VARS.fd"
UEFI_LOG="$TMP/uefi.log"
echo "=== QEMU UEFI smoke test ==="
set +e
timeout 180s qemu-system-x86_64 -machine q35,accel=tcg -m 3072 -smp 2 -cpu max \
  -drive "if=pflash,format=raw,readonly=on,file=$OVMF_CODE" \
  -drive "if=pflash,format=raw,file=$TMP/OVMF_VARS.fd" \
  -cdrom "$ISO" -boot order=d -display none -serial "file:$UEFI_LOG" -monitor none -no-reboot
STATUS=$?
set -e
if [ "$STATUS" -ne 0 ] && [ "$STATUS" -ne 124 ]; then cat "$UEFI_LOG" 2>/dev/null || true; exit 1; fi
grep -Eqi 'Linux version|Run /init as init process|live-boot' "$UEFI_LOG" || { echo "UEFI did not reach Linux kernel." >&2; cat "$UEFI_LOG" || true; exit 1; }
echo "UEFI reached Linux kernel."
