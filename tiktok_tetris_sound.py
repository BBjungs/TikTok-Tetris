# tiktok_tetris_sound.py — Thai + Emoji fonts, stereo sound, robust TikTok handlers, manual drop
import pygame, random, sys, time, threading, queue, traceback, re
from dataclasses import dataclass

# ==== Sound ====
import numpy as np
import pygame.sndarray as sndarray

# ==== TikTokLive ====
from TikTokLive import TikTokLiveClient
from TikTokLive.events import ConnectEvent, CommentEvent, LikeEvent, GiftEvent

# ========= CONFIG =========
TIKTOK_USERNAME = "jinny279403"   # เช่น "yourname" หรือ "@yourname"
WINDOW_W, WINDOW_H = 300, 600
CELL_SIZE = 20

# WINDOW_W, WINDOW_H = 720, 1280
# CELL_SIZE = 40  # ปรับขนาดบล็อกให้สมดุล
COLS, ROWS = WINDOW_W // CELL_SIZE, WINDOW_H // CELL_SIZE
FPS = 60
BASE_FALL_SPEED = 0.5
AUTO_FALL = False   # ปิดตกอัตโนมัติ (ลงเฉพาะตามกติกา)
# =========================

# คิวคำสั่งจาก TikTok → เกม
cmd_q: "queue.Queue[str]" = queue.Queue(maxsize=400)
def enqueue(cmd: str):
    if not cmd_q.full():
        cmd_q.put(cmd)

# ---------- เลือกฟอนต์ ----------
def pick_font(name_list, size=16, bold=False):
    for name in name_list:
        try:
            f = pygame.font.SysFont(name, size, bold=bold)
            # ลองเรนเดอร์อะไรสั้น ๆ กันพัง
            _ = f.render("Aa", True, (255,255,255))
            return f
        except Exception:
            continue
    return pygame.font.SysFont(None, size, bold=bold)

# ---------- ฟอนต์ไทย + ฟอนต์อีโมจิ แยกกัน ----------
def make_fonts():
    # ฟอนต์ไทย
    thai_candidates = ["Tahoma", "TH Sarabun New", "Noto Sans Thai", "Angsana New", "Segoe UI"]
    font_th = pick_font(thai_candidates, 16)
    font_big = pick_font(thai_candidates, 32, bold=True)
    font_small = pick_font(thai_candidates, 16)

    # ฟอนต์อีโมจิ (pygame แสดงเป็นขาวดำ แต่ไม่เป็นสี่เหลี่ยม)
    emoji_candidates = ["Segoe UI Emoji", "Noto Color Emoji", "Apple Color Emoji", "Segoe UI Symbol"]
    font_emoji = pick_font(emoji_candidates, 16)

    return font_th, font_emoji, font_big, font_small

# ---------- วาดข้อความผสมไทย + อีโมจิ ----------
EMOJI_CHARS = {"❤️", "🌹"}  # เพิ่มได้ตามต้องการ
EMOJI_SPLIT_RE = re.compile("(" + "|".join(map(re.escape, EMOJI_CHARS)) + ")")

def blit_mixed_text(screen, base_font, emoji_font, text, color, x, y):
    cursor_x = x
    parts = [p for p in EMOJI_SPLIT_RE.split(text) if p != ""]
    for part in parts:
        if part in EMOJI_CHARS:
            surf = emoji_font.render(part, True, color)
        else:
            surf = base_font.render(part, True, color)
        screen.blit(surf, (cursor_x, y))
        cursor_x += surf.get_width()

# ---------- ฟังก์ชันสร้างเสียง (สเตอริโอ) ----------
def make_tone(freq=440, ms=120, vol=0.5, sr=22050):
    n = int(sr * ms / 1000)
    t = np.arange(n) / sr
    wave = (vol * 32767 * np.sin(2 * np.pi * freq * t)).astype(np.int16)  # (n,)
    stereo = np.column_stack([wave, wave])  # (n,2)
    return sndarray.make_sound(stereo)

SND = {}

