"""Opt-in assistant installer. Uses GitHub CLI's current github.com account."""

import argparse
import base64
import json
import re
import subprocess
import sys
from pathlib import Path

START = "<!-- pudding-express:start -->"
END = "<!-- pudding-express:end -->"
WORKFLOW = ".github/workflows/profile.yml"
ROOT = Path(__file__).resolve().parents[1]


def gh(*args, body=None):
    cmd = ["gh", *args]
    result = subprocess.run(cmd, input=body, capture_output=True, encoding="utf-8", timeout=60)
    if result.returncode:
        raise RuntimeError(
            "GitHub CLI failed. Check gh auth status, repository permissions and run history before retrying."
        )
    return result.stdout.strip()


def api(endpoint, method="GET", **payload):
    args = ["api", "--hostname", "github.com", "--method", method, endpoint]
    body = None
    if payload:
        args.extend(["--input", "-"])
        body = json.dumps(payload)
    response = gh(*args, body=body)
    return json.loads(response) if response else None


def contents(repo, path):
    item = api(f"repos/{repo}/contents/{path}")
    if (
        item.get("type") != "file"
        or item.get("encoding") != "base64"
        or item.get("path") != path
    ):
        raise ValueError("Expected a small regular file: " + path)
    return item["sha"], base64.b64decode(item["content"]).decode("utf-8")


def update_readme(text, repo):
    # Never replace an unmarked README section.
    url = f"https://raw.githubusercontent.com/{repo}/output/pudding"
    newline = chr(13) + chr(10) if chr(13) + chr(10) in text else chr(10)
    block = newline.join(
        [
            START,
            "<picture>",
            f'  <source media="(prefers-reduced-motion: reduce)" srcset="{url}.png">',
            f'  <img src="{url}.gif" width="100%" alt="Pudding Express contribution calendar">',
            "</picture>",
            END,
        ]
    )
    if START not in text and END not in text:
        if re.search(r"pudding[.](gif|png)|pudding-express:", text, re.I):
            raise ValueError("Existing unmarked Pudding Express content; review manually.")
        return text + newline * 2 + block + newline
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError("Missing, duplicated or reversed section markers.")
    if block not in text:
        raise ValueError("Managed section differs from expected content; review manually.")
    return text


def check_repo(repo, login):
    info = api("repos/" + repo)
    if (
        info["full_name"].lower() != repo.lower()
        or info["owner"]["login"] != login
        or info["visibility"] != "public"
        or info["archived"]
        or not info["permissions"]["push"]
    ):
        raise ValueError("Expected a writable public repository owned by " + login)
    return info["default_branch"]


def plan(repo):
    login = api("user")["login"]
    if not re.fullmatch(re.escape(login) + r"/[a-zA-Z0-9_.-]+", repo, re.I) or repo.split("/")[
        1
    ] in (".", ".."):
        raise ValueError("Use your own github.com repository: OWNER/REPO")
    profile = f"{login}/{login}"
    if repo.lower() == profile.lower():
        raise ValueError("Keep the generator separate from your profile repository.")
    branch = check_repo(repo, login)
    if branch == "output":
        raise ValueError("Do not use output as the default branch.")
    profile_branch = check_repo(profile, login)
    _, workflow = contents(repo, WORKFLOW)
    if workflow.splitlines() != (ROOT / WORKFLOW).read_text(encoding="utf-8").splitlines():
        raise ValueError("Workflow differs from local copy. Review the fork first.")
    status = api(f"repos/{repo}/actions/workflows/profile.yml")
    if status["state"] != "active":
        raise ValueError("Review and enable Actions in the generator copy first.")
    revision = api(f"repos/{repo}/commits/{branch}")["sha"]
    variables = api(f"repos/{repo}/actions/variables?per_page=100")
    if variables["total_count"] > len(variables["variables"]):
        raise ValueError("Too many variables to verify safely. Check configuration manually.")
    for variable in variables["variables"]:
        if variable["name"] == "PUDDING_USER" and variable["value"].lower() not in (
            "",
            login.lower(),
        ):
            raise ValueError("PUDDING_USER points at a different profile. Review it first.")
    sha, text = contents(profile, "README.md")
    updated = update_readme(text, repo)
    print(f"Generator: {repo} @ {revision} | daily 03:27 UTC | branch output")
    print(
        f"Profile: {profile} @ {sha} | "
        + ("append one block" if updated != text else "unchanged")
    )
    return branch, revision, profile, profile_branch, sha, text, updated


