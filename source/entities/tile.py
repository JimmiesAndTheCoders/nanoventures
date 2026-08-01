import pygame

class Tile(pygame.sprite.Sprite):
    def __init__(self, x, y, size, tile_type):
        super().__init__()
        self.image = pygame.Surface((size, size))
        self.tile_type = tile_type

        if (tile_type == 1):
            self.image.fill("green")
        elif (tile_type == 2):
            self.image.fill("brown")

        self.rect = self.image.get_rect(topleft=(x, y))
