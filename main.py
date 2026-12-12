import pygame
import random
import json
import sys
import os
from effects import random_effects

pygame.init()

font = pygame.font.Font(None, 16)

def textdraw(text, x, y, color, alpha=255, scale=3):
    pic = font.render(text, False, color)
    pic = pygame.transform.scale(pic, (pic.get_width() * scale, pic.get_height() * scale))
    pic.set_alpha(alpha)
    rect = pic.get_rect(center=(x, y))
    
    black_border = font.render(text, False, "black")
    black_border = pygame.transform.scale(black_border, (black_border.get_width() * scale, black_border.get_height() * scale))
    black_border.set_alpha(alpha)
    
    for dx in (-scale, 0, scale):
        for dy in (-scale, 0, scale):
            screen.blit(black_border, (rect.x + dx, rect.y + dy))

    screen.blit(pic, rect)

window = pygame.display.set_mode((1024, 576))
screen = pygame.Surface((1024, 576))
clock = pygame.time.Clock()
title = pygame.display.set_caption("Toast run")

def resource_path(relative):
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, relative)

if getattr(sys, "frozen", False):
    base = os.path.dirname(sys.executable)
else:
    base = os.path.dirname(os.path.abspath(__file__))

running = True

score = 0

SCORE_FILE = os.path.join(base, "highscore.json") 

high_score = 0
try:
    with open(SCORE_FILE) as f:
        high_score = json.load(f)
except (FileNotFoundError, ValueError):
    pass

current = "menu"

toast_y = 50
toast_speed = 0
on_ground = False
GROUND_Y  = 450
GRAVITY = 0.9
game_speed = 6
ground_x = 0

crank = 1
dragging = False

track = pygame.Rect(212, 480, 600, 10)
knob = pygame.Rect(212, 470, 30, 30)

obstacles = [1100, 2100, 3100]

death_timer = 0

active_effect = None
effect_timer = 0
roll_time = 0
roll_countdown = 600
slot_name = ""
jump_left = 1
changes = {}

obstacle_img = pygame.image.load(resource_path("pictures/game_obstacle.png")).convert_alpha()
obstacle_img = obstacle_img.subsurface(obstacle_img.get_bounding_rect()).copy()
obstacle_img = pygame.transform.smoothscale(obstacle_img, (400, 400))

toast_run1 = pygame.image.load(resource_path("pictures/toast_run1.png")).convert_alpha()
toast_run1 = pygame.transform.smoothscale(toast_run1, (200, 200))
toast_run2 = pygame.image.load(resource_path("pictures/toast_run2.png")).convert_alpha()
toast_run2 = pygame.transform.smoothscale(toast_run2, (200, 200))
toast_jump = pygame.image.load(resource_path("pictures/toast_jump.png")).convert_alpha()
toast_jump = pygame.transform.smoothscale(toast_jump, (200, 200))

toast_run = [toast_run1, toast_run2]

run_distance = 0

menu_song = "sounds/menu.wav"
game_song = "sounds/playing.wav"
gameover_sound = pygame.mixer.Sound(resource_path("sounds/game_over.wav"))
jump_sound = pygame.mixer.Sound(resource_path("sounds/jump.wav"))
song = ""

pygame.mixer.music.set_volume(1)
gameover_sound.set_volume(0.4)
jump_sound.set_volume(0.8)

