import pygame

from settings import TILE_SIZE, PLAYER_SPEED


class Player(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        print(self.groups)
        pygame.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill((200, 204, 126))
        self.rect = self.image.get_rect()
        self.velocity_x = 0
        self.velocity_y = 0
        self.x = x * TILE_SIZE
        self.y = y * TILE_SIZE

    def get_keys(self):
        self.velocity_x = 0
        self.velocity_y = 0
        keys = pygame.key.get_pressed()

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.velocity_y = -PLAYER_SPEED
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.velocity_x = -PLAYER_SPEED
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.velocity_y = PLAYER_SPEED
        if keys[pygame.K_DOWN] or keys[pygame.K_d]:
            self.velocity_x = PLAYER_SPEED
        if self.velocity_x != 0 and self.velocity_y != 0:
            self.velocity_x *= 0.7071
            self.velocity_y *= 0.7071

    'Updating the position of the player by value'
    # def move(self, change_of_x = 0, change_of_y = 0):
    #     if not self.collide_with_walls(change_of_x, change_of_y):
    #         self.x += change_of_x
    #         self.y += change_of_y

    def collide_with_walls(self, direction):
        if direction == 'x':
            hits = pygame.sprite.spritecollide(self, self.game.walls, False)
            if hits:
                if self.velocity_x > 0:
                    self.x = hits[0].rect.left - self.rect.width
                if self.velocity_x < 0:
                    self.x = hits[0].rect.right
                self.velocity_x = 0
                self.rect.x = self.x
        if direction == 'y':
            hits = pygame.sprite.spritecollide(self, self.game.walls, False)
            if hits:
                if self.velocity_y > 0:
                    self.y = hits[0].rect.top - self.rect.height
                if self.velocity_y < 0:
                    self.y = hits[0].rect.bottom
                self.velocity_y = 0
                self.rect.y = self.y

    'Updating the position of the player on the screen'
    def update(self):
        self.get_keys()
        self.x += self.velocity_x * self.game.dt
        self.y += self.velocity_y * self.game.dt
        self.rect.x = self.x
        self.collide_with_walls('x')
        self.rect.y = self.y
        self.collide_with_walls('y')


class Wall(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.walls
        print(self.groups)
        pygame.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill((0, 0, 0))
        self.rect = self.image.get_rect()
        self.x = x
        self.y = y
        self.rect.x = x * TILE_SIZE
        self.rect.y = y * TILE_SIZE