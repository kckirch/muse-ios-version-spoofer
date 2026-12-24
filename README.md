# Muse iOS Version Spoofer

[![Release](https://img.shields.io/github/v/release/kckirch/muse-ios-version-spoofer?label=release)](https://github.com/kckirch/muse-ios-version-spoofer/releases/latest) [![Build](https://github.com/kckirch/muse-ios-version-spoofer/actions/workflows/build.yml/badge.svg)](https://github.com/kckirch/muse-ios-version-spoofer/actions/workflows/build.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Muse checks the reported iOS version at launch and sign-in and refuses to proceed on some versions. This tweak makes those checks see **27.3.1** instead.

The IPA patcher changes Muse’s startup version check and Meta SDK version reporting, and bundles a `UIDevice.systemVersion` hook. The standalone dylib is an alternative for per-app injection.

## Compatibility

| | |
| --- | --- |
| Muse | **21.0.0** (build **1142803028**), `com.facebook.hatch` |
| Architecture | ARM64; original app minimum iOS 18.0 unchanged |
| Patched IPA | Launch and login verified on iOS 18 / LiveContainer |
| Standalone dylib | Host-tested; device testing pending |
| Other loaders | TrollStore, direct sideloading and jailbreak injection not yet tested |

## [Downloads](https://github.com/kckirch/muse-ios-version-spoofer/releases/latest)

| File | Description |
| --- | --- |
| [Muse-21.0.0-patcher.zip](https://github.com/kckirch/muse-ios-version-spoofer/releases/latest/download/Muse-21.0.0-patcher.zip) | **Recommended:** builds the tested patched IPA from your decrypted copy. |
| [MuseOSVersion.dylib](https://github.com/kckirch/muse-ios-version-spoofer/releases/latest/download/MuseOSVersion.dylib) | Experimental standalone per-app tweak. |
| [MuseOSVersion-UIKit-only.dylib](https://github.com/kckirch/muse-ios-version-spoofer/releases/latest/download/MuseOSVersion-UIKit-only.dylib) | Patcher helper only; not a complete fix when used alone. |
| [SHA256SUMS](https://github.com/kckirch/muse-ios-version-spoofer/releases/latest/download/SHA256SUMS) | Release checksums. |

## Install

### Patched IPA

1. Download and extract `Muse-21.0.0-patcher.zip`.
2. Put your already-decrypted Muse 21.0.0 IPA in the extracted folder and name it `Muse.ipa`.
3. Open Terminal or PowerShell in that folder. With Python 3 installed, run:

   ```sh
   python3 patch_muse.py Muse.ipa Muse-21.0.0-patched.ipa
   ```

   On Windows, use `py -3` in place of `python3` if needed.
4. Install or import `Muse-21.0.0-patched.ipa` using your usual sideloading method. The tweak is already bundled.

The patcher refuses a different build or unexpected executable bytes and leaves your original IPA unchanged.

### Standalone tweak

Inject `MuseOSVersion.dylib` into Muse only with your existing per-app tweak loader. Do not combine it with the patched IPA. See the [LiveContainer tweak guide](https://livecontainer.github.io/docs/guides/tweaks) for one example.

## Build

- [GitHub Actions: build the dylib](https://github.com/kckirch/muse-ios-version-spoofer/actions/workflows/build.yml) — no IPA required.
- [GitHub Actions: patch an IPA in your own private repo](docs/github-actions.md).
- On macOS with Xcode: `./build.sh`.

[Implementation and tests](docs/implementation.md) · [Contributing](CONTRIBUTING.md) · [Report compatibility](https://github.com/kckirch/muse-ios-version-spoofer/issues/new/choose)

**Notes:** LiveContainer does not support [remote push notifications](https://github.com/LiveContainer/LiveContainer#limitations). The project distributes original tooling only; bring your own IPA.

[MIT](LICENSE) · Unofficial; not affiliated with Meta, Apple or LiveContainer.
