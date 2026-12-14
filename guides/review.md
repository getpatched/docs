[Handbook](../README.md) / Review checklist

# Review one package and target

Copy the relevant sections into the PR. Repeat the evidence table for each target. Leave an untested item unchecked and explain why. Keep secrets and undisclosed details out of public evidence.

| Field | Record |
| --- | --- |
| Scope | Issue, public advisory, source, requested binary, OS, architecture, kernel claim or limitation |
| Inputs | Vendor source and binary versions, descriptor URL, signed index reference, digests and recipe commit |
| Output | Target ID, candidate version, binary set, selected patch IDs and upstream references |
| Package CI | Push run and attempt, reviewed Actions SHA, matrix results and build-input artifact digest |
| Platform | Verification run, policy revision, eligibility result, advisory coverage and unresolved findings |
| Distribution | Intended channel, public source link, exact signed index observation and client run |
| Decision | Reviewer, requested action, unresolved blockers and next check |

## Recipe and tests

- [ ] The affected binary belongs to this source version on this userspace. A vendor fix or newer version does not supersede the work.
- [ ] Original sources are pinned and authenticated. Patches are in the recipe and preserve upstream and distribution notices.
- [ ] Target selections, checksums, release serial and version ordering are consistent. Every affected target is represented in CI.
- [ ] Native build and upstream logs show which cases actually ran. Missing, skipped and excluded cases are recorded.
- [ ] Installed smoke and consumer tests exercise the requested binary. Fixtures reproduce the expected baseline behavior and the fixed candidate passes.
- [ ] Paired scans, advisory scope, signed temporary APT installation and source retrieval have been reviewed.
- [ ] A fresh independent reviewer inspected the diff. Confirmed findings are resolved and required checks pass on the final revision.

## Verification and release

- [ ] The request pins the current protected source commit and successful push attempt. Verification-only work stops before staging.
- [ ] Release approval, signer, protected tag object, immutable release settings, vendor comparison and channel policy are confirmed separately.
- [ ] The protected rebuild matches the verified binary and source hashes. Matching source is retrievable.
- [ ] The exact independent record and public vendor report are current. Any hold has an objective reopening condition. Private vendor QA is never a prerequisite.
- [ ] The [release PR](releases.md#3-release-only-with-explicit-authorization) adds only the unchanged preflight file on the same Platform base. Its approval, digest, CI and independent review cover this exact head. Check for previous dispatches and immutable records before merging.
- [ ] For an early release, anonymous denial and the actual clock are recorded. Active entitlement and eventual promotion are distinct checks.
- [ ] The public client verifies the key, signatures and hashes, installs the exact version and retrieves source. For promotion, compare with original staged hashes.

## Handoff

- [ ] Record dates in UTC and link immutable commits, run attempts, evidence, remaining limitations and the actual channel in [Platform status](https://github.com/getpatched/platform/blob/main/STATUS.md) and [evidence](https://github.com/getpatched/platform/blob/main/EVIDENCE.md).
- [ ] Update the package README, verified catalogue and reviewed community association where applicable. Check the [rendered result](https://getpatched.dev/packages).
- [ ] Consider a downstream change only after verifying that the project installs the exact binary on the matching distribution and architecture and can safely fetch the package. Exclude vendored copies and forced downgrades.
