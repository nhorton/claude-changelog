#!/usr/bin/env python3
"""Gather raw release data for a Claude Code version.

Fetches the official changelog entry from GitHub and the diff of extracted
strings from the Piebald-AI/claude-code-system-prompts repo.

Usage:
    python scripts/gather_release_data.py [version]

If version is omitted, auto-detects the latest version from Piebald-AI tags.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

PIEBALD_REPO = "https://github.com/Piebald-AI/claude-code-system-prompts.git"
CHANGELOG_RAW_URL = "https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md"
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def get_piebald_tags() -> list[str]:
    """Get all version tags from the Piebald repo, sorted by version number."""
    result = subprocess.run(
        ["git", "ls-remote", "--tags", PIEBALD_REPO],
        capture_output=True, text=True, check=True, timeout=30,
    )
    tags = []
    for line in result.stdout.strip().split("\n"):
        if not line:
            continue
        ref = line.split("\t")[1]
        tag = ref.replace("refs/tags/", "")
        if tag.startswith("v") and not tag.endswith("^{}"):
            tags.append(tag)

    def version_key(t: str):
        parts = t.lstrip("v").split(".")
        return tuple(int(p) for p in parts if p.isdigit())

    tags.sort(key=version_key)
    return tags


def resolve_versions(requested: str | None, tags: list[str]) -> tuple[str, str]:
    """Resolve the target and previous version tags.

    Returns (target_tag, previous_tag).
    """
    if requested:
        target = requested if requested.startswith("v") else f"v{requested}"
    else:
        target = tags[-1]

    if target not in tags:
        print(f"Error: tag '{target}' not found in Piebald repo", file=sys.stderr)
        print(f"Available tags (last 10): {tags[-10:]}", file=sys.stderr)
        sys.exit(1)

    idx = tags.index(target)
    if idx == 0:
        print(f"Error: '{target}' is the first tag, no previous version to diff against", file=sys.stderr)
        sys.exit(1)

    previous = tags[idx - 1]
    return target, previous


def fetch_official_changelog(version: str) -> str:
    """Fetch the official changelog and extract the section for this version."""
    version_no_v = version.lstrip("v")

    req = urllib.request.Request(CHANGELOG_RAW_URL, headers={"User-Agent": "claude-changelog-bot"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        changelog = resp.read().decode("utf-8")

    # Find the section for this version - look for heading with version number
    lines = changelog.split("\n")
    start = None
    end = None

    for i, line in enumerate(lines):
        if re.match(r"^#{1,3}\s+", line) and version_no_v in line:
            start = i
            continue
        if start is not None and re.match(r"^#{1,3}\s+", line) and version_no_v not in line:
            # Check if this is a same-level or higher heading (end of section)
            current_level = len(re.match(r"^(#{1,3})", lines[start]).group(1))
            next_level = len(re.match(r"^(#{1,3})", line).group(1))
            if next_level <= current_level:
                end = i
                break

    if start is None:
        return f"# Claude Code {version_no_v} -- Official Changelog\n\nNo entry found for version {version_no_v} in the official CHANGELOG.md.\n\nThe full changelog is available at:\n- https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md\n- https://code.claude.com/docs/en/changelog\n"

    section = "\n".join(lines[start:end]).strip()
    return f"# Claude Code {version_no_v} -- Official Changelog\n\n{section}\n"


# Piebald repo files that are metadata/housekeeping, not Claude Code prompt changes
PIEBALD_NOISE_FILES = {
    "CHANGELOG.md",
    "changelog.md",
    "README.md",
    ".gitignore",
    "package.json",
    "package-lock.json",
}


def filter_piebald_diff(diff_text: str) -> tuple[str, str]:
    """Split a diff into signal (system-prompts/) and noise (repo metadata).

    Returns (filtered_diff, noise_diff).
    """
    sections = re.split(r"(?=^diff --git )", diff_text, flags=re.MULTILINE)
    signal = []
    noise = []
    for section in sections:
        if not section.strip():
            continue
        match = re.match(r"diff --git a/(\S+)", section)
        if match:
            fname = match.group(1)
            if fname in PIEBALD_NOISE_FILES:
                noise.append(section)
            else:
                signal.append(section)
        else:
            signal.append(section)
    return "".join(signal), "".join(noise)


def fetch_piebald_diff(target: str, previous: str) -> str:
    """Clone the Piebald repo (shallow) and get the diff between two tags."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Fetch just the two commits we need
        subprocess.run(
            ["git", "clone", "--bare", "--filter=blob:none", PIEBALD_REPO, tmpdir + "/repo"],
            capture_output=True, text=True, check=True, timeout=120,
        )
        repo_dir = tmpdir + "/repo"

        # Fetch the specific tags
        subprocess.run(
            ["git", "-C", repo_dir, "fetch", "origin",
             f"refs/tags/{previous}:refs/tags/{previous}",
             f"refs/tags/{target}:refs/tags/{target}"],
            capture_output=True, text=True, check=True, timeout=60,
        )

        # Get the diff with generous context
        result = subprocess.run(
            ["git", "-C", repo_dir, "diff", "-U30", previous, target],
            capture_output=True, text=True, check=True, timeout=60,
        )
        return result.stdout


def main():
    requested = sys.argv[1] if len(sys.argv) > 1 else None

    print("Fetching Piebald-AI tags...", file=sys.stderr)
    tags = get_piebald_tags()
    print(f"Found {len(tags)} tags (latest: {tags[-1]})", file=sys.stderr)

    target, previous = resolve_versions(requested, tags)
    version_no_v = target.lstrip("v")
    print(f"Target version: {target}", file=sys.stderr)
    print(f"Previous version: {previous}", file=sys.stderr)

    # Create dataroom directory
    dataroom = PROJECT_ROOT / "releases" / f"{version_no_v}_changes_dataroom"
    dataroom.mkdir(parents=True, exist_ok=True)

    # Fetch official changelog
    print("Fetching official changelog...", file=sys.stderr)
    changelog_text = fetch_official_changelog(target)
    changelog_path = dataroom / "official_changelog.md"
    changelog_path.write_text(changelog_text)
    print(f"Saved: {changelog_path}", file=sys.stderr)

    # Fetch Piebald diff
    print("Fetching Piebald diff (this may take a moment)...", file=sys.stderr)
    raw_diff = fetch_piebald_diff(target, previous)
    filtered_diff, noise_diff = filter_piebald_diff(raw_diff)

    diff_path = dataroom / "piebald_diff.patch"
    diff_path.write_text(filtered_diff)
    print(f"Saved: {diff_path} ({len(filtered_diff)} bytes, prompt changes only)", file=sys.stderr)

    if noise_diff:
        noise_path = dataroom / "piebald_metadata_noise.patch"
        noise_path.write_text(noise_diff)
        print(f"Saved: {noise_path} ({len(noise_diff)} bytes, filtered repo metadata)", file=sys.stderr)

    # Output for the workflow to capture
    print(f"RESOLVED_VERSION={version_no_v}")
    print(f"PREVIOUS_VERSION={previous.lstrip('v')}")
    print(f"CHANGELOG_PATH={changelog_path}")
    print(f"DIFF_PATH={diff_path}")


if __name__ == "__main__":
    main()
