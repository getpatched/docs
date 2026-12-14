[Handbook](../README.md) / Operations

# Set up and operate the services

For contributors, [local recipe validation](setup.md) is sufficient to start. This page maps existing production responsibilities for maintainers. Changes to live settings, tag approvals, publication, recovery and credential rotation require their own authorization. Never put private signing material or access tokens into a recipe, this repository, screenshots, issue text, logs or build artifacts.

## Required configuration and checks

| Component | Setup | Check |
| --- | --- | --- |
| Public package repos | Enable Actions, check the exact shared workflow and tooling pins, protect maintained and default branches, require Package CI. Before releases protect annotated tag namespaces and enable immutable releases. | [Recipe validation](setup.md), actual PR and push results, branch rules and approved signer. |
| Platform | Protect main and enforce the catalogue check. Restrict production environments to trusted main workflows. Review enabled target profiles, candidate status and the effective `GETPATCHED_REPOSITORY_ENABLED` variable. | [Platform quality](https://github.com/getpatched/platform/actions/workflows/platform-quality.yml) and [policy](https://github.com/getpatched/platform/blob/main/packages.json). |
| `getpatched-index-build` | Scope GitHub OIDC to the permitted workflow and environment. Separate the package release dispatch credential and one exact annotated-tag approval from the package repos. | [Dispatch access check](https://github.com/getpatched/platform/actions/workflows/check-release-dispatch.yml) and [rotation runbook](https://github.com/getpatched/platform/blob/main/docs/package-requests.md#check-dispatch-access-after-rotation). This check can start a read-only APT client workflow. |
| `getpatched-signing` | Keep the production private key in its protected environment, scoped to the signing step. Set the independent signing fingerprint. Keep package builds separate from key access. | [Signing key self-test](https://github.com/getpatched/platform/actions/workflows/verify-signing-key.yml). Never export the key into a job report. |
| `getpatched-worker-deploy` | Use a scoped deployment credential and account identifier. Review custom domains, private storage and the [Worker configuration](https://github.com/getpatched/platform/blob/main/worker/wrangler.jsonc). | [Deployment checks](https://github.com/getpatched/platform/actions/workflows/worker-deploy.yml), website smoke checks and public APT client jobs. |
| Sponsor service | Configure GitHub Sponsors access, OAuth and entitlement reconciliation as in [the operations runbook](https://github.com/getpatched/platform/blob/main/docs/operations-runbook.md). Verify private reporting and portal configuration before inviting users. | Check anonymous denial and expiry. Test an entitled account only when available and authorized. |
| Community queue | Enable Issues, configure [labels](https://github.com/getpatched/requests/blob/main/labels.json), select Actions for Pages, restrict the Pages environment to main and require `contracts`. | [Forms](https://github.com/getpatched/requests/issues/new/choose), [sync runs](https://github.com/getpatched/requests/actions/workflows/sync.yml), [feed](https://getpatched.github.io/requests/requests.json) and rendered site. |
| Preview | Keep a distinct Worker, `getpatched-apt-preview` environment and bucket, signing key, credentials, harmless package and per-run prefixes on `preview.getpatched.dev`. | Follow [the isolated preview runbook](https://github.com/getpatched/platform/blob/main/docs/preview-apt-runbook.md). Never import preview trust into a production client. |

The production Worker uses `ASSETS` for the website and `RELEASES` for a private R2 bucket. Keep direct public bucket access off. `getpatched.dev` serves the site and account portal, `repo.getpatched.dev` serves public APT and `early.getpatched.dev` enforces sponsor access. The [binding self-test](https://github.com/getpatched/platform/actions/workflows/r2-storage-self-test.yml) writes, verifies and removes one diagnostic object. It is an operator check with a storage write.

## Schedules and side effects

| Process | Trigger | Effect |
| --- | --- | --- |
| [Daily package maintenance](https://github.com/getpatched/platform/actions/workflows/package-maintenance.yml) | 04:37 UTC daily or manually on main | Check every active recipe and CI baseline. [Platform maintenance issues](maintenance.md) update on changed signals. Manual preview is the default. |
| Package CI | Caller branch events, PRs, manual checks and weekly default-branch retests in the new template | Tests the declared matrix. A separate drift job may follow a package-specific schedule. |
| [Upstream watch](https://github.com/getpatched/actions/actions/workflows/upstream-watch.yml) | Wednesday at 07:41 UTC and manual runs on main | Tracks public metadata and repeats pinned diagnostic builds. No staging. |
| Worker reconciliation | Every minute for release reconciliation, every 15 minutes for sponsors | Checks due work or entitlements. A deadline alone does not sign a snapshot. |
| [Repository snapshot](https://github.com/getpatched/platform/actions/workflows/repository-snapshot.yml) | After successful staging, scheduled at minutes 07, 22, 37 and 52, plus weekly maintenance and manual operations | Builds changed indexes. An unchanged healthy inventory can legitimately skip signing. |
| [Directory refresh](https://github.com/getpatched/platform/actions/workflows/recipe-directory.yml) | After successful snapshot workflows, every four hours or manually | Refreshes website data and can trigger package request reconciliation. Scheduled and manual runs also check installations for approved promotions in signed public indexes. |
| [Release preflight](https://github.com/getpatched/platform/actions/workflows/prepare-release.yml) | Manually on main before the final release PR | Checks eligibility and produces a review file. No dispatch or signing. |
| [Package requests](https://github.com/getpatched/platform/actions/workflows/package-requests.yml) | When a promotion lands on Platform main, after successful directory refreshes, hourly or manually | A promotion push processes only its new record. Other triggers check the queue. Manual default checks only. Releases require a merged promotion. |
| [Queue sync](https://github.com/getpatched/requests/actions/workflows/sync.yml) | Issue events, main pushes, hourly or manually | Updates issue labels and the Pages feed. No signing or package authority. |

These are configured UTC schedules. Check delivered runs. GitHub may delay a schedule or end a long workflow chain. A main push touching deployed site, policy or selected Worker files can deploy the Worker automatically. Inspect the deployment path filters before merging.

## Troubleshooting

| Symptom | Inspect first | Safe next step |
| --- | --- | --- |
| A recipe is missing or stale | Default and maintained branches, manifest paths, target references, selected digests and the latest directory run | Compare the bundled snapshot and live header using [the catalogue guide](community.md). Preserve history. |
| Source or dependency fails | Failing URL, authenticated index, snapshot import, suite, SHA-256 and exact vendor version | Retry a transient transport failure on the same inputs. Stop on any identity or checksum mismatch. Review a new pin separately. |
| New package passes CI but Platform rejects it | Policy enrollment, CLI choices, source branch, immutable CI reference, exact attempt, artifact retention and recipe schema | Resolve the metadata first. Check the release validator separately. A build-only recipe may be working as designed. |
| Request is skipped or missing | Queue path, default branch, protected tips, run age, dispatch title and history | Inspect the prior run, including failed attempts. After a lost response check Actions before retrying. Never weaken duplicate checks. |
| Scheduled snapshot never started | [Schedule health](https://github.com/getpatched/platform/actions/workflows/snapshot-schedule-health.yml), default branch, trigger and Actions history | Distinguish missing delivery from a skipped job. Check effective enablement and upstream conclusion. |
| `repository snapshot is not available` | Host, channel, suite, architecture, enabled policy and active pointer | Ask an operator to check inventory, signed manifest health and the last signing job. An absent pointer needs a valid authorized snapshot. Never hand-edit indexes. |
| Stage succeeds but the public package is absent | Sponsor clock, release state, immutable assets, signed snapshot ID and live index | Respect the real deadline. Compare the exact target and binary names. Run the [clean client check](apt.md) once indexed. |
| APT reports a bad signature or hash | Independent fingerprint, both signature formats, signed Release hashes and downloaded object | Stop installation and publication. Preserve evidence and escalate privately. Never use insecure APT settings. |
| Public queue is empty | Distinguish a valid empty feed from a failed fetch. Check form labels, required headings, sync result and Pages deployment | Correct the form or reviewed association, then retry sync. Keep package operations separate. |

**Recovery** · Manual snapshot `inventory` inspects both channels without signing. A successful run can still trigger downstream directory and queue jobs. `publish`, `prune` and `rollback` change state. Require explicit approval and the [recovery runbook](https://github.com/getpatched/platform/blob/main/docs/operations-runbook.md#recovery-and-key-custody). For rollback capture the channel, target, retained ID, current active ID and ETag. Stop if the pointer changed, the candidate is ineligible or clients would regress. Never delete records, retag immutable versions or reset the sponsor clock.


## Investigate a blocked package

Open the [watch workflow](https://github.com/getpatched/actions/blob/main/.github/workflows/upstream-watch.yml).
The metadata job compares eight signals from the Poppler fixture and signing change, libpng issue,
curl disabled list and Debian Trixie stable package versions. The four version signals exclude
the updates and security pockets. Check those separately using signed-index drift. A changed value needs review. An unavailable
feed means the check could not establish the current value. Neither result authorizes a new source pin.

The diagnostic jobs independently retry the pinned Trixie Poppler and curl recipes, curl's four
[source profiles](testing.md#compare-test-cases) (OpenSSL, GnuTLS, debug with memory tracking and direct IPv4) and Focal libpng installed regressions. Use the job log
and retained reports to distinguish download or build errors from actual nonpasses. Update or retire the
reviewed retry pins when the tracked recipe changes. A passing retry requires follow-up on the package PR.
Only a successful push to the configured branch can supply handoff evidence.
