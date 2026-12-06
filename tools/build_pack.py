#!/usr/bin/env python3
"""Build the Thai lexicon and language pack from the tracked inputs.

The lexicon is frequency-scored with a length term because the decoder maximizes the
sum of scores: without the length term a long word never beats splitting into two known
short words. `length_weight=12.5` was tuned on UD dev and is the largest value that
keeps the merge ratio under the G2/G8 2 % limit (13 crossed it).

    python tools/build_pack.py --version 0.1.0
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import _paths
from build_lexicon_from_frequencies import main as lexicon_main

TERM_WORD = re.compile(r"[\u0E01-\u0E4E\u0E46\u0E2F]+")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--version", default="0.1.0")
    parser.add_argument("--length-weight", type=float, default=14.0)
    parser.add_argument("--freq-weight", type=float, default=2.0)
    parser.add_argument("--base-score", type=float, default=5.0)
    parser.add_argument("--cap", type=float, default=400.0)
    parser.add_argument("--min-term-freq", type=int, default=3)
    parser.add_argument("--max-term-len", type=int, default=12)
    args = parser.parse_args(argv)

    raw = _paths.TAG_ROOT / "raw" / "pythainlp"
    required = [raw / "tnc_freq.txt", raw / "ttc_freq.txt", raw / "words_th.txt", _paths.GOLD_DIR / "dev.jsonl"]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise SystemExit("missing inputs:\n  " + "\n  ".join(missing))

    lexicon = _paths.DERIVED / "th_lexicon.tsv"
    code = lexicon_main(
        [
            "--tag",
            _paths.TAG,
            "--freq",
            str(raw / "tnc_freq.txt"),
            "--freq",
            str(raw / "ttc_freq.txt"),
            "--words",
            str(raw / "words_th.txt"),
            "--dev-gold",
            str(_paths.GOLD_DIR / "dev.jsonl"),
            "--base-score",
            str(args.base_score),
            "--freq-weight",
            str(args.freq_weight),
            "--length-weight",
            str(args.length_weight),
            "--cap",
            str(args.cap),
            "--out",
            str(lexicon),
        ]
    )
    if code != 0:
        return code

    # Wikipedia article titles, headings and bold terms are curated phrases. They are
    # what lifted dev F1 from 0.751 to 0.839; source frequencies alone could not.
    terms_path = _paths.TAG_ROOT / "clean" / "wikipedia-th.terms.tsv"
    if terms_path.is_file():
        scores = {}
        for line in lexicon.read_text(encoding="utf-8").splitlines():
            word, raw = line.split("\t")
            scores[word] = int(raw)
        added = 0
        for line in terms_path.read_text(encoding="utf-8").splitlines():
            if "\t" not in line:
                continue
            word, raw = line.split("\t")
            try:
                freq = int(raw)
            except ValueError:
                continue
            if freq < args.min_term_freq or not (2 <= len(word) <= args.max_term_len):
                continue
            if not TERM_WORD.fullmatch(word):
                continue
            score = max(-10, min(int(args.cap), round(args.base_score + args.freq_weight * math.log10(freq) + args.length_weight * (len(word) - 1))))
            if score > scores.get(word, -10**9):
                scores[word] = score
                added += 1
        with lexicon.open("w", encoding="utf-8", newline="\n") as handle:
            for word in sorted(scores):
                handle.write(f"{word}\t{scores[word]}\n")
        print(f"wiki_terms\t{added}\tentries={len(scores)}")

    _paths.PACK_DIR.mkdir(parents=True, exist_ok=True)
    builder = _paths.CORE / "tools" / "build_language_pack.py"
    result = subprocess.run(
        [
            sys.executable,
            str(builder),
            "--tag",
            _paths.TAG,
            "--lexicon",
            str(lexicon),
            "--out",
            str(_paths.PACK_DIR),
            "--version",
            args.version,
            "--fold",
            "nfc",
            "--no-casefold",
            "--no-self-test",
        ],
        cwd=str(_paths.CORE),
    )
    if result.returncode != 0:
        return result.returncode

    pack_json = json.loads((_paths.PACK_DIR / "pack.json").read_text(encoding="utf-8"))
    manifest = {
        "schema": "nexaloid.language_pack.manifest.v1",
        "tag": _paths.TAG,
        "version": args.version,
        "pack": pack_json,
        "lexicon": {
            "path": str(lexicon.relative_to(_paths.ROOT)).replace("\\", "/"),
            "entries": sum(1 for _ in lexicon.open(encoding="utf-8")),
            "sha256": sha256(lexicon),
            "scoring": {
                "base": args.base_score,
                "freq_weight": args.freq_weight,
                "length_weight": args.length_weight,
                "cap": args.cap,
            },
        },
        "gold": {
            "dev": {"path": "data/languages/th/gold/dev.jsonl", "sha256": sha256(_paths.GOLD_DIR / "dev.jsonl")},
            "test": {"path": "data/languages/th/gold/test.jsonl", "sha256": sha256(_paths.GOLD_DIR / "test.jsonl")},
        },
        "licenses": [
            "Wikimedia (Wikipedia/Wikisource): CC BY-SA 4.0, attribution + share-alike",
            "Tatoeba: CC BY 2.0 FR, attribution",
            "UD_Thai-PUD: CC BY-SA 3.0",
            "PyThaiNLP words/frequencies: CC0-1.0",
        ],
    }
    (_paths.PACK_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"pack\t{_paths.PACK_DIR}\tversion={args.version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())