# ---------- TikTok listener ----------
def run_tiktok():
    client = TikTokLiveClient(unique_id=TIKTOK_USERNAME)
    like_counter = {"count": 0}

    @client.on(ConnectEvent)
    async def on_connect(_):
        print(f"[TikTok] Connected to {TIKTOK_USERNAME}")

    # ❤️ Like สะสมครบ 10 = DOWN  (รองรับ like_count / likeCount / count)
    @client.on(LikeEvent)
    async def on_like(ev: LikeEvent):
        n = (getattr(ev, "like_count", None)
             or getattr(ev, "likeCount", None)
             or getattr(ev, "count", None)
             or 1)
        try: n = int(n)
        except Exception: n = 1
        like_counter["count"] += n
        if like_counter["count"] >= 10:
            like_counter["count"] = 0
            enqueue("DOWN")

    # 💬 คอมเมนต์: ซ้าย/ขวา/หมุน
    @client.on(CommentEvent)
    async def on_comment(ev: CommentEvent):
        txt = (ev.comment or "").strip().lower()
        if "ซ้าย" in txt:
            enqueue("LEFT")
        elif "ขวา" in txt:
            enqueue("RIGHT")
        elif ("หมุน" in txt) or ("rotate" in txt):
            enqueue("ROTATE")

    # 🌹 กุหลาบ 1 ดอก = ROTATE  (กันซ้ำด้วย repeat_end)
    @client.on(GiftEvent)
    async def on_gift(ev: GiftEvent):
        try:
            gift = getattr(ev, "gift", None)
            name = (getattr(gift, "name", None)
                    or getattr(gift, "gift_name", None)
                    or "").lower()
            repeat_end = bool(getattr(ev, "repeat_end", getattr(gift, "repeat_end", True)))
            repeat_count = getattr(ev, "repeat_count", getattr(gift, "repeat_count", 1)) or 1
            try: repeat_count = int(repeat_count)
            except Exception: repeat_count = 1
            if (("rose" in name) or ("กุหลาบ" in name)) and repeat_end and repeat_count == 1:
                enqueue("ROTATE")
        except Exception:
            pass

    try:
        client.run()
    except Exception:
        print("[TikTok] ERROR:"); traceback.print_exc()

# ---------- Tetris core ----------
BLACK  = (0,0,0)
WHITE  = (255,255,255)
GRID   = (30,30,30)
COLORS = [
    (0,255,255), (0,0,255), (255,165,0),
    (255,255,0), (0,255,0), (160,32,240), (255,0,0)
]
SHAPES = [
    [[1,1,1,1]], [[1,1],[1,1]], [[0,1,0],[1,1,1]],
    [[1,0,0],[1,1,1]], [[0,0,1],[1,1,1]],
    [[1,1,0],[0,1,1]], [[0,1,1],[1,1,0]]
]

@dataclass
class Piece:
    x: int; y: int; shape: list; color: tuple