while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and jump_left > 0 and current == "playing":
                toast_speed = -21
                jump_left -= 1
                on_ground = False
                jump_sound.play()
            elif event.key == pygame.K_r and current == "game over":
                toast_y = 50
                toast_speed = 0
                on_ground = False
                current = "playing"
                score = 0
                obstacles = [1100, 2100, 3100]
                active_effect = None
                effect_timer = 0
                roll_time = 0
                roll_countdown = 600
                slot_name = ""
                jump_left = 1
                changes = {}
            elif event.key == pygame.K_ESCAPE and (current == "game over" or current == "paused"):
                current = "menu"
                toast_y = 50
                toast_speed = 0
                on_ground = False
                score = 0
                obstacles = [1100, 2100, 3100]
                active_effect = None
                effect_timer = 0
                roll_time = 0
                roll_countdown = 600
                slot_name = ""
                jump_left = 1
                changes = {}
            elif event.key == pygame.K_ESCAPE and current == "playing":
                current = "paused"
            elif event.key == pygame.K_RETURN and (current == "menu" or current == "paused"):
                current = "playing"
        if event.type == pygame.MOUSEBUTTONDOWN:
            if current == "menu" and knob.collidepoint(event.pos):
                dragging = True
        if event.type == pygame.MOUSEMOTION:
                if dragging == True:
                    knob.centerx = (event.pos[0])
                    if knob.right > track.right:
                        knob.right = track.right
                    if knob.left < track.left:
                        knob.left = track.left

                    fraction = (knob.left - track.left)/(track.width - knob.width)
                    crank = round((fraction * 10) + 1)

        if event.type == pygame.MOUSEBUTTONUP:
            dragging = False

    if active_effect is not None:
        changes = active_effect["change"]
    else:
        changes = {}

    if  current == "menu" and song != "menu":
        pygame.mixer.music. load(resource_path(menu_song))
        pygame.mixer.music.play(-1)
        song = "menu"
    if current == "playing" and song != "game":
        pygame.mixer.music.load(resource_path(game_song))
        pygame.mixer.music.set_volume(0.4 + crank * 0.05)
        pygame.mixer.music.play(-1)
        song = "game"
    if current == "game over" and song != "over":
        pygame.mixer.music.stop()
        gameover_sound.play()
        song = "over"
    if current == "paused":
        pygame.mixer.music.pause()
    else:
        pygame.mixer.music.unpause()

    sky_red = 135 + ((crank - 1) * 12)
    sky_green = 206 - ((crank - 1) * 18)
    sky_blue = 235 - ((crank - 1) * 20)
    screen.fill((sky_red, sky_green, sky_blue))
    block_h = 100 + ((crank - 1) * 10)
    block_w = block_h
    ground = pygame.Rect(0, GROUND_Y, 1024, 126)
    pygame.draw.rect(screen, "saddlebrown", ground)

    for x in range(ground_x - 80, 1024, 80):
        pygame.draw.rect(screen, "sienna", (x, GROUND_Y, 10, 126))
    
    toast = pygame.Rect(100, toast_y, 200, 200)
    if on_ground == False:
        screen.blit(toast_jump, toast)
    else:
        screen.blit(toast_run[(run_distance // 60) % 2], toast)

    for x in obstacles:
        obstakle = pygame.Rect(x, (GROUND_Y - block_h), block_w, block_h)
        screen.blit(pygame.transform.smoothscale(obstacle_img, (block_w, block_h)), obstakle)
    
    if current == "playing":
        game_speed = int((crank + 4) * changes.get("speed", 1))
        ground_x = ((ground_x - game_speed) % 80)
        toast_speed += GRAVITY * changes.get("gravity", 1)
        toast_y += toast_speed
        if toast_y < 0:
            toast_y = 0
            toast_speed = 0
        score += 0.1 * changes.get("score", 1)
        toast_bottom = (toast_y + 200)
        run_distance += game_speed
        if roll_time > 0:
            roll_time -= 1
            if roll_time % 5 == 0 and roll_time > 0:
                slot = random.choice(random_effects)
                slot_name = slot["name"]
            if roll_time == 0:
                active_effect = slot
                effect_timer = 480
        elif effect_timer > 0:
            effect_timer -= 1
            if effect_timer == 0:
                active_effect = None
                roll_countdown = 600
        else:
            roll_countdown -= 1
            if roll_countdown == 0:
                roll_time = 90
        if (toast_bottom >= GROUND_Y):
            toast_y = GROUND_Y - 200
            toast_speed = 0
            on_ground = True
            jump_left = changes.get("jumps", 1)
        toast_hit = pygame.Rect(165, (toast_y + 30), 60, 160)
        for i in range(len(obstacles)):
            obstacles[i] -= game_speed
            if obstacles[i] <= -block_w:
                obstacles[i] = max(obstacles) + random.randint(((crank + 4) * 60), (((crank + 4) * 60) + 400))
            block = pygame.Rect((obstacles[i] + 30), ((GROUND_Y - block_h) + 15), (block_w - 60),block_h - 15)
            if toast_hit.colliderect(block):
                current = "game over"
                death_timer = 30
                if (score > high_score):
                    high_score = score
                    with open(SCORE_FILE, "w") as f:
                        json.dump(int(high_score), f)

    textdraw(f"Score : {int(score)}", 100, 40, "white")

    if current == "playing":
        if roll_time > 0:
            textdraw("ROLLING...." + slot_name, 512, 140, "yellow", scale = 4)
        elif active_effect is not None:
            seconds = effect_timer // 60 + 1
            if active_effect["bool"]:
                textdraw("+ " + active_effect["name"] + " " + str(seconds), 512, 140, "lightgreen", scale = 4)
            else:
                textdraw("- " + active_effect["name"] + "  " + str(seconds), 512, 140, "red", scale=4)

    if crank == 11 and current == "playing" and score < 12:
        if ((pygame.time.get_ticks() // 200) % 2) == 0:
            textdraw("CRANKED TO 11 !!", 512, 100, "yellow", scale = 7)

    if current == "menu":
        textdraw("TOAST RUN", 512, 250, "lightyellow", scale=9)
        textdraw("Press ENTER To START the Game", 512, 320, "white")
        pygame.draw.rect(screen, "red", track)
        pygame.draw.rect(screen, "black", knob)
        textdraw(f"CRANK: {crank}", 512, 420, "white")

    if current == "paused":
        textdraw("GamE PauSeD !", 512, 250, "lightyellow", scale = 6)
        textdraw("Press ESC to REturN TO MenU", 512, 320, "white")
        textdraw("Press EnTER To CONtInUe", 512, 400, "white")

    if current == "game over":
        textdraw("ReTRoCrOW ATE You !", 512, 250, "yellow", scale= 6)
        textdraw("Press R To Restart", 512, 320, "white")
        textdraw(f"Best: {int(high_score)}", 512, 390, "white")

    shake = 0
    if current == "playing":
        shake = max(0, crank - 4) * 2
    if death_timer > 0:
        shake = 20
        death_timer -= 1
    window.fill("black")
    window.blit(screen, (random.randint(-shake, shake), random.randint(-shake, shake)))
    pygame.display.flip()

    clock.tick(60)

pygame.quit()