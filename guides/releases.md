[Handbook](../README.md) / Handoff and release

# Request verification from a package repository

Start with a successful **push** to the protected maintained branch. Record the exact recipe commit, target, version, run ID and attempt. A pull request merge ref, drift check or manual package run cannot substitute for that push. Use the current [Platform policy](https://github.com/getpatched/platform/blob/main/packages.json) and [handoff validator](https://github.com/getpatched/platform/blob/main/scripts/recipe_handoff.py).

## 1. Check the handoff without dispatching

On Platform main with GitHub CLI read access, set `RUN_URL` to the current successful Jammy push attempt that uses the accepted tooling pin. It reads run and artifact metadata. The [manual handoff workflow](https://github.com/getpatched/platform/actions/workflows/recipe-handoff.yml) offers the same check with `verify` left off.

```bash
python3 -B scripts/recipe_handoff.py --target ubuntu-jammy-amd64 \
  --run-url "${RUN_URL:?Set the URL of the reviewed push attempt}"
```

Check the returned `source_commit`, target, attempt and artifact digest against that push. The [historical run](https://github.com/getpatched/packaging-libgit2/actions/runs/49010709220) uses an older tooling pin and cannot qualify for a new handoff. The validator checks workflow identity, the reviewed Actions pin, job and step conclusions, and an unexpired build-input artifact with a GitHub digest. The queue checks additional policy and ref constraints.

## 2. Open a verification-only package PR

On the **default branch** of the package repository add `requests/<target-id>.json` as a regular file. Use only these four fields. The [historic Jammy example](https://github.com/getpatched/packaging-libgit2/blob/13de4afac9045fcdcc4747e88813e1cbf32a28a5/requests/ubuntu-jammy-amd64.json) was already processed. Replace its values together for the new push.

```json
{
  "operation": "verify",
  "version": "1.1.0+dfsg.1-4.1ubuntu0.1+getpatched1",
  "commit": "dc0f86e4fd044a9436ae8b196a42fd18acab562f",
  "run": "https://github.com/getpatched/packaging-libgit2/actions/runs/49010709220/attempts/1"
}
```

- Use the exact target filename and current attempt URL. Keep unrelated files, including README files, out of `requests/`. The push run must be at most 14 days old, measured from run creation.
- The package must be public, maintained and enrolled in Platform. Protect both the default and maintained branches. The target must match the policy version, baseline, serial, ordered binaries and access fields. A CI baseline cannot request verification.
- If the maintained branch differs from the default, pin its current tested tip. When they coincide, limit subsequent changes to `requests/`. Platform checks ancestry and compares the remaining Git tree.

After review and merge, follow [Reconcile package requests](https://github.com/getpatched/platform/actions/workflows/package-requests.yml). Scheduled and successful directory-triggered runs can dispatch work. Manual reconciliation defaults to validation only. An enabled dispatch processes the entire eligible queue. Check for other requests before using it.

**Checkpoint** · A new verification-only run has a title beginning with `Verification only` and a request suffix identifying the CI run and attempt. Review the [test evidence](testing.md). Remove processed files by PR when appropriate. If the request was already dispatched, inspect that exact run before retrying. Failed and cancelled dispatches also count. Never delete history to force a new build.

## 3. Release only with explicit authorization

Confirm the exact signed OpenVEX document and inventory are live before preflight. Compare the reviewed binary SHA-256 values with immutable release assets after publication. The [scanner assessment procedure](https://github.com/getpatched/platform/blob/main/docs/scanner-assessments.md) explains how to verify the attestation, handle expiry and preserve unrelated holds. A signed assessment can exist before a release.

Before approving any tag or merging a package release request, confirm [Platform #392](https://github.com/getpatched/platform/pull/392) is active on main. Earlier reconcilers can dispatch immediately without a final release PR.

Stop here for ordinary testing. A release request can publish real binaries. Obtain release-specific approval and an independent review of the target, changes, upstream and regression evidence, scans, licensing, [stock vendor version checks](https://github.com/getpatched/platform/actions/workflows/vendor-apt-versions.yml) and intended channel.

| Owner | Required decision or evidence |
| --- | --- |
| Package maintainer | Exact tested commit on the maintained branch. Protected, GitHub-verified annotated tag `getpatched/<target-id>/<version>` signed by the approved signer, immutable releases enabled and source and binary tag protections in place. |
| Platform maintainer | Candidate status `development-verified-production-release-pending`, enabled target repository, Worker allowlist, matching access policy and effective `GETPATCHED_REPOSITORY_ENABLED=true`. No gate change is implicit in a request. |
| Authorized release agent | Follow [delegated tag approval](https://github.com/getpatched/platform/blob/main/docs/package-tag-signing.md#delegated-release-policy) in a trusted Platform checkout. Use the signing run and verified artifact to record the exact **annotated tag object** as `getpatched/packaging-<source>@<tag-object-sha>` in `GETPATCHED_APPROVED_TAG_OBJECT` in the protected `getpatched-index-build` environment. No separate personal tag confirmation is needed. Verify dispatch access and clear only this approval after successful staging. |
| Package maintainer | Through a reviewed default-branch PR request `operation` of `release` only for that authorized target. Confirm the exact approved tag, version, commit and current push evidence again. |

**The final Platform PR is the release decision.** A package release request waits for it. Follow the [release on merge runbook](https://github.com/getpatched/platform/blob/main/docs/release-on-merge.md).

1. Confirm the exact independently reviewed installed results, version, commit and complete matrix. Use the [retry decision](https://github.com/getpatched/platform/blob/main/docs/verification-status.md#retry-decision) for missing evidence. Never wait for Ubuntu Pro or private vendor QA. Preserve the hold if mandatory evidence is missing.
2. Run **Prepare verified release PR** on protected Platform main. Check the signed public vendor version comparison and the proof. Add only its unchanged `promotions/<source>/<target>/<recipe-commit>.json` on that base. If the base changes, prepare again.
3. Obtain independent review of the exact PR head and all applicable checks including `catalogue`. Recheck release authority. Only an explicit instruction to publish the target delegates the final promotion merge to the release agent. Tag approval alone does not. Squash merge the reviewed head only when ready to publish. The reconciler requests verification with staging enabled. Scheduled reconciliation covers missed triggers. Check for existing runs and release records before recovery.

Manual staging requires the same merged proof, approved tag and package request, exact reviewed workflow and passing tests. Leave `stage_on_success` off for testing. Staging compares the current proof with verification and retests the rebuilt binaries. To withdraw approval, cancel active verification and staging runs immediately and clear the protected approval. Each workflow captures the value when its approval job runs. See [operator requirements](https://github.com/getpatched/platform/blob/main/docs/package-requests.md) for the dispatch credential and rotation check.

## 4. Follow the authorized release

1. [Platform verification](https://github.com/getpatched/platform/actions/workflows/package-verification.yml) checks the source branch and rebuilds. Confirm the release eligibility report and the exact run title beginning with `Verify`.
2. [Private staging](https://github.com/getpatched/platform/actions/workflows/private-staging.yml) checks the originating run, rebuilds and compares source and binary hashes. A mismatch stops the handoff. Keep the original artifacts for investigation.
3. The Worker verifies identity, policy and release records. Matching source is published under `getpatched-source/<target-id>/<version>`. For `public-after-checks`, eligible binaries can proceed to immutable public release. For `sponsor-first`, private binaries require the authenticated early channel.
4. [Snapshot publication](https://github.com/getpatched/platform/actions/workflows/repository-snapshot.yml) builds and signs channel indexes. The Worker checks stored objects before switching active pointers. Verify the exact version in [a clean client](apt.md).

5. Confirm the refreshed [catalogue](https://getpatched.dev/packages). The scheduled or manually started directory workflow runs public install, source, provenance and asset checks for promoted versions listed in the signed public indexes. Save evidence, review the [community link](community.md) against the actual release run and investigate failures before claiming availability.

For new sponsor-first records the 168-hour clock starts only after the healthy early snapshot contains the release. Preserve the recorded timestamp and deadline. At or after eligibility the reconciler can promote the original bytes. Public APT still needs a signed snapshot. Check the real public index and compare the files with staged hashes before marking the transition complete. Never move a clock, recreate a tag, or replace a release to force a test.

**Next** · [Verify clients](apt.md), then [link the real verification run to the community issue](community.md).
