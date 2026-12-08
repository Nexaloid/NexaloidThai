# NexaloidThai

**คลังภาษไทย** ของตระกูลตัวตัดคำ Nexaloid ความสามารถทั่วไปอยู่ใน `Nexaloid`
(แกนตัดคำ, C ABI, binding ภาษา) และ `NexaloidData` (เครื่องมือโรงงานข้อมูลทั่วไป)
คลังนี้เก็บเฉพาะส่วนที่เป็นของภาษาไทย: แหล่งที่มาของคลังข้อความ, ข้อความที่ทำความสะอาด
แล้ว, gold ที่ตรึงไว้, รายการคำ, แพ็กภาษา และด่านตรวจก่อนปล่อย

ทิศทางการพึ่งพาเป็นทางเดียว: คลังนี้พึ่งคลังทั่วไป แต่คลังทั่วไปไม่พึ่งคลังนี้

[English](README.md) · [中文](README.zh-CN.md) · **ไทย**

## สถานะ

- **คลังข้อความ**: วิกิพีเดียภาษาไทย (325 ล้านอักขระไทย) + วิกิซอร์ซ (17.6 ล้าน) +
  Tatoeba + UD_Thai-PUD + รายการคำและความถี่ CC0 จาก PyThaiNLP รวมเป็น
  **343 ล้านอักขระไทยที่เผยแพร่ได้** ทุกแหล่งมีสัญญาอนุญาตและ sha256 อยู่ใน
  `data/languages/th/sources.json`
- **gold**: 1,000 ประโยคที่ตัดคำด้วยมือจาก UD_Thai-PUD แบ่ง dev 200 / test 800 ตรึงไว้ใน
  `data/languages/th/gold/` และปักหมุดแฮชไว้ใน manifest ของรุ่น
- **แพ็กภาษา**: `releases/pack-th` (v1.0.0, 156,996 คำ สร้างด้วย `tools/build_pack.py`)
- **คุณภาพ**: dev **F1 0.983**, test **F1 0.848** ผ่านทั้งด่าน **L1 และ L2** บนชุด
  เดียวกัน เส้นฐานภายนอกคือ attacut 0.846 และ PyThaiNLP newmm 0.680 เกณฑ์ L2 ถูก
  ปรับให้อิงเส้นฐานภายนอก (0.848) พร้อมเพดานการรวมคำ 3 % วิธีและการทดลองที่ถูกปฏิเสธอยู่ใน
  `docs/decisions.md`

## โครงสร้าง

```text
data/languages/th/
  sources.json        แหล่งที่มา, สัญญาอนุญาต, verdict, sha256, จำนวนไบต์, บทบาท
  raw/                ไฟล์ดาวน์โหลดดิบ (gitignore)
  clean/              ข้อความที่ทำความสะอาดแล้วและรายการคำ (gitignore)
  gold/               dev.jsonl / test.jsonl (ตรึงไว้, เข้า git)
  derived/            รายการคำและอินพุตสำหรับสร้างแพ็ก
releases/pack-th/     ไฟล์แพ็กและ manifest ของรุ่น (ไบนารี gitignore)
tools/                เครื่องมือเฉพาะภาษาไทย (ตัวห่อบาง ๆ ของเครื่องมือทั่วไป)
manifests/            เวอร์ชันของ dependency และเมทริกซ์การปล่อย
docs/                 บันทึกการตัดสินใจและสถานะ
```

## การพึ่งพา

| dependency | ใช้ทำอะไร | ตำแหน่งเริ่มต้น | ตัวแปรแทนที่ |
|---|---|---|---|
| `Nexaloid` | แกน, Python binding, ตัวสร้างแพ็ก, ด่านคุณภาพ | `../Nexaloid` | `NEXALOID_CORE_DIR` |
| `NexaloidData` | เครื่องมือดาวน์โหลด / ทำความสะอาด / รายการคำ / gold | `../NexaloidData` | `NEXALOID_DATA_DIR` |

`tools/_paths.py` หาตำแหน่งทั้งสองและตั้ง `NEXALOID_LANG_DATA_ROOT` ให้ชี้ไปที่
`data/languages` ของคลังนี้ เครื่องมือทั่วไปจึงไม่ต้องรู้ชื่อคลัง

## สร้างและตรวจสอบ

```powershell
cd NexaloidThai

# 1. ดาวน์โหลด (ตั้ง NEXALOID_PROXY เมื่อต้องใช้พร็อกซี)
$env:NEXALOID_PROXY = "http://127.0.0.1:7890"
python tools/fetch_corpus.py --tag th --source all

# 2. ทำความสะอาดและสร้าง gold ใหม่
python tools/extract_corpus.py --tag th --source all
python tools/convert_gold.py --tag th

# 3. รายการคำและแพ็กภาษา
python tools/build_pack.py --version 1.0.0

# 4. ด่านก่อนปล่อย (L1 ต้องผ่าน; L2 คือเกณฑ์เส้นฐานภายนอก)
python tools/check_release.py --l1
python tools/check_release.py --l2
```

## การวัดเทียบ

`NexaloidBench` ให้คะแนนแพ็กนี้เทียบกับ PyThaiNLP `newmm` / `longest`, attacut และ
เส้นฐานแบบกฎ บน gold ที่ตรึงไว้ชุดเดียวกัน:

| ตัวตัดคำ | ประเภท | F1 | อักขระ/วินาที |
|---|---|---|---|
| `nexaloid+pack` (แพ็กนี้) | พจนานุกรม | **0.8480** | 542,761 |
| `attacut` | โครงข่ายประสาท | 0.8465 | 9,903 |
| `pythainlp-newmm` | พจนานุกรม | 0.6798 | 506,487 |
| `pythainlp-longest` | พจนานุกรม | 0.6639 | 93,352 |
| `uax29` | กฎ | 0.0532 | 100,244 |

## สัญญาอนุญาต

โค้ดเป็น Apache-2.0 คลังข้อความและรายการคำเผยแพร่ตามสัญญาของแต่ละแหล่ง บันทึกทีละรายการ
ใน `sources.json` และ `NOTICE.md`: Wikimedia CC BY-SA 4.0, Tatoeba CC BY 2.0 FR,
UD_Thai-PUD CC BY-SA 3.0, รายการของ PyThaiNLP CC0-1.0 แหล่งที่ใช้เพียงประเมิน
(TED2020, OpenSubtitles) ไม่เข้าไปในรายการคำหรือชุดทดสอบที่เผยแพร่
