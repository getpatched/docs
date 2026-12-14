[Handbook](../README.md) / Release responsibilities

# From a request to signed availability

Use the [issue goal](https://github.com/getpatched/requests/blob/main/GOAL.md)
with one canonical open issue. Follow the [release checklist](releases.md).
A recipe merge creates the evidence needed for verification. A separate
Platform release merge starts publication after approval.

## Where to make changes

Recurring updates to existing recipes start with [daily maintenance](maintenance.md).
Platform owns this queue. The requests repository handles community submissions.

The December 2026 review covered these 24 public repositories. Repeat the
inventory when adding a repository. Check maintained branches, local agent
instructions, skills, README files and workflows for conflicting guidance.

| Repository | Responsibility |
| --- | --- |
| [requests](https://github.com/getpatched/requests) | Validate the issue and reviewed mapping. Supply the reusable goal and show observed status. |
| [packaging-template](https://github.com/getpatched/packaging-template) | Generate a CI-only baseline. Use the [setup instructions](packages.md) before enrollment. |
| The 17 packaging repositories below | Maintain public source, patches, hooks, protected CI and version-pinned verification or release requests. |
| [actions](https://github.com/getpatched/actions) | Supply pinned shared CI and installed-runtime checks. A successful build alone grants no permission to publish. |
| [platform](https://github.com/getpatched/platform) | Own independent evidence, holds, policy, approvals, the [single-file release PR](https://github.com/getpatched/platform/blob/main/docs/release-on-merge.md), signing, distribution and catalogue checks. |
| [docs](../README.md) | Keep the operator sequence, review checklist and troubleshooting guidance consistent. |
| [.github](https://github.com/getpatched/.github) and [art](https://github.com/getpatched/art) | Direct readers to the live catalogue from the profile. Artwork has no release role. |

The recipe inventory covers `packaging-` repositories for apache2, bind9,
brotli, c-ares, curl, expat, ffmpeg, imagemagick, libarchive, libgit2,
libpng1.6, libxml2, openssh, packagekit, poppler, python-msgpack and tiff.
This list records repository ownership. Check signed availability for each
version and architecture separately.

Avoid bulk documentation commits on maintained recipe branches. They change
the tip used to verify package identity. Update target-specific guidance with
its next reviewed recipe change. Keep release instructions here and in the
Platform runbook. Do not copy deployment credentials into recipe repositories.

## When public evidence stops

Use public upstream and distribution sources to establish patch provenance
and applicability. Test the exact installed baseline and candidate independently.
One package can be ready while another is on hold. For example, an inconclusive
Focal libpng baseline leaves the candidate outcome unknown. A public comparison
or private release announcement cannot fill in either result. Record the exact
gap and what new evidence would reopen the [hold](https://github.com/getpatched/platform/blob/main/docs/verification-status.md#retry-decision).
Finish unrelated work and report the blocker without polling for a vendor release.
