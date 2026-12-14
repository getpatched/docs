[Handbook](../README.md) / Patches and versions

# Add a fix or refresh a source version

Work on a branch based on the maintained target. Keep the upstream source in its authenticated archive. Use patch files for distribution backports. Leave downstream vendored copies untouched.

## Trace one patch

For a [daily maintenance issue](maintenance.md), establish the exact target
and vendor coverage for each selected patch and follow-up first.

For Jammy, [the target](https://github.com/getpatched/packaging-libgit2/blob/dc0f86e4fd044a9436ae8b196a42fd18acab562f/targets/ubuntu/jammy-amd64.json) selects `cve-2026-53584-jammy`. [Patch metadata](https://github.com/getpatched/packaging-libgit2/blob/dc0f86e4fd044a9436ae8b196a42fd18acab562f/patches/metadata.json) maps it to [the patch](https://github.com/getpatched/packaging-libgit2/blob/dc0f86e4fd044a9436ae8b196a42fd18acab562f/patches/CVE-2026-53584-jammy.patch), upstream attribution and test expectations. The Focal recipe selects its own adaptation.

From the lab root, check the exact bytes with Python.

```bash
python3 - <<'PY'
import hashlib, json
from pathlib import Path
root = Path("recipe/patches")
records = json.loads((root / "metadata.json").read_text())["patches"]
item, = [p for p in records if p["id"] == "cve-2026-53584-jammy"]
digest = hashlib.sha256((root / item["file"]).read_bytes()).hexdigest()
if digest != item["sha256"]:
    raise SystemExit("Patch digest mismatch")
print(item["file"], digest)
PY
```

```text
CVE-2026-53584-jammy.patch c1b7d2ba4829ed3d4e611057f1bc3a738dfab38ef9bfab63f6d42de948ceb78f
```

## Prepare the change

1. **Establish scope.** Compare the vendor source and existing distribution patch series to the public upstream fix. Identify affected binaries. Record the baseline version, expected behavior, fixed behavior and a harmless isolated regression fixture. Verify that unaffected targets remain excluded.
2. **Backport minimally.** Work in an extracted throwaway tree for that exact vendor version. Keep upstream attribution and DEP-3 fields, including origin, forwarding information and update date. Use a unique plain `.patch` basename. Check for context drift, unintended fuzz and conflicts with existing quilt entries.
3. **Record the bytes.** Give the patch a unique ID, title, license, SHA-256, full upstream commit, repository, URL and public CVE list. Use `kind: security` and select it through `patches`. Put compatibility-only changes in `buildPatches` with `kind: build-compatibility` and an empty CVE list. Never describe a build adjustment as a security fix.
4. **Bind the target.** Add one matching `appliesTo` entry for the target ID and exact `sourceVersion`. Avoid overlapping ranges. Recheck every target sharing a file. The [materializer](https://github.com/getpatched/platform/blob/main/verification/materialize-package.py) preserves the vendor quilt series, appends selected security patches in order, then compatibility patches. An unselected file does not run.
5. **Connect tests.** Record the test ID, runner, baseline and patched expectations, and the paths and hashes of fixtures and reference files under `tests/fixtures/`. Match test IDs to executable coverage. Add a reviewed Platform regression when the existing runner lacks that behavior. Metadata alone cannot run it.
6. **Preserve rights.** Update the manifest's file licenses, upstream notices and distribution copyright. MIT covers GetPatched-authored material. Adaptations retain the applicable third-party terms. See [policy](https://github.com/getpatched/platform/blob/main/docs/project-policies.md).

## Version the result

| Change | Action |
| --- | --- |
| New candidate for the same vendor version | Increment `releaseSerial` and change `packageVersion` to the vendor version plus `+getpatchedN`. Update changelog and tests together. Never replace published bytes. |
| New vendor revision | Reauthenticate all source files, refresh baseline and supported versions, reassess every patch and fixture, and choose a fresh serial for that version. Verify Debian ordering against the live vendor and previously published versions. |
| Vendor now includes the fix | Remove the redundant selection in a reviewed change, preserve history and reassess the remaining CVEs. If no security change remains, review retirement or a CI-only baseline. |
| New distro or architecture | Follow [new targets](packages.md). Verify the complete build and installation on that target before claiming support. |

Update matching Platform policy in a separate review when the source is enrolled. The union of selected security CVEs must match `targetCves`. If only some binaries are affected, set the same ordered `advisoryPackages` list in the [recipe target](https://github.com/getpatched/platform/blob/a3b1ce394e89879929cd54feec3ad60daf8fdb1c/scripts/package_recipe.py#L208-L212) and [Platform policy](https://github.com/getpatched/platform/blob/a3b1ce394e89879929cd54feec3ad60daf8fdb1c/scripts/platform_policy.py#L162-L205). When omitted it defaults to `binaryPackages`. For per-CVE differences, add `advisoryPackagesByCve` only in Platform policy. Its keys must exactly match `targetCves` and each value must be a nonempty list of distinct configured binaries. A documentation subpackage, for example, may ship with a library without containing its affected code.

**Before merging** · Require passing PR [tests](testing.md) and an independent review of the final diff. Refresh digests only after reviewing why the bytes changed.

**After merging** · Wait for the maintained branch push run to pass on the merged commit. Use that exact push and attempt for [handoff](releases.md).
