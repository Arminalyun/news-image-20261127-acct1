#!/usr/bin/env python3
"""Local build runner: renders entry.png into ./out and ./entry.png."""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
env = dict(os.environ, MAKEFUN_OUTPUT_DIR=OUT)
r = subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                   env=env, check=False)
if r.returncode != 0:
    raise SystemExit(r.returncode)
shutil.copy(os.path.join(OUT, "entry.png"), os.path.join(HERE, "entry.png"))
print("copied to entry.png")
