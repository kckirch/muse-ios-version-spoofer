# Implementation

Muse 21.0.0 (1142803028), `com.facebook.hatch`, ARM64.

## Version reporting

| Path | Patched value |
| --- | --- |
| `UIDevice.systemVersion` | `27.3.1` |
| Muse startup version check | `27.3.1` |
| `METAOSGetVersion` and the derived cached version string | `27.3.1` |

The IPA patcher verifies the app build, executable code hashes and expected instruction bytes, applies two version-reporting changes, and adds the UIKit-only helper. It removes stale signature metadata from modified executables and checks that unrelated archive entries remain identical. Signing and installation are left to the loader.

The standalone dylib uses a Foundation method hook scoped to callers in the `HCHNetworkStack` image plus the Muse-scoped UIKit hook. Other Foundation callers retain the actual OS version. It requires compatible injection timing and bundle identity.

No deployment-target lowering, authentication logic changes, device attestation changes or new entitlements.

## Validation

| Verification | Result |
| --- | --- |
| Exact app build, code fingerprints and opcode guards | Passed |
| ARM64 version-return fixtures | Passed |
| ZIP CRC and unchanged resource hashes | Passed |
| Python patcher guard tests | Passed |
| Standalone caller-scope host test | Passed |
| GitHub Actions standalone build and checksum | Passed |
| Patched IPA launch/login, iOS 18 / LiveContainer | Passed on physical device |
| Standalone dylib and other installers on physical devices | Not verified |

Reference output SHA-256: `9c42ad8cc56881d776476df17885ea6152f7dfcfc4d3d57735980771d589544f`. ZIP metadata can differ for other matching inputs. See release `SHA256SUMS` for actual tool files.
