# VEYRA OS 1.0

**LIGHTWEIGHT. REFINED. YOURS.**

VEYRA OS is an amd64 Live Linux distribution based on Debian 13 (Trixie), using XFCE, LightDM and Calamares. The project is maintained in this repository under the `os/` directory.

## Current desktop

- Dark graphite interface with orange VEYRA accents, custom wallpaper, icon and GTK/XFWM theme.
- XFCE session with LightDM. The Live account is created by live-config as `veyra`; its default password is `live`.
- Branded LightDM greeter background. The live session's autologin is handled by live-config rather than a persistent LightDM autologin rule, so an installed system does not inherit a hard-coded `veyra` autologin.
- VEYRA Control Center launches the real desktop tools: XFCE Settings, Synaptic package manager, XFCE Terminal, XFCE Task Manager, Thunar, VEYRA IDE and Calamares.
- VEYRA Files, VEYRA Terminal, VEYRA Monitor and VEYRA Settings are branded launchers for their respective XFCE applications.
- VEYRA Store opens Synaptic and uses the configured Debian APT repositories; it is not a separate proprietary app marketplace.

## VEYRA language and IDE

The image includes the VEYRA interpreter and Tk-based VEYRA IDE.

```sh
veyra program.vy
veyra --interactive
veyra-ide
veyra-control-center
```

The OS runtime supports variables, expressions, output, conditionals, `while`, `repeat`, `each`, functions, inclusive `for name in first..last` loops and `sleep(seconds)`. The documented syntax is tested in CI with an executable `.vy` sample. The IDE includes editing, syntax highlighting, file open/save, line numbers and program execution.

## GitHub Actions build

Workflow: `.github/workflows/veyra-os-build.yml`

A push to an `os/**` branch or manual `workflow_dispatch` starts the build. The artifact is named `veyra-os-1.0-amd64` and contains the ISO, SHA256 checksum and build logs.

Expected output:
- `dist/VEYRA-OS-1.0-amd64.iso`
- `dist/VEYRA-OS-1.0-amd64.iso.sha256`
- ISO volume label: `VEYRA_OS_1.0`

## Local build

Use a Debian Trixie amd64 host with root privileges and at least 10 GiB free. Install the same build packages listed in the workflow, then run:

```sh
sudo bash os/scripts/build-iso.sh
```

The build script checks host tools, package availability, dependency health and disk space before building. It cleans only generated Live-Build state under `os/`.

## Verification and limitations

- `test-source.sh` checks shell/Python syntax and executes the documented VEYRA language example.
- `verify-iso.sh` checks ISO metadata, BIOS and UEFI El Torito records, embedded SquashFS and core system files.
- `qemu-smoke-test.sh` attempts BIOS and UEFI virtual boots and looks for Linux kernel/live-boot output on the serial console.
- A QEMU smoke test is not a full hardware compatibility test and does not prove that Calamares can complete an installation to a physical disk. Those checks remain required before calling the release production-ready.
- The package store is Synaptic over Debian repositories. Several branded launchers intentionally integrate proven XFCE applications rather than reimplementing desktop infrastructure.
- Package versions and Debian snapshot repositories are not yet pinned for strict reproducible builds.

## Installation

1. Download the ISO artifact from the successful GitHub Actions run.
2. Write the ISO to a USB drive with an image-writing utility.
3. Boot the computer from the USB drive and test the Live desktop.
4. Launch **Install VEYRA OS** from the desktop or Control Center and follow Calamares.

Do not install over a disk containing data you need to keep unless you have a separate backup.