def new_piece():
    return Piece(COLS//2-2, 0, random.choice(SHAPES), random.choice(COLORS))

def rotate_shape(shape):
    return [list(row) for row in zip(*shape[::-1])]

def valid(board, piece, offx=0, offy=0, shape=None):
    s = shape if shape is not None else piece.shape
    for y,row in enumerate(s):
        for x,val in enumerate(row):
            if val:
                nx, ny = piece.x + x + offx, piece.y + y + offy
                if nx < 0 or nx >= COLS or ny >= ROWS: return False
                if ny >= 0 and board[ny][nx]: return False
    return True

def place(board, piece):
    for y,row in enumerate(piece.shape):
        for x,val in enumerate(row):
            if val:
                board[piece.y+y][piece.x+x] = piece.color

def clear_rows(board):
    new_board = [row for row in board if any(c == 0 for c in row)]
    cleared = ROWS - len(new_board)
    while len(new_board) < ROWS:
        new_board.insert(0, [0]*COLS)
    return new_board, cleared

def draw_grid(screen):
    for x in range(COLS):
        pygame.draw.line(screen, GRID, (x*CELL_SIZE, 0), (x*CELL_SIZE, WINDOW_H))
    for y in range(ROWS):
        pygame.draw.line(screen, GRID, (0, y*CELL_SIZE), (WINDOW_W, y*CELL_SIZE))

def draw_board(screen, board):
    for y,row in enumerate(board):
        for x,val in enumerate(row):
            if val:
                pygame.draw.rect(screen, val, (x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE))
                pygame.draw.rect(screen, BLACK, (x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)

def draw_piece(screen, piece):
    for y,row in enumerate(piece.shape):
        for x,val in enumerate(row):
            if val:
                px, py = (piece.x+x)*CELL_SIZE, (piece.y+y)*CELL_SIZE
                if py >= 0:
                    pygame.draw.rect(screen, piece.color, (px, py, CELL_SIZE, CELL_SIZE))
                    pygame.draw.rect(screen, BLACK, (px, py, CELL_SIZE, CELL_SIZE), 1)

def game_over(screen, score, font_big, font_small):
    if SND.get("game_over"): SND["game_over"].play()
    overlay = pygame.Surface((WINDOW_W, WINDOW_H)); overlay.set_alpha(200); overlay.fill((0,0,0))
    screen.blit(overlay, (0,0))
    msg = font_big.render("GAME OVER", True, WHITE)
    sc  = font_small.render(f"Score: {score}", True, WHITE)
    screen.blit(msg, (WINDOW_W//2 - msg.get_width()//2, WINDOW_H//2 - 30))
    screen.blit(sc,  (WINDOW_W//2 - sc.get_width()//2,  WINDOW_H//2 + 10))
    pygame.display.update(); pygame.time.wait(1200)

def lock_and_new(screen, board, piece, score, font_big, font_small):
    place(board, piece)
    board, cleared = clear_rows(board)
    if cleared:
        SND["clear"].play()
        score += [0,100,300,500,800][min(cleared,4)]
    piece = new_piece()
    if not valid(board, piece, 0, 0):
        game_over(screen, score, font_big, font_small)
        board = [[0]*COLS for _ in range(ROWS)]
        piece = new_piece(); score = 0
    return board, piece, score

def main():
    # --- Audio: stereo ---
    pygame.mixer.pre_init(22050, -16, 2, 512)
    pygame.init()
    if not pygame.mixer.get_init():
        pygame.mixer.init(22050, -16, 2, 512)
    pygame.mixer.set_num_channels(16)

    # Sounds
    global SND
    SND = {
        "left": make_tone(440, 80, 0.35),
        "right": make_tone(494, 80, 0.35),
        "down": make_tone(330, 80, 0.35),
        "rotate": make_tone(660, 120, 0.40),
        "clear": make_tone(880, 120, 0.45),
        "game_over": make_tone(200, 600, 0.40),
    }

    # TikTok listener
    threading.Thread(target=run_tiktok, daemon=True).start()

    screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
    pygame.display.set_caption("TikTok Tetris")
    clock = pygame.time.Clock()

    # ฟอนต์
    font_th, font_emoji, font_big, font_small = make_fonts()

    board = [[0]*COLS for _ in range(ROWS)]
    piece = new_piece(); score = 0; fall_timer = 0.0; last_time = time.time()
    running = True

    while running:
        now = time.time(); dt = now - last_time; last_time = now; fall_timer += dt

        # Keyboard
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT and valid(board,piece,-1,0):
                    piece.x -= 1; SND["left"].play()
                elif event.key == pygame.K_RIGHT and valid(board,piece,1,0):
                    piece.x += 1; SND["right"].play()
                elif event.key == pygame.K_DOWN:
                    if valid(board,piece,0,1):
                        piece.y += 1; SND["down"].play()
                    else:
                        board,piece,score = lock_and_new(screen,board,piece,score, font_big, font_small)
                elif event.key == pygame.K_UP:
                    r = rotate_shape(piece.shape)
                    if valid(board,piece,0,0,r):
                        piece.shape = r; SND["rotate"].play()

        # TikTok commands
        cmds_this_frame = 20
        while not cmd_q.empty() and cmds_this_frame > 0:
            cmd = cmd_q.get_nowait(); cmds_this_frame -= 1
            if cmd=="LEFT" and valid(board,piece,-1,0):
                piece.x -= 1; SND["left"].play()
            elif cmd=="RIGHT" and valid(board,piece,1,0):
                piece.x += 1; SND["right"].play()
            elif cmd=="DOWN":
                if valid(board,piece,0,1):
                    piece.y += 1; SND["down"].play()
                else:
                    board,piece,score = lock_and_new(screen,board,piece,score, font_big, font_small)
            elif cmd=="ROTATE":
                r = rotate_shape(piece.shape)
                if valid(board,piece,0,0,r):
                    piece.shape = r; SND["rotate"].play()

        # Auto fall (ปิดด้วย AUTO_FALL)
        if AUTO_FALL and fall_timer >= BASE_FALL_SPEED:
            if valid(board,piece,0,1):
                piece.y += 1
            else:
                board,piece,score = lock_and_new(screen,board,piece,score, font_big, font_small)
            fall_timer = 0.0

        # Draw
        screen.fill((10,10,12))
        # กริด & ชิ้น
        for x in range(COLS):
            pygame.draw.line(screen, GRID, (x*CELL_SIZE, 0), (x*CELL_SIZE, WINDOW_H))
        for y in range(ROWS):
            pygame.draw.line(screen, GRID, (0, y*CELL_SIZE), (WINDOW_W, y*CELL_SIZE))
        draw_board(screen,board); draw_piece(screen,piece)

        # HUD ภาษาไทย + emoji (เรนเดอร์แบบผสม)
        hud_lines = [
            f"Score: {score}",
            "❤️ x10 = DOWN",
            "คอมเมนต์: ซ้าย = LEFT, ขวา = RIGHT",
            "🌹 = ROTATE หมุน",
        ]
        for i, line in enumerate(hud_lines):
            blit_mixed_text(screen, font_th, font_emoji, line, WHITE, 10, 5 + 22*i)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit(); sys.exit()

if __name__ == "__main__":
    main()
