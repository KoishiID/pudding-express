"""Opt-in delivery from trusted automation. No listener, credentials or delivery by default."""

import argparse
import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def event(repo, revision):
    if not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}", repo
    ) or repo.split("/")[1] in (".", ".."):
        raise ValueError("Expected OWNER/REPOSITORY")
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("Expected the full published output SHA")
    base = f"https://raw.githubusercontent.com/{repo}/{revision}/pudding"
    return dict(
        event="pudding.updated",
        repository=repo,
        revision=revision,
        gif=base + ".gif",
        png=base + ".png",
        latest=f"https://raw.githubusercontent.com/{repo}/output/pudding.gif",
    )


def post(url, headers, payload):
    parts = urlsplit(url)
    if (
        parts.scheme != "https"
        or not parts.hostname
        or parts.username
        or parts.password
        or parts.fragment
    ):
        raise ValueError("Use a trusted HTTPS endpoint with no embedded credentials")
    request = Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    with build_opener(NoRedirects()).open(request, timeout=15) as response:
        if not 200 <= response.status < 300:
            raise RuntimeError("Unexpected downstream response")
        return response.status, response.read(65536)


def deliver(info, target, env, public=False):
    if target == "memos":
        status, body = post(
            env["PUDDING_MEMOS_ENDPOINT"],
            {"Authorization": "Bearer " + env["PUDDING_MEMOS_TOKEN"]},
            {
                "content": f"![Pudding Express]({info['gif']})",
                "visibility": "PUBLIC" if public else "PRIVATE",
            },
        )
        try:
            created = json.loads(body)
        except (ValueError, UnicodeError) as exc:
            raise RuntimeError("No verifiable memo receipt") from exc
        if not isinstance(created, dict) or not str(created.get("name", "")).startswith(
            "memos/"
        ):
            raise RuntimeError("No verifiable memo receipt")
        return (
            f"Memos returned a resource (HTTP {status}); visibility not independently verified"
        )
    if target == "webhook":
        status, _ = post(
            env["PUDDING_WEBHOOK"],
            {
                "Authorization": "Bearer " + env["PUDDING_WEBHOOK_TOKEN"],
                "Idempotency-Key": info["revision"],
            },
            info,
        )
        return f"Webhook accepted (HTTP {status}); downstream delivery not verified"
    if target == "apprise":
        import apprise

        client = apprise.Apprise()
        if not client.add(env["PUDDING_APPRISE_URL"]):
            raise ValueError("Invalid Apprise destination")
        if client.notify(title="Pudding Express", body=info["gif"]) is not True:
            raise RuntimeError("No notification receipt")
        return "Apprise reported success for the link; recipient visibility not verified"
    raise ValueError("Unknown destination")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--target", choices=["memos", "webhook", "apprise"], required=True)
    parser.add_argument(
        "--send", action="store_true", help="Actually contact the configured destination once"
    )
    parser.add_argument(
        "--public", action="store_true", help="Request public visibility for Memos only"
    )
    args = parser.parse_args()
    if args.public and args.target != "memos":
        parser.error("--public is a Memos option")
    try:
        payload = event(args.repo, args.revision)
        if not args.send:
            print(
                json.dumps(
                    {"dry_run": True, "target": args.target, "public": args.public, **payload},
                    indent=2,
                )
            )
            return
        print(deliver(payload, args.target, os.environ, args.public))
    except KeyError as exc:
        parser.error(f"Missing configuration: {exc.args[0]}")
    except ImportError:
        parser.error("Install the optional notify extra for Apprise")
    except HTTPError as exc:
        parser.error(f"HTTP {exc.code}; verify at destination before retrying")
    except (OSError, ValueError, RuntimeError, URLError):
        parser.error(
            "Configuration rejected or outcome unknown. Inspect the destination; no automatic retry."
        )


if __name__ == "__main__":
    main()
