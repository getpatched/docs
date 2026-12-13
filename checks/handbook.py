"""Check Markdown and compare worked results to immutable public inputs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "guides"
PINS = {
    "tooling": "a777d68174a0c9ec801c2f59918121c17eb7c51b",
    "platform": "21ee0cf10d18bb76e92d982d4d173459a2031b7a",
    "recipe": "dc0f86e4fd044a9436ae8b196a42fd18acab562f",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def blocks(text, language):
    return re.findall(r"^```" + language + r"\n(.*?)^```$", text, re.M | re.S)


def check_pages():
    pages = sorted(ROOT.glob("*.md")) + sorted(GUIDES.glob("*.md"))
    index = (ROOT / "README.md").read_text()
    for path in pages:
        text = path.read_text()
        require(text.count("\n```") % 2 == 0, f"{path}: unmatched fence")
        require(len(re.findall(r"^# ", text, re.M)) == 1, f"{path}: expected one title")
        if path.parent == GUIDES:
            require(f"(guides/{path.name})" in index, f"{path}: absent from index")
            require("(../README.md)" in text, f"{path}: missing home link")
        for target in re.findall(r"\]\(([^)]+)\)", text):
            url = urlsplit(target)
            if url.scheme:
                require(url.scheme == "https" and url.hostname and not url.username,
                        f"{path}: invalid external URL")
                continue
            local = (path.parent / url.path).resolve()
            require(not url.netloc and local.is_relative_to(ROOT) and local.is_file(),
                    f"{path}: missing or unsafe local link {target}")
        for snippet in blocks(text, "json"):
            json.loads(snippet)
        for snippet in blocks(text, "bash"):
            subprocess.run(["bash", "-n"], input=snippet, text=True, check=True)
    print(f"Checked {len(pages)} Markdown pages")


def check_lab(lab):
    lab = lab.resolve()
    setup = (GUIDES / "setup.md").read_text()
    for name, revision in PINS.items():
        head = subprocess.check_output(["git", "-C", str(lab / name), "rev-parse", "HEAD"], text=True)
        require(head.strip() == revision and f"{name} switch --detach {revision}" in setup,
                f"Wrong revision for {name}")
    recipe = lab / "recipe"
    scripts = lab / "tooling/scripts"
    caller = (recipe / ".github/workflows/package-ci.yml").read_text()
    workflow = (lab / "tooling/.github/workflows/package-ci.yml").read_text()
    require("package-ci.yml@" + PINS["tooling"] in caller and
            "tooling_ref: " + PINS["tooling"] in caller and
            "ref: " + PINS["platform"] in workflow, "Caller or workflow pin drifted")

    def validate(*args):
        env = os.environ.copy()
        env.pop("GITHUB_OUTPUT", None)
        return json.loads(subprocess.check_output([
            sys.executable, "-B", "tooling/scripts/recipe_ci.py", "--platform", "platform",
            "--recipe", "recipe", "--repository", "getpatched/packaging-libgit2", *args,
        ], cwd=lab, env=env))

    require(validate() == json.loads(blocks(setup, "json")[0]), "Matrix differs")
    policy = validate("--target", "ubuntu-jammy-amd64")
    summary = " ".join([policy["version"], *policy["binaryPackages"]]) + "\n" + " ".join(policy["patches"])
    require(summary == blocks(setup, "text")[0].strip(), "Jammy policy differs")
    request = json.loads(blocks((GUIDES / "releases.md").read_text(), "json")[0])
    require(request["operation"] == "verify" and request["commit"] == PINS["recipe"]
            and request["version"] == policy["version"], "Handoff differs")
    metadata = json.loads((recipe / "patches/metadata.json").read_text())
    patch, = [item for item in metadata["patches"] if item["id"] == "cve-2026-53584-jammy"]
    digest = hashlib.sha256((recipe / "patches" / patch["file"]).read_bytes()).hexdigest()
    example = blocks((GUIDES / "patches.md").read_text(), "text")[0].strip()
    require(digest == patch["sha256"] and example == patch["file"] + " " + digest, "Patch differs")
    with tempfile.TemporaryDirectory() as tmp:
        config = Path(tmp) / "suites.json"
        config.write_text(blocks((GUIDES / "testing.md").read_text(), "json")[0])
        sys.path.insert(0, str(scripts))
        from upstream_tests import load_suites
        require(len(load_suites(config)) == 1, "Invalid suite example")
    print("Verified pinned matrix, Jammy policy, handoff fields, patch digest and suite schema")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lab", type=Path)
    args = parser.parse_args()
    check_pages()
    if args.lab:
        check_lab(args.lab)
