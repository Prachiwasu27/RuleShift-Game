import pygame
import sys
import random
import os

# ---------- INIT ----------
pygame.init()
pygame.mixer.init()

# ---------- SCREEN ----------
WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RuleShift")
clock = pygame.time.Clock()

# ---------- PATH ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------- FONT ----------
FONT_PATH = os.path.join(BASE_DIR, "assets", "font", "Oribtron-Bold.ttf")
TITLE_FONT = pygame.font.Font(FONT_PATH, 64)
MAIN_FONT = pygame.font.Font(FONT_PATH, 32)
SMALL_FONT = pygame.font.Font(FONT_PATH, 22)

# ---------- SOUNDS ----------
SOUND_DIR = os.path.join(BASE_DIR, "assets", "sound")
START_SOUND = pygame.mixer.Sound(os.path.join(SOUND_DIR, "start.wav"))
CORRECT_SOUND = pygame.mixer.Sound(os.path.join(SOUND_DIR, "correct.wav"))
WRONG_SOUND = pygame.mixer.Sound(os.path.join(SOUND_DIR, "wrong.wav"))
GAMEOVER_SOUND = pygame.mixer.Sound(os.path.join(SOUND_DIR, "gameover.wav"))
STAR_SOUND = pygame.mixer.Sound(os.path.join(SOUND_DIR, "star.wav"))
BOMB_SOUND = pygame.mixer.Sound(os.path.join(SOUND_DIR, "bomb.wav"))
FREEZE_SOUND = pygame.mixer.Sound(os.path.join(SOUND_DIR, "freeze.wav"))

# ---------- COLORS ----------
TOP_COLOR = (35, 45, 90)
BOTTOM_COLOR = (10, 10, 25)
TEXT_COLOR = (255, 255, 255)
RULE_COLOR = (255, 255, 0)
BUTTON_COLOR = (60, 200, 255)

RED = (255, 80, 80)
GREEN = (80, 200, 120)
BLUE = (80, 150, 255)
GOLD = (255, 215, 0)
CYAN = (120, 255, 255)
BLACK = (20, 20, 20)

# ---------- PLAYER ----------
player_w, player_h = 60, 80
player_x = WIDTH // 2 - player_w // 2
player_y = HEIGHT - player_h - 30
player_speed = 6

def draw_player(x, y):
    pygame.draw.rect(screen, (120, 200, 255),
                     (x, y, player_w, player_h), border_radius=18)

# ---------- OBJECTS ----------
BASE_OBJECT_SPEED = 3
object_speed = BASE_OBJECT_SPEED

def create_object():
    roll = random.randint(1, 20)

    if roll == 1:
        return {"type": "star", "x": random.randint(40, WIDTH-40), "y": -20}
    if roll == 2:
        return {"type": "bomb", "x": random.randint(40, WIDTH-40), "y": -20}
    if roll == 3:
        return {"type": "freeze", "x": random.randint(40, WIDTH-40), "y": -20}

    return {
        "type": "normal",
        "shape": random.choice(["circle", "rectangle", "triangle"]),
        "color": random.choice([RED, GREEN, BLUE]),
        "x": random.randint(30, WIDTH-30),
        "y": -20
    }

objects = [create_object() for _ in range(6)]

# ---------- RULES ----------
RULES = [
    {"text": "COLLECT CIRCLE", "shape": "circle", "color": None},
    {"text": "COLLECT RECTANGLE", "shape": "rectangle", "color": None},
    {"text": "COLLECT GREEN CIRCLE", "shape": "circle", "color": GREEN},
    {"text": "COLLECT BLUE RECTANGLE", "shape": "rectangle", "color": BLUE},
]

current_rule = None
rule_timer = 0
rule_msg_timer = 0
rule_active = False

START_DELAY = 10000
RULE_INTERVAL = 15000

# ---------- GAME STATE ----------
score = 0
combo = 0
lives = 3
game_state = "HOME"
game_time = 0
freeze_timer = 0

# ---------- UI ----------
def draw_gradient():
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = TOP_COLOR[0]*(1-ratio)+BOTTOM_COLOR[0]*ratio
        g = TOP_COLOR[1]*(1-ratio)+BOTTOM_COLOR[1]*ratio
        b = TOP_COLOR[2]*(1-ratio)+BOTTOM_COLOR[2]*ratio
        pygame.draw.line(screen, (int(r),int(g),int(b)), (0,y), (WIDTH,y))

