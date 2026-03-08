import sys
import os
import pygame
import random
import math

from scripts.entities import PhysicsEntity, Player, Enemy
from scripts.utils import load_images, load_image, Animation
from scripts.tilemap import Tilemap
from scripts.clouds import Clouds
from scripts.particle import Particle
from scripts.spark import Spark
from scripts.start_screen import show_start_screen_with_music



class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.original_image = pygame.image.load("images/coins/coin.png").convert_alpha()
        self.original_image = pygame.transform.scale(self.original_image, (12, 12))
        self.image = self.original_image
        self.rect = self.image.get_rect(center=(x, y))
        self.angle = 0

    def update(self):
        self.angle = (self.angle + 5) % 360
        self.image = pygame.transform.rotozoom(self.original_image, self.angle, 1)
        self.rect = self.image.get_rect(center=self.rect.center)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((640, 480))
        self.display = pygame.Surface((320, 240), pygame.SRCALPHA)
        self.display_2 = pygame.Surface((320, 240))
        pygame.display.set_caption("Retro Shinobi")
        self.clock = pygame.time.Clock()

        self.sfx = {
            'jump': pygame.mixer.Sound('audio/jump.wav'),
            'dash': pygame.mixer.Sound('audio/dash.wav'),
            'hit': pygame.mixer.Sound('audio/hit.wav'),
            'shoot': pygame.mixer.Sound('audio/shoot.wav'),
            'ambience': pygame.mixer.Sound('audio/ambience.wav'),
        }

        self.sfx['ambience'].set_volume(0.2)
        self.sfx['shoot'].set_volume(0.4)
        self.sfx['hit'].set_volume(0.8)
        self.sfx['dash'].set_volume(0.3)
        self.sfx['jump'].set_volume(0.7)

        show_start_screen_with_music()

        self.movement = [False, False]
        self.state = "playing" 

        self.assets = {
            'decor': load_images('tiles/decor'),
            'grass': load_images('tiles/grass'),
            'large_decor': load_images('tiles/large_decor'),
            'stone': load_images('tiles/stone'),
            'player': load_image('entities/player.png'),
            'background': load_image('background.png'),
            'clouds': load_images('clouds'),
            'enemy/idle': Animation(load_images('entities/enemy/idle'), img_dur=6),
            'enemy/run': Animation(load_images('entities/enemy/run'), img_dur=4),
            'player/idle': Animation(load_images('entities/player/idle'), img_dur=6),
            'player/run': Animation(load_images('entities/player/run'), img_dur=4),
            'player/jump': Animation(load_images('entities/player/jump')),
            'player/slide': Animation(load_images('entities/player/slide')),
            'player/wall_slide': Animation(load_images('entities/player/wall_slide')),
            'particle/leaf': Animation(load_images('particles/leaf'), img_dur=20, loop=False),
            'particle/particle': Animation(load_images('particles/particle'), img_dur=6, loop=False),
            'gun': load_image('gun.png'),
            'projectile': load_image('projectile.png'),
        }


        self.clouds = Clouds(self.assets['clouds'], count=16)
        self.player = Player(self, (50, 50), (8, 15))
        self.tilemap = Tilemap(self, tile_size=16)
        self.level = 0
        self.load_level(self.level)
        self.screenshake = 0
        self.score = 0
    
    def load_level(self, map_id):
        self.tilemap.load('maps/' + str(map_id) + '.json')
        self.leaf_spawners = []
        for tree in self.tilemap.extract([('large_decor', 2)], keep=True):
            self.leaf_spawners.append(pygame.Rect(4 + tree['pos'][0], 4 + tree['pos'][1], 23, 13))

        self.enemies = []
        for spawner in self.tilemap.extract([('spawners', 0), ('spawners', 1)]):
            if spawner['variant'] == 0:
                self.player.pos = spawner['pos']
                self.player.air_time = 0
            else:
                self.enemies.append(Enemy(self, spawner['pos'], (8, 15)))

        self.projectiles = []
        self.particles = []
        self.sparks = []
        self.scroll = [0, 0]
        self.dead = 0
        self.transistion = -30
        self.coin_group = pygame.sprite.Group()

        ground_tiles = self.tilemap.extract([('grass', 0), ('grass', 1), ('grass', 2)], keep=True)
        for tile in ground_tiles:
            x, y = tile['pos']
            if random.random() < 0.5:
                coin_y = y - 20
                self.coin_group.add(Coin(x + 8, coin_y))

    def show_message_screen(self, title, subtitle, button_image_path, button_action):
        button_rect = pygame.Rect(0, 0, 100, 100)
        button_rect.center = (320, 380)

        try:
            button_img = pygame.image.load(button_image_path).convert_alpha()
            button_img = pygame.transform.scale(button_img, (100, 100))
        except Exception:
            button_img = None

        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if button_rect.collidepoint(event.pos):
                        waiting = False
                        button_action()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    waiting = False

            self.screen.fill((0, 0, 0))
            font_big = pygame.font.Font(None, 72)
            font_small = pygame.font.Font(None, 36)
            text1 = font_big.render(title, True, (255, 255, 255))
            text2 = font_small.render(subtitle, True, (255, 255, 0))
            text3 = font_small.render(f"Score: {self.score}", True, (255, 255, 255))

            self.screen.blit(text1, text1.get_rect(center=(320, 150)))
            self.screen.blit(text2, text2.get_rect(center=(320, 220)))
            self.screen.blit(text3, text3.get_rect(center=(320, 280)))

            if button_img:
                self.screen.blit(button_img, button_rect)
            else:
                pygame.draw.circle(self.screen, (255, 255, 255), button_rect.center, 46, 4)
                cx, cy = button_rect.center
                pygame.draw.polygon(self.screen, (255, 255, 255),
                                    [(cx-10, cy-14), (cx+18, cy), (cx-10, cy+14)])

            pygame.display.flip()
            self.clock.tick(60)



    def run(self):
        pygame.mixer.music.load('audio/music.wav')
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        self.sfx['ambience'].play(-1)

        while True:
            if self.state == "playing":
                self.playing_loop()

            elif self.state == "level_complete":
                self.show_message_screen(
                    "Level Complete!",
                    "Good Job!",
                    "images/icons/next.png",
                    lambda: self.next_level()
                )

            elif self.state == "game_over":
                self.show_message_screen(
                    "You Lost!",
                    "Try Again!",
                    "images/icons/replay.png",
                    lambda: self.replay_level()
                )


    def next_level(self):
        self.level = min(self.level + 1, len(os.listdir('maps/')) - 1)
        self.load_level(self.level)
        self.score = 0
        self.state = "playing"

    def replay_level(self):
        self.load_level(self.level)
        self.score = 0
        self.state = "playing"
        try:
            pygame.mixer.music.load('audio/music.wav')
            pygame.mixer.music.set_volume(0.5)
            pygame.mixer.music.play(-1)
            self.sfx['ambience'].play(-1)
        except Exception:
            pass

    def playing_loop(self):
        self.display.fill((0, 0, 0, 0))
        self.display_2.blit(self.assets['background'], (0, 0))
        self.screenshake = max(0, self.screenshake - 1)

        if not len(self.enemies):
            self.state = "level_complete"
            return

        if self.dead:
            self.dead += 1
            if self.dead > 40:
                self.state = "game_over"
                return


        self.scroll[0] += (self.player.rect().centerx - self.display.get_width() / 2 - self.scroll[0]) / 30
        self.scroll[1] += (self.player.rect().centery - self.display.get_height() / 2 - self.scroll[1]) / 30
        render_scroll = (int(self.scroll[0]), int(self.scroll[1]))

        self.clouds.update()
        self.clouds.render(self.display, offset=render_scroll)
        self.tilemap.render(self.display, offset=render_scroll)

        for enemy in self.enemies.copy():
            kill = enemy.update(self.tilemap, (0, 0))
            enemy.render(self.display, offset=render_scroll)
            if kill:
                for i in range(16):
                    angle = random.uniform(0, math.pi * 2)
                    speed = random.uniform(2, 6)
                    self.sparks.append(Spark(enemy.rect().center, angle, speed))
                self.enemies.remove(enemy)


        if not self.dead:
            self.player.update(self.tilemap, (self.movement[1] - self.movement[0], 0))
            self.player.render(self.display, offset=render_scroll)
            self.coin_group.update()

        for coin in self.coin_group:
            self.display.blit(coin.image, (coin.rect.x - render_scroll[0], coin.rect.y - render_scroll[1]))

        player_rect = self.player.rect()
        for coin in self.coin_group.copy():
            if player_rect.colliderect(coin.rect):
                self.coin_group.remove(coin)
                self.score += 1
        for projectile in self.projectiles.copy():
            projectile[0][0] += projectile[1]
            projectile[2] += 1
            img = self.assets['projectile']
            self.display.blit(
                img,
                (
                    projectile[0][0] - img.get_width() / 2 - render_scroll[0],
                    projectile[0][1] - img.get_height() / 2 - render_scroll[1],
                ),
            )

            if self.tilemap.solid_check(projectile[0]):
                self.projectiles.remove(projectile)
                for i in range(12):  
                    angle = random.uniform(0, math.pi * 2)
                    speed = random.uniform(2, 6)
                    self.sparks.append(Spark(projectile[0], angle, speed))

            elif projectile[2] > 360:
                self.projectiles.remove(projectile)

            elif abs(self.player.dashing) < 50:
                if self.player.rect().collidepoint(projectile[0]):
                    self.projectiles.remove(projectile)
                    self.dead += 1
                    self.sfx['hit'].play()
                    self.screenshake = max(16, self.screenshake)
                    for i in range(30):
                        angle = random.random() * math.pi * 2
                        speed = random.random() * 5
                        self.sparks.append(Spark(self.player.rect().center, angle, 2 + random.random()))
                        self.particles.append(
                            Particle(
                                self,
                                'particle',
                                self.player.rect().center,
                                velocity=[
                                    math.cos(angle + math.pi) * speed * 0.5,
                                    math.sin(angle + math.pi) * speed * 0.5,
                                ],
                                frame=random.randint(0, 7),
                            )
                        )

                

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.movement[0] = True
                if event.key == pygame.K_RIGHT:
                    self.movement[1] = True
                if event.key == pygame.K_UP:
                    if self.player.jump():
                        self.sfx['jump'].play()
                if event.key == pygame.K_x:
                    self.player.dash()
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_LEFT:
                    self.movement[0] = False
                if event.key == pygame.K_RIGHT:
                    self.movement[1] = False

        font = pygame.font.Font(None, 36)
        score_text = font.render(f"Score: {self.score}", True, (255, 255, 255))
        for spark in self.sparks.copy():
            kill = spark.update()
            spark.render(self.display, offset=render_scroll)
            if kill:
                self.sparks.remove(spark)

        for particle in self.particles.copy():
            kill = particle.update()
            particle.render(self.display, offset=render_scroll)
            if kill:
                self.particles.remove(particle)
        self.display_2.blit(self.display, (0, 0))
        

        screenshake_offset = (
            random.random() * self.screenshake - self.screenshake / 2,
            random.random() * self.screenshake - self.screenshake / 2,
        )
        self.screen.blit(pygame.transform.scale(self.display_2, self.screen.get_size()), screenshake_offset)
        self.screen.blit(score_text, (20, 20))
        pygame.display.update()
        self.clock.tick(60)


Game().run()
