# Contributing

Thanks for testing or improving this project. Keep changes focused on version reporting and compatibility, not login or device security mechanisms.

## Reporting a bug

Use the [issue form](https://github.com/kckirch/muse-ios18-compatibility/issues/new/choose). Include the exact Muse version/build, iOS version, device model, loader and version, whether you used the IPA patcher or standalone dylib, and the steps to reproduce. Remove account IDs, phone numbers, login codes and tokens from logs. Do not attach original or patched proprietary IPAs.

## Building and testing

The patcher uses the Python standard library. In the repository root:

```sh
python3 -m unittest discover -s tests
```

On a Mac with Xcode and the iPhoneOS SDK, check the standalone scope and compile:

```sh
tests/test_standalone.sh
./build.sh
```

Standalone output is `dist/MuseOSVersion.dylib`. The separate UIKit-only helper used to reproduce the original release is available in `fixtures/`; its matching source is `src/UIDeviceHook.m`. The patcher requires this exact helper so the tested output can be reproduced. For the repository checkout, run the patcher with `--hook fixtures/MuseOSVersion-UIKit-only.dylib`.

For a new supported app build, use fresh code fingerprints and expected instruction patterns. Include independent reproduction evidence, verify other resources remain unchanged, and record the actual device and method tested. Do not label a host-only test a device pass.
