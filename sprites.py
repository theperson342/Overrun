import random
from random import *

import pygame

from settings import (TILE_SIZE, PLAYER_SPEED, PLAYER_ROT_SPEED, PLAYER_HIT_RECT, MOB_HIT_RECT, \
                      BARREL_OFFSET, PLAYER_HEALTH, MOB_HEALTH,
                      AVOID_RADIUS, EFFECTS_LAYER, FLASH_DURATION, PLAYER_LAYER, MOB_LAYER, BULLET_LAYER, WALL_LAYER,
                      ITEMS_LAYER, BOB_RANGE, BOB_SPEED, WEAPONS, DETECT_RADIUS, DAMAGE_ALPHA)
from tile_map import collide_hit_rect
import pytweening
from itertools import chain

vec = pygame.math.Vector2


def collide_with_walls(sprite, direction, group):
    if direction == 'x':
        hits = pygame.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                sprite.position.x = hits[0].rect.left - sprite.hit_rect.width / 1.9
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.position.x = hits[0].rect.right + sprite.hit_rect.width / 1.9
            sprite.velocity.x = 0
            sprite.hit_rect.centerx = sprite.position.x
    if direction == 'y':
        hits = pygame.sprite.spritecollide(sprite, sprite.game.walls, False, collide_hit_rect)
        if hits:
            if hits[0].rect.centery > sprite.hit_rect.centery:
                sprite.position.y = hits[0].rect.top - sprite.hit_rect.height / 1.9
            if hits[0].rect.centery < sprite.hit_rect.centery:
                sprite.position.y = hits[0].rect.bottom + sprite.hit_rect.height / 1.9
            sprite.velocity.y = 0
            sprite.hit_rect.centery = sprite.position.y


