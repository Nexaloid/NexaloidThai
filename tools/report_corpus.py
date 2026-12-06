#!/usr/bin/env python3
"""Write the generated corpus report (sources, licenses, hashes, character counts)."""

from __future__ import annotations

import sys

import _paths  # noqa: F401
from corpus_report import main

if __name__ == "__main__":
    sys.exit(main(["--tag", "th", *sys.argv[1:]]))