# Muse iOS Version Spoofer

[![Release](https://img.shields.io/github/v/release/kckirch/muse-ios-version-spoofer?label=release)](https://github.com/kckirch/muse-ios-version-spoofer/releases/latest) [![Build](https://github.com/kckirch/muse-ios-version-spoofer/actions/workflows/build.yml/badge.svg)](https://github.com/kckirch/muse-ios-version-spoofer/actions/workflows/build.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Run Muse without changing your actual iOS version.**

- **What:** Makes Muse's version checks report iOS **27.3.1** instead of your real iOS version.
- **Why:** Muse was refusing to launch or log in on an older iOS version, even though the app could run.
- **How:** The IPA patcher changes two Muse-specific version checks and adds a small version-reporting tweak. The standalone dylib provides a separate per-app injection option.

Nothing is installed into the operating system, and SMS verification is unchanged. This is a version-reporting fix, not an iOS upgrade. The patched IPA has been tested on a physical iPhone running iOS 18 with LiveContainer; other loaders and the standalone dylib are not yet device-tested.

**[Download the latest release](https://github.com/kckirch/muse-ios-version-spoofer/releases/latest)** · [Report an issue](https://github.com/kckirch/muse-ios-version-spoofer/issues/new/choose) · [Technical details](docs/implementation.md)

## Compatibility

| Item | Status |
| --- | --- |
| Muse version | **21.0.0**, build **1142803028** (`com.facebook.hatch`) |
| Minimum OS | Original app and compiled tweak require iOS 18.0 or later; no deployment-target lowering |
| Verified runtime | ARM64 physical iPhone, iOS 18, LiveContainer |
| Other loaders | TrollStore, direct sideloading and jailbreak injection are untested; require their own compatible OS and signing/injection setup |
| Patched IPA | Startup and login confirmed on device |
| Standalone dylib | Builds and passes a scoped host test; physical-device testing pending |
| Other app builds / iOS versions / loaders | Not verified |
| Remote push notifications in LiveContainer | Not supported by LiveContainer |

## Downloads

| File | Use |
| --- | --- |
| [Muse-21.0.0-patcher.zip](https://github.com/kckirch/muse-ios-version-spoofer/releases/latest/download/Muse-21.0.0-patcher.zip) | **Recommended.** Creates the device-tested patched IPA from your own decrypted Muse copy. |
| [MuseOSVersion.dylib](https://github.com/kckirch/muse-ios-version-spoofer/releases/latest/download/MuseOSVersion.dylib) | Experimental standalone tweak for per-app injection. |
| [MuseOSVersion-UIKit-only.dylib](https://github.com/kckirch/muse-ios-version-spoofer/releases/latest/download/MuseOSVersion-UIKit-only.dylib) | Original helper used by the patcher. Included for reproducibility; not a complete fix by itself. |
| [SHA256SUMS](https://github.com/kckirch/muse-ios-version-spoofer/releases/latest/download/SHA256SUMS) | Verify the published release files. |

This repository distributes the original patching tools and tweaks, not Meta's proprietary IPA. Bring your own already-decrypted copy of the supported app build.

## Install

### Option A: patch an IPA (recommended)

**Requirements:** Python 3.8 or newer, your own already-decrypted copy of Muse 21.0.0 (1142803028), and an installer/loader already compatible with your device. No Xcode is needed to run the patcher.

1. Extract `Muse-21.0.0-patcher.zip` into a folder.
2. Put your Muse IPA in that folder, then run the command below. On Windows, use `py -3` instead of `python3` if needed.

   ```sh
   python3 patch_muse.py Muse.ipa Muse-21.0.0-patched.ipa
   ```

3. Save the resulting IPA and import or sign it using your preferred compatible installer. For LiveContainer, import it from the `+` menu (device-tested). For TrollStore or another sideloading method, install the IPA using that loader’s usual procedure if it supports your device and the original app’s minimum OS (not device-tested here). The tweak is bundled already; no separate tweak installation is required.

The patcher leaves the input unchanged and refuses other builds, encrypted executables, unexpected instruction bytes or a mismatched helper. It does not download, install or sign the app itself. Keep an existing installation and its data intact while testing.

### Option B: inject the standalone dylib (experimental)

Download `MuseOSVersion.dylib` and use your existing per-app tweak injection setup for Muse only. For example, see [LiveContainer’s tweak guide](https://livecontainer.github.io/docs/guides/tweaks). Do not install it globally or combine it with the patched IPA. This method still needs physical testing; if it does not work, use Option A.

## Build it yourself

**On GitHub:** use [Actions → Build standalone dylib](https://github.com/kckirch/muse-ios-version-spoofer/actions/workflows/build.yml) → **Run workflow**. Once the job finishes, download the artifact from the run. A Muse IPA is not needed to build the standalone tweak. To produce your own patched IPA using Actions instead, follow the [private-repository guide](docs/github-actions.md).

**On a Mac:** install Xcode with the iPhoneOS SDK, clone this repository and run:

```sh
./build.sh
```

The output is `dist/MuseOSVersion.dylib`. See [CONTRIBUTING.md](CONTRIBUTING.md) for the test commands and patcher reproduction details.

## Frequently asked questions

**Can I use a newer version of Muse?** Not automatically. The patcher checks the exact compatible build and executable fingerprints. A new version requires a fresh inspection, patch and test.

**Can I use TrollStore, another sideloading tool or a jailbreak?** The patch format does not require LiveContainer: it is an unsigned patched IPA, and the separate tweak is an ARM64 dylib. Other installers and injection methods still need testing. The installer must support your actual OS, and the original app needs iOS 18.0 or later. The project does not lower that target, grant entitlements or sign the output.

**Will notifications work?** LiveContainer [does not support remote push notifications](https://github.com/LiveContainer/LiveContainer#limitations). If Muse needs local notification permission, try LiveContainer's per-app **Fix Local Notifications** setting. This patch does not grant notification entitlements.

**Does this update iOS or make older iOS secure?** No. It changes version reporting only for the relevant app code, not the system or available APIs. It does not install Apple's security fixes or make unsupported software officially supported. SMS/account verification is still required.

**Why is there no prepatched IPA in the release?** Muse is third-party software. Keeping the project limited to our original tweak and patching code makes the process independently reviewable and lets users work with their own copy.

## How it works

The first version-only UIKit override was insufficient: Muse reads a separate numeric OS version in its startup logic, and Meta's shared SDK also derives a cached version string. The device-tested patcher handles those two exact executable locations and bundles the small UIKit helper. It does not modify SMS or account verification, tokens, device attestation, system files or kernel version. The standalone variant instead uses a narrowly scoped Foundation method hook. [Read the implementation notes and test evidence](docs/implementation.md).

## Contributing

Reports from other compatible devices are welcome, especially standalone-dylib tests. Please include the app build, iOS version, device model, installation method and reproducible steps. Never attach an IPA, credentials, login codes or private account information. See [CONTRIBUTING.md](CONTRIBUTING.md).

[MIT license](LICENSE) applies to the original code in this repository. Muse is proprietary software belonging to Meta. This project is unofficial and is not affiliated with or endorsed by Meta, Apple or LiveContainer.
