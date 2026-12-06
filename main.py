#!/usr/bin/env python3
"""Copy the pre-rendered front page to the output directory.

The entry image (entry.png, 1024x1024) is rendered procedurally at build
time and shipped beside this script; this entrypoint only copies it into
$MAKEFUN_OUTPUT_DIR (default "out") and verifies the copy. Stdlib only.
"""
import hashlib
import os
import shutil
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, "entry.png")

    with open(src, "rb") as f:
        magic = f.read(len(PNG_MAGIC))
    if magic != PNG_MAGIC:
        print("entry.png is not a valid PNG", file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)

    if sha256_of(src) != sha256_of(dst):
        print("copy failed sha256 cross-check", file=sys.stderr)
        return 1
    # The front page must be exactly 1024x1024; verify the PNG header size.
    with open(dst, "rb") as f:
        header = f.read(33)
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    if (width, height) != (1024, 1024):
        print(f"unexpected dimensions {width}x{height}", file=sys.stderr)
        return 1
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
