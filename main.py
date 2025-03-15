from os import path

import pygame
import sys

from settings import SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE
from settings import FPS
from sprites import Player, Wall
from tile_map import Camera


class Game:
    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Top Down Shooter')
        self.clock = pygame.time.Clock()
        pygame.key.set_repeat(50, 100)
        self.load_data()

    'Loading images into game'
    def load_data(self):
        game_folder = path.dirname(__file__)
        self.map_data = []

        with open(path.join(game_folder, 'tile_map.txt'), 'rt') as f:
            for line in f:
                self.map_data.append(line)
            print(self.map_data)

    'Initializing all variables and do all the setup for the game'
    def new(self):
        self.all_sprites = pygame.sprite.Group()
        self.walls = pygame.sprite.Group()
        for row, tiles in enumerate(self.map_data):
            for col, tile in enumerate(tiles):
                if tile == '1':
                    Wall(self, col, row)
                if tile == 'P':
                    self.player = Player(self, col, row)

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

    def show_start_screen(self):
        pass

    def show_go_screen(self):
        pass


    def draw_grid(self):
        for x in range(0, SCREEN_WIDTH, TILE_SIZE):
            pygame.draw.line(self.display_surface, (0, 0, 0), (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, TILE_SIZE):
            pygame.draw.line(self.display_surface, (0, 0, 0), (0, y), (SCREEN_WIDTH, y))

    def update(self):
        self.all_sprites.update()

    def draw(self):
        self.display_surface.fill((57, 150, 82))
        self.draw_grid()
        self.all_sprites.draw(self.display_surface)
        pygame.display.flip()

    def run(self):
        self.running = True

        while self.running:
            self.dt = self.clock.tick(FPS) / 1000
            self.events()
            self.update()
            self.draw()

if __name__ == '__main__':
    game = Game()
    game.show_start_screen()

    game.new()
    game.run()
    game.show_go_screen()
