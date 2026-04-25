import random
import pygame

from persistence import add_score

WIDTH, HEIGHT = 400, 600
FPS = 60
FINISH_DISTANCE = 3000

WHITE = (255, 255, 255)
BLACK = (10, 10, 10)
GRAY = (70, 70, 70)
LIGHT_GRAY = (160, 160, 160)
RED = (220, 60, 60)
BLUE = (50, 120, 255)
GREEN = (50, 190, 90)
YELLOW = (240, 210, 60)
ORANGE = (255, 150, 40)
PURPLE = (160, 80, 230)

ROAD_LEFT = 50
ROAD_RIGHT = 350
LANES = [90, 160, 230, 300]


class Player(pygame.sprite.Sprite):
    def __init__(self, color):
        super().__init__()
        self.image = pygame.Surface((40, 60))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2
        self.rect.bottom = HEIGHT - 15
        self.speed = 6

    def update(self):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            self.rect.move_ip(-self.speed, 0)
        if keys[pygame.K_RIGHT]:
            self.rect.move_ip(self.speed, 0)
        if keys[pygame.K_UP]:
            self.rect.move_ip(0, -self.speed)
        if keys[pygame.K_DOWN]:
            self.rect.move_ip(0, self.speed)

        if self.rect.left < ROAD_LEFT:
            self.rect.left = ROAD_LEFT
        if self.rect.right > ROAD_RIGHT:
            self.rect.right = ROAD_RIGHT
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > HEIGHT:
            self.rect.bottom = HEIGHT


class Enemy(pygame.sprite.Sprite):
    def __init__(self, speed, player_rect):
        super().__init__()
        self.image = pygame.Surface((40, 60))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.speed = speed
        self.player_rect = player_rect
        self.reset()

    def reset(self):
        lane = random.choice(LANES)

        while abs(lane - self.player_rect.centerx) < 45:
            lane = random.choice(LANES)

        self.rect.centerx = lane
        self.rect.bottom = random.randint(-500, -80)

    def update(self):
        self.rect.move_ip(0, self.speed)

        if self.rect.top > HEIGHT:
            self.reset()


class Coin(pygame.sprite.Sprite):
    def __init__(self, speed):
        super().__init__()
        self.size = 22
        self.weight = 1
        self.speed = speed
        self.image = pygame.Surface((self.size, self.size))
        self.rect = self.image.get_rect()
        self.reset()

    def reset(self):
        self.weight = random.choice([1, 2, 5])

        if self.weight == 1:
            color = YELLOW
        elif self.weight == 2:
            color = ORANGE
        else:
            color = GREEN

        self.image = pygame.Surface((self.size, self.size))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.centerx = random.choice(LANES)
        self.rect.bottom = random.randint(-700, -50)

    def update(self):
        self.rect.move_ip(0, self.speed)

        if self.rect.top > HEIGHT:
            self.reset()


class Obstacle(pygame.sprite.Sprite):
    def __init__(self, speed, player_rect):
        super().__init__()
        self.speed = speed
        self.player_rect = player_rect
        self.kind = random.choice(["barrier", "oil", "pothole", "slow"])
        self.image = pygame.Surface((50, 30))
        self.rect = self.image.get_rect()
        self.reset()

    def reset(self):
        self.kind = random.choice(["barrier", "oil", "pothole", "slow"])

        if self.kind == "barrier":
            color = RED
        elif self.kind == "oil":
            color = BLACK
        elif self.kind == "pothole":
            color = GRAY
        else:
            color = ORANGE

        self.image = pygame.Surface((50, 30))
        self.image.fill(color)
        self.rect = self.image.get_rect()

        lane = random.choice(LANES)

        while abs(lane - self.player_rect.centerx) < 45:
            lane = random.choice(LANES)

        self.rect.centerx = lane
        self.rect.bottom = random.randint(-900, -100)

    def update(self):
        self.rect.move_ip(0, self.speed)

        if self.rect.top > HEIGHT:
            self.reset()


