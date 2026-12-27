# /// script
# requires-python = ">=3.15"
# dependencies = ["packaging==25.0"]
# ///
"""Resolve and propose a PyPI update to cavi-mcp-core."""

import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path

from packaging.version import InvalidVersion, Version

PACKAGE = "cavi-mcp-core"
PREFIX = "bot/pin-core-"
LOCKFILE = "uv.lock"


def run(*args):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE).stdout


def remote_git(*args):
    return run("git", "-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential",
               *args)


def locked_version(lock):
    return Version(next(p["version"] for p in tomllib.loads(lock)["package"] if p["name"] == PACKAGE))


def resolve(requested, automatic):
    before = locked_version(Path(LOCKFILE).read_text())
    if requested and automatic and Version(requested) <= before:
        return
    package = f"{PACKAGE}=={Version(requested)}" if requested else PACKAGE
    subprocess.run(["uv", "lock", "--upgrade-package", package], check=True)
    after = locked_version(Path(LOCKFILE).read_text())
    if after != before and (not automatic or after > before):
        with open(os.environ["GITHUB_OUTPUT"], "a") as output:
            print(f"version={after}", file=output)


def open_pins(repo, base):
    pages = json.loads(run("gh", "api", "--method", "GET", "--paginate", "--slurp",
                           f"repos/{repo}/pulls", "-f", "state=open", "-f", f"base={base}",
                           "-F", "per_page=100"))
    for page in pages:
        for pull in page:
            head = pull["head"]
            branch = head["ref"]
            if (head["repo"] or {}).get("full_name") != repo or not branch.startswith(PREFIX):
                continue
            try:
                version = Version(branch.removeprefix(PREFIX))
            except InvalidVersion:
                continue
            yield version, branch, str(pull["number"])


def ensure_branch(branch, target, title):
    ref = f"refs/heads/{branch}"
    if remote_git("ls-remote", "--refs", "origin", ref):
        remote_git("fetch", "--no-tags", "origin", ref)
        files = run("git", "diff", "--name-only", "HEAD...FETCH_HEAD").splitlines()
        # A previous attempt can leave the branch behind before its PR is created.
        if files != [LOCKFILE]:
            raise SystemExit(f"Existing branch {branch} changes files other than {LOCKFILE}")
        if locked_version(run("git", "show", f"FETCH_HEAD:{LOCKFILE}")) != target:
            raise SystemExit(f"Existing branch {branch} does not contain the expected lock update")
        return
    run("git", "switch", "-c", branch)
    run("git", "add", "--", LOCKFILE)
    run("git", "-c", "user.name=github-actions[bot]", "-c",
        "user.email=41898282+github-actions[bot]@users.noreply.github.com", "commit", "-m", title)
    remote_git("push", f"--force-with-lease={ref}:", "origin", f"HEAD:{ref}")


def propose(repo, base, target, automatic):
    pins = list(open_pins(repo, base))
    if automatic and any(version > target for version, _, _ in pins):
        print(f"A newer {PACKAGE} pin is already open")
        return

    branch = f"{PREFIX}{target}"
    if not any(head == branch for _, head, _ in pins):
        title = f"chore: pin {PACKAGE} {target}"
        before = locked_version(run("git", "show", f"HEAD:{LOCKFILE}"))
        ensure_branch(branch, target, title)
        print(run("gh", "pr", "create", "--repo", repo, "--base", base, "--head", branch,
                  "--title", title, "--body", f"- {PACKAGE} {before} -> {target}").strip())

    for version, _, number in pins:
        if version < target:
            run("gh", "pr", "close", number, "--repo", repo, "--delete-branch",
                "--comment", f"Superseded by a newer {PACKAGE} pin.")


if __name__ == "__main__":
    automatic = os.environ.get("AUTOMATIC") == "true"
    if sys.argv[1] == "resolve":
        resolve(os.environ.get("VERSION", ""), automatic)
    else:
        if not os.environ.get("GH_TOKEN"):
            raise SystemExit("::error::Set the CORE_PIN_PR_TOKEN secret before proposing a pin")
        propose(os.environ["GITHUB_REPOSITORY"], os.environ["DEFAULT_BRANCH"],
                Version(os.environ["VERSION"]), automatic)
