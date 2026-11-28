import json
import random
from pathlib import Path

import pygame


pygame.init()
WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NEON RUSH | 2D Racing")
clock = pygame.time.Clock()

# Colors
NIGHT = (12, 18, 29)
GRASS = (28, 93, 66)
ROAD = (49, 54, 67)
ROAD_EDGE = (222, 229, 236)
WHITE = (245, 247, 250)
MUTED = (166, 178, 194)
CYAN = (43, 220, 235)
ORANGE = (255, 139, 58)
RED = (246, 75, 91)
GOLD = (255, 202, 73)

font_small = pygame.font.SysFont("segoeui", 18)
font = pygame.font.SysFont("segoeui", 24, bold=True)
font_big = pygame.font.SysFont("segoeui", 58, bold=True)
font_huge = pygame.font.SysFont("segoeui", 78, bold=True)

ROAD_LEFT, ROAD_RIGHT = 205, 795
ROAD_WIDTH = ROAD_RIGHT - ROAD_LEFT
LANES = [ROAD_LEFT + ROAD_WIDTH * (i + 0.5) / 3 for i in range(3)]
PLAYER_Y = 555
PLAYER_W, PLAYER_H = 52, 88
SAVE_FILE = Path(__file__).with_name("neon_rush_best.json")


def load_best():
    try:
        return int(json.loads(SAVE_FILE.read_text(encoding="utf-8")).get("best", 0))
    except (OSError, ValueError, TypeError):
        return 0


def save_best(value):
    try:
        SAVE_FILE.write_text(json.dumps({"best": value}), encoding="utf-8")
    except OSError:
        pass


best_score = load_best()


def text(surface, value, fnt, color, pos, center=True):
    image = fnt.render(str(value), True, color)
    rect = image.get_rect(center=pos) if center else image.get_rect(topleft=pos)
    surface.blit(image, rect)


def rounded_rect(surface, color, rect, radius=12, border=0, border_color=None):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surface, border_color, rect, border, border_radius=radius)


def draw_car(surface, x, y, color, player=False):
    """Draw a detailed car using shapes, so the game needs no image assets."""
    body = pygame.Rect(int(x - PLAYER_W / 2), int(y - PLAYER_H / 2), PLAYER_W, PLAYER_H)
    # soft shadow, wheels and body
    pygame.draw.ellipse(surface, (20, 24, 31), body.inflate(12, 7).move(2, 5))
    for wheel_y in (body.y + 17, body.y + 59):
        pygame.draw.rect(surface, (13, 16, 22), (body.x - 5, wheel_y, 8, 20), border_radius=3)
        pygame.draw.rect(surface, (13, 16, 22), (body.right - 3, wheel_y, 8, 20), border_radius=3)
    pygame.draw.rect(surface, color, body, border_radius=13)
    pygame.draw.rect(surface, (255, 255, 255), body, 2, border_radius=13)
    # windshields and cabin
    pygame.draw.polygon(surface, (22, 39, 57), [(body.x + 10, body.y + 21), (body.right - 10, body.y + 21), (body.right - 14, body.y + 39), (body.x + 14, body.y + 39)])
    pygame.draw.polygon(surface, (22, 39, 57), [(body.x + 14, body.y + 53), (body.right - 14, body.y + 53), (body.right - 10, body.y + 69), (body.x + 10, body.y + 69)])
    if player:
        pygame.draw.line(surface, CYAN, (body.centerx, body.y + 7), (body.centerx, body.bottom - 7), 3)
        pygame.draw.rect(surface, (255, 244, 179), (body.x + 6, body.y + 3, 12, 5), border_radius=2)
        pygame.draw.rect(surface, (255, 244, 179), (body.right - 18, body.y + 3, 12, 5), border_radius=2)
    else:
        pygame.draw.rect(surface, (255, 85, 85), (body.x + 6, body.bottom - 8, 12, 5), border_radius=2)
        pygame.draw.rect(surface, (255, 85, 85), (body.right - 18, body.bottom - 8, 12, 5), border_radius=2)
    return body


