#!/usr/bin/env python3
"""Convert UD_Thai-PUD to the frozen dev/test gold files and a dev lexicon seed."""

from __future__ import annotations

import sys

import _paths  # noqa: F401
from ud_conllu_to_gold import main

if __name__ == "__main__":
    sys.exit(main(["--tag", "th", *sys.argv[1:]]))