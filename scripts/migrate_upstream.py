#!/usr/bin/env python3
"""Upgrade this Arduino fork to a newer version of the upstream KISS FFT library.

Upstream files are copied over unchanged and the Arduino changes are re-applied.

Arduino changes compared to upstream:
  Added files (never touched by this script, apart from the version number):
    kiss_arduino_config.h   settings: data type and use of PSRAM
    kiss_arduino_platform.h selects the data type (float with an FPU, otherwise
                            16 bit fixed point) and the memory allocation
    kiss_arduino_malloc.c   memory allocation (PSRAM on ESP32 and Pico)
    kiss_fix.h, kiss_fix.cpp
                            C++ wrappers around kiss_fft_alloc() / kiss_fft()
                            to work around a linking problem in an ESP32 core
    library.properties      Arduino library metadata
  Modified files (re-applied by this script):
    kiss_fft.h              includes kiss_arduino_config.h when ARDUINO is
                            defined (unless KISSFFT_IGNORE_ARDUINO_CONFIG)
    README.md               "ARDUINO" section (from scripts/arduino_readme.md)

The upstream commit that the working tree is based on is recorded in
.kissfft-upstream. Changes are left uncommitted for review.

Usage:
    scripts/migrate_upstream.py [--ref REF] [--dry-run] [--force]
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

UPSTREAM_URL = "https://github.com/mborgerding/kissfft.git"
REMOTE = "upstream"
STATE_FILE = ".kissfft-upstream"
ROOT = Path(__file__).resolve().parent.parent

# file -> (anchor, insert before (False) or after (True) the anchor, text)
PATCHES = {
    "kiss_fft.h": (
        "#include <string.h>\n\n",
        True,
        "#if defined(ARDUINO) && !defined(KISSFFT_IGNORE_ARDUINO_CONFIG)\n"
        '#include "kiss_arduino_config.h"\n'
        "#endif\n"
        "\n\n",
    ),
    "README.md": (
        "## BACKGROUND\n",
        False,
        (ROOT / "scripts" / "arduino_readme.md").read_text(encoding="utf-8"),
    ),
}


class MigrationError(Exception):
    pass


def git(*args):
    result = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)
    if result.returncode != 0:
        raise MigrationError(
            f"git {' '.join(args)} failed:\n{result.stderr.decode(errors='replace')}")
    return result.stdout


def resolve(ref):
    return git("rev-parse", "--verify", f"{ref}^{{commit}}").decode().strip()


def fetch_upstream():
    if REMOTE not in git("remote").decode().split():
        git("remote", "add", REMOTE, UPSTREAM_URL)
    git("fetch", "--tags", REMOTE)


def tree(commit):
    """Returns {path: (mode, blob id)} for all files of a commit."""
    files = {}
    for entry in git("ls-tree", "-r", "-z", commit).split(b"\0"):
        if entry:
            info, path = entry.split(b"\t", 1)
            mode, _, blob = info.decode().split()
            files[path.decode()] = (mode, blob)
    return files


def blob(files, path):
    return git("cat-file", "blob", files[path][1]) if path in files else None


def arduinize(path, data):
    """Applies the Arduino changes to the content of an upstream file."""
    if data is None or path not in PATCHES:
        return data
    anchor, after, text = PATCHES[path]
    content = data.decode("utf-8", errors="surrogateescape")
    if content.count(anchor) != 1:
        raise MigrationError(
            f"{path}: expected exactly one {anchor.strip()!r} to place the Arduino "
            "change; upstream has changed, please update PATCHES")
    content = content.replace(anchor, anchor + text if after else text + anchor)
    return content.encode("utf-8", errors="surrogateescape")


def read(path):
    file = ROOT / path
    return file.read_bytes() if file.is_file() else None


def base_commit(target):
    state = ROOT / STATE_FILE
    if state.exists():
        return resolve(state.read_text().split()[0])
    return git("merge-base", "HEAD", target).decode().strip()


def plan(base, target):
    """Returns ({path: (content, mode)}, [paths to delete], [conflicts])."""
    old, new = tree(base), tree(target)
    writes, deletes, conflicts = {}, [], []
    for path in sorted(old.keys() | new.keys()):
        current = read(path)
        old_data, new_data = blob(old, path), blob(new, path)
        wanted = arduinize(path, new_data)
        if current == wanted:
            continue
        expected = [old_data, new_data]
        expected.append(arduinize(path, old_data))
        if current not in expected:
            conflicts.append(path)
        if wanted is None:
            deletes.append(path)
        else:
            writes[path] = (wanted, new[path][0])
    return writes, deletes, conflicts


def upstream_version(target):
    """Latest upstream release tag that is contained in target."""
    tag = git("describe", "--tags", "--abbrev=0", target).decode().strip()
    match = re.fullmatch(r"v?(\d+\.\d+\.\d+)", tag)
    if not match:
        raise MigrationError(f"cannot derive a version from tag {tag!r}; use --version")
    return match.group(1)


def set_version(version, dry_run):
    file = ROOT / "library.properties"
    content = file.read_bytes()
    updated, count = re.subn(
        rb"(?m)^version=[^\r\n]*", b"version=" + version.encode(), content)
    if count != 1:
        raise MigrationError("library.properties: no version entry found")
    if updated != content:
        print(f"  update  library.properties (version={version})")
        if not dry_run:
            file.write_bytes(updated)


def migrate(args):
    if not args.no_fetch:
        fetch_upstream()
    target = resolve(args.ref)
    base = base_commit(target)
    version = args.version or upstream_version(target)
    print(f"Upgrading from upstream {base[:7]} to {target[:7]} ({args.ref})")

    writes, deletes, conflicts = plan(base, target)
    if conflicts and not args.force:
        raise MigrationError(
            "these files have local changes which would be lost:\n  "
            + "\n  ".join(conflicts)
            + "\nAdd the changes to this script or use --force to overwrite them.")

    for path, (content, mode) in writes.items():
        print(f"  {'update' if (ROOT / path).exists() else 'add   '}  {path}")
        if not args.dry_run:
            file = ROOT / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(content)
            file.chmod(0o755 if mode == "100755" else 0o644)
    for path in deletes:
        print(f"  delete  {path}")
        if not args.dry_run:
            (ROOT / path).unlink(missing_ok=True)

    set_version(version, args.dry_run)
    if args.dry_run:
        print("Dry run: nothing was changed.")
    else:
        (ROOT / STATE_FILE).write_text(target + "\n")
        print("Done. Review with 'git status' and 'git diff', then commit.")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ref", default=f"{REMOTE}/master",
                        help="upstream branch, tag or commit (default: %(default)s)")
    parser.add_argument("--version",
                        help="version for library.properties (default: latest release tag)")
    parser.add_argument("--dry-run", action="store_true", help="only report changes")
    parser.add_argument("--force", action="store_true",
                        help="overwrite files that have unexpected local changes")
    parser.add_argument("--no-fetch", action="store_true", help="do not contact upstream")
    try:
        migrate(parser.parse_args())
    except MigrationError as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
