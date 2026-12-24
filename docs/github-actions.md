# GitHub Actions: build a private patched IPA

The public [Build standalone dylib](https://github.com/kckirch/muse-ios-version-spoofer/actions/workflows/build.yml) workflow needs no Muse files. The separate **Patch a private Muse IPA** workflow lets you use your own input without setting up Python locally.

1. On the project homepage, select **Use this template → Create a new repository**. Choose **Private**. Do not use a public fork for the IPA. Keep this repository private, including Releases and Actions artifacts.
2. Create a release in your private repository. Attach your own already-decrypted Muse 21.0.0 (1142803028) IPA as an asset. Use a simple filename such as `Muse.ipa` and a tag such as `input-21.0.0`.
3. Open **Actions → Patch a private Muse IPA → Run workflow**. Supply the exact input tag and asset filename.
4. When the job finishes, download the artifact on the run page. Extract the IPA and import or sign it using your preferred compatible IPA installer. LiveContainer is the tested path.

The workflow checks repository privacy before obtaining the input and before uploading output. It refuses unsupported or encrypted app builds and retains the private output artifact for one day. It does not publish a release, install anything on your device, or acquire an IPA from an external site. Delete the private input release yourself when you no longer need it.

Alternatively run the local patcher described in the [README](../README.md); that keeps the IPA entirely on your own computer.
