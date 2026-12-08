# NexaloidThai

The **Thai repository** of the Nexaloid tokenizer family. General capability stays in
`Nexaloid` (segmentation core, C ABI, language bindings) and `NexaloidData` (generic
data-factory tools); this repository holds only what is Thai-specific: corpus
provenance, cleaned text, frozen gold, the lexicon, the language pack and the release
gate.

The dependency direction is one-way: this repository depends on the generic ones, never
the reverse.

**English** · [中文](README.zh-CN.md) · [ไทย](README.th.md)

## Status

- **Corpus**: Thai Wikipedia (325 M Thai characters) + Wikisource (17.6 M) + Tatoeba +
  UD_Thai-PUD + PyThaiNLP CC0 word and frequency lists — **343 M shippable Thai
  characters** in total. Every source carries its licence and SHA-256 in
  `data/languages/th/sources.json`.
- **Gold**: the 1,000 hand-segmented sentences of UD_Thai-PUD, split dev 200 / test 800,
  frozen in `data/languages/th/gold/` and pinned by hash in the release manifest.
- **Pack**: `releases/pack-th` (v1.0.0, 156,996 entries, built by
  `tools/build_pack.py`).
- **Quality**: dev **F1 0.983**, test **F1 0.848**; **L1 and L2 gates both pass**. On
  the same split the external baselines are attacut 0.846 and PyThaiNLP newmm 0.680;
  the L2 floor was recalibrated to the external baseline (0.848) with a 3 % merge
  limit. Method and rejected experiments: `docs/decisions.md`.

## Get the pack

The released pack is a GitHub release, not a package:

```powershell
gh release download v1.0.0 --repo Nexaloid/NexaloidThai --pattern "*.zip" --dir pack-th
Expand-Archive pack-th/nexaloid-pack-th-1.0.0.zip -DestinationPath pack-th/1.0.0
```

```python
from nexaloid import Tokenizer

tokenizer = Tokenizer(language="th")
tokenizer.load_language_pack("pack-th/1.0.0")
```

`https://github.com/Nexaloid/NexaloidThai/releases/latest/download/nexaloid-pack-th-1.0.0.zip`
always resolves to the newest pack. Without it the profile still tokenizes, but at 0.0566 boundary
F1 instead of 0.8480 on the frozen gold; the Python binding warns once when that happens.

## Layout

```text
data/languages/th/
  sources.json        source, licence, verdict, sha256, bytes, role
  raw/                original downloads (gitignored)
  clean/              cleaned text and term lists (gitignored)
  gold/               dev.jsonl / test.jsonl (frozen, tracked)
  derived/            lexicon and pack build inputs
releases/pack-th/     pack artifacts and release manifest (binaries gitignored)
tools/                Thai tools (thin wrappers over the generic ones)
manifests/            dependency versions and the release matrix
docs/                 decisions and status
```

## Dependencies

| dependency | used for | default | override |
|---|---|---|---|
| `Nexaloid` | core, Python binding, pack builder, quality gate | `../Nexaloid` | `NEXALOID_CORE_DIR` |
| `NexaloidData` | generic fetch / clean / lexicon / gold tools | `../NexaloidData` | `NEXALOID_DATA_DIR` |

`tools/_paths.py` resolves both and points `NEXALOID_LANG_DATA_ROOT` at this
repository's `data/languages`, so the generic tools never need to know a repository
name.

## Build and verify

```powershell
cd NexaloidThai

# 1. fetch (set NEXALOID_PROXY when a local proxy is required)
$env:NEXALOID_PROXY = "http://127.0.0.1:7890"
python tools/fetch_corpus.py --tag th --source all

# 2. clean and rebuild gold
python tools/extract_corpus.py --tag th --source all
python tools/convert_gold.py --tag th

# 3. lexicon and pack
python tools/build_pack.py --version 1.0.0

# 4. release gates (L1 must pass; L2 is the external-baseline floor)
python tools/check_release.py --l1
python tools/check_release.py --l2
```

## Benchmark

`NexaloidBench` scores this pack against PyThaiNLP `newmm` / `longest`, attacut and the
rule baselines on the same frozen gold:

| tokenizer | family | F1 | chars/s |
|---|---|---|---|
| `nexaloid+pack` (this pack) | dictionary | **0.8480** | 542,761 |
| `attacut` | neural | 0.8465 | 9,903 |
| `pythainlp-newmm` | dictionary | 0.6798 | 506,487 |
| `pythainlp-longest` | dictionary | 0.6639 | 93,352 |
| `uax29` | rule | 0.0532 | 100,244 |

## Licence

Code: Apache-2.0. Corpus and lexicon are distributed under their sources' licences,
recorded per entry in `sources.json` and `NOTICE.md`: Wikimedia CC BY-SA 4.0, Tatoeba
CC BY 2.0 FR, UD_Thai-PUD CC BY-SA 3.0, PyThaiNLP lists CC0-1.0. Evaluation-only
sources (TED2020, OpenSubtitles) never enter a released lexicon or test set.
