# Muse iOS 18 Compatibility

[![Release](https://img.shields.io/github/v/release/kckirch/muse-ios18-compatibility?label=release)](https://github.com/kckirch/muse-ios18-compatibility/releases/latest) [![Build](https://github.com/kckirch/muse-ios18-compatibility/actions/workflows/build.yml/badge.svg)](https://github.com/kckirch/muse-ios18-compatibility/actions/workflows/build.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

An unofficial compatibility patch for **Muse 21.0.0 (1142803028)** on iOS 18, for people who cannot update their test device and use [LiveContainer](https://github.com/LiveContainer/LiveContainer).

It addresses the app's startup and sign-in iOS version prompts. The patched IPA was tested on a physical iPhone, where login succeeded. A separate injectable dylib is also available, but has not yet been verified on a physical device.

**[Download the latest release](https://github.com/kckirch/muse-ios18-compatibility/releases/latest)** · [Report an issue](https://github.com/kckirch/muse-ios18-compatibility/issues/new/choose) · [Technical details](docs/implementation.md)

## Compatibility

| Item | Status |
| --- | --- |
| Muse version | **21.0.0**, build **1142803028** (`com.facebook.hatch`) |
| Runtime | iOS 18, ARM64; LiveContainer confirmed on one physical iPhone |
| Patched IPA | Startup and login confirmed on device |
| Standalone dylib | Builds and passes a scoped host test; physical-device testing pending |
| Other app builds / iOS versions / loaders | Not verified |
| Remote push notifications in LiveContainer | Not supported by LiveContainer |

## Downloads

| File | Use |
| --- | --- |
| [Muse-21.0.0-patcher.zip](https://github.com/kckirch/muse-ios18-compatibility/releases/latest/download/Muse-21.0.0-patcher.zip) | **Recommended.** Creates the device-tested patched IPA from your own decrypted Muse copy. |
| [MuseOSVersion.dylib](https://github.com/kckirch/muse-ios18-compatibility/releases/latest/download/MuseOSVersion.dylib) | Experimental standalone tweak for per-app injection. |
| [MuseOSVersion-UIKit-only.dylib](https://github.com/kckirch/muse-ios18-compatibility/releases/latest/download/MuseOSVersion-UIKit-only.dylib) | Original helper used by the patcher. Included for reproducibility; not a complete fix by itself. |
| [SHA256SUMS](https://github.com/kckirch/muse-ios18-compatibility/releases/latest/download/SHA256SUMS) | Verify the published release files. |

This repository distributes the original patching tools and tweaks, not Meta's proprietary IPA. Bring your own already-decrypted copy of the supported app build.

## Install

### Option A: patch an IPA (recommended)

**Requirements:** Python 3.8 or newer, your own already-decrypted copy of Muse 21.0.0 (1142803028), and a working LiveContainer setup. No Xcode is needed to run the patcher.

1. Extract `Muse-21.0.0-patcher.zip` into a folder.
2. Put your Muse IPA in that folder, then run the command below. On Windows, use `py -3` instead of `python3` if needed.

   ```sh
   python3 patch_muse.py Muse.ipa Muse-21.0.0-ios18.ipa
   ```

3. Save the resulting IPA to Files and import it from LiveContainer's `+` menu. The tweak is bundled already; no separate tweak installation is required.

The patcher leaves the input unchanged and refuses other builds, encrypted executables, unexpected instruction bytes or a mismatched helper. It does not download, install or sign the app itself. Keep an existing installation and its data intact while testing.

### Option B: inject the standalone dylib (experimental)

Download `MuseOSVersion.dylib` and use the loader's [per-app tweak installation procedure](https://livecontainer.github.io/docs/guides/tweaks) for Muse only. Do not install it globally or combine it with the patched IPA. This method still needs physical testing; if it does not work, use Option A.

## Build it yourself

**On GitHub:** use [Actions → Build standalone dylib](https://github.com/kckirch/muse-ios18-compatibility/actions/workflows/build.yml) → **Run workflow**. Once the job finishes, download the artifact from the run. A Muse IPA is not needed to build the standalone tweak. To produce your own patched IPA using Actions instead, follow the [private-repository guide](docs/github-actions.md).

**On a Mac:** install Xcode with the iPhoneOS SDK, clone this repository and run:

```sh
./build.sh
```

The output is `dist/MuseOSVersion.dylib`. See [CONTRIBUTING.md](CONTRIBUTING.md) for the test commands and patcher reproduction details.

## Frequently asked questions

**Can I use a newer version of Muse?** Not automatically. The patcher checks the exact compatible build and executable fingerprints. A new version requires a fresh inspection, patch and test.

**Can I sideload it directly using another IPA installer or TrollStore?** Those installation paths have not been tested. The current device proof is LiveContainer. The patcher does not grant entitlements or sign the output.

**Will notifications work?** LiveContainer [does not support remote push notifications](https://github.com/LiveContainer/LiveContainer#limitations). If Muse needs local notification permission, try LiveContainer's per-app **Fix Local Notifications** setting. This patch does not grant notification entitlements.

**Does this update iOS or make older iOS secure?** No. It changes version reporting only for the relevant app code, not the system or available APIs. It does not install Apple's security fixes or make unsupported software officially supported. SMS/account verification is still required.

**Why is there no prepatched IPA in the release?** Muse is third-party software. Keeping the project limited to our original tweak and patching code makes the process independently reviewable and lets users work with their own copy.

## How it works

The first version-only UIKit override was insufficient: Muse reads a separate numeric OS version in its startup logic, and Meta's shared SDK also derives a cached version string. The device-tested patcher handles those two exact executable locations and bundles the small UIKit helper. It does not modify SMS or account verification, tokens, device attestation, system files or kernel version. The standalone variant instead uses a narrowly scoped Foundation method hook. [Read the implementation notes and test evidence](docs/implementation.md).

## Contributing

Reports from other compatible devices are welcome, especially standalone-dylib tests. Please include the app build, iOS version, device model, installation method and reproducible steps. Never attach an IPA, credentials, login codes or private account information. See [CONTRIBUTING.md](CONTRIBUTING.md).

[MIT license](LICENSE) applies to the original code in this repository. Muse is proprietary software belonging to Meta. This project is unofficial and is not affiliated with or endorsed by Meta, Apple or LiveContainer.
