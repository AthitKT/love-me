"""Loves me, loves me not - เกมเด็ดกลีบดอกไม้แบบ pixel art

ติดตั้ง:  python -m pip install pygame-ce
รัน:      python loves_me.py

คลิก / Space = เด็ดกลีบทันที   R = เริ่มใหม่   Esc = ออก
"""
import math
import random

import pygame

# ---------- ปรับแต่งได้ตรงนี้ ----------
PETALS = 9          # เลขคี่ = จบที่ LOVES ME, เลขคู่ = จบที่ LOVES ME NOT
AUTO_PLUCK = False  # True = กลีบหลุดเองเรื่อยๆ, False = รอให้คลิก
PLUCK_EVERY = 36    # จำนวนเฟรมระหว่างกลีบ (30 เฟรม = 1 วินาที)
SCALE = 3           # ขนาดหน้าต่าง: ภาพจริง 160x220 คูณค่านี้
# ---------------------------------------

W, H, FPS = 160, 220, 30
CX, CY = 76, 98     # กลางดอก
GROUND = 184        # ขอบบนของพื้นหญ้า

PINK, BLUE, DARK = (255, 143, 192), (112, 176, 255), (16, 14, 44)
PETAL, PETAL_SHADE = (240, 246, 255), (176, 196, 232)

# ฟอนต์ 5x7 เฉพาะตัวอักษรที่ใช้
FONT = {
    "L": ["1....", "1....", "1....", "1....", "1....", "1....", "11111"],
    "O": [".111.", "1...1", "1...1", "1...1", "1...1", "1...1", ".111."],
    "V": ["1...1", "1...1", "1...1", "1...1", "1...1", ".1.1.", "..1.."],
    "E": ["11111", "1....", "1....", "1111.", "1....", "1....", "11111"],
    "S": [".1111", "1....", "1....", ".111.", "....1", "....1", "1111."],
    "M": ["1...1", "11.11", "1.1.1", "1.1.1", "1...1", "1...1", "1...1"],
    "N": ["1...1", "11..1", "11..1", "1.1.1", "1..11", "1..11", "1...1"],
    "T": ["11111", "..1..", "..1..", "..1..", "..1..", "..1..", "..1.."],
}
HEART = [".11.11.", "1111111", "1111111", ".11111.", "..111..", "...1..."]
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def draw_bitmap(surf, rows, x, y, color, size=1):
    for j, row in enumerate(rows):
        for i, bit in enumerate(row):
            if bit == "1":
                surf.fill(color, (x + i * size, y + j * size, size, size))


def draw_text(surf, text, y, color):
    x0 = (W - (len(text) * 12 - 2)) // 2
    for offset, col in ((1, DARK), (0, color)):   # เงาก่อน แล้วค่อยตัวจริง
        for i, ch in enumerate(text):
            if ch in FONT:
                draw_bitmap(surf, FONT[ch], x0 + i * 12 + offset, y + offset, col, 2)


