from text.text import Text
from entities.player import Player
from world.level import Level
import pygame
import sys

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Nanoventures - Build 2.5")

clock = pygame.time.Clock()
fps = 60

# Load Level
level = Level("assets/levels/level1.nvl")

# Spawn player at level's designated spawn point
player = Player(*level.player_spawn)

all_sprites = pygame.sprite.Group()
all_sprites.add(player)

title_font = Text("assets/fonts/cressida.ttf", 36, (255, 255, 255))
hud_font = Text("assets/fonts/montserrat.ttf", 14, (200, 205, 215))

score = 0
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    all_sprites.update(level.tiles)

    screen.fill(level.bg_color)

    level.tiles.draw(screen)
    all_sprites.draw(screen)

    title_font.draw(screen, "Nanoventures", 300, 20)
    hud_font.draw(screen, "Development Log 1.5", 300, 60)
    hud_font.draw(screen, f"Level: {level.level_name}", 300, 73)
    hud_font.draw(screen, f"Score: {score}", 20, 20)
    hud_font.draw(screen, f"FPS: {int(clock.get_fps())}", 730, 20)

    pygame.display.flip()
    clock.tick(fps)

pygame.quit()
sys.exit()
