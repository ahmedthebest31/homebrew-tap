#!/usr/bin/env python3
"""Refresh the formula and the casks from the latest upstream releases.

For each package this reads the latest release, downloads every macOS asset,
hashes the bytes that actually came back, and rewrites the version and the
checksums in place. It writes nothing when they already match, so a day with no
release produces no commit.

The cask keeps its version in a `version` stanza. The formula has no stanza: a
formula that declares a version and also carries it in the URL is rejected by
`brew audit`, so the version lives in the release URL and is read back from
there.

A checksum is never copied from a `.sha256` file or from the release API: the
file is downloaded and hashed here. Where the API also publishes a digest, the
two are compared and a mismatch stops the run.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ROOT = Path(__file__).resolve().parent.parent
MESSAGE_FILE = Path(os.environ.get("COMMIT_MESSAGE_FILE", "/tmp/commit-message.txt"))
DRY_RUN = "--dry-run" in sys.argv

# Each asset is (architecture, file name, the text that marks its url line).
# The marker is how the checksum below a url is matched to the right download.
PACKAGES = [
    {
        "name": "purelink",
        "repo": "ahmedthebest31/PureLink",
        "file": ROOT / "Formula" / "purelink.rb",
        "assets": [
            ("arm", "PureLink-v{version}-aarch64-apple-darwin", "aarch64-apple-darwin"),
            ("intel", "PureLink-v{version}-x86_64-apple-darwin", "x86_64-apple-darwin"),
        ],
    },
    {
        "name": "cliptype",
        "repo": "ahmedthebest31/ClipType",
        "file": ROOT / "Casks" / "cliptype.rb",
        "assets": [
            ("universal", "ClipType-macOS-universal.zip", None),
        ],
    },
]


def fail(message: str) -> "NoReturn":
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def api(path: str) -> dict:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "homebrew-tap-updater"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    request = urllib.request.Request(API + path, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        fail(f"GET {path} returned {error.code}: {error.read()[:200]!r}")


def sha256_of(url: str) -> str:
    """Download the URL and return the SHA-256 of the bytes that arrived."""
    request = urllib.request.Request(url, headers={"User-Agent": "homebrew-tap-updater"})
    digest = hashlib.sha256()
    size = 0
    try:
        with urllib.request.urlopen(request, timeout=900) as response:
            for chunk in iter(lambda: response.read(1 << 20), b""):
                digest.update(chunk)
                size += len(chunk)
    except urllib.error.HTTPError as error:
        fail(f"downloading {url} returned {error.code}")
    if size == 0:
        fail(f"downloading {url} returned an empty file")
    return digest.hexdigest()


def latest_release(repo: str) -> dict:
    release = api(f"/repos/{repo}/releases/latest")
    if release.get("draft") or release.get("prerelease"):
        fail(f"{repo} has no stable release yet")
    return release


STANZA_VERSION = re.compile(r'(?m)^\s*version\s+"([^"]*)"')
URL_VERSION = re.compile(r"/releases/download/v([^/]+)/")


def current_version(text: str) -> str | None:
    """The version the file carries now, from its stanza or from its release URL."""
    stanza = STANZA_VERSION.search(text)
    if stanza:
        return stanza.group(1)
    url = URL_VERSION.search(text)
    if url:
        return url.group(1)
    return None


def replace_version(text: str, version: str) -> str:
    """Rewrite the version where this file keeps it, and in any release URL."""
    old = current_version(text)
    if old is None:
        fail("no version stanza and no release URL to read the version from")
    if STANZA_VERSION.search(text):
        text = re.sub(
            r'(?m)^(\s*version\s+")[^"]*(")',
            lambda match: match.group(1) + version + match.group(2),
            text,
            count=1,
        )
    if old != version:
        text = text.replace(f"v{old}", f"v{version}")
    return text


def replace_checksums(text: str, digests: dict, markers: dict) -> str:
    """Replace each sha256 with the digest belonging to the url above it."""
    out = []
    pending = None
    replaced = set()
    for line in text.splitlines(keepends=True):
        for arch, marker in markers.items():
            if marker and marker in line:
                pending = arch
        if re.match(r'\s*sha256\s+"', line):
            arch = pending
            if arch is None and len(digests) == 1:
                arch = next(iter(digests))
            if arch is None or arch not in digests:
                fail("a sha256 line has no url above it, so its architecture is unknown")
            line = re.sub(
                r'(sha256\s+")[0-9a-f]{64}(")',
                lambda match: match.group(1) + digests[arch] + match.group(2),
                line,
                count=1,
            )
            replaced.add(arch)
            pending = None
        out.append(line)
    missing = set(digests) - replaced
    if missing:
        fail(f"these architectures were never written into the file: {sorted(missing)}")
    return "".join(out)


def main() -> int:
    changes = []
    details = []

    for package in PACKAGES:
        release = latest_release(package["repo"])
        tag = release["tag_name"]
        version = tag[1:] if tag.startswith("v") else tag
        by_name = {asset["name"]: asset for asset in release.get("assets", [])}

        digests = {}
        for arch, template, _marker in package["assets"]:
            name = template.format(version=version)
            asset = by_name.get(name)
            if asset is None:
                fail(f"{package['repo']} {tag} has no asset called {name}")
            digest = sha256_of(asset["browser_download_url"])
            published = asset.get("digest")
            if published and published != f"sha256:{digest}":
                fail(f"{name}: the downloaded bytes hash to {digest} but the release says {published}")
            digests[arch] = digest
            print(f"{package['name']} {version} {arch}: {digest}")

        path = package["file"]
        before = path.read_text()
        markers = {arch: marker for arch, _template, marker in package["assets"]}
        after = replace_checksums(before, digests, markers)
        after = replace_version(after, version)

        old_version = current_version(before)
        version_changed = old_version is None or old_version != version

        if after != before:
            if DRY_RUN:
                print(f"{path.relative_to(ROOT)} would change")
            else:
                path.write_text(after)
                print(f"{path.relative_to(ROOT)} updated")
            changes.append((package["name"], version, version_changed))
            details.append(f"{package['name']} {version}")
            for arch in sorted(digests):
                details.append(f"  {arch:<9} {digests[arch]}")
        else:
            print(f"{path.relative_to(ROOT)} is already at {version}")

        # Read the file back: what is committed has to contain the hash of the
        # bytes that were just downloaded.
        if not DRY_RUN:
            written = path.read_text()
            if version not in written:
                fail(f"{path.relative_to(ROOT)} does not contain version {version} after the rewrite")
            for digest in digests.values():
                if digest not in written:
                    fail(f"{path.relative_to(ROOT)} does not contain {digest} after the rewrite")

    if changes:
        if all(changed for _name, _version, changed in changes):
            subject = "bump " + " and ".join(f"{name} to {version}" for name, version, _ in changes)
        elif not any(changed for _name, _version, changed in changes):
            subject = "refresh the checksums for " + " and ".join(name for name, _version, _ in changes)
        else:
            subject = "update " + " and ".join(name for name, _version, _ in changes)
        message = f"chore(packages): {subject}\n\n" + "\n".join(details) + "\n"
        if DRY_RUN:
            print("\n--- commit message ---")
            print(message)
        else:
            MESSAGE_FILE.write_text(message)
            print(f"commit message written to {MESSAGE_FILE}")
    else:
        print("nothing to do")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
