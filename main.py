from os import path
from turtledemo.nim import SCREENHEIGHT

import pygame
import sys

from settings import (SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE, PLAYER_IMAGE, MOB_IMAGE, WALL_IMAGE, BULLET_IMAGE, \
                      PLAYER_HEALTH, MOB_DAMAGE, vec, BAR_LENGTH, BAR_HEIGHT, MOB_KNOCKBACK, MUZZLE_FLASHES,
                      ITEM_IMAGES, \
                      MINI_HEALTH_PACK_AMOUNT, BG_MUSIC, EFFECTS_SOUNDS, ZOMBIE_HIT_SOUNDS, GUN_SOUNDS, ZOMBIE_SOUNDS,
                      PLAYER_HIT_SOUNDS, \
                      WEAPONS, SPLAT_IMAGE, NIGHT_COLOR, LIGHT_MASK, LIGHT_RADIUS)
from settings import FPS
from sprites import Player, Mob, Obstacles, Items
from tile_map import Camera, collide_hit_rect, TiledMap
from random import random, choice
import time

def draw_player_health(surface, x, y, percent):
    if percent < 0:
        percent = 0
    fill = percent * BAR_LENGTH
    outline_rect = pygame.Rect(x, y, BAR_LENGTH, BAR_HEIGHT)
    fill_rect = pygame.Rect(x, y, fill, BAR_HEIGHT)
    if percent > 0.6:
        color = (68, 224, 20)
    elif percent > 0.3:
        color = (203, 222, 29)
    else:
        color = (222, 29, 29)
    pygame.draw.rect(surface, color, fill_rect)
    pygame.draw.rect(surface, (255, 255, 255), outline_rect, 2)