class PowerUp(pygame.sprite.Sprite):
    def __init__(self, speed):
        super().__init__()
        self.kind = random.choice(["nitro", "shield", "repair"])
        self.speed = speed
        self.spawn_time = pygame.time.get_ticks()
        self.image = pygame.Surface((32, 32))
        self.rect = self.image.get_rect()
        self.reset()

    def reset(self):
        self.kind = random.choice(["nitro", "shield", "repair"])

        if self.kind == "nitro":
            color = BLUE
        elif self.kind == "shield":
            color = GREEN
        else:
            color = PURPLE

        self.image = pygame.Surface((32, 32))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.centerx = random.choice(LANES)
        self.rect.bottom = random.randint(-1800, -700)
        self.spawn_time = pygame.time.get_ticks()

    def update(self):
        self.rect.move_ip(0, self.speed)

        if self.rect.top > HEIGHT:
            self.reset()


class RoadEvent(pygame.sprite.Sprite):
    def __init__(self, speed):
        super().__init__()
        self.speed = speed
        self.kind = random.choice(["move", "boost"])
        self.direction = 1
        self.image = pygame.Surface((70, 25))
        self.rect = self.image.get_rect()
        self.reset()

    def reset(self):
        self.kind = random.choice(["move", "boost"])

        if self.kind == "move":
            self.image = pygame.Surface((80, 25))
            self.image.fill(RED)
            self.rect = self.image.get_rect()
            self.rect.centerx = WIDTH // 2
        else:
            self.image = pygame.Surface((60, 25))
            self.image.fill(BLUE)
            self.rect = self.image.get_rect()
            self.rect.centerx = random.choice(LANES)

        self.rect.bottom = random.randint(-2200, -1000)

    def update(self):
        self.rect.move_ip(0, self.speed)

        if self.kind == "move":
            self.rect.move_ip(self.direction * 3, 0)

            if self.rect.left < ROAD_LEFT or self.rect.right > ROAD_RIGHT:
                self.direction *= -1

        if self.rect.top > HEIGHT:
            self.reset()


