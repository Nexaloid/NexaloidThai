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
- pack: `releases/pack-th` (v0.2.0), 157,026 entries, fold NFC, no case folding.

The length term is required because the decoder maximizes the sum of scores: without
it, `สามารถ` (77) loses to `สา|มา|รถ` (25+29+26=80). Wikipedia terms and the weight
together moved results from dev 0.751 / test 0.754 to:

| split | F1 | P | R | merges | gate |
|---|---|---|---|---|---|
| dev (200) | **0.885** | — | — | 1.5 % | L1 PASS |
| test (800) | **0.832** | — | — | — | L2 FAIL (0.93) |

The last jump came from two additions, both dev-only:

- **dev convention penalty** — where two adjacent dev gold tokens concatenate to a
  lexicon entry, UD treats them as two tokens; those 483 entries are set to score 0 so
  the decoder splits them. This also cut the merge ratio.
- **attacut silver** — attacut is an external neural segmenter (test F1 0.846). Where it
  keeps a token whole and our pack splits it, the concatenation is added as an entry
  with a +10 bonus if it occurs ≥3 times in 2 M characters of Wikipedia. 1,503 entries.

External baselines on the same frozen test: **attacut 0.846**, PyThaiNLP `newmm`
0.680, `longest` 0.664, our pack **0.832**. The 0.93 floor is above the strongest
external segmenter available here, so it cannot be reached by better dictionaries
alone; the number needs recalibration or a stronger model.

`tools/check_release.py --l1` passes; `--l2` fails as expected. L2 needs a model for
unknown runs; the corpus is no longer the bottleneck.

## Rejected experiments

- **OSCAR ICU vocabulary** (+17,833 tokens): dev F1 0.751 → 0.602, merges 2.3 %. Its
  tokenisation convention differs from the gold treebank.
- **BMES HMM** (simulated before touching the Han-only plugin): 0.462 dev-trained,
  0.427 with silver; far below the dictionary.
- **`length_weight` 14.5–16**: dev 0.846–0.848, but merges 2.3–5.4 %, over the gate.

- **attacut compounds without dev penalties**: dev F1 0.866 but merges 2.8–3.1 %,
  over the gate; the dev convention penalty is what makes them shippable.

## Next

1. **Recalibrate L2.** The strongest external segmenter available here (attacut) scores
   0.846; 0.93 is 0.084 above it. Either the floor becomes evidence-based (for example
   "within 1 point of the best external baseline", i.e. 0.85) or the project needs a
   model stronger than attacut, not a better dictionary.
2. If 0.93 stays mandatory, the path is a transformer/LLM-distilled segmenter trained on
   dev + large silver, evaluated on the same frozen test; runtime integration would need
   a new candidate provider.
3. Keep test frozen; all tuning above was on dev only.