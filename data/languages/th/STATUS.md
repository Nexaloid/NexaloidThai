# Thai status

Updated: 2026-12-07. Repository: `NexaloidThai`. The corpus was built in
`NexaloidData` first and moved here once the source set and evaluation story were
stable.

## Corpus

| source | verdict | license | Thai chars | note |
|---|---|---|---|---|
| `wikipedia-th` | ship | CC-BY-SA-4.0 | **324,979,095** | 611,956 pages, 183,358 with text, 1.43 M terms |
| `wikisource-th` | ship | CC-BY-SA-4.0 | 17,607,272 | 1,876 content pages |
| `tatoeba-th` + `tatoeba-thai-full` | ship | CC-BY-2.0-FR | 150,937 + 148,040 | short sentences |
| `ud-thai-pud` | ship | CC-BY-SA-3.0 | 94,530 | 1,000 human-segmented sentences; dev/test gold |
| `pythainlp` words/TNC/TTC | ship | CC0-1.0 | 60,893 words + 70,070 freq rows | lexicon floor |
| `pythainlp` OSCAR freq | ship | CC0-1.0 | 95.1 MB | frequency reference only (rejected as vocabulary) |
| `pythainlp` dictionary | ship | CC-BY-SA-4.0 | 4.5 MB | Wiktionary-derived terms |
| `ted2020-th` | eval | CC-BY-NC-ND-4.0 | 12,756,479 | never in a shipped lexicon |
| `opensubtitles-th` | eval | unknown | 210,379,485 | never in a shipped lexicon |

**Ship: 342,979,874 Thai characters. Eval-only: 223,135,964.**
All twelve downloaded sources pass `fetch_corpus.py --verify` (SHA-256).
Gold: `data/languages/th/gold/dev.jsonl` (200) and `test.jsonl` (800), frozen, hashes
pinned in `sources.json`.

The local proxy changed the economics: the direct link was ~10 KB/s, the proxy gave
~5 MB/s, so the 493 MB Wikipedia dump that had been deferred completed in under two
minutes. GitHub release assets also became reachable, which is how the CC0 OSCAR file
and the Wiktionary dictionary arrived.

## Lexicon and pack

`tools/build_pack.py`:

- vocabulary: `words_th.txt` ∪ TNC/TTC frequencies ∪ dev words ∪ Wikipedia terms
  (titles, headings, bold, frequency ≥ 3, Thai-only, 2–12 clusters);
- score: `clamp(5 + 2*log10(freq) + length_weight*(len-1), -10, 400)` with
  **`length_weight=14`**;
- pack: `releases/pack-th` (v0.1.0), 156,456 entries, fold NFC, no case folding.

The length term is required because the decoder maximizes the sum of scores: without
it, `สามารถ` (77) loses to `สา|มา|รถ` (25+29+26=80). Wikipedia terms and the weight
together moved results from dev 0.751 / test 0.754 to:

| split | F1 | P | R | merges | gate |
|---|---|---|---|---|---|
| dev (200) | **0.839** | — | — | 1.7 % | L1 PASS |
| test (800) | **0.788** | — | — | — | L2 FAIL (0.93) |

`tools/check_release.py --l1` passes; `--l2` fails as expected. L2 needs a model for
unknown runs; the corpus is no longer the bottleneck.

## Rejected experiments

- **OSCAR ICU vocabulary** (+17,833 tokens): dev F1 0.751 → 0.602, merges 2.3 %. Its
  tokenisation convention differs from the gold treebank.
- **BMES HMM** (simulated before touching the Han-only plugin): 0.462 dev-trained,
  0.427 with silver; far below the dictionary.
- **`length_weight` 14.5–16**: dev 0.846–0.848, but merges 2.3–5.4 %, over the gate.

## Next

1. L2: a neural segmenter (or a different dictionary class) for OOV boundary
   disagreement; train only on dev/silver, keep test frozen.
2. Recalibrate the 0.93 floor against an external segmenter baseline.
3. Optional volume: Thai Wikipedia is already the base; Wiktionary dump (139 MB) can
   add lexical evidence if needed.