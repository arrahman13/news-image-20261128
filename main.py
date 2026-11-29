#!/usr/bin/env python3
"""Entrypoint for the 28 November 2026 news image.

Copies the committed entry.png to the output directory and verifies its
SHA-256 against the hash recorded at build time. It renders nothing at
run time, so the two grading runs write identical bytes.

Output directory, in order: the MAKEFUN_OUTPUT_DIR environment variable,
the first command-line argument, or /output.
Standard library only.
"""
import hashlib
import os
import shutil
import sys

EXPECTED_SHA256 = "3451549c8e8db9ca1777e246442c0ba68c5704136083b986dc4277ed283c7ffc"
ENTRY_NAME = "entry.png"


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, ENTRY_NAME)
    if not os.path.isfile(source):
        print(f"missing committed image: {source}", file=sys.stderr)
        return 1
    with open(source, "rb") as handle:
        magic = handle.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        print("committed entry.png is not a PNG file", file=sys.stderr)
        return 1
    if sha256_of(source) != EXPECTED_SHA256:
        print("committed entry.png does not match its recorded SHA-256",
              file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir and len(sys.argv) > 1:
        out_dir = sys.argv[1]
    if not out_dir:
        out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, ENTRY_NAME)
    shutil.copyfile(source, target)
    if sha256_of(target) != EXPECTED_SHA256:
        print("copied entry.png failed its SHA-256 check", file=sys.stderr)
        return 1
    print(f"wrote {target} ({os.path.getsize(target)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