def draw_road(offset):
    screen.fill(GRASS)
    # roadside texture marks
    for y in range(-40, HEIGHT + 60, 100):
        yy = (y + int(offset * 0.55)) % (HEIGHT + 100) - 50
        pygame.draw.circle(screen, (37, 113, 77), (95, yy), 23)
        pygame.draw.circle(screen, (37, 113, 77), (905, yy + 42), 23)
        pygame.draw.rect(screen, (210, 211, 195), (125, yy + 15, 42, 24), border_radius=4)
        pygame.draw.rect(screen, (210, 211, 195), (833, yy - 20, 42, 24), border_radius=4)
    pygame.draw.rect(screen, ROAD_EDGE, (ROAD_LEFT - 9, 0, ROAD_WIDTH + 18, HEIGHT))
    pygame.draw.rect(screen, ROAD, (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT))
    # red and white kerb blocks
    block_h = 36
    for y in range(-block_h, HEIGHT + block_h, block_h):
        yy = (y + int(offset * 1.6)) % (HEIGHT + block_h) - block_h
        color = RED if (y // block_h) % 2 == 0 else WHITE
        pygame.draw.rect(screen, color, (ROAD_LEFT - 9, yy, 9, block_h))
        pygame.draw.rect(screen, color, (ROAD_RIGHT, yy, 9, block_h))
    # lane markings
    for lane_mark in (ROAD_LEFT + ROAD_WIDTH / 3, ROAD_LEFT + ROAD_WIDTH * 2 / 3):
        for y in range(-80, HEIGHT + 80, 100):
            yy = (y + int(offset * 1.8)) % (HEIGHT + 100) - 50
            pygame.draw.rect(screen, (223, 226, 231), (int(lane_mark - 3), yy, 6, 48), border_radius=3)


def draw_hud(score, speed, coins):
    rounded_rect(screen, (13, 20, 32), (24, 20, 175, 78), 14, 1, (54, 69, 89))
    text(screen, "SCORE", font_small, MUTED, (43, 31), center=False)
    text(screen, f"{score:06d}", font, WHITE, (43, 52), center=False)
    rounded_rect(screen, (13, 20, 32), (801, 20, 175, 78), 14, 1, (54, 69, 89))
    text(screen, "SPEED", font_small, MUTED, (820, 31), center=False)
    text(screen, f"{int(speed * 8)} km/h", font, CYAN, (820, 52), center=False)
    text(screen, f"◆  {coins}", font_small, GOLD, (500, 30))


def draw_button(label, rect, fill, outline=None):
    rounded_rect(screen, fill, rect, 13, 2 if outline else 0, outline)
    text(screen, label, font, WHITE, rect.center)


def draw_menu():
    screen.fill(NIGHT)
    # decorative neon streaks
    for i in range(6):
        pygame.draw.line(screen, (24, 42, 61), (0, 100 + i * 100), (WIDTH, 40 + i * 100), 2)
    pygame.draw.circle(screen, (19, 38, 53), (500, 340), 230)
    pygame.draw.circle(screen, (23, 55, 70), (500, 340), 190, 2)
    text(screen, "NEON", font_huge, WHITE, (500, 190))
    text(screen, "RUSH", font_huge, CYAN, (500, 270))
    text(screen, "ARCADE RACING", font, MUTED, (500, 338))
    draw_car(screen, 500, 442, ORANGE, True)
    draw_button("START RACE", pygame.Rect(365, 530, 270, 58), (27, 116, 119))
    text(screen, "Move:  ← →  or  A / D     |     Pause: P", font_small, MUTED, (500, 620))
    text(screen, f"BEST SCORE  {best_score:06d}", font_small, GOLD, (500, 660))


def draw_gameover(score, coins):
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((5, 9, 16, 205))
    screen.blit(shade, (0, 0))
    rounded_rect(screen, (20, 30, 47), (275, 180, 450, 365), 25, 2, (72, 94, 120))
    text(screen, "RACE OVER", font_big, RED, (500, 245))
    text(screen, f"SCORE  {score:06d}", font, WHITE, (500, 330))
    text(screen, f"BEST   {best_score:06d}     ◆ {coins}", font, GOLD, (500, 375))
    draw_button("RACE AGAIN", pygame.Rect(365, 435, 270, 55), (27, 116, 119))
    text(screen, "Press SPACE to restart  •  ESC for menu", font_small, MUTED, (500, 515))


def main():
    global best_score
    state = "menu"
    player_x = float(LANES[1])
    enemies = []
    coins_list = []
    score = 0
    coins = 0
    road_offset = 0.0
    spawn_timer = 0.0
    coin_timer = 0.0
    game_time = 0.0
    speed = 5.0
    paused = False
    running = True

    def reset_race():
        nonlocal state, player_x, enemies, coins_list, score, coins, road_offset, spawn_timer, coin_timer, game_time, speed, paused
        state, player_x, enemies, coins_list = "playing", float(LANES[1]), [], []
        score, coins, road_offset, spawn_timer, coin_timer, game_time = 0, 0, 0.0, 0.0, 0.0, 0.0
        speed, paused = 5.0, False

    while running:
        dt = min(clock.tick(60) / 1000.0, 0.04)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if state == "menu" and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    reset_race()
                elif state == "gameover":
                    if event.key == pygame.K_SPACE:
                        reset_race()
                    elif event.key == pygame.K_ESCAPE:
                        state = "menu"
                elif state == "playing":
                    if event.key in (pygame.K_p, pygame.K_ESCAPE):
                        paused = not paused
                    if not paused and event.key in (pygame.K_LEFT, pygame.K_a):
                        player_x = max(ROAD_LEFT + 48, player_x - ROAD_WIDTH / 3)
                    if not paused and event.key in (pygame.K_RIGHT, pygame.K_d):
                        player_x = min(ROAD_RIGHT - 48, player_x + ROAD_WIDTH / 3)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if state == "menu" and pygame.Rect(365, 530, 270, 58).collidepoint(event.pos):
                    reset_race()
                elif state == "gameover" and pygame.Rect(365, 435, 270, 55).collidepoint(event.pos):
                    reset_race()

        if state == "menu":
            draw_menu()
        else:
            if state == "playing" and not paused:
                keys = pygame.key.get_pressed()
                if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                    player_x -= 360 * dt
                if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                    player_x += 360 * dt
                player_x = max(ROAD_LEFT + 48, min(ROAD_RIGHT - 48, player_x))
                game_time += dt
                speed = min(13, 5 + game_time / 18)
                road_offset += speed * 60 * dt
                score += int(speed * 4 * dt)
                spawn_timer -= dt
                coin_timer -= dt
                if spawn_timer <= 0:
                    lane = random.randrange(3)
                    if not any(abs(e["x"] - LANES[lane]) < 5 and e["y"] < 170 for e in enemies):
                        enemies.append({"x": LANES[lane], "y": -100, "color": random.choice([RED, ORANGE, (122, 139, 255), (231, 83, 183)]), "speed": random.uniform(0.6, 1.15)})
                    spawn_timer = max(0.48, 1.15 - game_time / 95) * random.uniform(0.75, 1.15)
                if coin_timer <= 0:
                    coins_list.append([random.choice(LANES), -25])
                    coin_timer = random.uniform(1.4, 2.6)
                for enemy in enemies:
                    enemy["y"] += speed * 70 * enemy["speed"] * dt
                for coin in coins_list:
                    coin[1] += speed * 70 * dt
                enemies = [e for e in enemies if e["y"] < HEIGHT + 110]
                coins_list = [c for c in coins_list if c[1] < HEIGHT + 30]
                player_rect = pygame.Rect(int(player_x - PLAYER_W / 2 + 7), PLAYER_Y - PLAYER_H // 2 + 9, PLAYER_W - 14, PLAYER_H - 18)
                for enemy in enemies:
                    other = pygame.Rect(int(enemy["x"] - PLAYER_W / 2 + 7), int(enemy["y"] - PLAYER_H / 2 + 9), PLAYER_W - 14, PLAYER_H - 18)
                    if player_rect.colliderect(other):
                        state = "gameover"
                        if score > best_score:
                            best_score = score
                            save_best(best_score)
                        break
                for coin in coins_list[:]:
                    if player_rect.collidepoint(int(coin[0]), int(coin[1])):
                        coins += 1
                        score += 150
                        coins_list.remove(coin)

            draw_road(road_offset)
            for coin_x, coin_y in coins_list:
                pygame.draw.circle(screen, (140, 100, 22), (int(coin_x), int(coin_y) + 3), 13)
                pygame.draw.circle(screen, GOLD, (int(coin_x), int(coin_y)), 12)
                pygame.draw.circle(screen, (255, 235, 157), (int(coin_x), int(coin_y)), 6, 2)
            for enemy in enemies:
                draw_car(screen, enemy["x"], enemy["y"], enemy["color"])
            draw_car(screen, player_x, PLAYER_Y, ORANGE, True)
            draw_hud(score, speed, coins)
            if paused and state == "playing":
                shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                shade.fill((5, 9, 16, 175))
                screen.blit(shade, (0, 0))
                text(screen, "PAUSED", font_big, WHITE, (WIDTH // 2, HEIGHT // 2 - 20))
                text(screen, "Press P to continue", font, CYAN, (WIDTH // 2, HEIGHT // 2 + 35))
            if state == "gameover":
                draw_gameover(score, coins)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
