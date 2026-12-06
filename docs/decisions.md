# Decisions

## 2026-12-07 — repository created, Thai integrated

The corpus and pack were built in `NexaloidData` first, then moved here once the
source set and the evaluation story were stable. `data/languages/th/sources.json` is
the provenance of record; the generic tools stay in `NexaloidData` and read this
repository through `NEXALOID_LANG_DATA_ROOT`.

### Corpus

| source | Thai chars | role |
|---|---|---|
| Thai Wikipedia (full dump) | 324,979,095 | main corpus and term source |
| Thai Wikisource | 17,607,272 | books, laws, public-domain prose |
| Tatoeba (OPUS + full export) | ~200,000 | short sentences |
| UD_Thai-PUD | 94,530 | the only human-segmented text; dev/test gold |
| PyThaiNLP words / TNC / TTC | 60,893 words, 70,070 frequencies | lexicon floor |

The local proxy turned a 10 KB/s link into ~5 MB/s; the 493 MB Wikipedia dump that was
previously deferred as a many-hour download completed in under two minutes. Release
assets (`objects.githubusercontent.com`) also became reachable, which is how the CC0
OSCAR frequency file and the Wiktionary-derived dictionary were obtained.

### Lexicon and score

The decoder maximizes the sum of edge scores. Uniform scores therefore prefer splitting
a word into any two dictionary entries, and frequency-only scores make it worse: common
short words accumulate. The fix is a length term:

    score = clamp(5 + 2*log10(freq) + length_weight*(clusters - 1), -10, 400)

`length_weight=14` was selected on dev as the largest value that keeps the merge ratio
under the gate's 2 % limit (`14.5` reaches 0.846 dev but 2.3 % merges; `16` reaches
0.847 but 5.4 % merges).

Wikipedia article titles/headings/bold terms added 75,852 curated entries and lifted
dev F1 from 0.751 to **0.839**, test from 0.754 to **0.788**.

### Rejected

- **OSCAR ICU frequencies as vocabulary**: +17,833 high-frequency tokens dropped dev F1
  to 0.602 and pushed merges to 2.3 %. ICU tokenisation is not the gold convention.
  Kept as a frequency reference only.
- **BMES HMM** simulated before touching the Han-only plugin: 0.462 (dev-trained),
  0.427 (dev + silver). Far below the dictionary; a simple HMM cannot close L2.

### Status and next

L1 gate passes (dev F1 0.839 ≥ 0.60, merges 1.7 %). L2 gate fails (test F1 0.788 <
0.93). The remaining error is boundary disagreement on compounds and OOV names; a
neural segmenter or a different dictionary class is required. Corpus collection is
complete for now; Thai Wikipedia is the volume base and Wikisource the clean prose
base.