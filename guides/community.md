[Handbook](../README.md) / Community and catalogue

# Triage a request and keep the website accurate

## Accept a public request

For a maintainer-led agent run, start with the [issue goal](https://github.com/getpatched/requests/blob/main/GOAL.md) and run `python3 -B request_goal.py URL` in the requests repository. Recheck the form fingerprint and disposition before making changes and before release. A changed form requires a new scope review. The issue conveys no authority to publish.

1. Search [the queue](https://getpatched.dev/requests) by binary, source, release and CVE. Use a thumbs-up reaction on the original issue to vote and Subscribe to follow it. Submit one target per issue through the [package, public CVE or OS and architecture forms](https://github.com/getpatched/requests/issues/new/choose). Report an existing package defect in that package's repository. Send undisclosed vulnerabilities [privately](https://github.com/getpatched/platform/security/advisories/new).
2. Confirm distribution, release, architecture, source-to-binary mapping, installed version, public advisory and use case. Check kernel constraints and available vendor fixes. Preserve the form headings. Missing required fields can produce `needs details` and keep the issue off the site.
3. Review similar requests before closing duplicates. Normalized package, target and CVE drive suggestions. Mark a request `status: investigating` while checking it. Explain a decline or supersession and close it with the corresponding disposition.
4. To accept work, follow the [triage instructions](https://github.com/getpatched/requests#triage). In a reviewed PR against [links.json](https://github.com/getpatched/requests/blob/main/links.json), key the entry by issue number. Use the reviewed form type and body fingerprint plus `plan` of `accepted` or `in progress`. Remove the investigating disposition when proceeding. An issue body or type change invalidates the association.
5. After a successful Platform verification, replace the plan through another PR with the fingerprint, source, target, version, full recipe commit and numeric **Platform verification** run ID. Use the [binding example](https://github.com/getpatched/requests#connect-a-verified-build). A package CI run or a general release URL cannot replace it.

## Interpret the result

| View | What has to happen |
| --- | --- |
| [Requests](https://getpatched.dev/requests) | GitHub receives a parseable issue. The [sync workflow](https://github.com/getpatched/requests/actions/workflows/sync.yml) reconciles labels and publishes a [minimal feed](https://getpatched.github.io/requests/requests.json) on Pages. |
| [Roadmap](https://getpatched.dev/roadmap) | The issue reaches accepted, in progress, testing or sponsor early access. Completed items remain searchable in the request list. |
| Testing | A linked successful run matches the source, target, commit, version, requested binary and applicable CVE scope at that Platform revision. |
| Sponsor early access or available | [Active evidence](https://getpatched.dev/api/community-evidence) also matches the linked release run and current policy. Historical and current coverage must overlap. Early access requires a valid sponsor window. Public availability requires a signed index observation. |

If the release uses a different verification run than the earlier candidate, review and update the link. An old observation (24 hours), an elapsed sponsor deadline or missing proof cannot establish availability. Check feed age, the issue digest, manual labels and run identity before changing labels. The queue runs on issue events, main pushes, manual dispatch and an hourly schedule. Votes refresh at the next successful sync. Keep its Pages deployment restricted to main.

## Publish accurate catalogue information

The [package catalogue](https://getpatched.dev/packages) combines two inputs.

- [Recipe inventory](https://getpatched.dev/recipes.json) describes maintained recipes, CI baselines, retired targets and unselected patch history. Platform enumerates public `packaging-*` repositories and reads Git objects without executing their code. Maintained branches take precedence over default copies.
- [Verified catalogue](https://getpatched.dev/catalogue.json) includes reviewed versions, security records, evidence and access policy. Update [the bundled catalogue](https://github.com/getpatched/platform/blob/main/site/catalogue.json) through a Platform PR with real run links and stable, globally unique patch slugs. Follow [security record conventions](https://github.com/getpatched/platform/blob/main/docs/security-record-pages.md). The directory refresh adds dated checks against signed public indexes.

The [directory job](https://github.com/getpatched/platform/actions/workflows/recipe-directory.yml) runs after successful main snapshot workflows, every four hours and on manual dispatch. The protected job writes only the website record. **A successful refresh can trigger reconciliation of already-authorized package requests.** Check pending requests first.

To compare the bundled fallback with public Git trees, run this from current Platform main with Git and authenticated GitHub CLI read access.

```bash
python3 -B scripts/recipe_directory.py --check
```

If drift is expected, run the generator without `--check` on a review branch, inspect `site/recipes.json` and submit a PR. Verify the live `x-getpatched-directory-run` header on `/recipes.json` and compare the selected target, version and branch. Missing or invalid stored data can yield the bundled fallback. Preserve old records and use [the retirement procedure](https://github.com/getpatched/platform/blob/main/docs/recipe-directory.md) before removing a target. Never delete an old recipe just to clear a refresh error.
