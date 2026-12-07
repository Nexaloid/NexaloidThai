# NOTICE

`NexaloidThai` code is Apache-2.0. The corpus and the derived lexicon are distributed
under the licenses of their sources. Every source, its license and its SHA-256 are
recorded in `data/languages/th/sources.json`.

## Shipped into the lexicon

| Source | License | Obligation |
|---|---|---|
| Thai Wikipedia (`wikipedia-th`) | CC BY-SA 4.0 | attribution + share-alike |
| Thai Wikisource (`wikisource-th`) | CC BY-SA 4.0 | attribution + share-alike |
| Tatoeba (`tatoeba-th`, `tatoeba-thai-full`) | CC BY 2.0 FR | attribution |
| UD_Thai-PUD (`ud-thai-pud`) | CC BY-SA 3.0 | attribution + share-alike |
| PyThaiNLP words/frequencies/dictionary | CC0-1.0 (words, TNC/TTC, OSCAR) / CC BY-SA 4.0 (Wiktionary-derived dictionary) | attribution for the dictionary |
| `words_th.txt`, `tnc_freq.txt`, `ttc_freq.txt`, `oscar_word_freq.csv` | CC0-1.0 | none |

A language pack built from this lexicon must carry the attribution and share-alike
notice above.

## Evaluation only — never in a shipped lexicon or released test set

| Source | License | Reason |
|---|---|---|
| `ted2020-th` | CC BY-NC-ND 4.0 | non-commercial, no derivatives |
| `opensubtitles-th` | unknown at OPUS | no verified redistribution license |
| `cc-aligned-th` | unknown | per-document licenses not carried by OPUS |
| `lst20` | non-commercial, no redistribution | terms forbid redistribution |

## Tooling used to build the lexicon (not redistributed)

`attacut` (MIT) segmented 2 M characters of the Wikipedia corpus offline. Its output is
used only as evidence for missing or under-scored compounds; the model itself is not
shipped, and every added entry is a Wikipedia phrase (CC BY-SA 4.0).

## Unused / rejected for the lexicon

`pythainlp-oscar-freq` (CC0) was downloaded and measured: adding its 17.8k
high-frequency tokens to the lexicon dropped dev F1 from 0.751 to 0.602 and pushed the
merge ratio over the gate, because ICU tokenisation splits Thai differently from the
gold treebank. It stays as a frequency reference only.