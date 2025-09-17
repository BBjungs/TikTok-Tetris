# TikTok Tetris — Thai + Emoji + Stereo Sound + TikTok Controls

เกมเททริสด้วย Python + Pygame ที่เชื่อมต่อ TikTok Live แบบเรียลไทม์ รองรับข้อความภาษาไทย + อีโมจิ (สองฟอนต์), เสียงสเตอริโอ, และตัวจัดการอีเวนต์ของ TikTok ที่ทนทาน (รองรับฟิลด์ชื่อแตกต่างกัน)

> ไฟล์หลัก: `tiktok_tetris_sound.py`

---

## คุณสมบัติเด่น

* ✅ ฟอนต์ไทย + ฟอนต์อีโมจิ แยกกัน เรนเดอร์แบบผสม (ไม่เป็นสี่เหลี่ยม)
* ✅ เสียง **สเตอริโอ** (tone generator ด้วย NumPy + `pygame.sndarray`)
* ✅ เชื่อม TikTok Live ด้วย `TikTokLive` และแฮนด์เลอร์ที่ทนต่อความแตกต่างของฟิลด์
* ✅ ระบบคิวคำสั่ง thread-safe (TikTok → เกม) ป้องกันสแปมด้วย `maxsize`
* ✅ กติกาเริ่มต้น: ❤️ like สะสมครบ 10 = **ลง 1 ช่อง**, คอมเมนต์ “ซ้าย/ขวา/หมุน”, 🌹 1 ดอก = **หมุน**
* ✅ ปรับขนาดหน้าต่างเกมให้ตรงหน้าจอ live (เช่น 720×1280)
* ✅ ปิดการตกอัตโนมัติได้ (เล่นแบบ manual ตามอีเวนต์)

---

## ความต้องการระบบ (Requirements)

* Python 3.9–3.12 (แนะนำ 3.11/3.12)
* Windows 10/11, macOS, หรือ Linux
* อินเทอร์เน็ตสำหรับเชื่อมต่อ TikTok Live
* ฟอนต์ที่มี **ไทย** (เช่น `Tahoma`, `TH Sarabun New`, `Noto Sans Thai`) และฟอนต์ **อีโมจิ** (Windows: `Segoe UI Emoji`, macOS: `Apple Color Emoji`, Linux: `Noto Color Emoji`)

### Python Packages

```bash
pip install pygame numpy TikTokLive
```

> ถ้าใช้หลายโปรเจกต์ แนะนำสร้าง virtualenv ก่อน

```bash
# สร้างและเปิดใช้งาน venv (Windows)
python -m venv .venv
.\.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate

# ติดตั้งไลบรารี
pip install -U pip
pip install pygame numpy TikTokLive
```

> **หมายเหตุ**: `pygame` สำหรับ Windows มักมี wheel พร้อมใช้งานแล้ว ถ้าเจอ error เรื่อง build tools ให้ลองอัปเดต pip หรือติดตั้งจาก wheel เวอร์ชันที่รองรับ Python ของคุณ

---

## การติดตั้งฟอนต์ (แก้ปัญหาอีโมจิเป็นสี่เหลี่ยม)

* **Windows 10/11**: มี `Segoe UI Emoji` อยู่แล้ว และมี `Tahoma/Segoe UI` สำหรับไทย สามารถใช้ได้ทันที
* **macOS**: มี `Apple Color Emoji` ติดเครื่องอยู่ และมีฟอนต์ไทยชุด `Thonburi`/`Helvetica Neue` แต่โค้ดนี้พยายามเลือกจากรายการ: `Tahoma`, `TH Sarabun New`, `Noto Sans Thai`, `Angsana New`, `Segoe UI`
* **Linux (Ubuntu/Debian)**: ติดตั้งฟอนต์เพิ่ม:

  ```bash
  sudo apt update
  sudo apt install fonts-noto-color-emoji fonts-noto fonts-noto-cjk fonts-thai-tlwg
  ```

  จากนั้นรีสตาร์ทหรือ logout/login ใหม่เพื่อให้ระบบเห็นฟอนต์

---

## การตั้งค่า (CONFIG)

เปิดไฟล์ `tiktok_tetris_sound.py` และแก้ไขค่าต่อไปนี้ตามต้องการ:

```python
TIKTOK_USERNAME = "ชื่อ tiktok"  # เช่น "yourname" หรือ "@yourname"
WINDOW_W, WINDOW_H = 300, 600
CELL_SIZE = 20
FPS = 60
BASE_FALL_SPEED = 0.5
AUTO_FALL = False  # ปิดตกอัตโนมัติ (เล่นแบบ manual ตามกติกา)
```