class Game:
    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Top Down Shooter')
        self.clock = pygame.time.Clock()
        #pygame.key.set_repeat(50, 100)
        self.load_data()
        pygame.mouse.set_visible(True)

    def draw_text(self, text, font_name, size, color, x, y, alignment):
        font = pygame.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        if alignment == 'n':
            text_rect.midtop = (x, y)
        if alignment == 's':
            text_rect.midbottom = (x, y)
        if alignment == 'e':
            text_rect.midright = (x, y)
        if alignment == 'w':
            text_rect.midleft = (x, y)
        if alignment == 'nw':
            text_rect.topleft = (x, y)
        if alignment == 'ne':
            text_rect.topright = (x, y)
        if alignment == 'sw':
            text_rect.bottomleft = (x, y)
        if alignment == 'se':
            text_rect.bottomright = (x, y)
        if alignment == 'center':
            text_rect.center = (x, y)
        self.display_surface.blit(text_surface, text_rect)

    #   Loading images into the game
    def load_data(self):
        # overall game folders
        game_folder = path.dirname(__file__)
        graphics_folder = path.join(game_folder, 'graphics')
        tile_maps_folder = path.join(game_folder, 'tile_maps')
        gun_vfx_folder = path.join(graphics_folder, 'gun_vfx')
        items_folder = path.join(graphics_folder, 'items')
        music_folder = path.join(game_folder, 'music')
        text_folder = path.join(game_folder, 'texts')
        sound_folder = path.join(game_folder, 'sound_effects')
        hurt_folder = path.join(game_folder, 'hurt')
        mob_hurt_folder = path.join(hurt_folder, 'mobs')

        self.title_font = path.join(text_folder, 'ZOMBIE.TTF')
        self.dim_screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)).convert_alpha()
        self.dim_screen.fill((0, 0, 0, 200))
        self.map = TiledMap(path.join(tile_maps_folder, 'TD_shooter_0.tmx'))
        self.map_image = self.map.make_map()
        self.map_rect = self.map_image.get_rect()
        self.player_image = pygame.image.load(path.join(graphics_folder, 'sprites', 'player', PLAYER_IMAGE)).convert_alpha()
        self.mob_image = pygame.image.load(path.join(graphics_folder, 'sprites', 'zoimbie', MOB_IMAGE)).convert_alpha()
        self.splat = pygame.image.load(path.join(mob_hurt_folder, SPLAT_IMAGE)).convert_alpha()
        self.splat = pygame.transform.scale(self.splat, (64, 64))
        self.wall_image = pygame.image.load(path.join(graphics_folder, 'tiles', WALL_IMAGE)).convert_alpha()
        self.wall_image = pygame.transform.scale(self.wall_image, (TILE_SIZE, TILE_SIZE))
        self.bullet_images = {}
        self.bullet_images['lg'] = pygame.image.load(path.join(graphics_folder, 'sprites', 'bullet', BULLET_IMAGE)).convert_alpha()
        self.bullet_images['sm'] = pygame.transform.scale(self.bullet_images['lg'], (10, 10))
        self.gun_flashes = []
        for image in MUZZLE_FLASHES:
            self.gun_flashes.append(pygame.image.load(path.join(gun_vfx_folder, image)).convert_alpha())
        self.item_images = {}
        for item in ITEM_IMAGES:
            self.item_images[item] = pygame.image.load(path.join(items_folder, ITEM_IMAGES[item])).convert_alpha()

        self.fog = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.fog.fill(NIGHT_COLOR)
        self.light_mask = pygame.image.load(path.join(graphics_folder, LIGHT_MASK))
        self.light_mask = pygame.transform.scale(self.light_mask, LIGHT_RADIUS)
        self.light_mask_rect = self.light_mask.get_rect()

        pygame.mixer.music.load(path.join(music_folder, BG_MUSIC))
        self.effects_sounds = {}
        for type in EFFECTS_SOUNDS:
            self.effects_sounds[type] = pygame.mixer.Sound(path.join(sound_folder, EFFECTS_SOUNDS[type]))
        self.weapon_sounds = {}
        for weapon in GUN_SOUNDS:
            self.weapon_sounds[weapon] = []
            for sound in GUN_SOUNDS[weapon]:
                snd = pygame.mixer.Sound(path.join(sound_folder, sound))
                snd.set_volume(0.3)
                self.weapon_sounds[weapon].append(snd)
        self.zombie_sounds = []
        for sound in ZOMBIE_SOUNDS:
            snd = pygame.mixer.Sound(path.join(sound_folder, sound))
            snd.set_volume(0.2)
            self.zombie_sounds.append(snd)
        self.player_hit_sounds = []
        for sound in PLAYER_HIT_SOUNDS:
            self.player_hit_sounds.append(pygame.mixer.Sound(path.join(hurt_folder, sound)))
        self.zombie_hit_sounds = []
        for sound in ZOMBIE_HIT_SOUNDS:
            self.zombie_hit_sounds.append(pygame.mixer.Sound(path.join(hurt_folder, sound)))



    'Initializing all variables and do all the setup for the game'
    def new(self):
        self.all_sprites = pygame.sprite.LayeredUpdates()
        self.walls = pygame.sprite.Group()
        self.mobs = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.items = pygame.sprite.Group()

        # for row, tiles in enumerate(self.map.data):
        #     for col, tile in enumerate(tiles):
        #         if tile == '1':
        #             Wall(self, col, row)
        #         if tile == 'P':
        #             self.player = Player(self, col, row)
        #         if tile == 'M':
        #             Mob(self, col, row)
        for tile_object in self.map.tmx_data.objects:
            object_center = vec(tile_object.x + tile_object.width / 2, tile_object.y + tile_object.height /2)
            if tile_object.name == 'Obstacles':
                Obstacles(self, tile_object.x, tile_object.y, tile_object.width, tile_object.height)
            if tile_object.name == 'Player':
                self.player = Player(self, object_center.x, object_center.y)
            if tile_object.name == 'Zombie':
                Mob(self, object_center.x, object_center.y)
            if tile_object.name in ['Health', 'Pistol', 'Shotgun']:
                Items(self, object_center, tile_object.name)
        self.camera = Camera(self.map.width, self.map.height)
        self.draw_debug = False
        self.paused = False
        self.night = False
        self.effects_sounds['level_start'].play()

    def quit(self):
        pygame.quit()
        sys.exit()

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                    self.quit()
                if event.key == pygame.K_h:
                    self.draw_debug = not self.draw_debug
                if event.key == pygame.K_p:
                    self.paused = not self.paused
                if event.key == pygame.K_n:
                    self.night = not self.night
                if event.key == pygame.K_r:
                    self.player.reload()

    def render_fog(self):
        self.fog.fill(NIGHT_COLOR)
        self.light_mask_rect.center = self.camera.apply(self.player).center
        self.fog.blit(self.light_mask, self.light_mask_rect)
        self.display_surface.blit(self.fog, (0, 0), special_flags=pygame.BLEND_MULT)


    def show_start_screen(self):
        self.display_surface.fill((255, 255, 255))


    def show_go_screen(self):
        self.display_surface.fill((0, 0, 0))
        self.draw_text('GAME OVER',
                       self.title_font, 100,
                       (255, 255, 255), SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, alignment='center')
        self.draw_text('Press a key to start', self.title_font, 25, (255, 255, 255),
                       SCREEN_WIDTH / 2, SCREEN_HEIGHT * 3 / 4, alignment='center')
        pygame.display.flip()
        self.wait_for_key()

    def wait_for_key(self):
        pygame.event.wait()
        waiting = True
        while waiting:
            self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    waiting = False
                    self.quit()
                if event.type == pygame.KEYUP:
                    waiting = False

    def draw_grid(self):
        for x in range(0, SCREEN_WIDTH, TILE_SIZE):
            pygame.draw.line(self.display_surface, (0, 0, 0), (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, TILE_SIZE):
            pygame.draw.line(self.display_surface, (0, 0, 0), (0, y), (SCREEN_WIDTH, y))

    def update(self):
        self.all_sprites.update()
        self.camera.update(self.player)

        hits = pygame.sprite.spritecollide(self.player, self.items, False)
        for hit in hits:
            if hit.type == 'Health' and self.player.health < PLAYER_HEALTH:
                hit.kill()
                self.effects_sounds['health'].play()
                self.player.add_health(MINI_HEALTH_PACK_AMOUNT)
            if hit.type == 'Pistol':
                hit.kill()
                self.effects_sounds['gun_pickup'].play()
                self.player.weapon = 'Pistol'
                self.player.magazine_size = WEAPONS['Pistol']['magazine_size']
                self.player.bullets_left = WEAPONS['Pistol']['bullets_left']
                self.player.extra_clips = WEAPONS['Pistol']['extra_clips']
                self.player.total_ammo = self.player.magazine_size * self.player.extra_clips
                self.player.reload_time = WEAPONS['Pistol']['reload_time']
            if hit.type == 'Shotgun':
                hit.kill()
                self.effects_sounds['gun_pickup'].play()
                self.player.weapon = 'Shotgun'
                self.player.magazine_size = WEAPONS['Shotgun']['magazine_size']
                self.player.bullets_left = WEAPONS['Shotgun']['bullets_left']
                self.player.extra_clips = WEAPONS['Shotgun']['extra_clips']
                self.player.total_ammo = self.player.magazine_size * self.player.extra_clips
                self.player.reload_time = WEAPONS['Shotgun']['reload_time']

        hits = pygame.sprite.spritecollide(self.player, self.mobs, False, collide_hit_rect)
        for hit in hits:
            if random() < 0.7:
                choice(self.player_hit_sounds).play()
            self.player.health -= MOB_DAMAGE
            hit.velocity = vec(0, 0)
            if self.player.health <= 0:
                self.running = False

        if hits:
            self.player.hit()
            self.player.position += vec(MOB_KNOCKBACK, 0).rotate(-hits[0].rot)

        # hits = pygame.sprite.groupcollide(self.mobs, self.bullets, False, True)
        # for hit in hits:
        #     hit.health -= WEAPONS[self.player.weapon]['bullet_damage'] * len(hits[hit])
        #     hit.velocity = vec(0, 0)

        for bullet in self.bullets:
            hits = pygame.sprite.spritecollide(bullet, self.mobs, False, collide_hit_rect)

            for mob in hits:
                if mob not in bullet.hit_mobs:
                    mob.health -= WEAPONS[self.player.weapon]['bullet_damage']
                    mob.velocity = vec(0, 0)
                    bullet.hit_mobs.add(mob)
                    bullet.penetration_remaining -= 1
                if mob.health <= 0:
                    mob.kill()
                if bullet.penetration_remaining <= 0:
                    bullet.kill()
                    break

    def draw(self):
        #self.display_surface.fill((57, 150, 82))
        # self.draw_grid()
        self.display_surface.blit(self.map_image, self.camera.apply_rect(self.map_rect))
        for sprite in self.all_sprites:
            if isinstance(sprite, Mob):
                sprite.draw_health()
            self.display_surface.blit(sprite.image, self.camera.apply(sprite))
            if self.draw_debug:
                try:
                    pygame.draw.rect(self.display_surface, (255, 0, 0), self.camera.apply_rect(sprite.hit_rect), 1)
                except AttributeError:
                    print('Shot cannot be fired in debug mode stupid ahh.')
        if self.draw_debug:
            for wall in self.walls:
                pygame.draw.rect(self.display_surface, (255, 0, 0), self.camera.apply_rect(wall.rect), 1)
        # black_tint = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        # black_tint.fill((0, 0, 0))
        # black_tint.set_alpha(100)
        # self.display_surface.blit(black_tint, (0, 0))
        if self.night:
            self.render_fog()
        draw_player_health(self.display_surface, 10, 10, self.player.health / PLAYER_HEALTH)
        self.display_surface.blit(self.item_images[self.player.weapon], (SCREEN_WIDTH - (SCREEN_WIDTH * 0.1), SCREEN_HEIGHT - (SCREEN_HEIGHT * 0.15)))
        self.draw_text(f'{self.player.bullets_left} / {self.player.total_ammo}', self.title_font, 25, (255, 255, 255), SCREEN_WIDTH - (SCREEN_WIDTH * 0.075), SCREEN_HEIGHT - (SCREEN_HEIGHT * 0.05), alignment='center')
        if self.paused:
            self.display_surface.blit(self.dim_screen, (0, 0))
            self.draw_text('paused', self.title_font, 100, (255, 255, 255), SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, alignment='center')

        pygame.display.flip()

    def run(self):
        self.running = True
        pygame.mixer.music.play(loops=-1)

        while self.running:
            self.dt = self.clock.tick(FPS) / 1000
            self.events()
            if not self.paused:
                self.update()
            self.draw()

if __name__ == '__main__':
    game = Game()
    game.show_start_screen()
    while True:
        game.new()
        game.run()
        game.show_go_screen()
