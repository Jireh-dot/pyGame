import pygame
import json
import os

pygame.init()
clock = pygame.time.Clock()

with open("level.json", "r") as f:
    level_data = json.load(f)

current_level_index = 0

def load_level(index):
    lvl = level_data["levels"][index]
    world_w = lvl["world_width"]
    world_h = lvl["world_height"]
    obstacles = [
        pygame.Rect(-20, 0, 20, world_h),
        pygame.Rect(world_w, 0, 20, world_h),
        pygame.Rect(0, -20, world_w, 20),
        pygame.Rect(0, world_h, world_w, 20),
    ]
    for obs in lvl["obstacles"]:
        obstacles.append(pygame.Rect(obs["x"], obs["y"], obs["w"], obs["h"]))
    return world_w, world_h, obstacles, lvl["name"]

WORLD_WIDTH, WORLD_HEIGHT, Obstacles, level_name = load_level(current_level_index)

scroll_x = 0
scroll_y = 0

WHITE = (240, 240, 240)
RED = (200, 70, 70)
BLUE = (80, 160, 255)
GREEN = (80, 220, 120)
GRAY = (100, 100, 100)
BLACK = (20, 20, 20)
MENU_BG = (10, 6, 24)
MENU_OUTLINE = (70, 150, 225)
MENU_TEXT = (170, 255, 220)
MENU_SHADOW = (20, 40, 80)
EXIT_BUTTON_COLOR = (28, 40, 70)
EXIT_BUTTON_HOVER = (58, 90, 170)
EXIT_BUTTON_RECT = pygame.Rect(1100, 20, 160, 42)
EXIT_BUTTON_LABEL = "MAIN MENU"

menu_items = ["Start Game", "Quit"]
menu_selected = 0
menu_state = "menu"

menu_title_font = pygame.font.SysFont("couriernew", 56, bold=True)
menu_item_font = pygame.font.SysFont("couriernew", 30, bold=True)
menu_small_font = pygame.font.SysFont("couriernew", 18)
hud_font = pygame.font.SysFont("couriernew", 24)

player = pygame.Rect(640, 360, 40, 66)
cat = pygame.image.load("wa.webp")
cat.set_colorkey((62, 136, 183))
cat = pygame.transform.scale(cat, (int(cat.get_width()/6), int(cat.get_height()/6)))
player_spd = 5
player_hp = 100
portal = pygame.Rect(1000, 800, 50, 76)

screen = pygame.display.set_mode((1280, 720))
TOTAL_LEVELS = len(level_data["levels"])

