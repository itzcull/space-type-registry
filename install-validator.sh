#!/bin/sh
set -eu

python3 -m venv .venv
.venv/bin/python -m pip install -r build-requirements.txt
# Use only the checked build tools for the skills-ref source archive.
.venv/bin/python -m pip install --no-build-isolation -r requirements.txt
.venv/bin/python -m pip check
