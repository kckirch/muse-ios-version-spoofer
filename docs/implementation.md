# Implementation and validation

## Scope

Muse 21.0.0 (1142803028), bundle ID `com.facebook.hatch`, ARM64. This is a version-specific compatibility experiment, not a general-purpose version spoofer.

## What we found

| Attempt | Change | Observed result |
| --- | --- | --- |
| v1 | Override `UIDevice.systemVersion` only | Startup “Update iOS to use Muse” remained. |
| v2 | Change the startup caller's numeric OS version result | Startup passed and the SMS screen appeared; a separate “Update iOS to log in” prompt remained. |
| v3 | Keep the startup change, update Meta's shared numeric OS getter, retain the UIKit helper | Login succeeded on an iOS 18 physical iPhone via LiveContainer. |

Static inspection found that the startup path calls Meta's `METAOSGetVersion`, backed by Foundation's `NSProcessInfo.operatingSystemVersion`. `METAOSGetVersionString` derives its cached string from that numeric getter. The project uses the same compatibility version (`27.3.1`) at those version-reporting points. The source of the second login prompt itself was not independently established; the exact prompt title was absent from the inspected app archive.

### Patched IPA

- `patch_muse.py` checks the app identifier, version, build, ARM64 executable code hashes and original instruction bytes before changing the two known sites.
- It adds the original UIKit helper, removes stale code-signature metadata from the modified executables, and validates the resulting ZIP. No unrelated resource is modified. The patcher never signs, installs, downloads or decrypts the app.
- The helper is generated from [`src/UIDeviceHook.m`](../src/UIDeviceHook.m). The exact released helper is included because reproducing the tested package requires its exact bytes. The helper alone is insufficient.

### Standalone tweak

[`src/StandaloneHook.m`](../src/StandaloneHook.m) implements an alternate runtime approach. It changes Foundation's numeric version result only for calls originating in the Meta `HCHNetworkStack` image, and scopes the UIKit getter to the selected Muse app. Other Foundation callers retain the real system version. Loading order and behavior in LiveContainer have not been confirmed on a physical device. It is not the same implementation as the verified patched IPA.

## Evidence

| Verification | Result |
| --- | --- |
| Exact source app build, code fingerprints and instruction patterns | Passed |
| ARM64 version-return instruction fixtures | Passed |
| Output ZIP CRC and unchanged entry SHA-256 comparisons | Passed |
| Reference input reproduces tested v3 IPA | Byte-for-byte identical |
| Python patcher guard tests | 2 passed locally |
| Standalone scope test using a mock SDK on macOS | Passed: mock Meta caller gets 27.3.1; unrelated caller retains actual OS |
| Patched IPA startup and login on physical iPhone, iOS 18 / LiveContainer | Confirmed by tester |
| Standalone physical device, remote push, other loaders and features | Not verified |

Reference patched package SHA-256: `9c42ad8cc56881d776476df17885ea6152f7dfcfc4d3d57735980771d589544f`. An IPA with different ZIP packaging can produce a different output hash even when its executable code matches. Published tool hashes are in the release's `SHA256SUMS`.
