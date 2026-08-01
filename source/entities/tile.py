import pygame

class Tile(pygame.sprite.Sprite):
    def __init__(self, x, y, size, tile_type):
        super().__init__()
        self.image = pygame.Surface((size, size))
        self.tile_type = tile_type

        # Color & Visual Styling matching editor.py palette
        if tile_type == 1: # Grass Block
            self.image.fill((34, 139, 34))
        elif tile_type == 2: # Wood Platform
            self.image.fill((160, 82, 45))
        elif tile_type == 3: # Stone Brick
            self.image.fill((120, 125, 135))
        elif tile_type == 4: # Coin
            self.image.fill((40, 44, 52)) # Match BG
            pygame.draw.circle(self.image, (255, 215, 0), (size // 2, size // 2), 8)
            pygame.draw.circle(self.image, (255, 255, 200), (size // 2, size // 2), 4)
        elif tile_type == 5: # Spike Hazard
            self.image.fill((40, 44, 52)) # Match BG
            pygame.draw.polygon(self.image, (220, 20, 60), [(0, size), (size // 2, 0), (size, size)])
        elif tile_type == 6: # Goal Flag
            self.image.fill((50, 205, 50))
        elif tile_type == 7: # Enemy Spawn
            self.image.fill((148, 0, 211))
        else:
            self.image.fill((100, 100, 100))

        self.rect = self.image.get_rect(topleft=(x, y))