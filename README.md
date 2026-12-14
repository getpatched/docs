# GetPatched handbook

GetPatched backports selected fixes to distribution packages. A public recipe describes the original source, the changes and the tests. The package repository runs its own builds. A separate Platform build verifies a release candidate before protected jobs can publish it to signed APT.

**Using a package?** Start with the [catalogue](https://getpatched.dev/packages) and [installation guide](guides/apt.md). **Missing a fix?** [Search or request it](https://getpatched.dev/requests). Report undisclosed vulnerabilities [privately](https://github.com/getpatched/platform/security/advisories/new).

## Start here

For a community request, use the [request goal](https://github.com/getpatched/requests/blob/main/GOAL.md). For a Platform issue from daily monitoring, follow [maintenance triage](guides/maintenance.md). Review [repository responsibilities](guides/release-automation.md) and the [final release PR](guides/releases.md#3-release-only-with-explicit-authorization) before release.

| I want to… | Guide | Result |
| --- | --- | --- |
| Understand which repository controls what | [System map](guides/system.md) | Trace a patch from issue to signed index |
| Set up a workspace | [First recipe](guides/setup.md) | Validate two targets and inspect Jammy without building |
| Triage a package, CVE or OS request | [Community and catalogue](guides/community.md) | Connect the issue to reviewed work and evidence |
| Add a source package or distribution target | [New packages](guides/packages.md) | Prepare a public recipe and its shared workflow |
| Backport a fix or rebase a package | [Patches and versions](guides/patches.md) | Pin the fix, scope, tests, version and notices |
| Respond to a daily maintenance issue | [Maintenance](guides/maintenance.md) | Confirm the signal and choose a backport, rebase, retirement or no change |
| Run upstream, installed and regression tests | [Testing](guides/testing.md) | Identify the reports that prove each claim |
| Request verification or an authorized release | [Handoff and release](guides/releases.md) | Trace a specific CI attempt to an active channel |
| Check an install and retrieve source | [APT clients](guides/apt.md) | Verify the exact version, signatures and hashes |
| Configure the services or investigate failures | [Operations](guides/operations.md) | Find the owning job, gate and recovery procedure |
| Review a change | [Review checklist](guides/review.md) | Attach the evidence needed for the next decision |

## What counts as available?

A recipe is a build description. A successful Package CI run proves its configured checks passed. A verified candidate has separate Platform evidence. **Public availability requires the exact binary version in the signed index for that distribution and architecture.** A sponsor deadline alone cannot prove promotion.

[Live release evidence](https://getpatched.dev/api/community-evidence) · [Roadmap](https://getpatched.dev/roadmap) · [Platform status](https://github.com/getpatched/platform/blob/main/STATUS.md) · [Verification history](https://github.com/getpatched/platform/blob/main/EVIDENCE.md)

Examples were checked on 13 December 2026. They deliberately pin historical revisions for reproducibility. Use the current protected policy and live evidence for new work. See [Contributing](CONTRIBUTING.md) to update the handbook.