def verify_images(repo):
    tree = api(f"repos/{repo}/git/trees/output")
    files = {entry["path"]: entry for entry in tree["tree"]}
    if tree.get("truncated") or set(files) != {"pudding.gif", "pudding.png"}:
        raise ValueError("Unexpected output branch contents.")
    for name, item in files.items():
        if item.get("mode") != "100644" or not 0 < item.get("size", 0) < 20_000_000:
            raise ValueError("Missing or invalid image: " + name)
        blob = api(f"repos/{repo}/git/blobs/" + item["sha"])
        image = base64.b64decode(blob["content"])
        magic = b"GIF8" if name.endswith(".gif") else bytes.fromhex("89504e470d0a1a0a")
        if not image.startswith(magic) or len(image) != item["size"]:
            raise ValueError("Image check failed: " + name)
    print("Verified both image blobs on output.")


def apply(repo, expected_revision, run_id=None):
    branch, revision, profile, profile_branch, sha, text, updated = plan(repo)
    if revision != expected_revision:
        raise ValueError("Revision changed. Review a new plan.")
    if run_id is None:
        result = api(
            f"repos/{repo}/actions/workflows/profile.yml/dispatches",
            "POST",
            ref=branch,
            return_run_details=True,
        )
        if not result or not result.get("workflow_run_id"):
            raise RuntimeError(
                "Dispatch sent. Inspect Actions and resume with --run-id; do not dispatch again."
            )
        run_id = result["workflow_run_id"]
        print("Dispatched run:", run_id, "Resume with --run-id after it succeeds.")
        return
    run = api(f"repos/{repo}/actions/runs/{run_id}")
    if (
        run["head_sha"] != revision
        or run["head_branch"] != branch
        or run["path"] != WORKFLOW
        or run["event"] != "workflow_dispatch"
        or run["conclusion"] != "success"
    ):
        raise ValueError(
            "Require a successful manual run at the reviewed workflow and revision."
        )
    jobs = api(f"repos/{repo}/actions/runs/{run_id}/jobs")["jobs"]
    if not any(job["name"] == "publish" and job["conclusion"] == "success" for job in jobs):
        raise ValueError("Publish job did not complete successfully.")
    verify_images(repo)
    if updated != text:
        api(
            f"repos/{profile}/contents/README.md",
            "PUT",
            message="Add Pudding Express contribution calendar",
            branch=profile_branch,
            sha=sha,
            content=base64.b64encode(updated.encode()).decode(),
        )
    if contents(profile, "README.md")[1] != updated:
        raise RuntimeError("Profile content could not be confirmed.")
    gh("variable", "set", "PUDDING_ENABLED", "--body", "true", "--repo", "github.com/" + repo)
    if gh("variable", "get", "PUDDING_ENABLED", "--repo", "github.com/" + repo) != "true":
        raise RuntimeError("Profile checked, daily setting still unverified.")
    print(
        "Profile README verified. Daily variable verified. Check the signed-out page and next scheduled run."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["plan", "apply"])
    parser.add_argument("--repo", required=True, help="Your public copy: OWNER/REPO")
    parser.add_argument("--revision", help="Full generator SHA shown by plan")
    parser.add_argument(
        "--run-id", type=int, help="Resume an existing manual run; never redispatch it"
    )
    args = parser.parse_args()
    if args.action == "apply" and not args.revision:
        parser.error("apply requires --revision from plan")
    if args.action == "plan" and (args.revision or args.run_id):
        parser.error("plan takes only --repo")
    try:
        if args.action == "plan":
            plan(args.repo)
        else:
            apply(args.repo, args.revision, args.run_id)
    except (RuntimeError, ValueError, OSError, KeyError, subprocess.TimeoutExpired) as error:
        sys.exit(f"Stopped: {error}. Check remote state before any retry.")


if __name__ == "__main__":
    main()
