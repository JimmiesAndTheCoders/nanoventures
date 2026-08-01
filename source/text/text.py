import pygame

class Text:
    def __init__(self, font_name="sans-serif", font_size=32, color=(255, 255, 255)):
        pygame.font.init()

        self.font = pygame.font.Font(font_name, font_size)
        self.color = color
    
    def draw(self, surface, message, x, y, antialias=True):
        text_surface = self.font.render(str(message), antialias, self.color)

        text_rect = text_surface.get_rect()
        text_rect.topleft = (x, y)

        surface.blit(text_surface, text_rect)