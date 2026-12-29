"""Choose a UTC calendar release tag for an exact, already tested commit."""

import argparse
import re
import subprocess
from datetime import date, datetime, timezone

TAG_PATTERN = re.compile(r"^v(\d{4}\.\d{2}\.\d{2})(?:\.([2-9]|[1-9]\d+))?$")
SHA_PATTERN = re.compile(r"^[0-9a-f]{40}$")


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True).strip()


def parse_tag(tag: str) -> tuple[date, int] | None:
    match = TAG_PATTERN.fullmatch(tag)
    if match is None:
        return None
    try:
        day = date.fromisoformat(match[1].replace(".", "-"))
    except ValueError:
        return None
    return day, int(match[2] or 1)


def allocate_tag(
    target: str,
    tags: dict[str, str],
    day: date,
) -> str:
    """Reuse an existing calendar tag for the exact SHA or allocate the next one."""
    used = []
    matching = []
    for tag, sha in tags.items():
        parsed = parse_tag(tag)
        if parsed is None:
            continue
        if sha == target:
            matching.append((parsed, tag))
        if parsed[0] == day:
            used.append(parsed[1])
    if matching:
        return min(matching)[1]
    sequence = max(used, default=0) + 1
    base = "v" + day.isoformat().replace("-", ".")
    return base if sequence == 1 else f"{base}.{sequence}"


def repository_tags() -> dict[str, str]:
    tags = {}
    for line in git(
        "for-each-ref",
        "--format=%(refname:strip=2) %(objectname) %(*objectname)",
        "refs/tags",
    ).splitlines():
        tag, sha, *peeled = line.split()
        tags[tag] = peeled[0] if peeled else sha
    return tags


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target_sha")
    args = parser.parse_args()
    target = args.target_sha
    if (
        not SHA_PATTERN.fullmatch(target)
        or git("rev-parse", f"{target}^{{commit}}") != target
    ):
        parser.error("target must be a complete commit SHA")
    print(allocate_tag(target, repository_tags(), datetime.now(timezone.utc).date()))


if __name__ == "__main__":
    main()
