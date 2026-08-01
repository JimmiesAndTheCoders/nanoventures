import pygame

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.Surface((28, 56))
        self.image.fill((34, 175, 245)) # Cyan Blue matching editor.py spawn indicator

        self.rect = self.image.get_rect(topleft=(x, y))

        self.vx = 0
        self.vy = 0
        self.speed = 5
        self.gravity = 0.8
        self.jump_force = -13
        self.on_ground = False
    
    def handle_input(self):
        keys = pygame.key.get_pressed()

        self.vx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vx = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = self.speed
        
        if (keys[pygame.K_UP] or keys[pygame.K_w] or keys[pygame.K_SPACE]) and self.on_ground:
            self.vy = self.jump_force
            self.on_ground = False

    def update(self, tiles=None):
        if tiles is None or isinstance(tiles, type):
            tiles = []

        self.handle_input()

        # Horizontal Collision
        self.rect.x += self.vx
        self.check_collision_x(tiles)

        # Vertical Gravity & Collision
        self.vy += self.gravity
        if self.vy > 16:
            self.vy = 16

        self.rect.y += self.vy
        self.on_ground = False
        self.check_collision_y(tiles)

    def check_collision_x(self, tiles):
        for tile in tiles:
            # Only collide with solid terrain blocks (1, 2, 3)
            if tile.tile_type in [1, 2, 3] and self.rect.colliderect(tile.rect):
                if self.vx > 0: self.rect.right = tile.rect.left
                elif self.vx < 0: self.rect.left = tile.rect.right

    def check_collision_y(self, tiles):
        for tile in tiles:
            if tile.tile_type in [1, 2, 3] and self.rect.colliderect(tile.rect):
                if self.vy > 0: # Falling onto solid floor
                    self.rect.bottom = tile.rect.top
                    self.vy = 0
                    self.on_ground = True
                elif self.vy < 0: # Ceiling collision
                    self.rect.top = tile.rect.bottom
                    self.vy = 0
                    