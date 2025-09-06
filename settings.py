import pygame

vec = pygame.math.Vector2

SCREEN_WIDTH = 1120
SCREEN_HEIGHT = 630
FPS = 60
TILE_SIZE: int = 64
PLAYER_SPEED = 150
PLAYER_IMAGE = 'hitman1_machine.png'
PLAYER_ROT_SPEED = 250
PLAYER_HIT_RECT = pygame.Rect(0, 0, 35, 35)
BARREL_OFFSET = vec(30, 10)
PLAYER_HEALTH = 100

WALL_IMAGE = 'tile_42.png'

MOB_IMAGE = 'zoimbie1_hold.png'
MOB_HEALTH = 100
MOB_DAMAGE = 5
MOB_KNOCKBACK = 10
AVOID_RADIUS = 50
DETECT_RADIUS = 400

MOB_HIT_RECT = pygame.Rect(0, 0, 30, 30)

BULLET_IMAGE = 'pellet.png'
SPLAT_IMAGE = 'splat_red.png'
WEAPONS = {}
WEAPONS['Pistol'] = {
    'bullet_speed': 650,
    'bullet_lifetime': 1000,
    'bullet_rate': 300,
    'kickback': 1,
    'bullet_spread': 3,
    'bullet_damage': 20,
    'bullet_size': 'lg',
    'bullet_count': 1,
    'pen': 1,
    'magazine_size': 15,
    'bullets_left': 15,
    'extra_clips': 3,
    'reload_time': 1500
}

WEAPONS['Shotgun'] = {
    'bullet_speed': 500,
    'bullet_lifetime': 750,
    'bullet_rate': 1000,
    'kickback': 10,
    'bullet_spread': 7.5,
    'bullet_damage': 15,
    'bullet_size': 'sm',
    'bullet_count': 10,
    'pen': 5,
    'magazine_size': 5,
    'bullets_left': 5,
    'extra_clips': 3,
    'reload_time': 2000
}

DAMAGE_ALPHA = [i for i in range(0, 255, 55)]
NIGHT_COLOR = (20, 20, 20)
LIGHT_RADIUS = (500, 500)
LIGHT_MASK = 'light_350_soft.png'

BAR_LENGTH = 100
BAR_HEIGHT = 20

MUZZLE_FLASHES = ['whitePuff15.png', 'whitePuff16.png', 'whitePuff17.png']
FLASH_DURATION = 40

WALL_LAYER = 1
ITEMS_LAYER = 1
MOB_LAYER = 2
PLAYER_LAYER = 2
BULLET_LAYER = 3
EFFECTS_LAYER = 4

ITEM_IMAGES = {
    'Health': 'MiniHealthPack.png',
    'Pistol': 'pistol2-1.png',
    'Shotgun': 'shotgun.png'
}
MINI_HEALTH_PACK_AMOUNT = 20
BOB_RANGE = 15
BOB_SPEED = 0.4

BG_MUSIC = 'espionage.ogg'
PLAYER_HIT_SOUNDS = ['player/8.wav', 'player/9.wav', 'player/10.wav',
                     'player/11.wav', 'player/12.wav', 'player/13.wav',
                     'player/14.wav']
ZOMBIE_SOUNDS = ['zombie-roar-7.wav']
ZOMBIE_HIT_SOUNDS = ['mobs/splat-15.wav']
GUN_SOUNDS = {
    'Pistol': ['pistol.wav'],
    'Assault': ['sfx_weapon_singleshot2.wav'],
    'Shotgun': ['shotgun.wav']
}
EFFECTS_SOUNDS = {
    'health': 'health_pack.wav',
    'level_start': 'level_start.wav',
    'gun_pickup': 'gun_pickup.wav'
}