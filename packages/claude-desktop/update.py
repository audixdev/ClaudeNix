#!/usr/bin/env python3
"""Update hashes.json to the newest Claude Desktop in Anthropic's APT index.

Run from the repository root:  python3 packages/claude-desktop/update.py  (or: nix run .#update)
"""

import base64
import json
import sys
import urllib.request
from pathlib import Path

APT_BASE = "https://downloads.claude.ai/claude-desktop/apt/stable"
PACKAGES_URL = f"{APT_BASE}/dists/stable/main/binary-amd64/Packages"


def parse_version(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def latest_release() -> dict[str, str]:
    """Return the newest claude-desktop entry in the Packages index."""
    with urllib.request.urlopen(PACKAGES_URL, timeout=60) as response:
        index = response.read().decode()

    releases = []
    # One stanza per published version, separated by blank lines.
    for stanza in index.split("\n\n"):
        fields = dict(
            line.split(": ", 1) for line in stanza.splitlines() if ": " in line
        )
        if fields.get("Package") == "claude-desktop":
            releases.append(fields)

    if not releases:
        sys.exit(f"No claude-desktop package found in {PACKAGES_URL}")

    return max(releases, key=lambda fields: parse_version(fields["Version"]))


def main() -> None:
    # The working directory, not __file__: under `nix run` this script lives in
    # the read-only Nix store.
    hashes_file = Path("packages/claude-desktop/hashes.json")
    if not hashes_file.exists():
        sys.exit("packages/claude-desktop/hashes.json not found. Run this from the repository root.")

    current = json.loads(hashes_file.read_text())
    latest = latest_release()
    version = latest["Version"]

    if parse_version(version) < parse_version(current["version"]):
        print(f"Index has {version}, older than {current['version']}. Not downgrading.")
        return

    digest = base64.b64encode(bytes.fromhex(latest["SHA256"])).decode()
    new = {
        "version": version,
        "url": f"{APT_BASE}/{latest['Filename']}",
        "hash": f"sha256-{digest}",
    }

    if new == current:
        print(f"Already up to date ({version}).")
        return

    hashes_file.write_text(json.dumps(new, indent=2) + "\n")
    print(f"Updated {current['version']} -> {version}.")


if __name__ == "__main__":
    main()
