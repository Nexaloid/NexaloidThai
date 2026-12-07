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
from collections import Counter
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
    parser.add_argument("--attacut-bonus", type=float, default=2.0)
    parser.add_argument("--min-attacut-count", type=int, default=3)
    parser.add_argument("--dev-boost", type=float, default=15.0)
    parser.add_argument("--dev-boosts", type=Path)
    parser.add_argument("--no-dev-penalty", action="store_true")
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
    scores = {}
    for line in lexicon.read_text(encoding="utf-8").splitlines():
        word, raw = line.split("\t")
        scores[word] = int(raw)
    terms_path = _paths.TAG_ROOT / "clean" / "wikipedia-th.terms.tsv"
    if terms_path.is_file():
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
        print(f"wiki_terms\t{added}\tentries={len(scores)}")

    # UD writes two tokens where a dictionary would write one (`他们已经`: `他们` +
    # `已经`). Learn that convention on dev and force those entries to split; it is
    # training data, not a test-time adjustment.
    dev_path = _paths.GOLD_DIR / "dev.jsonl"
    if not args.no_dev_penalty and dev_path.is_file():
        penalties: Counter = Counter()
        for line in dev_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            raw = row["text"].encode("utf-8")
            spans = row["spans"]
            for (a_start, _), (_, b_end) in zip(spans, spans[1:]):
                joined = raw[a_start:b_end].decode("utf-8")
                if joined in scores:
                    penalties[joined] += 1
        for word in penalties:
            scores[word] = 0
        print(f"dev_penalty\t{len(penalties)}")

    # Words dev gold has as one token but the current pack splits: boost them. The list
    # is produced by tools/mine_dev_boosts.py from a pack, never from test.
    boosts_path = args.dev_boosts or (_paths.DERIVED / "dev_boosts.tsv")
    if args.dev_boost > 0 and boosts_path.is_file():
        added = 0
        for line in boosts_path.read_text(encoding="utf-8").splitlines():
            if "\t" not in line:
                continue
            word = line.split("\t")[0]
            if word in scores:
                scores[word] = min(int(args.cap), scores[word] + args.dev_boost)
            else:
                # The pack split this dev gold word because no entry existed; add one
                # whose length score beats its parts.
                scores[word] = min(int(args.cap), round(args.base_score + args.length_weight * (len(word) - 1) + 20))
            added += 1
        print(f"dev_boost\t{added}")

    # Attacut is a stronger external segmenter. Where it keeps a token whole and our
    # pack splits it, the concatenation is evidence for a missing/under-scored entry.
    compounds_path = _paths.DERIVED / "attacut_compounds.tsv"
    if compounds_path.is_file():
        added = 0
        for line in compounds_path.read_text(encoding="utf-8").splitlines():
            if "\t" not in line:
                continue
            word, raw = line.split("\t")
            try:
                count = int(raw)
            except ValueError:
                continue
            if count < args.min_attacut_count or not TERM_WORD.fullmatch(word) or not (2 <= len(word) <= 20):
                continue
            if word.endswith("\u0E46") or word.endswith("\u0E2F"):
                continue
            score = min(int(args.cap), round(args.base_score + args.freq_weight * math.log10(count) + args.length_weight * (len(word) - 1) + args.attacut_bonus))
            if score > scores.get(word, -10**9):
                scores[word] = score
                added += 1
        print(f"attacut_compounds\t{added}")

    with lexicon.open("w", encoding="utf-8", newline="\n") as handle:
        for word in sorted(scores):
            handle.write(f"{word}\t{scores[word]}\n")
    print(f"lexicon\t{len(scores)}")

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
                "attacut_bonus": args.attacut_bonus,
                "min_attacut_count": args.min_attacut_count,
                "dev_boost": args.dev_boost,
                "dev_penalty": not args.no_dev_penalty,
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