class RacerGame:
    def __init__(self, screen, clock, settings, username):
        self.screen = screen
        self.clock = clock
        self.settings = settings
        self.username = username

        self.font_big = pygame.font.SysFont("Verdana", 42)
        self.font_small = pygame.font.SysFont("Verdana", 16)

        self.base_speed = {"easy": 4, "normal": 5, "hard": 6}.get(settings["difficulty"], 5)
        self.speed = self.base_speed

        colors = {
            "blue": BLUE,
            "red": RED,
            "green": GREEN
        }

        self.player = Player(colors.get(settings["car_color"], BLUE))

        self.all_sprites = pygame.sprite.Group()
        self.enemy_sprites = pygame.sprite.Group()
        self.coin_sprites = pygame.sprite.Group()
        self.obstacle_sprites = pygame.sprite.Group()
        self.powerup_sprites = pygame.sprite.Group()
        self.event_sprites = pygame.sprite.Group()

        self.all_sprites.add(self.player)

        self.enemy_count = {"easy": 2, "normal": 3, "hard": 4}.get(settings["difficulty"], 3)
        self.obstacle_count = {"easy": 1, "normal": 2, "hard": 3}.get(settings["difficulty"], 2)

        for _ in range(self.enemy_count):
            enemy = Enemy(self.speed, self.player.rect)
            self.enemy_sprites.add(enemy)
            self.all_sprites.add(enemy)

        for _ in range(3):
            coin = Coin(self.speed)
            self.coin_sprites.add(coin)
            self.all_sprites.add(coin)

        for _ in range(self.obstacle_count):
            obstacle = Obstacle(self.speed, self.player.rect)
            self.obstacle_sprites.add(obstacle)
            self.all_sprites.add(obstacle)

        powerup = PowerUp(self.speed)
        self.powerup_sprites.add(powerup)
        self.all_sprites.add(powerup)

        road_event = RoadEvent(self.speed)
        self.event_sprites.add(road_event)
        self.all_sprites.add(road_event)

        self.fix_overlapping_spawns()

        self.score = 0
        self.coins = 0
        self.coin_score = 0
        self.distance = 0
        self.last_speed_step = 0

        self.active_power = None
        self.power_end_time = 0
        self.shield_hits = 0

        self.finished = False
        self.game_over = False
        self.saved = False
        self.road_offset = 0

    def update_sprite_speeds(self):
        for sprite in self.enemy_sprites:
            sprite.speed = self.speed
        for sprite in self.coin_sprites:
            sprite.speed = self.speed
        for sprite in self.obstacle_sprites:
            sprite.speed = self.speed
        for sprite in self.powerup_sprites:
            sprite.speed = self.speed
        for sprite in self.event_sprites:
            sprite.speed = self.speed

    def fix_overlapping_spawns(self):
        sprites = []

        for group in [
            self.enemy_sprites,
            self.coin_sprites,
            self.obstacle_sprites,
            self.powerup_sprites,
            self.event_sprites
        ]:
            sprites.extend(group.sprites())

        for i in range(len(sprites)):
            for j in range(i + 1, len(sprites)):
                first = sprites[i]
                second = sprites[j]

                if first.rect.colliderect(second.rect.inflate(20, 70)):
                    second.rect.centerx = random.choice(LANES)
                    second.rect.bottom -= random.randint(120, 260)

                    if second.rect.bottom > -50:
                        second.rect.bottom = random.randint(-900, -100)

    def apply_powerup(self, kind):
        now = pygame.time.get_ticks()

        if kind == "nitro":
            self.active_power = "nitro"
            self.power_end_time = now + 4000
            self.score += 50

        elif kind == "shield":
            self.active_power = "shield"
            self.shield_hits = 1
            self.score += 40

        elif kind == "repair":
            if len(self.obstacle_sprites) > 0:
                obstacle = random.choice(self.obstacle_sprites.sprites())
                obstacle.reset()
            self.score += 60

    def crash(self):
        if self.active_power == "shield" and self.shield_hits > 0:
            self.shield_hits -= 1
            self.active_power = None

            for enemy in pygame.sprite.spritecollide(self.player, self.enemy_sprites, False):
                enemy.reset()

            for obstacle in pygame.sprite.spritecollide(self.player, self.obstacle_sprites, False):
                obstacle.reset()

            self.fix_overlapping_spawns()
            return

        self.game_over = True

    def check_collisions(self):
        collected_coins = pygame.sprite.spritecollide(self.player, self.coin_sprites, False)

        for coin in collected_coins:
            self.coins += coin.weight
            self.coin_score += coin.weight * 20
            coin.reset()
            self.fix_overlapping_spawns()

        collected_powerups = pygame.sprite.spritecollide(self.player, self.powerup_sprites, False)

        for powerup in collected_powerups:
            self.apply_powerup(powerup.kind)
            powerup.reset()
            self.fix_overlapping_spawns()

        for obstacle in pygame.sprite.spritecollide(self.player, self.obstacle_sprites, False):
            if obstacle.kind == "slow":
                self.speed = max(3, self.speed - 1)
                obstacle.reset()
                self.fix_overlapping_spawns()
            else:
                self.crash()
                return

        for event in pygame.sprite.spritecollide(self.player, self.event_sprites, False):
            if event.kind == "boost":
                self.active_power = "nitro"
                self.power_end_time = pygame.time.get_ticks() + 3000
                event.reset()
                self.fix_overlapping_spawns()
            else:
                self.crash()
                return

        if pygame.sprite.spritecollideany(self.player, self.enemy_sprites):
            self.crash()

    def update_progress(self):
        now = pygame.time.get_ticks()

        if self.active_power == "nitro":
            if now < self.power_end_time:
                self.speed = self.base_speed + 4 + int(self.distance // 700)
            else:
                self.active_power = None
                self.speed = self.base_speed + int(self.distance // 700)
        else:
            self.speed = self.base_speed + int(self.distance // 700)

        current_step = self.coins // 5

        if current_step > self.last_speed_step:
            self.base_speed += 1
            self.last_speed_step = current_step

        self.distance += self.speed * 0.15
        self.score = int(self.coin_score + self.distance * 0.4)

        if self.distance >= FINISH_DISTANCE:
            self.finished = True
            self.game_over = True

        self.update_sprite_speeds()

    def save_result(self):
        if not self.saved:
            add_score(self.username, self.score, int(self.distance), self.coins)
            self.saved = True

    def draw_road(self):
        self.screen.fill((25, 110, 45))
        pygame.draw.rect(self.screen, GRAY, (ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, HEIGHT))

        for x in [125, 200, 275]:
            pygame.draw.line(self.screen, LIGHT_GRAY, (x, 0), (x, HEIGHT), 2)

        self.road_offset = (self.road_offset + self.speed) % 40

        for y in range(-40, HEIGHT, 40):
            pygame.draw.rect(self.screen, YELLOW, (WIDTH // 2 - 3, y + self.road_offset, 6, 25))

    def draw_labels(self):
        for coin in self.coin_sprites:
            text = self.font_small.render(str(coin.weight), True, BLACK)
            self.screen.blit(text, text.get_rect(center=coin.rect.center))

        for powerup in self.powerup_sprites:
            if powerup.kind == "nitro":
                label = "N"
            elif powerup.kind == "shield":
                label = "S"
            else:
                label = "R"

            text = self.font_small.render(label, True, WHITE)
            self.screen.blit(text, text.get_rect(center=powerup.rect.center))

        for obstacle in self.obstacle_sprites:
            if obstacle.kind == "barrier":
                label = "BAR"
            elif obstacle.kind == "oil":
                label = "OIL"
            elif obstacle.kind == "pothole":
                label = "HOLE"
            else:
                label = "SLOW"

            text = self.font_small.render(label, True, WHITE)
            self.screen.blit(text, text.get_rect(center=obstacle.rect.center))

        for event in self.event_sprites:
            label = "MOVE" if event.kind == "move" else "BOOST"
            text = self.font_small.render(label, True, WHITE)
            self.screen.blit(text, text.get_rect(center=event.rect.center))

    def draw_hud(self):
        remaining = max(0, FINISH_DISTANCE - int(self.distance))

        power_text = "None"

        if self.active_power == "nitro":
            left = max(0, (self.power_end_time - pygame.time.get_ticks()) // 1000)
            power_text = f"Nitro {left}s"
        elif self.active_power == "shield":
            power_text = "Shield"

        lines = [
            f"Name: {self.username}",
            f"Score: {self.score}",
            f"Coins: {self.coins}",
            f"Speed: {self.speed}",
            f"Distance: {int(self.distance)}m",
            f"Remaining: {remaining}m",
            f"Power: {power_text}"
        ]

        for i, line in enumerate(lines):
            text = self.font_small.render(line, True, WHITE)
            self.screen.blit(text, (8, 8 + i * 22))

    def draw_game_over(self):
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(220)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        title = "FINISH!" if self.finished else "GAME OVER"
        text = self.font_big.render(title, True, WHITE)
        self.screen.blit(text, text.get_rect(center=(WIDTH // 2, 190)))

        lines = [
            f"Score: {self.score}",
            f"Distance: {int(self.distance)}m",
            f"Coins: {self.coins}",
            "R - Retry",
            "M - Main Menu"
        ]

        for i, line in enumerate(lines):
            image = self.font_small.render(line, True, WHITE)
            self.screen.blit(image, image.get_rect(center=(WIDTH // 2, 260 + i * 32)))

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"

                if self.game_over and event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        return "retry"
                    if event.key == pygame.K_m:
                        return "menu"

            if not self.game_over:
                self.all_sprites.update()
                self.fix_overlapping_spawns()
                self.check_collisions()
                self.update_progress()
            else:
                self.save_result()

            self.draw_road()
            self.all_sprites.draw(self.screen)
            self.draw_labels()
            self.draw_hud()

            if self.active_power == "shield":
                pygame.draw.rect(self.screen, BLUE, self.player.rect.inflate(10, 10), 3)

            if self.game_over:
                self.draw_game_over()

            pygame.display.flip()
            self.clock.tick(FPS)