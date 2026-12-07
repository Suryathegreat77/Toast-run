import pygame
import random
import json
import sys
import os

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

screen = pygame.display.set_mode((1024, 576))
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

current = "menu"

toast_y = 50
toast_speed = 0
on_ground = False
GROUND_Y  = 450
GRAVITY = 0.5

while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and (on_ground == True):
                toast_speed = -12
                on_ground = False

    toast_speed += GRAVITY
    toast_y += toast_speed

    screen.fill("skyblue")

    toast = pygame.Rect(100, toast_y, 50, 50)
    pygame.draw.rect(screen, "orange", toast)
    
    toast_bottom = (toast_y + 50)
    if (toast_bottom >= GROUND_Y):
        toast_y = GROUND_Y - 50
        toast_speed = 0
        on_ground = True

    pygame.display.flip()

    clock.tick(60)

pygame.quit()