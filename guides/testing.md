[Handbook](../README.md) / Testing

# Prove the fix on installed packages

The package repository runs the distribution build and ordinary-use tests. Platform independently reproduces the security behavior on a baseline and candidate. Review evidence from both. A scanner result alone cannot show that a regression was fixed.


For package patch PRs, keep the PR in draft until an independent reviewer can match the proposed tree, target, binary hashes and selected advisories to complete installed baseline and candidate results from both executions. Record any missing evidence, the next check and the responsible repository. Recheck after a head or base change. Package CI alone is insufficient. A protected push cannot establish pre-merge verification. Never substitute a release request for verification.

## Separate the package change from the test environment

| Change | Where to put it | What reviewers should check |
| --- | --- | --- |
| Security backport | Package patch series and patch metadata | Reference the upstream commit, affected versions, prerequisites, distro-specific changes and the exact installed baseline and candidate results. |
| Build compatibility | Separate, narrowly scoped packaging patch | Explain the compiler, library or OS constraint. Show how the change affects the shipped source and binaries. |
| Test environment | Target CI directory and test files | Pin fixtures and helper sources. Keep them out of the shipped package, preserve the original assertions and run the same setup on both sides of a comparison. |

An upstream fix is a change from the original project. GetPatched can review and backport it without waiting for a distribution update. An upstream advisory alone cannot establish that the backport works. Keep any [unconfirmed installed baseline](https://github.com/getpatched/packaging-libpng1.6/blob/main/README.md#patch-status) blocked.

## Package CI

Open the [shared workflow](https://github.com/getpatched/actions/blob/20dc96a00b1464032d004d745e774549a4730728/.github/workflows/package-ci.yml) at the pin selected by your caller. Each regular, non-drift target build resolves source assets, verifies downloads, materializes the recipe, builds the source package and binaries, and tests a temporary signed repository. The test clients check signatures, source retrieval and installed versions. Keep paired scanning enabled. The [template](https://github.com/getpatched/packaging-template) pins both the build workflow and its tooling to the same reviewed commit. The pinned [setup lab](setup.md) is a historical exercise and cannot supply current release evidence.

For every `ci/<target-id>/` directory supply **both installed hooks** and **exactly one upstream test definition**. The [policy and parser](https://github.com/getpatched/actions/blob/20dc96a00b1464032d004d745e774549a4730728/scripts/suite_policy.py) reject missing evidence and recognized failure and skip summaries even on zero exit. Inspect the logs and delegated scripts in review. Static checks cannot prove a shell assertion is meaningful.

| File | When and why |
| --- | --- |
| `dependencies.txt` | Extra build or upstream-test packages, one per line. |
| `native-tests.json` | Choose a distribution build that runs upstream tests. Set `{"format":"ctest","minimum":1}` with the reviewed minimum count. Supported formats are `ctest`, `automake` and `openssh`. |
| `upstream-tests.json` | Run upstream commands on the patched tree. Mark setup commands with `"setup": true`. Each remaining command must emit a recognized passing harness result. |
| `upstream.sh` | Run a custom offline suite and write passing JUnit cases to `/reports/upstream-junit.xml`. |
| `test-assets.json` | Pin external test inputs by approved HTTPS origin, exact byte count and SHA-256. See the [asset verifier](https://github.com/getpatched/actions/blob/20dc96a00b1464032d004d745e774549a4730728/scripts/test_assets.py). |
| `build-user.txt` and `prepare-tests.sh` | On [supporting revisions](https://github.com/getpatched/actions/blob/6163154b16a5467df5c128d57c448e8cb101d7f7/scripts/build.sh), select `gpbuild` and prepare test helpers offline before distribution tests. The hook receives `native`, `baseline` or `patched`. |
| `smoke.sh` and `smoke-dependencies.txt` | Exercise an installed binary on normal input and check the output. Include tools for installed distro tests here as needed. |
| `compatibility.sh` and `compatibility-dependencies.txt` | Build and run a small consumer against the installed headers and library. Check both exit status and behavior. |
| `test-matrix.json` and `coverage.sh` | Optional pair for [supplemental source comparisons](testing.md#compare-test-cases). |
| `autopkgtest.sh` | Optional. When present, write the passing case results to `/reports/autopkgtest-summary.txt`. A selected probe does not establish a full autopkgtest pass. |

The [builder](https://github.com/getpatched/actions/blob/20dc96a00b1464032d004d745e774549a4730728/scripts/build.sh) sets `DEB_BUILD_OPTIONS='check parallel=1'` and calls `dpkg-buildpackage`. Review `debian/rules` and the log for actual test counts, exclusions and skips. It reapplies the quilt series before an extra suite. The suite runs offline. Declare its dependencies up front.

For inherited native Perl TAP skips or TODOs, follow the [stock control and review procedure](https://github.com/getpatched/actions/blob/bca95b20100c49590c046240ee490f05684b2bad/INHERITED-TAP.md). Store the exact pending inventory only in `ci/<target-id>/inherited-tap.json` in the owning package repository. Keep raw logs private. Check the actual Package CI workflow and tooling pins support package-local review. A new patch set or changed build inputs need new evidence. Never add a package exception to shared Actions, copy approval fields or dismiss new failures.

Use the package PR to main as the review URL. Either a different eligible human or a fresh independent agent can review inherited TAP exceptions. For an agent review, use a new context without implementation history, credentials or write tools. Give the reviewer the task, exact package commit, locked inputs, original private stock bundle and reproducible comparison. Require an explicit verdict on the evidence, coverage gaps and exact head. The implementing agent cannot approve its own work.

Grant only read access to contents, pull requests and commit statuses in the package caller. Keep the runner token out of containers. For a proposed agent review use `agent:codex`, `agent:claude` or `agent:gemini` in `reviewedBy`, the UTC review date and expiry within 90 days. Only the trusted supervisor may record a successful GitHub status after independent acceptance using the linked procedure. CI checks the operator account and exact commit. The operator verifies independence and retains the private review. Repeat for every changed head. Only a stacked PR that adds or changes the policy file can receive its own verdict. Review unchanged-policy work on the parent. Always review the parent separately after integration. Rerun Package CI. Keep blocked work in draft. A baseline decision never approves a patched candidate, merge or publication.

A missing or failing test blocks the build. Investigate skipped cases and ignored failures. Outside the package-local inherited TAP procedure, the legacy skip path requires an individual supported skip record in the [shared list](https://github.com/getpatched/actions/blob/20dc96a00b1464032d004d745e774549a4730728/scripts/approved-skips.json). Bind the source, target, version, phase, suite and line digest to a reason, review PR and expiry. Never suppress failed assertions or reduce the minimum to achieve a green build.

### Supply test data before the build

If a distribution runs upstream tests inside `dpkg-buildpackage`, a post-build hook is too late to supply their fixtures. The [fixture-aware builder](https://github.com/getpatched/actions/blob/20dc96a00b1464032d004d745e774549a4730728/scripts/fixture_data.py) accepts a pinned gzip tarball named `test-data.tar.gz`. Package CI and the [Platform builder](https://github.com/getpatched/platform/blob/c087fe2b9987f481504d9f52fd44187258ef2248/scripts/build-package.py) verify the download before the offline build. Both mount the assets read-only at `/test-assets`. The loader copies regular files from `<root>/unittestcases/` and the sibling PDFs matching `<root>/tests/*.pdf` into `/build/test/`, preserving both directories before the distribution tests. Other filenames are available for explicit upstream commands.

Use the project's published corpus and pin an immutable revision. Check the [entry and size limits](https://github.com/getpatched/actions/blob/20dc96a00b1464032d004d745e774549a4730728/README.md) and review the test data license. Keep fixtures out of source packages. Verify the native test counts and failing assertions on every target. A matching checksum only establishes which files were tested.

For example, the [Trixie Poppler fixture loader](https://github.com/getpatched/actions/blob/48d581a498b3b174ac10feb9079562f602d015db/scripts/fixture_data.py) pins the original and corrected PDF hashes. It adjusts unsigned padding in the test copy. Both signed byte ranges and the signature remain unchanged. The original signer assertion must still pass. Verify the stock client rejects a changed signed byte as a negative control.

When a test needs a server feature missing from the distro helper, build a private test executable from pinned inputs inside the offline container. Require a feature check and an actual successful test. A failed server startup blocks verification. Never install test-only libraries into the client or replace its normal runtime dependencies.

For an existing release target, coordinate any caller upgrade with the [Platform handoff policy](https://github.com/getpatched/platform/blob/main/scripts/recipe_handoff.py). Both the reusable workflow and its required evidence step must use the exact revision accepted for that target. The starter generates build-only recipes.

### Choose an upstream suite

For a project with an existing `build/tests` make directory and a `check` target, the following illustrates the configuration. Substitute a real, verified test entry point for the package.

```json
{
  "schemaVersion": 1,
  "suites": [
    {
      "name": "Upstream unit tests",
      "command": ["make", "-C", "build/tests", "check"],
      "timeoutSeconds": 600,
      "env": {"LC_ALL": "C.UTF-8"}
    }
  ]
}
```

Use one to 32 uniquely named suites, argv arrays and timeouts of 1–1800 seconds. A timeout, missing command or failed command must fail CI. JUnit counts suite commands. Inspect the native test log for assertion counts. If the harness can exit successfully with no tests, add an explicit assertion. The [curl hook](https://github.com/getpatched/packaging-curl/blob/fdfd7b44ab0c4ccdd55b1c932f7971cc95a0e6b2/ci/debian-trixie-amd64/upstream.sh) checks eight expected case IDs and writes per-case JUnit. The [libgit2 consumer](https://github.com/getpatched/packaging-libgit2/blob/dc0f86e4fd044a9436ae8b196a42fd18acab562f/ci/compatibility.sh) compiles against the installed SDK. These test different claims.

### Compare test cases

Confirm the caller supports comparisons first. The baseline tooling at `20dc96a0` supports them.
The earlier revisions `634a9768` and `e2f2ea3c` do not. Debian Poppler now selects `48d581a4`. Adding files alone cannot enable those jobs.
Coordinate any release caller upgrade with Platform. Before claiming coverage, verify each
`Compare source tests` job and its `source-coverage-<target>-<profile>-<attempt>` artifact.

Use the [starter example](https://github.com/getpatched/packaging-template/tree/main/.starter/example/ci/ubuntu-jammy-amd64)
when a target needs extra configurations. Jammy's libgit2 package retains the `invasive` CTest registration.
The hook checks its exact Clar executable and arguments, runs it, and requires a passing JUnit case. That
is one suite-level result. Claim individual case coverage only when the harness identifies each case.

1. Choose reproducible profiles and declare their feature labels and minimum inventory. Pin the expected
   IDs or their digest independently of the test output. Review an inventory change alongside the version change.
2. Follow the [shared format](https://github.com/getpatched/actions/blob/20dc96a00b1464032d004d745e774549a4730728/README.md#supplemental-source-comparisons).
   The hook receives the profile and report path. Write the expected IDs before execution. Verify the actual
   compiled features. Record only explicit successes and label each nonpass. Return failure for missing evidence.
3. Check both phases in the same profile. The baseline uses the pinned distribution source. The patched phase
   adds the selected recipe changes. The two offline containers share the same immutable builder image.
   Inspect `coverage.json` for input commits, errors, changed IDs and lost or gained passes. Verify the paired
   toolchain inventory against its recorded SHA-256. A matching skip in both phases is insufficient evidence of applicability.
4. Keep normal distribution, installed and scan checks. Source comparisons cannot qualify a release or replace
   Platform's installed regression proof. A successful alternative profile cannot cancel a failure elsewhere.

### Review feature-dependent cases

By default every reported ID must pass. Where a package has mutually exclusive configurations, require a
reviewed, version-specific inventory outside the recipe. For example, the
[curl review](https://github.com/getpatched/actions/pull/26) covers a single Trixie amd64 source descriptor,
candidate version and profile matrix. The shared parser checks this inventory before the default skip list.
Read `nativeApplicability` in `test-evidence.json` for the two distribution builds and each profile's
`coverage.json` for paired outcomes. Never copy those exclusions to another package or target.

* Read the upstream feature requirement for each ID. Check the actual runtime capability. A symbol in a library can still return an explicit unsupported result.
* Keep all upstream-disabled cases visible. Record the exact reason, alternative profile or remaining gap, review link and expiry. Treat a changed reason, missing ID, failed probe or expired review as a blocker.
* Reconcile the raw summaries and case inventory. Count only explicit passes. Check each backend separately, then compare the paired profiles. An expected Windows-only exclusion establishes no Windows support.
* Review the installed client and development library, signed source retrieval and paired scan evidence separately. Supplemental tests cannot establish release eligibility.

### Validate a working recipe

From a disposable [lab](setup.md), use a separate worktree for the [template caller](https://github.com/getpatched/packaging-template/blob/main/.starter/package-ci.yml) pin. Replace `ready/packaging-libgit2` and its repository name with your generated package or reviewed working checkout. Compare the selected revision with `BASELINE_TOOLING` in the [handoff policy](https://github.com/getpatched/platform/blob/main/scripts/recipe_handoff.py) before use. The original lab recipe predates the required upstream test definition.

```bash
pin=20dc96a00b1464032d004d745e774549a4730728
git -C tooling fetch origin "$pin"
git -C tooling worktree add --detach ../current-tooling "$pin"
python3 -B current-tooling/scripts/recipe_ci.py --platform platform \
  --recipe ready/packaging-libgit2 --repository getpatched/packaging-libgit2
```

Check the matrix against your configured targets. The generated directory is enough for validation. For a full local run, commit the reviewed recipe in its own repository first. Confirm the [builder](https://github.com/getpatched/actions/blob/20dc96a00b1464032d004d745e774549a4730728/scripts/build_ci.py) will record the intended Git HEAD. Run the same validator on that clean checkout with `--target <id>` to generate a fresh policy. Use `current-tooling` for the build.

### Run the historical exercise locally

For the optional full lab build use a clean, disposable amd64 Linux runner with Docker BuildKit, Git, Bash, Python 3.11+, a system CA bundle, access to the pinned archives and scanner images, and room for container layers. Use a reviewed commit and no production credentials. Start at the [lab root](setup.md) with `jammy.json` generated from that exact tree. Rerun validation after edits. Keep report directories separate for each attempt.

```bash
mkdir reports-jammy
python3 -B tooling/scripts/build_ci.py --platform platform --recipe recipe \
  --policy jammy.json --reports reports-jammy --paired-scan
```

For other targets substitute the validated policy and a fresh output directory. Review the build log and `build-inputs.json`. Confirm the logs show real assertions for both installed hooks. The historical lab predates the mandatory checks. A local build cannot supply the hosted push evidence required by the release queue.

### Read the hosted artifacts

- `package-test-results-<target>-<attempt>` may include `upstream-junit.xml`, `autopkgtest-summary.txt`, `compatibility.txt`, `signed-apt.txt` and `vulnerability-comparison.json`. Read contents and warnings. Review unexpected new findings. Paired scan output reports differences and does not adjudicate every finding.
- `package-build-inputs-<target>-<attempt>` carries `test-evidence.json`, `installed-tests.txt`, `build-inputs.json`, `build-toolchain.tsv`, `signature-verification.txt` and `source-retrieval.txt`. Check the recipe, tooling and Platform commits, archive pins, exact binary versions and artifact digest. An expired artifact breaks the handoff.

## Platform verification

For all sources, follow [Platform report replay](https://github.com/getpatched/platform/blob/main/docs/independent-verification.md)
after a successful verification-only run. On a Platform revision with
`scripts/report_replay.py`, use `python3 -B scripts/report_replay.py --run RUN_ID`
with the numeric Platform run ID. Review the attempt, archive digest,
ordered patches, primary and scanner results, and all advisory coverage.
Check the protected recipe still matches. A green replay alone cannot
approve a PR or authorize publication. Record any missing evidence and
check retry eligibility before requesting another run.

Follow the [scanner assessment procedure](https://github.com/getpatched/platform/blob/main/docs/scanner-assessments.md) for each verified target. In Platform, `python3 -B scripts/assessment.py observe --run RUN_ID --output verification/assessments` downloads the pinned archive and writes a new pending review without overwriting an existing record. For a renewal, use a fresh temporary output directory and compare the result with the retained record. Explain raw matches per binary, including unpatched siblings. Preserve installed results and scope. Stop on any new or unexplained finding. Generate OpenVEX only after a supported decision. Obtain independent review and protected CI.

Use [verification only](releases.md) for a package in Platform policy. The [trusted build](https://github.com/getpatched/platform/blob/main/scripts/build-package.py) resolves the exact source commit and runs its own checks. Review `upstream-evidence.json` from the Platform rebuild alongside the public Package CI evidence. Both builders require upstream results. Platform reruns smoke and compatibility offline against its own candidate. Match `installed-hooks.json` to the binary hashes and confirm the private rebuild produces the same report before registration.

1. Define the expected baseline symptom and the expected fixed behavior. Use a bounded, isolated fixture and a normal-use control. Wire it into [the installed regression runner](https://github.com/getpatched/platform/blob/main/verification/regression.py) and test its verdicts in Platform.
2. Require the exact installed baseline version and the expected reproducible behavior. A missing tool, setup error, unrelated crash or timeout is inconclusive. Require the patched package to satisfy the fixed expectation while retaining normal behavior.
3. Match `baseline-regression.json` and `patched-regression.json` to the installed versions and scan image identities. Review the same-database Trivy reports, OSV responses, GetPatched scans and `advisory-comparison.json`. Investigate discrepancies at binary and CVE level.
4. Inspect the signed APT test, `binary-manifest.json`, `build-provenance.json`, `source-provenance.json`, source artifact and `release-eligibility.json`. A successful verification-only run should show `verificationChecksPassed=true` and `releaseEligible=false`.

## Test changes to shared tooling

From a current Platform checkout, run these focused tests.

```bash
PYTHONPATH=verification:scripts python3 -B -m unittest \
  verification.test_package_recipe verification.test_recipe_handoff \
  verification.test_package_requests verification.test_regression \
  verification.test_recipe_directory
```

From an Actions checkout, run the shared suite on Ubuntu with APT and GnuPG.

```bash
python3 -B -m unittest discover -s scripts -p 'test_*.py'
```

For changes to Platform use [Platform quality](https://github.com/getpatched/platform/blob/main/.github/workflows/platform-quality.yml) for the full Linux suite, its pinned Poppler checkout, Worker and website tests. Do not waive tests when local prerequisites are missing. Record which cases were skipped locally.
