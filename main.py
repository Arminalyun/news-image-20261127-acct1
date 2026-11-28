#!/usr/bin/env python3
"""news-image-20261127 acct1 -- graded entrypoint.

Stdlib only: no network, no PIL, nothing beyond the standard library.
The front page is pre-rendered by build.py (PIL, build-time only); this
file only copies the finished entry.png into /output/entry.png.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = "/output/entry.png"


def main():
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    shutil.copyfile(SRC, DST)
    print("wrote", DST, os.path.getsize(DST), "bytes")


if __name__ == "__main__":
    main()
