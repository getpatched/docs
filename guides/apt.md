[Handbook](../README.md) / APT clients

# Verify an install and retrieve its source

First check the [catalogue](https://getpatched.dev/packages), [public installation instructions](https://github.com/getpatched/platform/blob/main/docs/public-apt.md) and current target policy. Use a disposable client matching the requested OS, codename and architecture. Keep its normal distribution sources and priorities. Avoid adding this repository to a production machine for a test.

## Public client walkthrough

The worked example is Ubuntu 22.04 Jammy amd64, source `libgit2`, binary `libgit2-1.1`. Versions change. Stop if current evidence or APT selects another version.

1. Check `/etc/os-release` and `dpkg --print-architecture`. On Ubuntu keep Main and Universe available. Check vendor security coverage first, especially on Pro or ESM systems, which are outside the pilot's tested scope.
2. Follow [Configure the signed archive](https://github.com/getpatched/platform/blob/main/docs/public-apt.md#configure-the-signed-archive). Verify the primary fingerprint against an independently trusted [pin](https://github.com/getpatched/platform/blob/a5b53e8f2026a947d6397cff5f20bd4f20a24382/site/keys/getpatched-archive-key-fingerprint.txt). The documented key on 13 December 2026 was `B991ED931616E1DDA7CFA9CBA319D07C93A4EDCD`. Investigate any change before trusting it. Use a scoped `Signed-By` keyring for `https://repo.getpatched.dev` and enable both `deb` and `deb-src`.
3. Update APT and check the candidate. A simulation must show the exact intended version without removals or downgrades. The [guarded installation example](https://github.com/getpatched/platform/blob/main/docs/public-apt.md#install-a-package-and-retrieve-source) prompts before installation. Never force an older candidate or override a signature error.
4. After installation, run the following in Bash as an ordinary user in an empty writable directory on that client.

```bash
set -eu
binary=libgit2-1.1
version=$(dpkg-query -W -f='${Version}' "$binary")
test "$version" = '1.1.0+dfsg.1-4.1ubuntu0.1+getpatched1'
apt-get source "libgit2=$version"
```

Check the installed library with its ordinary consumer. Confirm the retrieved descriptor and extracted changelog match the expected source and version. Keep source retrieval and installed behavior as separate results.

## Reproduce the release audit

Run [Verify public APT client](https://github.com/getpatched/platform/actions/workflows/verify-public-apt.yml) on Platform main. Enter the **source** and exact target ID. Enable `live_vendor_sources` to test stock priorities and `verify_release_assets` to compare immutable GitHub assets. Use `require_provenance` for releases that require both provenance documents. Older releases may predate those sidecars. Report missing provenance explicitly.

Review the retained client evidence.

- `metadata-verification.json` records the signed Release and index checks, source descriptors and file digests. Both `InRelease` and `Release.gpg` must authenticate the same Release bytes. Verify suite, architecture and origin.
- Compare binary and source filenames, sizes and SHA-256 values with the signed Packages and Sources indexes and immutable GitHub assets. Preserve the run and attempt URL.
- `client-result.txt` should identify the exact version, installed package set and `source_retrieval=passed`. Read `client.log` for the installed checks and failures.

For an example, [four clean clients](https://github.com/getpatched/platform/actions/runs/49055735248) covered Focal libarchive, Focal and Jammy libgit2, and Focal Poppler. See [the evidence index](https://github.com/getpatched/platform/blob/main/EVIDENCE.md) for scope and dates.

## Sponsor-first and preview checks

Early metadata and binaries on `early.getpatched.dev` require authorization. Anonymous early metadata should return 401. Confirm the gated version is absent from public binary indexes and cannot be fetched through another path. A public source release is expected. Test active entitlement only with an authorized sponsor account and the [account portal](https://getpatched.dev/account). Never paste access credentials into issues, URLs, logs or command history.

After the real deadline, check the exact public version in a fresh client and compare promoted bytes with the original staged hashes. Platform's `verify_promotion` option is specific to the recorded libxml2 case. Keep a missing public snapshot or missing evidence marked pending. Preview smoke packages use a separate key and route. [Preview instructions](https://github.com/getpatched/platform/blob/main/docs/preview-apt-runbook.md) apply only there.