### โหมดหน้าจอ Live แนวตั้ง (แนะนำสำหรับสตรีม)

```python
# WINDOW_W, WINDOW_H = 720, 1280
# CELL_SIZE = 40
```

> เมื่อเปิดใช้ ให้คอมเมนต์บรรทัด 300×600 ออก และปลดคอมเมนต์บรรทัด 720×1280 เพื่อให้กราฟิกคมชัดบนสตรีมแนวตั้ง

### ฟอนต์ไทย + อีโมจิ

* ระบบจะลองเลือกจากรายการฟอนต์ที่กำหนดในฟังก์ชัน `make_fonts()`
* ถ้าไม่มีฟอนต์ตามชื่อ ระบบจะ fallback ไปยังฟอนต์ดีฟอลต์ของ Pygame

---

## วิธีรัน

```bash
python tiktok_tetris_sound.py
```

หรือ (ถ้าใช้ venv):

```bash
# Windows
.\.venv\Scripts\activate
python tiktok_tetris_sound.py

# macOS / Linux
source .venv/bin/activate
python3 tiktok_tetris_sound.py
```

> **Windows Firewall** อาจถามสิทธิ์การเชื่อมต่ออินเทอร์เน็ต ให้กดยอมรับ (Allow access) เพื่อให้เชื่อม TikTok ได้

---

## การควบคุม (Controls)

### คีย์บอร์ด (สำหรับทดสอบ/สตรีมเดี่ยว)

* ◀️ `Left` : เลื่อนซ้าย
* ▶️ `Right`: เลื่อนขวา
* 🔽 `Down` : ลง 1 ช่อง (ถ้าชนพื้นจะทำการล็อกและสุ่มชิ้นใหม่)
* 🔼 `Up`   : หมุนชิ้น (Rotate)

### TikTok Live (โหมดอินเทอร์แอกทีฟ)

* ❤️ **Like สะสมครบ 10** ⇒ สั่ง **DOWN** 1 ครั้ง (รองรับฟิลด์ `like_count`/`likeCount`/`count`)
* 💬 **คอมเมนต์** ที่มีคำว่า `ซ้าย` ⇒ **LEFT**
* 💬 **คอมเมนต์** ที่มีคำว่า `ขวา` ⇒ **RIGHT**
* 💬 **คอมเมนต์** ที่มีคำว่า `หมุน` หรือ `rotate` ⇒ **ROTATE**
* 🌹 **กุหลาบ 1 ดอก (repeat\_end = True, repeat\_count = 1)** ⇒ **ROTATE** (กันสแปมโดยเช็ค repeat)

> โค้ดรองรับความแตกต่างของฟิลด์ในอีเวนต์โดยใช้ `getattr(...)` หลายชื่อ เพื่อให้ทนต่อการเปลี่ยนแปลงของไลบรารี

---

## สถาปัตยกรรมย่อ (Flow)

```text
[TikTokLiveClient] --(events)--> [Handlers: Like/Comment/Gift]
         |                                    |
         | put(cmd)                           | enqueue("LEFT/RIGHT/DOWN/ROTATE")
         v                                    v
                   [queue.Queue cmd_q (maxsize=400)]
                                   |
                                   v
                          [Game Loop / Pygame]
                    - ดึงคำสั่งจากคิว (สูงสุด 20 ต่อเฟรม)
                    - ตรวจสอบชน/ขอบเขต
                    - อัปเดตบอร์ด/คะแนน
                    - เล่นเสียงสเตอริโอ
                    - เรนเดอร์กริด/ชิ้น/ HUD ไทย+อีโมจิ
```

---

## องค์ประกอบในโค้ด (สำคัญ)

* `make_fonts()`, `pick_font(...)`: จัดการเลือกฟอนต์ไทย+อีโมจิแยกกัน เพื่อนำมาเรนเดอร์แบบผสม
* `blit_mixed_text(...)`: วาดสตริงที่มีทั้งไทยและอีโมจิ โดยแตกสตริงตามชุด `EMOJI_CHARS` แล้วเรนเดอร์ด้วยฟอนต์คนละตัว
* `make_tone(...)`: สร้างเสียง **สเตอริโอ** จาก sine wave โดยใช้ `numpy` แล้วแปลงเป็น `pygame.sndarray.Sound`
* `run_tiktok()`: รัน `TikTokLiveClient` ใน **thread** แยก, ผูกอีเวนต์ `ConnectEvent/LikeEvent/CommentEvent/GiftEvent` แล้วส่งคำสั่งเข้า `cmd_q`
* ระบบเกม (Tetris core):

  * `Piece` (dataclass), `rotate_shape`, `valid`, `place`, `clear_rows`
  * `lock_and_new(...)`: ล็อกชิ้น, เช็คเคลียร์แถว, เพิ่มคะแนน, สุ่มชิ้นใหม่, ตรวจ `game_over`
  * คะแนน: เคลียร์ 1–4 แถว = `[0,100,300,500,800][cleared]`
