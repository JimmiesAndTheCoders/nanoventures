from text.text import Text
from entities.player import Player
import pygame
import sys

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Nanoventures Devlog 1")

clock = pygame.time.Clock()
fps = 60

all_sprites = pygame.sprite.Group()

player = Player(100, 100)
all_sprites.add(player)

title_font = Text("assets/fonts/cressida.ttf", 40, (255, 255, 255))
hud_font = Text("assets/fonts/montserrat.ttf", 12, (125, 125, 125))

score = 0

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    all_sprites.update()

    screen.fill("black")

    pygame.draw.line(screen, (0, 255, 0), (0, 550), (SCREEN_WIDTH, 550), 2)
    all_sprites.draw(screen)

    title_font.draw(screen, "Nanoventures", 300, 20)
    hud_font.draw(screen, "Development Log 1", 300, 60)
    hud_font.draw(screen, f"Score: {score}", 20, 20)
    hud_font.draw(screen, f"FPS: {int(clock.get_fps())}", 730, 20)

    pygame.display.flip()
    clock.tick(fps)

pygame.quit()
sys.exit()
