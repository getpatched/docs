[Handbook](../README.md) / New packages

# Add a package or a target

Start with one source and one userspace. If the requested name is a binary, find its source using `apt-cache show` on the matching distribution and confirm the mapping in the signed Sources index. For example, `libgit2-1.1` belongs in `packaging-libgit2`. Add another target to an existing source repository whenever possible.

## 1. Decide whether to proceed

Record the distribution, exact vendor source and binary versions, architecture, public advisory, upstream fix and user impact. Check whether the installed vendor build already carries a backport. Prefer a fixed vendor package when available. Stop if the code is unaffected, the baseline cannot reproduce the issue or the proposed candidate would downgrade a client. Record those findings on the request. Work only on public, redistributable source. Keep unpublished issues in [private reporting](https://github.com/getpatched/platform/security/advisories/new).

## 2. Choose the maintained branch

Read the target profile in [Platform policy](https://github.com/getpatched/platform/blob/main/packages.json) and in the Platform revision pinned by the shared workflow. A new suite or architecture needs a reviewed build profile in both paths before its first CI build.

| Target ID | Maintained source branch | Target file | Repository policy on 13 Dec 2026 |
| --- | --- | --- | --- |
| `ubuntu-focal-amd64` | `getpatched/focal` | `targets/ubuntu/focal-amd64.json` | Enabled |
| `ubuntu-jammy-amd64` | `getpatched/jammy` | `targets/ubuntu/jammy-amd64.json` | Enabled |
| `debian-bookworm-amd64` | `getpatched/debian-bookworm` | `targets/debian/bookworm-amd64.json` | Disabled |
| `debian-trixie-amd64` | `getpatched/debian-trixie` | `targets/debian/trixie-amd64.json` | Disabled |

The last column concerns the suite. Individual releases require separate approval. CI builds the targets declared **in the checked-out commit**. The directory prefers a target's maintained branch when it exists. Keep the default branch useful as an index, even when it contains fewer targets. A distribution branch can itself be the default.

Containers share the host kernel. Record any ABI or kernel requirement separately. To claim kernel support, test the exact kernel and configuration in a booted VM or appropriate native runner, retain the kernel release, config and results, and review how CI will repeat the test. An amd64 container run alone establishes no kernel matrix.

## 3. Prepare the public repository

For a new source, [use the public package template](https://github.com/getpatched/packaging-template/generate). Follow the [worked example and setup steps](https://github.com/getpatched/packaging-template) to prepare verified source pins, notices and installed tests outside the checkout. Generate a CI-only baseline and replace the starter files in one reviewed PR. Keep the exact `.getpatched-template` marker on the default branch until then. Create the maintained branches only after the complete recipe merges. The directory ignores a new marked copy without a manifest or separate maintained branches. An incomplete real recipe can block refreshes for everyone.

The generator starts a new source at serial 1. For an existing source, edit the maintained recipe in place. Compare the [libgit2 manifest](https://github.com/getpatched/packaging-libgit2/blob/dc0f86e4fd044a9436ae8b196a42fd18acab562f/package-manifest.json) and [Jammy target](https://github.com/getpatched/packaging-libgit2/blob/dc0f86e4fd044a9436ae8b196a42fd18acab562f/targets/ubuntu/jammy-amd64.json) for examples. Avoid copying another package's release requests.

```text
package-manifest.json
targets/<distribution>/<codename>-<architecture>.json
patches/metadata.json
patches/*.patch
tests/fixtures/
ci/<target-id>/
.github/workflows/package-ci.yml
README.md
LICENSE
LICENSES/
```

| File | What to record |
| --- | --- |
| `package-manifest.json` | Schema 3. Set `project.repository`, `package.source`, upstream project and repository, copyright file, unique target IDs and relative file paths, `patchMetadata`, fixture directory, runner and licenses. |
| Target JSON | Schema 2. Match `base` to the profile. Record the source pocket, descriptor, files, release serial, changelog, version, selected binary names, patch IDs and target status. |
| `patches/metadata.json` | Each selected ID maps to one patch, digest, scope and test evidence. Follow [the patch guide](patches.md). |
| `ci/<target-id>/` | Provide smoke and compatibility scripts plus one upstream test definition for every target. Declare test dependencies and pin offline assets. Follow [the testing guide](testing.md). |
| README and license files | Document supported userspace, kernel limits, original source, patch purposes, upstream notices, CI and published evidence. Preserve third-party rights. |

Use the [schemas](https://github.com/getpatched/platform/tree/main/schemas) alongside the [Package CI validator](https://github.com/getpatched/actions/blob/20dc96a00b1464032d004d745e774549a4730728/scripts/recipe_ci.py) and [release validator](https://github.com/getpatched/platform/blob/main/scripts/package_recipe.py). A schema-valid file can still conflict with profile, license or release policy.

**Starting with a build-only baseline?** Set `status` to `ci-baseline` in both the target and patch metadata. Keep metadata and target `patches` empty, omit build patches and omit target `releaseAccess`. The validator still expects a positive release serial and candidate version. Baseline status is shared through the metadata file, so keep its target set consistent. A baseline supplies CI evidence only. To introduce the first fix, update the affected target set together.

1. Remove the top-level `status` field from `patches/metadata.json` and add the security patch records and test references. The only allowed metadata status is `ci-baseline`.
2. Change the target's `status` to a candidate state such as `unreleased-development-candidate`. Fill in `source.publishedAt`, a nonempty `patches` list and the complete reviewed `releaseAccess` object.
3. Recheck the manifest licensing and platform fields, run every declared target and keep publication disabled until separately approved.

## 4. Pin the source

Authenticate the distribution Release and Sources index for that pocket. Match the source name and exact version. Record the `3.0 (quilt)` descriptor and every required source archive with URL, filename, byte count and SHA-256. Retain the publication reference. Record separately whether the uploader signature was verified. Signed archive metadata alone does not establish that second check.

Include the exact source version in `supportedSourceVersions`. Each target pins one actual source version. Additional supported versions in metadata do not create extra build jobs. Separate releases need their own tested input and immutable evidence. Preserve epochs in Debian versions and match filenames to the archive. For a Debian snapshot override pin both archive imports in `ci/<target-id>/archive-snapshots.json`. Record legitimate vendor binary rebuild suffixes such as `+b1` in `baseline-versions.json` only when verified. Review Platform's independent snapshot pins separately.

**Check for release validator differences.** At the cited Package CI pin, the descriptor filename check strips the epoch from the version. Platform's [release validator at the reviewed revision](https://github.com/getpatched/platform/blob/a5b53e8f2026a947d6397cff5f20bd4f20a24382/scripts/package_recipe.py) checks the full version and accepts only `signatureVerification.verified=false`. A package with an epochless descriptor for an epoch-bearing version or a separately verified uploader signature may pass Package CI but fail release validation. Preserve the archive filename and accurate signature evidence. Stop at CI and request a reviewed Platform change with tests for that input.

## 5. Wire up CI and review

Use the [thin caller](https://github.com/getpatched/packaging-template/blob/main/.starter/package-ci.yml). Adjust branch names. Keep pull request, merge queue, maintained-branch push and manual events. Set `contents: read`. Pin the reusable build workflow and `tooling_ref` to the same full reviewed Actions commit. The template supplies the pin for CI-only baselines, which have no release handoff. For an enrolled release target, use the exact revision required for that package and target by [Platform handoff](https://github.com/getpatched/platform/blob/main/scripts/recipe_handoff.py). Enable `paired_scan: true`. Keep the weekly pinned retest and signed-index drift in separate jobs. GitHub schedules run on the default branch. A drift run checks archive movement and cannot replace a build. Keep credentials and publication steps out of the caller.

Validate locally with [the current recipe check](testing.md#validate-a-working-recipe), substituting the checkout and canonical repository name. Get an independent review of the initial tree. Merge the complete tree after the package checks pass, create the maintained branch and verify both branches run CI. Require PRs and the actual `package / Package CI` result on default and maintained branches. Block force pushes and deletion. Check the first hosted logs and [directory](community.md). For an existing repo use a PR to the maintained branch and update default-branch references as needed.

## 6. Decide whether to onboard for release

The [daily maintenance inventory](maintenance.md) also covers CI-only recipes.
Check the first report after a new source or suite lands. Submit reviewed
upstream references and confirm public advisory and vendor index coverage.

Recipe merges produce the protected push needed for review. Keep credentials and publication triggers in Platform. Use the [repository checklist](release-automation.md) when adding a new source or target. Reserve the final release merge for the approved Platform promotion alone.

A public recipe can remain CI-only. For example, [curl on Trixie](https://github.com/getpatched/packaging-curl/tree/fdfd7b44ab0c4ccdd55b1c932f7971cc95a0e6b2) has its own tests outside Platform's release allowlist.

For release onboarding, submit a separate Platform review. Add the source and exact target policy, binary set, builder and regression dependencies, advisory-to-binary mapping, version, licenses and intended access. Start with an unverified candidate. Update workflow package choices, trusted regression and installed-client coverage, applicable schemas and tests. Review the Worker repository and target allowlists, signed-tag protections, immutable release settings and archive routing before enabling publication. Run [independent verification](releases.md) and review the evidence before changing candidate status or listing a verified release.