* ตัวเลือก `AUTO_FALL`: ถ้า `True` จะตกอัตโนมัติทุก `BASE_FALL_SPEED` วินาที ถ้า `False` จะตกเฉพาะเมื่อมีคำสั่ง (like 10 ครั้ง หรือกดคีย์/คอมเมนต์/กิฟต์)

---

## การปรับแต่ง (Tweaks)

* **เพิ่มอีโมจิที่รองรับ**: เพิ่มตัวอักษรลงใน `EMOJI_CHARS = {"❤️", "🌹"}` (รองรับเป็นตัว ๆ)
* **ปรับความไวการตก**: แก้ `BASE_FALL_SPEED`
* **จำกัดปริมาณคำสั่งต่อเฟรม**: เปลี่ยนค่า `cmds_this_frame = 20`
* **ขนาดกริด/บล็อก**: ปรับ `CELL_SIZE`, `WINDOW_W`, `WINDOW_H`
* **เสียง**: ปรับความถี่/เวลา/ความดังใน `SND = { ... }`

---

## เคล็ดลับสำหรับ Live

* ตั้งค่าหน้าต่างเป็น `720×1280` และเพิ่ม `CELL_SIZE` ให้เหมาะกับความคมชัด
* ใช้ OBS จับหน้าต่างเกมแล้วจัดวางใน Canvas แนวตั้ง 9:16
* ปิดการนอนหลับจอ / สกรีนเซฟเวอร์ เพื่อไม่ให้เกมหยุด

---

## การแก้ปัญหา (Troubleshooting)

### 1) อีโมจิแสดงเป็นสี่เหลี่ยม/ช่องว่าง

* ติดตั้งฟอนต์อีโมจิตามระบบด้านบน แล้วรีสตาร์ทเครื่อง/เซสชัน
* ตรวจว่า `EMOJI_CHARS` มีอีโมจิที่ต้องการหรือไม่ (เรนเดอร์เฉพาะตัวที่อยู่ในชุด)

### 2) เสียงแตก/กระตุก

* ลด `vol` หรือเพิ่ม `ms` ใน `make_tone(...)`
* ลองเพิ่ม buffer ของมิกเซอร์: `pygame.mixer.pre_init(22050, -16, 2, 1024)`

### 3) ต่อ TikTok ไม่ได้ / หลุดบ่อย

* ตรวจอินเทอร์เน็ต และเวลาระบบให้ตรง (NTP)
* หลีกเลี่ยง VPN/Proxy ที่บล็อกเว็บโซเชียล
* อัปเดต `TikTokLive` เป็นเวอร์ชันล่าสุด: `pip install -U TikTokLive`

### 4) หน้าต่างเล็ก/ใหญ่เกินบนสตรีม

* ปรับ `WINDOW_W/HEIGHT`, `CELL_SIZE` ให้สมดุลกับ Canvas ของ OBS

### 5) คอมเมนต์ไทยไม่ทำงาน

* เงื่อนไขใช้ `.lower()` + เช็คคำว่า `"ซ้าย"`, `"ขวา"`, `"หมุน"` — ตรวจสะกด/วรรณยุกต์ให้ตรง

---

## โครงสร้างโปรเจกต์ (แนะนำ)

```
project/
├─ tiktok_tetris_sound.py
├─ README.md   # ไฟล์นี้
├─ requirements.txt  # ออปชัน
└─ .venv/ (ถ้ามี)
```

### ตัวอย่าง `requirements.txt`

```
pygame>=2.5.0
numpy>=1.24
TikTokLive>=6.0.0
```

---

## ใบอนุญาต (License)

โปรเจกต์ตัวอย่างเพื่อการศึกษา/สตรีมส่วนตัว คุณสามารถนำไปดัดแปลงได้ตามต้องการ โปรดตรวจสอบไลบรารีบุคคลที่สามตามสัญญาอนุญาตของแต่ละแพ็กเกจ

---

## เครดิต

ผู้พัฒนา/ผู้ปรับแต่ง: คุณบี (รักษ์ศักดิ์ อาจวิชัย) + ChatGPT
