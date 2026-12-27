# Simple-WSA — Pure 64-Bit WSA for Surface Pro 11 (ARM64)

> [!NOTE]
> Simple-WSA is **free for personal noncommercial use** at `https://github.com/simplelumine/simple-wsa-pub` under the [PolyForm Noncommercial License 1.0.0](LICENSE) (with Linux kernel configuration and patches open-sourced under [`GPL-2.0-only`](kernel/)). Commercial resale, paid bundling, activation-code wrappers, or paid installation services are strictly prohibited — if you paid for this package anywhere, please request a refund.

A clean, pure 64-bit (`arm64-v8a`) Windows Subsystem for Android (WSA) setup put together for **Microsoft Surface Pro 11 (Snapdragon / ARM64)**.

---

## Why This Exists

Microsoft discontinued Windows Subsystem for Android right before the Surface Pro 11 shipped — just as Surface finally moved to native ARM64 hardware where mobile apps feel right at home on a 2-in-1 PC. Because the final official WSA release (`2407.40000.4.0`) still relied on legacy 32-bit ARM components that Surface Pro 11 hardware no longer executes, stock builds do not work cleanly out of the box.

Simple-WSA is a personal hobby project built to keep everyday Android apps working smoothly on my own Surface Pro 11 without root hacks or bloat, shared freely as-is in case fellow Surface Pro 11 owners find it useful.

---

## Overview

- **Pure 64-Bit (`arm64-v8a`) Setup**: Adapted for Surface Pro 11's 64-bit-only architecture with legacy 32-bit components removed and a custom 64-bit Linux kernel ([`kernel/`](kernel/)).
- **Smooth Everyday Experience**: Working hardware video playback, responsive 120Hz window rendering, and modest memory usage tuned for daily apps.
- **Clean, Rootless Google Play**: Minimal Google Play Store & Play Services with an updated 64-bit WebView (updatable via Play Store), with Amazon Appstore and telemetry uploaders removed.
- **Plain-Text Installer**: Straightforward `Install.cmd` + `Install.ps1` scripts that you can inspect in Notepad — no unsigned third-party `.exe` installers.

---

## Hardware & Prerequisites

- **Target Device**: Built and tested on **Microsoft Surface Pro 11 (Snapdragon / Windows 11 ARM64, `24H2` or newer)** — *note: this is for the Snapdragon ARM64 edition, not the Intel `x86_64` Lunar Lake business model*.
- **System Prerequisites**: Same standard Windows 11 prerequisite as official Microsoft WSA (**Virtual Machine Platform** enabled under *Turn Windows features on or off*).
- **Personal Project Note**: Because this was put together by one person for personal daily use on a Surface Pro 11, it may still have rough edges and does not make compatibility promises for other devices.

---

## Quick Start Installation

### 1. Extract to `C:\ProgramData\SimpleWSA`
*(Ensure Windows **Virtual Machine Platform** is enabled as required by standard WSA, and uninstall any existing WSA installation from Windows Settings first.)*

1. Download the latest `simple-wsa-<version>-arm64-full.7z` archive from [**GitHub Releases**](../../releases/latest).
2. Extract the archive using [7-Zip](https://www.7-zip.org/) or NanaZip directly to:
   ```text
   C:\ProgramData\SimpleWSA
   ```
   *(Tip: `C:\ProgramData` is hidden in File Explorer by default — paste `C:\ProgramData\SimpleWSA` directly into the address bar or 7-Zip extraction path.)*

> [!IMPORTANT]
> **Do NOT delete, move, or rename `C:\ProgramData\SimpleWSA` after installation!**
> Simple-WSA registers directly from this folder so it does not duplicate `1.5 GB` of partition images under `C:\Program Files\WindowsApps`.

### 2. Run `Install.cmd`
Double-click **`Install.cmd`** inside `C:\ProgramData\SimpleWSA`:
1. Approve the Windows Administrator (UAC) prompt.
2. `Install.ps1` verifies the SHA-256 checksums of the extracted package files, enables Windows Developer Mode sideloading, registers Simple-WSA in-place, and quietly initializes the subsystem in the background (adding **Play Store** to your Windows Start Menu).
3. On a fresh installation, click **OK** once on the one-time notice dialog (~4 seconds after installation finishes; it disables itself permanently afterward).

---

## Recommended Setting (`As needed`)

> [!TIP]
> **Leave "Subsystem resources" set to `As needed` (the default) in Windows Subsystem for Android Settings.**
> - Simple-WSA starts in a few seconds when you open an Android app and drops back to **`0 MB` RAM** once all Android windows are closed, while avoiding Windows Modern Standby (`S0ix`) sleep/wake graphics quirks that can occur in background-resident modes.

---

## Checksum Verification

You can verify the downloaded `.7z` archive against `SHA256SUMS.txt` (and GitHub's asset SHA-256 badge) on the [**Releases**](../../releases/latest) page before extracting:

```powershell
Get-FileHash .\simple-wsa-*-arm64-full.7z -Algorithm SHA256
```

`Install.ps1` also checks the SHA-256 hashes of all extracted files automatically prior to registration.

---

## Troubleshooting

- **Subsystem does not start right after enabling `VirtualMachinePlatform`**: Restart Windows once after enabling `VirtualMachinePlatform`.
- **`Add-AppxPackage` reports missing `Microsoft.UI.Xaml.2.8` or `Microsoft.VCLibs.140.00` (`0x80073CF3`)**: On freshly installed or stripped Windows 11 systems, open **Microsoft Store → Library → Get updates** once to pull Microsoft's standard WinUI / Visual C++ UWP runtime packages, then re-run `Install.cmd`.

---

## In-Place Upgrades & Uninstallation

### Updating Without Losing Data
Your installed Android apps and user data are stored separately by Windows under:
`%LOCALAPPDATA%\Packages\MicrosoftCorporationII.WindowsSubsystemForAndroid_8wekyb3d8bbwe\LocalCache\`

To update to a newer release while keeping your data:
1. Close open Android apps (or run `WsaClient.exe /shutdown`) and extract the new archive over `C:\ProgramData\SimpleWSA`.
2. Double-click **`Install.cmd`**.

### Uninstallation
To remove Simple-WSA (note: removing the Appx package also deletes your Android user data under `LocalCache`):
```powershell
Get-AppxPackage MicrosoftCorporationII.WindowsSubsystemForAndroid* | Remove-AppxPackage
```
Once completed, you can delete `C:\ProgramData\SimpleWSA`.

---

## Kernel Source (`GPL-2.0`)

Kernel configuration and patches for `Tools/kernel` (`GPL-2.0-only`) are available in [`kernel/`](kernel/).

---

## Disclaimer

Simple-WSA is an independent personal hobby project for Surface Pro 11 and is provided "as is" without warranty of any kind. It is **not** affiliated with, endorsed by, or sponsored by Microsoft Corporation, Google LLC, or Qualcomm Technologies, Inc. All third-party product names and trademarks belong to their respective owners. See [`LICENSE`](LICENSE) for full notices.

---

*Crafted for Surface Pro 11 · with Gemini*
