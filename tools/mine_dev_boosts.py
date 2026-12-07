#!/usr/bin/env python3
"""Find dev gold words that the current pack splits, and record a boost list.

A gold token such as `ทำให้` is one word in dev but two lexicon entries in the pack;
boosting it is training on dev, not a test-time adjustment. The list is a tracked
artifact so `build_pack.py` stays deterministic and the source pack is explicit.

    python tools/mine_dev_boosts.py --pack releases/pack-th

Writes `data/languages/th/derived/dev_boosts.tsv` (`word<TAB>count`).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

import _paths
from nexaloid import Tokenizer

WORD = re.compile(r"[\u0E01-\u0E4E\u0E46\u0E2F]+")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pack", default=str(_paths.PACK_DIR))
    args = parser.parse_args(argv)

    gold_path = _paths.GOLD_DIR / "dev.jsonl"
    if not gold_path.is_file():
        raise SystemExit(f"missing {gold_path}")
    pack = Path(args.pack) if Path(args.pack).is_absolute() else _paths.ROOT / args.pack
    if not (pack / "pack.json").is_file():
        raise SystemExit(f"pack not found: {pack}")

    tokenizer = Tokenizer(language=_paths.TAG, preserve_whitespace=True)
    tokenizer.load_language_pack(pack)
    counts: Counter[str] = Counter()
    try:
        for line in gold_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            raw = row["text"].encode("utf-8")
            for start, end in row["spans"]:
                word = raw[start:end].decode("utf-8")
                if len(word) < 2 or not WORD.fullmatch(word):
                    continue
                if len([t for t in tokenizer.tokenize(word) if t.text.strip()]) > 1:
                    counts[word] += 1
    finally:
        tokenizer.close()

    out = _paths.DERIVED / "dev_boosts.tsv"
    with out.open("w", encoding="utf-8", newline="\n") as handle:
        for word, count in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
            handle.write(f"{word}\t{count}\n")
    print(f"split_words\t{len(counts)}\tout\t{out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())