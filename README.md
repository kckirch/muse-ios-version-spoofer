# Muse iOS Version Spoofer

[![Release](https://img.shields.io/github/v/release/kckirch/muse-ios-version-spoofer?label=release)](https://github.com/kckirch/muse-ios-version-spoofer/releases/latest) [![Build](https://github.com/kckirch/muse-ios-version-spoofer/actions/workflows/build.yml/badge.svg)](https://github.com/kckirch/muse-ios-version-spoofer/actions/workflows/build.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

App-specific iOS version spoof for **Muse**. Reports **27.3.1** to Muse's version checks to resolve its OS version restriction. The patcher modifies the relevant Meta SDK numeric version reporting and the startup check, and bundles a `UIDevice.systemVersion` hook. The alternative standalone dylib uses runtime hooks. Account verification is unchanged.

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

Extract the patcher and place your own already-decrypted, matching Muse IPA in the folder. Run:

```sh
python3 patch_muse.py Muse.ipa Muse-21.0.0-patched.ipa
```

Use `py -3` on Windows if necessary. Import the unsigned output with your preferred compatible installer. The tweak is included. The patcher refuses a different build or unexpected executable bytes and leaves your input unchanged.

### Standalone tweak

Inject `MuseOSVersion.dylib` into Muse only with your existing per-app tweak loader. Do not combine it with the patched IPA. See the [LiveContainer tweak guide](https://livecontainer.github.io/docs/guides/tweaks) for one example.

## Build

- [GitHub Actions: build the dylib](https://github.com/kckirch/muse-ios-version-spoofer/actions/workflows/build.yml) — no IPA required.
- [GitHub Actions: patch an IPA in your own private repo](docs/github-actions.md).
- On macOS with Xcode: `./build.sh`.

[Implementation and tests](docs/implementation.md) · [Contributing](CONTRIBUTING.md) · [Report compatibility](https://github.com/kckirch/muse-ios-version-spoofer/issues/new/choose)

**Notes:** LiveContainer does not support [remote push notifications](https://github.com/LiveContainer/LiveContainer#limitations). The project distributes original tooling only; bring your own IPA. No new OS APIs or entitlements are added.

[MIT](LICENSE) · Unofficial; not affiliated with Meta, Apple or LiveContainer.
