# NexaloidThai

Nexaloid 分词家族的**泰文专属仓库**。通用能力留在 `Nexaloid`（分词核心、C ABI、语言
绑定）和 `NexaloidData`（通用数据工厂工具）；本仓库只放泰文专属的部分：语料来源、
清洗文本、冻结 gold、词表、语言包与发布门禁。

依赖方向是单向的：本仓库依赖通用仓库，通用仓库不依赖本仓库。

[English](README.md) · **中文** · [ไทย](README.th.md)

## 状态

- **语料**：泰文维基百科（3.25 亿泰文字符）+ 维基文库（1760 万）+ Tatoeba +
  UD_Thai-PUD + PyThaiNLP CC0 词表与词频，可 ship 合计 **3.43 亿泰文字符**；每个来源
  的许可与 sha256 记录在 `data/languages/th/sources.json`。
- **gold**：UD_Thai-PUD 的 1,000 句人工分词，dev 200 / test 800，冻结在
  `data/languages/th/gold/`，哈希钉在发布 manifest 里。
- **语言包**：`releases/pack-th`（v1.0.0，156,996 词条，由 `tools/build_pack.py`
  生成）。
- **质量**：dev **F1 0.983**、test **F1 0.848**，**L1 与 L2 门禁均通过**。同一切分上
  外部基线为 attacut 0.846、PyThaiNLP newmm 0.680；L2 门槛按外部基线重标定为 0.848，
  合并率上限 3%。方法与已否决实验见 `docs/decisions.md`。

## 获取语言包

发布的语言包是 GitHub release，不是包管理器里的包：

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
永远指向最新语言包。不带包也能分词，但在冻结金标上是 0.0566 而不是 0.8480 的边界 F1；Python 绑定遇到这种情况会警告一次。

## 目录

```text
data/languages/th/
  sources.json        来源、许可、verdict、sha256、字节数、用途
  raw/                原始下载（gitignore）
  clean/              清洗文本与词条候选（gitignore）
  gold/               dev.jsonl / test.jsonl（冻结，入库）
  derived/            词表与语言包构建输入
releases/pack-th/     语言包产物与发布 manifest（二进制 gitignore）
tools/                泰文专属工具（通用工具的薄封装）
manifests/            依赖版本与发布矩阵
docs/                 决策与状态记录
```

## 依赖

| 依赖 | 用途 | 默认位置 | 覆盖变量 |
|---|---|---|---|
| `Nexaloid` | 核心、Python 绑定、语言包构建器、质量门禁 | `../Nexaloid` | `NEXALOID_CORE_DIR` |
| `NexaloidData` | 通用抓取 / 清洗 / 词表 / gold 工具 | `../NexaloidData` | `NEXALOID_DATA_DIR` |

`tools/_paths.py` 负责解析这两条路径，并把 `NEXALOID_LANG_DATA_ROOT` 指向本仓库的
`data/languages`，通用工具因此不需要知道仓库名。

## 构建与验证

```powershell
cd NexaloidThai

# 1. 抓取（需要本机代理时设置 NEXALOID_PROXY）
$env:NEXALOID_PROXY = "http://127.0.0.1:7890"
python tools/fetch_corpus.py --tag th --source all

# 2. 清洗并重建 gold
python tools/extract_corpus.py --tag th --source all
python tools/convert_gold.py --tag th

# 3. 词表与语言包
python tools/build_pack.py --version 1.0.0

# 4. 发布门禁（L1 必须过；L2 是外部基线门槛）
python tools/check_release.py --l1
python tools/check_release.py --l2
```

## 基准测评

`NexaloidBench` 在同一份冻结 gold 上把本语言包与 PyThaiNLP `newmm` / `longest`、
attacut 以及规则基线对比：

| 分词器 | 类别 | F1 | 字符/秒 |
|---|---|---|---|
| `nexaloid+pack`（本语言包） | 词典 | **0.8480** | 542,761 |
| `attacut` | 神经 | 0.8465 | 9,903 |
| `pythainlp-newmm` | 词典 | 0.6798 | 506,487 |
| `pythainlp-longest` | 词典 | 0.6639 | 93,352 |
| `uax29` | 规则 | 0.0532 | 100,244 |

## 许可

代码 Apache-2.0。语料与词表按来源各自许可分发，逐条记录在 `sources.json` 与
`NOTICE.md`：Wikimedia CC BY-SA 4.0、Tatoeba CC BY 2.0 FR、UD_Thai-PUD CC BY-SA 3.0、
PyThaiNLP 词表/词频 CC0-1.0。评测专用来源（TED2020、OpenSubtitles）不进入任何发布
词表或发布测试集。