class Player(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        self._layer = PLAYER_LAYER
        self.groups = game.all_sprites
        print(self.groups)
        pygame.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill((200, 204, 126))
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.velocity = vec(0, 0)
        self.position = vec(x, y)
        self.rot = 0
        self.image = game.player_image
        self.rect = self.image.get_rect()
        self.hit_rect = PLAYER_HIT_RECT
        self.hit_rect.center = self.rect.center
        self.last_shot = 0
        self.health = PLAYER_HEALTH
        self.weapon = 'Pistol'
        self.magazine_size = WEAPONS[self.weapon]['magazine_size']
        self.bullets_left = WEAPONS[self.weapon]['bullets_left']
        self.extra_clips = WEAPONS[self.weapon]['extra_clips']
        self.total_ammo = self.magazine_size * self.extra_clips
        self.reloading = False
        self.reload_time = WEAPONS[self.weapon]['reload_time']
        self.last_reload = 0

        self.damaged = False

    def shoot(self):
        now = pygame.time.get_ticks()

        if self.reloading or self.bullets_left <= 0:
            return

        if now - self.last_shot > WEAPONS[self.weapon]['bullet_rate']:
            self.last_shot = now
            self.bullets_left -= 1

            direction = vec(1, 0).rotate(-self.rot)
            position = self.position + BARREL_OFFSET.rotate(-self.rot)
            self.velocity = vec(-WEAPONS[self.weapon]['kickback'], 0).rotate(-self.rot)

            for i in range(WEAPONS[self.weapon]['bullet_count']):
                spread = uniform(-WEAPONS[self.weapon]['bullet_spread'], WEAPONS[self.weapon]['bullet_spread'])
                Bullet(self.game, position, direction.rotate(spread))
                sound = choice(self.game.weapon_sounds[self.weapon])
                if sound.get_num_channels() > 2:
                    sound.stop()
                sound.play()
            MuzzleFlash(self.game, position)

    def reload(self):
        if self.reloading or self.bullets_left == self.magazine_size or self.extra_clips <= 0:
            return
        self.reloading = True
        self.last_reload = pygame.time.get_ticks()


    def get_keys(self):
        self.rotational_speed = 0
        self.velocity = vec(0, 0)
        keys = pygame.key.get_pressed()

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.velocity += vec(PLAYER_SPEED, 0).rotate(-self.rot)
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.velocity += vec(-PLAYER_SPEED * 0.5, 0).rotate(-self.rot)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            # self.rotational_speed = PLAYER_ROT_SPEED
            self.velocity += vec(PLAYER_SPEED, 0).rotate(-self.rot - 90)
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.velocity += vec(PLAYER_SPEED, 0).rotate(-self.rot + 90)
        # if keys[pygame.K_SPACE]:
        #     self.shoot()
        if pygame.mouse.get_pressed()[0]:
            self.shoot()

    def add_health(self, amount):
        self.health += amount
        if self.health > PLAYER_HEALTH:
            self.health = PLAYER_HEALTH

    def hit(self):
        self.damaged = True
        self.damage_alpha = chain(DAMAGE_ALPHA * 4)

    'Updating the position of the player by value'
    # def move(self, change_of_x = 0, change_of_y = 0):
    #     if not self.collide_with_walls(change_of_x, change_of_y):
    #         self.x += change_of_x
    #         self.y += change_of_y

    'Updating the position of the player on the screen'
    def update(self):
        self.get_keys()
        # self.rot = (self.rot + self.rotational_speed * self.game.dt) % 360
        mouse_x, mouse_y = pygame.mouse.get_pos()
        offset = vec(mouse_x, mouse_y) - self.game.camera.apply(self).center
        self.rot = offset.angle_to(vec(0, 0))
        self.image = pygame.transform.rotate(self.game.player_image, self.rot)
        if self.damaged:
            try:
                self.image.fill((255, 255, 255, next(self.damage_alpha)), special_flags=pygame.BLEND_RGBA_MULT)
            except:
                self.damaged = False
        if self.bullets_left <= 0 and self.total_ammo > 0:
            self.reload()
        if self.reloading:
            if pygame.time.get_ticks() - self.last_reload >= self.reload_time:
                self.reloading = False
                if self.total_ammo <= 0:
                    self.total_ammo = 0
                else:
                    self.total_ammo -= (self.magazine_size - self.bullets_left)
                if self.total_ammo <= self.magazine_size:
                    self.bullets_left = self.total_ammo
                else:
                    self.bullets_left = self.magazine_size


        self.rect = self.image.get_rect()
        self.rect.center = self.position
        self.position += self.velocity * self.game.dt

        self.hit_rect.centerx = self.position.x
        collide_with_walls(self, 'x', self.game.walls)
        self.hit_rect.centery = self.position.y
        collide_with_walls(self, 'y', self.game.walls)
        self.rect.center = self.hit_rect.center


class Mob(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        self._layer = MOB_LAYER
        self.groups = game.all_sprites, game.mobs
        pygame.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.image = game.mob_image.copy()
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.position = vec(x, y)
        self.hit_rect = MOB_HIT_RECT.copy()
        self.hit_rect.center = self.rect.center
        self.position = vec(x, y)
        self.velocity = vec(0, 0)
        self.acceleration = vec(0, 0)
        self.rect.center = self.position
        self.rot = 0
        self.health = MOB_HEALTH
        self.speed = randint(750, 3000)
        self.target = game.player

    def draw_health(self):
        if self.health > 60:
            health_color = (68, 224, 20)
        elif self.health > 30:
            health_color = (203, 222, 29)
        else:
            health_color = (222, 29, 29)
        width = int(self.rect.width * self.health / MOB_HEALTH)
        self.health_bar = pygame.Rect(0, 0, width, 7)
        if self.health < MOB_HEALTH:
            pygame.draw.rect(self.image, health_color, self.health_bar)

    def avoid_mobs(self):
        for mob in self.game.mobs:
            if mob != self:
                dist = self.position - mob.position
                if 0 < dist.length() < AVOID_RADIUS:
                    self.acceleration += dist.normalize()


    def update(self):
        target_distance = self.target.position - self.position
        if target_distance.length_squared() < DETECT_RADIUS ** 2:
            if random() < 0.002:
                choice(self.game.zombie_sounds).play()
        # Rotation added to zombie when player is in its proximity
        self.rot = target_distance.angle_to(vec(1, 0))
        self.image = pygame.transform.rotate(self.game.mob_image, self.rot)
#        self.rect = self.image.get_rect()
        self.rect.center = self.position
        self.acceleration = vec(self.speed, 0).rotate(-self.rot)
        self.avoid_mobs()
        # self.acceleration.scale_to_length(150)
        self.acceleration += self.velocity * -1
        self.velocity = self.acceleration * self.game.dt
        self.position += self.velocity * self.game.dt + 0.5 * self.acceleration * self.game.dt ** 2
        self.hit_rect.centerx = self.position.x
        collide_with_walls(self, 'x', self.game.walls)
        self.hit_rect.centery = self.position.y
        collide_with_walls(self, 'y', self.game.walls)
        self.rect.center = self.hit_rect.center
        if self.health <= 0:
            choice(self.game.zombie_hit_sounds).play()
            self.kill()

class Bullet(pygame.sprite.Sprite):
    def __init__(self, game, position, direction):
        self._layer = BULLET_LAYER
        self.groups = game.all_sprites, game.bullets
        pygame.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.image = game.bullet_images[WEAPONS[game.player.weapon]['bullet_size']]
        self.rect = self.image.get_rect()
        self.hit_rect = self.rect
        self.position = vec(position)
        self.rect.center = position
        self.velocity = direction * WEAPONS[game.player.weapon]['bullet_speed']
        self.penetration_remaining = WEAPONS[game.player.weapon].get('pen', 1)
        self.spawn_time = pygame.time.get_ticks()
        self.hit_mobs = set()

    def update(self):
        self.position += self.velocity * self.game.dt
        self.rect.center = self.position
        if pygame.sprite.spritecollideany(self, self.game.walls):
            self.kill()
        if pygame.time.get_ticks() - self.spawn_time > WEAPONS[self.game.player.weapon]['bullet_lifetime']:
            self.kill()

class Wall(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        self._layer = WALL_LAYER
        self.groups = game.all_sprites, game.walls
        print(self.groups)
        pygame.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.image = game.wall_image
        self.rect = self.image.get_rect()
        self.x = x
        self.y = y
        self.rect.x = x * TILE_SIZE
        self.rect.y = y * TILE_SIZE


class Obstacles(pygame.sprite.Sprite):
    def __init__(self, game, x, y, w, h):
        self.groups = game.walls
        pygame.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.rect = pygame.Rect(x, y, w, h)
        self.hit_rect = self.rect
        self.x = x
        self.y = y
        self.rect.x = x
        self.rect.y = y


class MuzzleFlash(pygame.sprite.Sprite):
    def __init__(self, game, position):
        self._layer = EFFECTS_LAYER
        self.groups = game.all_sprites
        pygame.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        size = randint(20, 50)
        self.image = pygame.transform.scale(choice(game.gun_flashes), (size, size))
        self.rect = self.image.get_rect()
        self.position = position
        self.rect.center = position
        self.spawn_time = pygame.time.get_ticks()

    def update(self):
        if pygame.time.get_ticks() - self.spawn_time > FLASH_DURATION:
            self.kill()


class Items(pygame.sprite.Sprite):
    def __init__(self, game, position, type):
        self._layer = ITEMS_LAYER
        self.groups = game.all_sprites, game.items
        pygame.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.image = game.item_images[type]
        self.rect = self.image.get_rect()
        self.type = type
        self.position = position
        self.rect.center = position
        self.tween = pytweening.easeInOutSine
        self.step = 0
        self.direction = 1

    def update(self):
        offset = BOB_RANGE * (self.tween(self.step / BOB_RANGE) - 0.5)
        self.rect.centery = self.position.y + offset * self.direction
        self.step += BOB_SPEED
        if self.step > BOB_RANGE:
            self.step = 0
            self.direction *= -1