def make_background():
    """วาดฉากครั้งเดียวแล้วใช้ซ้ำทุกเฟรม"""
    bg = pygame.Surface((W, H))
    rng = random.Random(7)
    sky = [(14, 16, 58), (20, 28, 92), (28, 44, 128), (44, 68, 164), (96, 88, 170)]

    # ท้องฟ้าไล่สีแบบ dithering
    for y in range(H):
        level = min(y / 165, 1) * (len(sky) - 1)
        base = min(int(level), len(sky) - 2)
        for x in range(W):
            step = (level - base) > (BAYER[y % 4][x % 4] + 0.5) / 16
            bg.set_at((x, y), sky[base + step])

    for _ in range(60):
        bg.set_at((rng.randrange(W), rng.randrange(130)), (190, 206, 250))

    # พระจันทร์ + แสงเรือง
    mx, my = 132, 48
    for y in range(my - 24, my + 25):
        for x in range(mx - 24, mx + 25):
            d = math.hypot(x - mx, y - my)
            if 10 < d < 24 and (1 - (d - 10) / 14) * 0.7 > (BAYER[y % 4][x % 4] + 0.5) / 16:
                if x < W:
                    bg.set_at((x, y), (92, 122, 206))
    pygame.draw.circle(bg, (250, 243, 200), (mx, my), 10)
    for x, y, r in ((128, 45, 2), (135, 51, 2), (134, 43, 1)):
        pygame.draw.circle(bg, (228, 216, 164), (x, y), r)

    # ภูเขาสองชั้น
    for x in range(W):
        far = int(158 + 9 * math.sin(x * 0.045 + 1) + 3 * math.sin(x * 0.13))
        near = int(170 + 7 * math.sin(x * 0.06 + 4))
        pygame.draw.line(bg, (34, 40, 104), (x, far), (x, H))
        pygame.draw.line(bg, (22, 28, 78), (x, near), (x, H))

    # หญ้า
    greens = [(30, 84, 52), (38, 104, 58), (52, 128, 66)]
    for y in range(GROUND, H):
        for x in range(W):
            bg.set_at((x, y), rng.choice(greens[:2] if y > GROUND + 6 else greens))
    for x in range(W):
        pygame.draw.line(bg, rng.choice(greens), (x, GROUND), (x, GROUND - rng.randrange(1, 7)))
    return bg


def draw_petal(surf, x, y, angle, width=1.0):
    """วาดกลีบจากโคน (x, y) ชี้ไปทาง angle; width ใกล้ 0 = เห็นด้านข้าง"""
    ca, sa = math.cos(angle), math.sin(angle)

    def pt(along, across):
        return (round(x + ca * along - sa * across * width),
                round(y + sa * along + ca * across * width))

    side = [(0, 1.5), (10, 3.5), (20, 5.5), (26, 5), (30, 2.5)]
    outline = [pt(a, c) for a, c in side] + [pt(a, -c) for a, c in reversed(side)]
    pygame.draw.polygon(surf, PETAL, outline)
    pygame.draw.polygon(surf, PETAL_SHADE, outline, 1)
    if width > 0.5:
        pygame.draw.line(surf, PETAL_SHADE, pt(8, 0), pt(23, 0))


def draw_stem(surf):
    prev = None
    for y in range(CY, GROUND + 5):
        x = round(CX + 3 * math.sin((y - CY) / (GROUND - CY) * math.pi))
        surf.fill((58, 146, 70), (x - 1, y, 3, 1))
        surf.set_at((x + 1, y), (34, 100, 54))
        prev = x
    for d, y in ((-1, 160), (1, 170)):
        leaf = [(prev, y), (prev + d * 8, y - 11), (prev + d * 20, y - 14), (prev + d * 14, y - 4)]
        pygame.draw.polygon(surf, (70, 164, 78), leaf)
        pygame.draw.polygon(surf, (34, 100, 54), leaf, 1)
        pygame.draw.line(surf, (34, 100, 54), leaf[0], leaf[2])


def draw_center(surf):
    pygame.draw.circle(surf, (168, 92, 28), (CX, CY), 9)
    pygame.draw.circle(surf, (242, 170, 50), (CX, CY), 8)
    for y in range(-6, 7):
        for x in range(-6, 7):
            if x * x + y * y < 42 and (x + y * 2) % 4 == 0:
                surf.set_at((CX + x, CY + y), (206, 122, 34))


