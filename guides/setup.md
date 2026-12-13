[Handbook](../README.md) / First recipe

# Validate a package without publishing anything

This exercise uses Git, Bash and Python 3.11 or newer. It reads public Git data, validates a real recipe and prints the exact binary set. No account, Docker daemon, signing key or production access is needed. Use a fresh directory. Leave `GITHUB_OUTPUT` unset for interactive output.

## 1. Check out the three inputs

```bash
set -eu
mkdir getpatched-lab
cd getpatched-lab
git clone https://github.com/getpatched/actions.git tooling
git -C tooling switch --detach a777d68174a0c9ec801c2f59918121c17eb7c51b
git clone https://github.com/getpatched/platform.git platform
git -C platform switch --detach 21ee0cf10d18bb76e92d982d4d173459a2031b7a
git clone https://github.com/getpatched/packaging-libgit2.git recipe
git -C recipe switch --detach dc0f86e4fd044a9436ae8b196a42fd18acab562f
```

The [package caller](https://github.com/getpatched/packaging-libgit2/blob/dc0f86e4fd044a9436ae8b196a42fd18acab562f/.github/workflows/package-ci.yml) pins shared tooling. That [shared workflow](https://github.com/getpatched/actions/blob/a777d68174a0c9ec801c2f59918121c17eb7c51b/.github/workflows/package-ci.yml) pins its own Platform checkout. These exact commits let you reproduce what the package validator saw. Use a separate checkout of current Platform main for release-policy work. Keep this exercise detached.

## 2. Resolve the matrix

Run from `getpatched-lab`.

```bash
python3 -B tooling/scripts/recipe_ci.py --platform platform --recipe recipe \
  --repository getpatched/packaging-libgit2
```

Expected output for these commits

```json
{"include": [{"target": "ubuntu-focal-amd64", "runner": "ubuntu-24.04"}, {"target": "ubuntu-jammy-amd64", "runner": "ubuntu-24.04"}]}
```

The runner hosts containers. The two target IDs determine the distribution userspaces. If Jammy is absent, check the recipe commit. The default branch and the maintained Jammy branch can declare different target sets.

## 3. Inspect the selected policy

```bash
python3 -B tooling/scripts/recipe_ci.py --platform platform --recipe recipe \
  --repository getpatched/packaging-libgit2 --target ubuntu-jammy-amd64 > jammy.json
python3 - <<'PY'
import json
from pathlib import Path
p = json.loads(Path("jammy.json").read_text())
print(p["version"], *p["binaryPackages"])
print(*p["patches"])
PY
```

```text
1.1.0+dfsg.1-4.1ubuntu0.1+getpatched1 libgit2-1.1 libgit2-dev
cve-2026-53584-jammy cve-2026-53585-jammy cve-2026-53586-jammy
```

Open [the target](https://github.com/getpatched/packaging-libgit2/blob/dc0f86e4fd044a9436ae8b196a42fd18acab562f/targets/ubuntu/jammy-amd64.json) and trace one patch ID into [metadata](https://github.com/getpatched/packaging-libgit2/blob/dc0f86e4fd044a9436ae8b196a42fd18acab562f/patches/metadata.json). Find its source-version constraint and test fixtures. The validator checked selection and file digests. Actual source extraction, patch application and installation happen during [testing](testing.md).

## 4. Compare with hosted evidence

The [package push](https://github.com/getpatched/packaging-libgit2/actions/runs/49010709220) ran both matrix entries. Its Jammy attempt was used for [independent verification](https://github.com/getpatched/platform/actions/runs/49045571007). That request was verification only. The public Jammy release came from a [different verification run](https://github.com/getpatched/platform/actions/runs/47762765701). Identical version strings alone do not identify the same build.

**Next** · [Create a recipe](packages.md) or [run a test build](testing.md).
