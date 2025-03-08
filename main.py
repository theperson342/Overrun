import pygame
import sys

from settings import SCREEN_WIDTH, SCREEN_HEIGHT
from settings import FPS
from sprites import Player, Wall


class Game:
    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Top Down Shooter')
        self.clock = pygame.time.Clock()

    'Loading images into game'
    def load_data(self):
        pass
    'Initializing all variables and do all the setup for the game'
    def new(self):
        self.all_sprites = pygame.sprite.Group()
        self.walls = pygame.sprite.Group()
        self.player = Player(self, 10, 10)
        for x in range(10, 20):
            Wall(self, x, 5)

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
                if event.key == pygame.K_w:
                    self.player.move(change_of_y=-1)
                if event.key == pygame.K_a:
                    self.player.move(change_of_x=-1)
                if event.key == pygame.K_s:
                    self.player.move(change_of_y=1)
                if event.key == pygame.K_d:
                    self.player.move(change_of_x=1)

    def show_start_screen(self):
        pass

    def show_go_screen(self):
        pass


    def update(self):
        self.all_sprites.update()

    def draw(self):
        self.display_surface.fill((57, 150, 82))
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