class Game:
    def __init__(self):
        self.bg = make_background()
        self.twinkles = [(random.randrange(W), random.randrange(120), random.random() * 6)
                         for _ in range(14)]
        self.flies = [(random.randrange(W), random.randrange(125, GROUND), random.random() * 6)
                      for _ in range(8)]
        self.frame = 0
        self.reset()

    def reset(self):
        self.petals = [{"state": "attached", "angle": -math.pi / 2 + i * math.tau / PETALS}
                       for i in range(PETALS)]
        self.plucked = 0
        self.timer = 0
        self.hearts = []

    @property
    def loves(self):
        return self.plucked % 2 == 1

    @property
    def finished(self):
        return self.plucked == PETALS

    def pluck(self):
        left = [p for p in self.petals if p["state"] == "attached"]
        if not left:
            return
        p = random.choice(left)
        p.update(state="falling", x=CX + math.cos(p["angle"]) * 8,
                 y=CY + math.sin(p["angle"]) * 8,
                 vx=math.cos(p["angle"]) * 0.9, vy=-1.3,
                 spin=random.choice((-1, 1)) * random.uniform(0.03, 0.07),
                 phase=random.random() * 6, floor=random.randrange(GROUND + 8, H - 6))
        self.plucked += 1
        self.timer = 0

    def update(self):
        self.frame += 1
        self.timer += 1
        if AUTO_PLUCK and not self.finished and self.timer >= PLUCK_EVERY:
            self.pluck()

        for p in self.petals:
            if p["state"] != "falling":
                continue
            p["vy"] = min(p["vy"] + 0.07, 1.5)                    # แรงโน้มถ่วง
            p["phase"] += 0.12
            p["x"] += p["vx"] + math.sin(p["phase"]) * 0.7        # ส่ายซ้ายขวา
            p["x"] = max(18, min(W - 18, p["x"]))
            p["y"] += p["vy"]
            p["angle"] += p["spin"]
            if p["y"] >= p["floor"]:
                p["state"] = "landed"
                p["angle"] = random.choice((0, math.pi)) + random.uniform(-0.3, 0.3)

        if self.finished and self.loves and self.timer > 20 and self.frame % 5 == 0:
            self.hearts.append([random.randrange(4, W - 10), H, random.uniform(0.8, 1.8)])
        for h in self.hearts:
            h[1] -= h[2]
        self.hearts = [h for h in self.hearts if h[1] > -8]

    def draw(self, s):
        s.blit(self.bg, (0, 0))
        for x, y, ph in self.twinkles:
            if math.sin(self.frame * 0.08 + ph) > 0.4:
                s.set_at((x, y), (255, 255, 255))
        draw_stem(s)

        for state in ("landed", "attached", "falling"):
            if state == "falling":
                draw_center(s)
            for p in self.petals:
                if p["state"] != state:
                    continue
                if state == "attached":
                    sway = math.sin(self.frame * 0.05) * 0.03
                    draw_petal(s, CX + math.cos(p["angle"]) * 6, CY + math.sin(p["angle"]) * 6,
                               p["angle"] + sway)
                else:
                    flip = 0.55 if state == "landed" else 0.2 + 0.8 * abs(math.cos(p["phase"]))
                    draw_petal(s, p["x"] - math.cos(p["angle"]) * 15,
                               p["y"] - math.sin(p["angle"]) * 15, p["angle"], flip)

        for x, y, ph in self.flies:
            if math.sin(self.frame * 0.06 + ph) > 0.1:
                fx = int(x + 5 * math.sin(self.frame * 0.02 + ph))
                s.set_at((fx, y), (243, 255, 138))
        for x, y, _ in self.hearts:
            draw_bitmap(s, HEART, x, int(y), (255, 92, 138))

        if self.plucked:
            color = PINK if self.loves else BLUE
            if self.timer < 4 or (self.finished and self.timer // 10 % 2):
                color = (255, 255, 255)
            draw_text(s, "LOVES ME" if self.loves else "LOVES ME NOT", 12, color)


def main():
    pygame.init()
    screen = pygame.display.set_mode((W * SCALE, H * SCALE))
    pygame.display.set_caption("Loves me, loves me not")
    canvas = pygame.Surface((W, H))
    clock = pygame.time.Clock()
    game = Game()

    running = True
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                running = False
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                game.reset()
            elif e.type == pygame.MOUSEBUTTONDOWN or (
                    e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE):
                game.pluck()
        game.update()
        game.draw(canvas)
        pygame.transform.scale(canvas, screen.get_size(), screen)
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()


if __name__ == "__main__":
    main()
