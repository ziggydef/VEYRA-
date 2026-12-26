# VEYRA OS 1.0

**LIGHTWEIGHT. REFINED. YOURS.**  
Developed by Ziggy

VEYRA OS is a Debian 13 (Trixie) amd64 Live system with XFCE, LightDM and Calamares. This directory contains the Live-Build configuration and CI pipeline.

## GitHub Actions

Workflow: .github/workflows/veyra-os-build.yml

A push to an os/** branch or manual workflow_dispatch starts the build. The Actions artifact is named veyra-os-1.0-amd64 and contains the ISO, SHA256 file and build logs. The ISO workspace path is dist/VEYRA-OS-1.0-amd64.iso; generated binaries are not committed.

## Local build

Use a Debian Trixie amd64 host with root privileges and at least 10 GiB free. Install the same build packages listed in the workflow, then run:

    sudo bash os/scripts/build-iso.sh

The build script checks tools, package availability, dependency health and disk space before starting. It cleans only generated Live-Build state under os/.

## Included system

- Debian 13 Trixie, amd64, Live-Build and SquashFS
- GRUB BIOS and UEFI, Live / Safe Graphics / Failsafe entries
- XFCE and LightDM, VEYRA dark-violet wallpaper and theme
- Firefox ESR, Thunar, Mousepad, archive utilities
- NetworkManager, PipeWire, GParted and system diagnostics
- Calamares with Debian's packaged module configuration and VEYRA branding override

## Verification

verify-iso.sh checks the ISO with xorriso, BIOS and UEFI El Torito records, extracts and tests the embedded SquashFS, and checks core system files. qemu-smoke-test.sh attempts BIOS and UEFI virtual boots.

A QEMU boot reaching the Linux kernel is only a smoke test; it is not a full hardware or completed installer test. Those require a writable VM target or real hardware.

## Output

- dist/VEYRA-OS-1.0-amd64.iso
- dist/VEYRA-OS-1.0-amd64.iso.sha256
- Volume label: VEYRA_OS_1.0

For strict reproducibility, package versions and Debian snapshot repositories should be pinned before production signing.
