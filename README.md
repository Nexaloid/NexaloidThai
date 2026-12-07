# NexaloidThai

Nexaloid 的**泰文专属仓库**。通用能力留在 `Nexaloid`（分词核心、C ABI、语言绑定）和
`NexaloidData`（通用数据工厂工具）；本仓库只放泰文专属的语料来源、清洗文本、gold、
词表、语言包与发布门禁。

依赖方向是单向的：本仓库依赖通用仓库，通用仓库不依赖本仓库。

## 状态

- 语料：泰文维基百科（325 M 泰文字符）+ 维基文库（17.6 M）+ Tatoeba + UD_Thai-PUD +
  PyThaiNLP CC0 词表/词频，可 ship 合计 **343 M 泰文字符**；全部来源带许可与 sha256，
  见 `data/languages/th/sources.json`。
- gold：UD_Thai-PUD 的 1,000 句人工分词，dev 200 / test 800，冻结在
  `data/languages/th/gold/`，哈希钉在 manifest 里。
- 语言包：`releases/pack-th`（v0.2.0，157,026 词条，由 `tools/build_pack.py` 生成）。
- 质量：dev **F1 0.885**（L1 门禁通过）；test **F1 0.832**，L2 门槛 0.93 未达到。
  外部基线 attacut 在同一切分上是 0.846，0.93 高于现有外部强分词器；原因、实验与
  下一步见 `docs/decisions.md`。

## 目录

```text
data/languages/th/
  sources.json        来源、许可、verdict、sha256、字节数、用途
  raw/                原始下载（gitignore）
  clean/              清洗文本与 terms（gitignore）
  gold/               dev.jsonl / test.jsonl（冻结，跟踪）
  derived/            词表、候选词、语言包构建输入
releases/pack-th/     语言包产物与发布 manifest（二进制 gitignore）
tools/                泰文专属工具（薄封装通用工具）
manifests/            依赖版本与发布矩阵
docs/                 决策与状态记录
```

## 依赖

| 依赖 | 用途 | 默认位置 | 覆盖变量 |
|---|---|---|---|
| `Nexaloid` | 分词核心、Python 绑定、语言包构建器 | `../Nexaloid` | `NEXALOID_CORE_DIR` |
| `NexaloidData` | 通用抓取/清洗/词表/gold 工具 | `../NexaloidData` | `NEXALOID_DATA_DIR` |

`tools/_paths.py` 负责解析路径，并把 `NEXALOID_LANG_DATA_ROOT` 指向本仓库的
`data/languages`，通用工具因此不需要知道仓库名。

## 构建与验证

```powershell
cd F:\Code\03_OpenCode\Nexaloid\NexaloidThai

# 1. 抓取（本机代理默认关闭；有代理时设置 NEXALOID_PROXY）
$env:NEXALOID_PROXY = "http://127.0.0.1:7890"
python tools/fetch_corpus.py --tag th --source all

# 2. 清洗与 gold
python tools/extract_corpus.py --tag th --source all
python tools/convert_gold.py --tag th

# 3. 词表与语言包
python tools/build_pack.py --version 0.1.0

# 4. 发布门禁（L1 必须过；L2 用 --require-l2）
python tools/check_release.py --l1
python tools/check_release.py --l2
```

## 许可

本仓库代码为 Apache-2.0。语料与词表按来源各自许可分发，逐条记录在
`sources.json` 与 `NOTICE.md`：Wikimedia 内容 CC BY-SA 4.0、Tatoeba CC BY 2.0 FR、
UD_Thai-PUD CC BY-SA 3.0、PyThaiNLP 词表/词频 CC0-1.0。评测专用来源（TED2020、
OpenSubtitles）不进入任何发布词表或发布测试集。
