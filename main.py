#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261127 (account 1).

Copies the pre-drawn front page (entry.png, stored beside this file) to the
output location the grader reads. Runs offline, writes identical bytes on
every run.
"""

import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)


if __name__ == "__main__":
    main()
