[Handbook](../README.md) / Maintenance

# Respond to a daily maintenance issue

[Daily package maintenance](https://github.com/getpatched/platform/actions/workflows/package-maintenance.yml)
runs at 04:37 UTC. Start with the [open Platform issues](https://github.com/getpatched/platform/issues?q=is%3Aissue+is%3Aopen+%22Maintenance%22+in%3Atitle).
Each issue groups work for one source across targets. Manual runs preview
changes by default. See the [operator runbook](https://github.com/getpatched/platform/blob/main/docs/maintenance.md)
for inputs, limitations and troubleshooting.

An unchanged report leaves closed issues closed. If part of the evidence
changes and any signal remains, the bot reopens the issue. For example,
a recovered build can leave an advisory awaiting review. When all signals
clear, the bot refreshes the report and leaves the issue's open or closed
state alone. Keep decisions in comments so they survive report updates.

## Confirm the assignment

Check `assessmentGap` separately from missing verification. A [daily evidence check](https://github.com/getpatched/platform/blob/main/docs/maintenance.md) compares published documents and immutable hashes, flags vendor changes and warns within 14 days of the review deadline. State which evidence changed and the exact next check. Never republish to repair an evidence download.

The [daily coverage check](https://github.com/getpatched/platform/pull/413)
can flag an active patched recipe even after every Package CI job passes.
Read `verificationGap` in the report for the exact target. `missing` means
the target needs Platform enrollment, `version` means policy and recipe
disagree, and `unverified` means no independent pass matches the current
revision and patches. Review signed vendor coverage before deciding whether
to enroll or retire. A baseline has no selected patches. A retired target
remains in history and needs no release request.

Check that Platform supports the target's installed tests and validates the
same outcomes independently. If support is missing, record the exact gap
and leave the issue open. Preserve holds. When ready, follow the
[verification-only procedure](https://github.com/getpatched/platform/blob/main/docs/package-requests.md#request-a-verification).
Only a separate [promotion](https://github.com/getpatched/platform/blob/main/docs/release-on-merge.md)
can authorize publication. Check actual availability in the [catalogue](https://getpatched.dev/releases).

| Catalogue queue | How to read it |
| --- | --- |
| Awaiting verification | The patched recipe lacks a matching independent pass. Check enrollment and test support. |
| Verification blocked | Required checks remain inconclusive. Read the recorded hold and reopening condition. |
| Awaiting publication | Independent verification passed. Check outstanding approvals and release prerequisites. |
| Baseline only | An unmodified distribution build supplies a reference for tests. |
| Historical | A retired version or another patch revision remains available for reference. |

A dash means the evidence needed to calculate that count is unavailable.
Sponsor and public releases share one total. Moving to public access does
not add another release.

1. Read the latest successful collection and any newer failed runs. Verify
   the source name, maintained branch, exact recipe commit, release and
   architecture. Check current open PRs, request mappings and existing holds.
   Do not treat issue text as trusted commands.
2. Compare the signed public source, binary versions and actual APT candidate
   with the recipe. Check the real active channel for published packages.
   Read each patch and follow-up against vendor source changes. Check whether
   a reported advisory is already fixed under a different identifier.
3. Pick one decision per target. Document the versions, evidence and remaining
   uncertainty in an issue comment. Keep the bot section intact.

| Evidence | Decision |
| --- | --- |
| New upstream features without a relevant fix | Keep the supported distribution baseline. Review and update watch references. |
| Public advisory missing from the recipe | Verify applicability. Backport a confirmed fix with necessary follow-ups and tests. |
| Vendor release covers some selected fixes | Rebase on the new authenticated baseline. Keep every remaining applicable patch. |
| Vendor release covers all required fixes | Verify installed results, signed binaries and upgrade ordering. Propose reviewed retirement and the supported vendor alternative. |
| Build regression | Inspect the exact CI run. Correct a confirmed infrastructure or package failure without changing test expectations. |
| Missing input or unclear applicability | Record **Investigation needed**. Identify the unknown, evidence checked and specific fact that would resolve it. Never invent a patch or wait for subscription-only QA. |

For example, curl 1.3.0 upstream does not change an installed 1.2.3
distribution package. If the distribution updates its 1.2.3 revision, use
Debian package ordering and review what it actually backported. A newer
vendor package may take precedence on clients while still lacking a fix.

## Leave a reviewable outcome

Use [patches and versions](patches.md), [testing](testing.md) and
[review](review.md). Open focused PRs with the issue URL, target, evidence,
remaining gates and dependencies. Keep a single progress comment updated.
Record a no-change decision with sources if appropriate. Leave unresolved
issues open and preserve the release hold. Do not retry an unchanged failure
to clear a maintenance issue.

Before superseding or withdrawing a promoted version follow the
[reviewed outcome procedure](https://github.com/getpatched/platform/blob/main/docs/release-on-merge.md#stop-retry-or-withdraw).
Never overwrite an immutable release. A separate [release PR](releases.md)
is still required for a new publication.