run = True
while run:
    screen.fill((0, 0, 0))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        if menu_state == "menu":
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    menu_selected = (menu_selected - 1) % len(menu_items)
                if event.key in (pygame.K_DOWN, pygame.K_s):
                    menu_selected = (menu_selected + 1) % len(menu_items)
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if menu_items[menu_selected] == "Start Game":
                        menu_state = "play"
                        player.topleft = (640, 360)
                        scroll_x, scroll_y = 0, 0
                    else:
                        run = False
                if event.key == pygame.K_ESCAPE:
                    run = False
            if event.type == pygame.MOUSEMOTION:
                mx, my = event.pos
                for index, label in enumerate(menu_items):
                    button_rect = pygame.Rect(520, 320 + index * 70, 240, 54)
                    if button_rect.collidepoint(mx, my):
                        menu_selected = index
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                for index, label in enumerate(menu_items):
                    button_rect = pygame.Rect(520, 320 + index * 70, 240, 54)
                    if button_rect.collidepoint(mx, my):
                        if label == "Start Game":
                            menu_state = "play"
                            player.topleft = (640, 360)
                            scroll_x, scroll_y = 0, 0
                        else:
                            run = False

        else:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    menu_state = "menu"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if EXIT_BUTTON_RECT.collidepoint(event.pos):
                    menu_state = "menu"


    if menu_state == "menu":
        screen.fill(MENU_BG)

        # Retro background scanlines
        for y in range(0, screen.get_height(), 8):
            pygame.draw.line(screen, (14, 10, 36), (0, y), (screen.get_width(), y), 1)

        # Title with glow shadow
        title_surf = menu_title_font.render("DANTE'S INFERNO", True, MENU_TEXT)
        shadow_surf = menu_title_font.render("DANTE'S INFERNO", True, MENU_SHADOW)
        title_pos = title_surf.get_rect(center=(screen.get_width() / 2 - 2, 140 - 2))
        screen.blit(shadow_surf, title_pos)
        screen.blit(title_surf, title_surf.get_rect(center=(screen.get_width() / 2, 140)))
        subtitle = menu_small_font.render("A 2D Top-Down Adventure Game", True, (150, 200, 255))
        screen.blit(subtitle, subtitle.get_rect(center=(screen.get_width() / 2, 190)))

        for index, label in enumerate(menu_items):
            rect = pygame.Rect(520, 320 + index * 70, 240, 54)
            selected = index == menu_selected
            bg_color = (18, 14, 40) if not selected else (32, 24, 72)
            outline = MENU_OUTLINE if selected else (40, 70, 120)
            text_color = MENU_TEXT if selected else (180, 210, 255)

            pygame.draw.rect(screen, bg_color, rect, border_radius=12)
            pygame.draw.rect(screen, outline, rect, 3, border_radius=12)
            label_surf = menu_item_font.render(label, True, text_color)
            screen.blit(label_surf, label_surf.get_rect(center=rect.center))

        hint = menu_small_font.render("Use arrow keys or mouse, press Enter to select", True, (170, 190, 255))
        screen.blit(hint, hint.get_rect(center=(screen.get_width() / 2, 520)))

    else:
        screen.fill((0, 0, 0))
        keys = pygame.key.get_pressed()
        cx, cy = pygame.mouse.get_pos()
        player_scroll = pygame.Rect(player.x - scroll_x, player.y - scroll_y, player.width, player.height)

        mouse_offset_x = (cx - screen.get_width() / 2) * 0.5
        mouse_offset_y = (cy - screen.get_height() / 2) * 0.5
        scroll_x += (player.x - scroll_x - screen.get_width()/2 + player.width/2 + (mouse_offset_x/2)) / 15
        scroll_y += (player.y - scroll_y - screen.get_height()/2 + player.height/2 + (mouse_offset_y/2)) / 15

        # Clamp scroll to world boundaries
        scroll_x = max(0, min(scroll_x, WORLD_WIDTH - screen.get_width()))
        scroll_y = max(0, min(scroll_y, WORLD_HEIGHT - screen.get_height()))

        flip_cat = cx < screen.get_width() / 2
        cat_display = pygame.transform.flip(cat, flip_cat, False)
        screen.blit(cat_display, (player_scroll.x - 22, player_scroll.y - 5))

        # Horizontal movement and collision
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) * player_spd - (keys[pygame.K_LEFT] or keys[pygame.K_a]) * player_spd
        player.x += dx
        for obs in Obstacles:
            if player.colliderect(obs):
                if dx > 0:
                    player.right = obs.left
                elif dx < 0:
                    player.left = obs.right

        # Vertical movement and collision
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) * player_spd - (keys[pygame.K_UP] or keys[pygame.K_w]) * player_spd
        player.y += dy
        for obs in Obstacles:
            if player.colliderect(obs):
                if dy > 0:
                    player.bottom = obs.top
                elif dy < 0:
                    player.top = obs.bottom

        for obs in Obstacles:
            pygame.draw.rect(screen, (0, 255, 255), (obs.x - scroll_x, obs.y - scroll_y, obs.width, obs.height))

        # Draw portal
        portal_draw = pygame.draw.rect(screen, WHITE, (portal.x - scroll_x, portal.y - scroll_y, portal.width, portal.height))
        
        # Portal collision - fixed to use actual portal rect not drawn rect
        if player.colliderect(portal):
            current_level_index = (current_level_index + 1) % TOTAL_LEVELS
            WORLD_WIDTH, WORLD_HEIGHT, Obstacles, level_name = load_level(current_level_index)
            player.topleft = (640, 360)
            scroll_x, scroll_y = 0, 0

        pygame.draw.rect(screen, RED, (10, 10, 200, 20))
        pygame.draw.rect(screen, GREEN, (10, 10, int(2 * player_hp), 20))
        
        # Exit to menu button
        exit_hover = EXIT_BUTTON_RECT.collidepoint((cx, cy))
        pygame.draw.rect(screen, EXIT_BUTTON_HOVER if exit_hover else EXIT_BUTTON_COLOR, EXIT_BUTTON_RECT, border_radius=10)
        pygame.draw.rect(screen, MENU_OUTLINE, EXIT_BUTTON_RECT, 2, border_radius=10)
        exit_label = menu_small_font.render(EXIT_BUTTON_LABEL, True, MENU_TEXT)
        screen.blit(exit_label, exit_label.get_rect(center=EXIT_BUTTON_RECT.center))
        
        # Display level name and controls
        level_text = hud_font.render(f"Level: {level_name}", True, WHITE)
        screen.blit(level_text, (10, 40))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()