"""Refresh the contributor avatars in both AutoSwarm READMEs from GitHub."""

import argparse
import json
import os
import re
from itertools import count
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com/repos/HKUDS/AutoSwarm/contributors"
START = "<!-- contributors:start -->"
END = "<!-- contributors:end -->"
MAINTAINERS = {90381931, 145887958}  # Zhonghang Li and Zongwei Li
AUTOMATION = {"claude", "copilot", "cursoragent", "sisyphus-dev-ai"}


def fetch_contributors():
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "AutoSwarm-README"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    for page in count(1):
        request = Request(f"{API}?per_page=100&page={page}", headers=headers)
        with urlopen(request, timeout=30) as response:
            batch = json.load(response)
        if not isinstance(batch, list):
            raise ValueError("Expected a list of GitHub contributors")
        yield from batch
        if len(batch) < 100:
            return


def render(contributors, order):
    users = {}
    for entry in contributors:
        if entry["type"] != "User" or entry["id"] in MAINTAINERS:
            continue
        login = entry["login"]
        if login.lower() in AUTOMATION or login.lower().endswith("[bot]"):
            continue
        if not re.fullmatch(r"[A-Za-z0-9_-]+", login):
            raise ValueError(f"Unexpected GitHub login {login!r}")
        users[int(entry["id"])] = (login, entry["contributions"])

    # Keep ties stable and avoid silently dropping credits on an incomplete API response.
    missing = order.keys() - users.keys() - MAINTAINERS
    if missing or not users:
        raise ValueError(f"Check missing GitHub contributor IDs before refreshing: {sorted(missing)}")
    avatars = []
    for uid in sorted(users, key=lambda i: (-users[i][1], order.get(i, len(order)), users[i][0].lower())):
        login = users[uid][0]
        avatars.append(
            f'<a href="https://github.com/{login}" title="{login}">'
            f'<img src="https://avatars.githubusercontent.com/u/{uid}?v=4&amp;s=48" '
            f'width="48" height="48" alt="{login}"></a>'
        )
    return "\n<p>\n" + "\n".join(avatars) + "\n</p>\n"


def update(root: Path, *, check: bool) -> list[str]:
    sections = {}
    order = {}
    for path in (root / "README.md", root / "README.zh-CN.md"):
        text = path.read_text(encoding="utf-8")
        before, _, tail = text.partition(START)
        wall, end, after = tail.partition(END)
        if not end or text.count(START) != 1 or text.count(END) != 1:
            raise ValueError(f"Invalid contributor markers in {path.name}")
        sections[path] = (before, wall, after)
        for uid in re.findall(r"avatars\.githubusercontent\.com/u/(\d+)", wall):
            order.setdefault(int(uid), len(order))

    refreshed = render(fetch_contributors(), order)
    changed = []
    for path, (before, wall, after) in sections.items():
        if wall != refreshed:
            changed.append(path.name)
            if not check:
                path.write_text(before + START + refreshed + END + after, encoding="utf-8", newline="\n")
    return changed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Report stale READMEs without editing them")
    args = parser.parse_args()
    changed = update(ROOT, check=args.check)
    if args.check and changed:
        raise SystemExit("Out of date: " + ", ".join(changed))
    print("Updated " + ", ".join(changed) if changed else "Contributor lists are current.")
