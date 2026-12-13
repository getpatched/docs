[Handbook](../README.md) / Testing

# Prove the fix on installed packages

The package repository runs the distribution build and ordinary-use tests. Platform independently reproduces the security behavior on a baseline and candidate. Review evidence from both. A scanner result alone cannot show that a regression was fixed.

## Package CI

Open the [shared workflow](https://github.com/getpatched/actions/blob/a777d68174a0c9ec801c2f59918121c17eb7c51b/.github/workflows/package-ci.yml) at the pin selected by your caller. Each matrix job resolves source assets, verifies downloads, materializes the recipe, builds the source package and binaries, and tests a temporary signed repository. The test clients check signatures, source retrieval and installed versions. Configure paired scanning in the caller.

Use `ci/<target-id>/` in the recipe for these files.

| File | When and why |
| --- | --- |
| `dependencies.txt` | Extra build or upstream-test packages, one per line. |
| `upstream-tests.json` **or** `upstream.sh` | Additional tests in the patched source root after the native build. Choose one. Both together fail validation during the build. |
| `test-assets.json` | Pin external test inputs for the build. Follow the [asset validator](https://github.com/getpatched/actions/blob/a777d68174a0c9ec801c2f59918121c17eb7c51b/scripts/test_assets.py). |
| `smoke.sh` and `smoke-dependencies.txt` | Exercise an installed binary on normal input and check the output. Include tools for installed distro tests here as needed. |
| `compatibility.sh` and `compatibility-dependencies.txt` | Build and run a small consumer against the installed headers and library. Check both exit status and behavior. |
| `autopkgtest.sh` | Run relevant installed distribution tests and record precisely which cases ran. A selected probe does not establish a full autopkgtest pass. |

The [builder](https://github.com/getpatched/actions/blob/a777d68174a0c9ec801c2f59918121c17eb7c51b/scripts/build.sh) sets `DEB_BUILD_OPTIONS='check parallel=1'` and calls `dpkg-buildpackage`. Review `debian/rules` and the log for actual test counts, exclusions and skips. It reapplies the quilt series before an extra suite. The suite runs offline. Declare its dependencies up front.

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

### Run locally

For the optional full lab build use a clean, disposable amd64 Linux runner with Docker BuildKit, Git, Bash, Python 3.11+, a system CA bundle, access to the pinned archives and scanner images, and room for container layers. Use a reviewed commit and no production credentials. Start at the [lab root](setup.md) with `jammy.json` generated from that exact tree. Rerun validation after edits. Keep report directories separate for each attempt.

```bash
mkdir reports-jammy
python3 -B tooling/scripts/build_ci.py --platform platform --recipe recipe \
  --policy jammy.json --reports reports-jammy --paired-scan
```

For other targets substitute the validated policy and a fresh output directory. Review the build log and `build-inputs.json`. A missing hook may only warn. Record it as unconfigured. A local build cannot supply the hosted push evidence required by the release queue.

### Read the hosted artifacts

- `package-test-results-<target>-<attempt>` may include `upstream-junit.xml`, `autopkgtest-summary.txt`, `compatibility.txt`, `signed-apt.txt` and `vulnerability-comparison.json`. Read contents and warnings. Review unexpected new findings. Paired scan output reports differences and does not adjudicate every finding.
- `package-build-inputs-<target>-<attempt>` carries `build-inputs.json`, `build-toolchain.tsv`, `signature-verification.txt` and `source-retrieval.txt`. Check the recipe, tooling and Platform commits, archive pins, exact binary versions and artifact digest. An expired artifact breaks the handoff.

## Platform verification

Use [verification only](releases.md) for a package in Platform policy. The [trusted build](https://github.com/getpatched/platform/blob/main/scripts/build-package.py) resolves the exact source commit and runs its own checks. Package-specific upstream hooks belong to Package CI. Review those results separately.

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
