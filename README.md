# Muse iOS Compatibility

Unofficial, version-specific compatibility experiment for **Muse 21.0.0 (build 1142803028)** on an iOS 18 test device with LiveContainer. Bundle ID: `com.facebook.hatch`.

**Status:** The exact patched IPA produced by the release patcher was reported working through login on an iOS 18 physical iPhone. The separately built standalone dylib has a host scope test but has not yet been verified on a physical iPhone. Neither changes the real OS, installs security updates, or disables SMS verification. Using an older OS and a modified app has risks; this does not make an older OS secure or officially supported.

## Easiest: patch your own IPA

1. Download `Muse-21.0.0-patcher.zip` from Releases and extract it.
2. Provide your own lawfully obtained, already decrypted Muse **21.0.0 / 1142803028** IPA. No app binary or decryption service is supplied here.
3. From the extracted folder, run:
   ```sh
   python3 patch_muse.py /path/to/Muse.ipa Muse-21.0.0-ios18.ipa
   ```
4. Import the result into LiveContainer using its normal IPA import. The output is not independently signed; LiveContainer handles its normal signing/import process. Do not delete an existing installation or its data just to test the new copy.

The patcher will refuse an encrypted file, different build, unexpected executable code, or incorrect hook. It creates a new IPA and checks all unrelated archive entries are byte-identical. It makes no network calls and does not access your account.

## Standalone tweak (experimental)

`MuseOSVersion.dylib` is the independently built tweak for an existing authorized injection setup (e.g. per-app LiveContainer tweak loading). Use it for **Muse only**. Do not install it globally. It scopes the numeric version override to calls from the `HCHNetworkStack` SDK, and the UIKit getter to the Muse app. Injection timing, bundle identity and the actual native login path must still be tested on device; this is not the exact tested IPA route.

`MuseOSVersion-UIKit-only.dylib` is the small original helper used in the verified IPA patcher. It **does not** solve both checks by itself. It is included for byte-for-byte reproducibility, not as a recommended standalone tweak.

## GitHub Actions

- **Build standalone dylib:** Actions → *Build standalone dylib* → Run workflow. Downloads a small artifact with the dylib and checksum; no Muse IPA is needed.
- **Patch a private IPA:** create a **new private repository** containing this source (do not upload any proprietary IPA to the public repository). Put your own exact decrypted IPA on a private release in that repository. In Actions, run *Patch a private Muse IPA*, specifying the private release tag and exact asset filename. Download the resulting private Actions artifact, then import it into LiveContainer. The job refuses public repositories and keeps the output for one day. Keep that repository private; or use the local patcher instead.

You can also build the standalone dylib locally on a Mac with the iPhoneOS SDK using `./build.sh`. Run `python3 -m unittest discover -s tests` and `tests/test_standalone.sh` for the local checks.

## What changed

The first attempt only changed `UIDevice.systemVersion`. It still showed the startup “Update iOS to use Muse” screen. Static inspection showed the relevant startup caller uses Meta’s `METAOSGetVersion`, backed by Foundation’s `NSProcessInfo.operatingSystemVersion`.

The second IPA made that particular caller see the selected compatibility version; on the test iPhone it reached the SMS verification screen, but a separate “Update iOS to log in” prompt appeared. That second title was absent from the app archive, so it may be service-provided; the source of the message was not independently confirmed.

The third IPA preserves the startup patch, makes the shared Meta numeric version getter report **27.3.1** (its cached string representation is derived from it), and bundles the original UIKit version-reporting helper. The login then worked on the test device. The patch touches two exact executable locations, checked against known code hashes, and adds only our small dylib. No login decisions, SMS codes, tokens, device attestation, system files, actual API availability or kernel version are modified. This does not reproduce any actual newer iOS capability.

The experimental standalone dylib instead overrides Foundation's numeric version getter for Meta SDK callers using an Objective-C method hook. It leaves other Foundation callers unchanged. A mock SDK test exercises that distinction; it is not yet proof of LiveContainer injection or a successful phone login.

## Validation and limitations

- Original version/build and expected executable code verified before patching.
- ARM64 instruction fixtures returned the expected version; complete archive CRC and resource-hash comparisons passed.
- The original release input reproduced the working third IPA byte-for-byte (SHA-256 `9c42ad8cc56881d776476df17885ea6152f7dfcfc4d3d57735980771d589544f`). Other valid input ZIP packaging can change output archive bytes.
- Device test: the user confirmed the third build worked. No claim about universal device support, unrelated Muse features, future builds, or availability of a service.
- Original Muse is proprietary software belonging to Meta. No original or modified app IPA is hosted here. This project is not affiliated with or endorsed by Meta, Apple or LiveContainer. Only original compatibility tooling is released.
