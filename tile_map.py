import pygame
import pytmx

from settings import TILE_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT

def collide_hit_rect(one, two):
    return one.hit_rect.colliderect(two.rect)

class Map:
    def __init__(self, file_name):
        self.data = []
        with open(file_name, 'rt') as f:
            for line in f:
                self.data.append(line.strip())

        self.tile_width = len(self.data[0])
        self.tile_height = len(self.data)
        self.width = self.tile_width * TILE_SIZE
        self.height = self.tile_height * TILE_SIZE


class TiledMap:
    def __init__(self, file_name):
        tile_map = pytmx.load_pygame(file_name, pixelalpha=True)
        self.width = tile_map.width * tile_map.tilewidth
        self.height = tile_map.height * tile_map.tileheight
        self.tmx_data = tile_map

    def render(self, display_surface):
        tile_iden = self.tmx_data.get_tile_image_by_gid
        for layer in self.tmx_data.visible_layers:
            if isinstance(layer, pytmx.TiledTileLayer):
                for x, y, gid in layer:
                    tile = tile_iden(gid)
                    if tile:
                        display_surface.blit(tile, (x * self.tmx_data.tilewidth, y * self.tmx_data.tileheight))

    def make_map(self):
        tempor_surface = pygame.Surface((self.width, self.height))
        self.render(tempor_surface)
        return tempor_surface

class Camera:
    def __init__(self, width, height):
        self.camera = pygame.Rect(0, 0, width, height)
        self.width = width
        self.height = height

    def apply(self, entity):
        return entity.rect.move(self.camera.topleft)

    def apply_rect(self, rect):
        return rect.move(self.camera.topleft)

    def update(self, target):
        x = -target.hit_rect.x + (SCREEN_WIDTH // 2)
        y = -target.hit_rect.y + (SCREEN_HEIGHT // 2)

        x = min(0, x)
        y = min(0, y)
        x = max(-(self.width - SCREEN_WIDTH), x)
        y = max(-(self.height - SCREEN_HEIGHT), y)
        self.camera = pygame.Rect(x, y, self.width, self.height)