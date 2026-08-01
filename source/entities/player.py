import pygame

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.Surface((32, 64))
        self.image.fill(((34, 175, 245)))

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.vx = 0
        self.vy = 0
        self.speed = 5
        self.gravity = 0.8
        self.jump_force = -14
        self.on_ground = False
    
    def handle_input(self):
        keys = pygame.key.get_pressed()

        self.vx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vx = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = self.speed
        
        if (keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground:
            self.vy = self.jump_force
            self.on_ground = False
    
    def update(self):
        self.handle_input()

        self.vy += self.gravity

        if self.vy > 24:
            self.vy = 24
        
        self.rect.x += self.vx
        self.rect.y += self.vy

        if self.rect.bottom >= 550:
            self.rect.bottom = 550
            self.vy = 0
            self.on_ground = True
