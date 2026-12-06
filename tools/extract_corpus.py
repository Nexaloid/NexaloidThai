#!/usr/bin/env python3
"""Extract clean Thai text, terms and gold-side data from downloaded sources."""

from __future__ import annotations

import sys

import _paths  # noqa: F401
from extract_language_text import main

if __name__ == "__main__":
    sys.exit(main(["--tag", "th", *sys.argv[1:]]))