def draw_text(font, text, x, y, color=TEXT_COLOR):
    txt = font.render(text, True, color)
    screen.blit(txt, txt.get_rect(center=(x,y)))

def draw_button(text, x, y, w, h):
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(screen, BUTTON_COLOR, rect, border_radius=16)
    draw_text(MAIN_FONT, text, rect.centerx, rect.centery, BLACK)
    return rect

def draw_object(obj):
    if obj["type"] == "star":
        pygame.draw.circle(screen, GOLD, (obj["x"], obj["y"]), 15)
    elif obj["type"] == "bomb":
        pygame.draw.circle(screen, RED, (obj["x"], obj["y"]), 15)
    elif obj["type"] == "freeze":
        pygame.draw.circle(screen, CYAN, (obj["x"], obj["y"]), 15)
    else:
        if obj["shape"] == "circle":
            pygame.draw.circle(screen, obj["color"], (obj["x"], obj["y"]), 15)
        elif obj["shape"] == "rectangle":
            pygame.draw.rect(screen, obj["color"], (obj["x"]-15, obj["y"]-15, 30, 30))
        else:
            pts = [(obj["x"], obj["y"]-15),
                   (obj["x"]-15, obj["y"]+15),
                   (obj["x"]+15, obj["y"]+15)]
            pygame.draw.polygon(screen, obj["color"], pts)

# ---------- GAME LOOP ----------
running = True
while running:
    dt = clock.tick(60)
    draw_gradient()

    if game_state == "PLAYING":
        game_time += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if game_state == "HOME":
                START_SOUND.play()
                game_state = "PLAYING"
                score = combo = 0
                lives = 3
                game_time = rule_timer = 0
                rule_active = False
                current_rule = None
                objects = [create_object() for _ in range(6)]

            if game_state == "GAMEOVER":
                game_state = "HOME"

    # ---------- HOME ----------
    if game_state == "HOME":
        draw_text(TITLE_FONT, "RULESHIFT", WIDTH//2, HEIGHT//2 - 120)
        start_btn = draw_button("START", WIDTH//2-120, HEIGHT//2, 240, 60)

    # ---------- PLAY ----------
    elif game_state == "PLAYING":
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: player_x -= player_speed
        if keys[pygame.K_RIGHT]: player_x += player_speed
        player_x = max(0, min(WIDTH-player_w, player_x))

        if game_time >= START_DELAY:
            rule_active = True
            rule_timer += dt
            if rule_timer >= RULE_INTERVAL or current_rule is None:
                current_rule = random.choice(RULES)
                rule_msg_timer = 2500
                rule_timer = 0

        if rule_msg_timer > 0 and current_rule:
            draw_text(TITLE_FONT, current_rule["text"], WIDTH//2, HEIGHT//2, RULE_COLOR)
            rule_msg_timer -= dt

        draw_player(player_x, player_y)
        player_rect = pygame.Rect(player_x, player_y, player_w, player_h)

        if freeze_timer > 0:
            freeze_timer -= dt
            object_speed = 1
        else:
            object_speed = BASE_OBJECT_SPEED

        for obj in objects:
            obj["y"] += object_speed
            draw_object(obj)
            rect = pygame.Rect(obj["x"]-15, obj["y"]-15, 30, 30)

            if player_rect.colliderect(rect):
                if obj["type"] == "star":
                    score += 5
                    STAR_SOUND.play()
                elif obj["type"] == "bomb":
                    lives -= 1
                    BOMB_SOUND.play()
                elif obj["type"] == "freeze":
                    freeze_timer = 4000
                    FREEZE_SOUND.play()
                else:
                    CORRECT_SOUND.play()
                    score += 1

                obj.update(create_object())

            if obj["y"] > HEIGHT:
                obj.update(create_object())

        draw_text(SMALL_FONT, f"Score: {score}", 90, 30)
        draw_text(SMALL_FONT, f"Lives: {'❤️'*lives}", WIDTH-150, 30)

        if lives <= 0:
            GAMEOVER_SOUND.play()
            game_state = "GAMEOVER"

    # ---------- GAME OVER ----------
    elif game_state == "GAMEOVER":
        draw_text(TITLE_FONT, "GAME OVER", WIDTH//2, HEIGHT//2 - 100)
        draw_text(MAIN_FONT, f"Score: {score}", WIDTH//2, HEIGHT//2)
        restart_btn = draw_button("RESTART", WIDTH//2-120, HEIGHT//2+80, 240, 60)

    pygame.display.update()

pygame.quit()
sys.exit()
