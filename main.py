#!/usr/bin/env python3
"""Entrypoint: copy the pre-rendered entry image to the output directory.

Standard library only, no network, no clock. The image is rendered
offline by render.py and committed in this repository; this program
only copies its bytes, so two runs write identical output.
"""
import os
import shutil


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        raise SystemExit("MAKEFUN_OUTPUT_DIR is not set")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
