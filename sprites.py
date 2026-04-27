import pygame
import random
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    PLANE_TYPES, ENEMY_TYPES, POWERUP_TYPES,
    BLUE, GREEN, RED, YELLOW
)
from utils import (
    create_plane_surface, create_bullet_surface,
    create_powerup_surface
)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, speed, damage, color, is_player=True):
        super().__init__()
        self.width = 4 if is_player else 6
        self.height = 12 if is_player else 8
        self.image = create_bullet_surface(self.width, self.height, color, is_player)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y if is_player else y + self.height
        self.speed = speed
        self.damage = damage
        self.is_player = is_player
    
    def update(self):
        if self.is_player:
            self.rect.y -= self.speed
        else:
            self.rect.y += self.speed
        
        if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
            self.kill()

class LaserBeam(pygame.sprite.Sprite):
    def __init__(self, x, y, damage):
        super().__init__()
        self.width = 20
        self.height = SCREEN_HEIGHT
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.rect(self.image, (0, 200, 255, 200), (0, 0, self.width, self.height))
        pygame.draw.rect(self.image, (255, 255, 255, 255), (0, 0, self.width, self.height), 2)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.damage = damage
        self.lifetime = 500
        self.created_time = pygame.time.get_ticks()
    
    def update(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.created_time > self.lifetime:
            self.kill()

class Missile(pygame.sprite.Sprite):
    def __init__(self, x, y, damage, target_group):
        super().__init__()
        self.width = 8
        self.height = 16
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, (255, 100, 0), (0, 0, self.width, self.height))
        pygame.draw.ellipse(self.image, (255, 255, 255), (0, 0, self.width, self.height), 1)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speed = 10
        self.damage = damage
        self.target_group = target_group
        self.target = None
        self.turn_speed = 3
    
    def update(self):
        if not self.target or not self.target.alive():
            if self.target_group:
                closest = None
                min_distance = float('inf')
                for enemy in self.target_group:
                    distance = (enemy.rect.centerx - self.rect.centerx) ** 2 + (enemy.rect.centery - self.rect.centery) ** 2
                    if distance < min_distance:
                        min_distance = distance
                        closest = enemy
                self.target = closest
        
        if self.target and self.target.alive():
            dx = self.target.rect.centerx - self.rect.centerx
            dy = self.target.rect.centery - self.rect.centery
            
            if dx > 0:
                self.rect.x += min(self.turn_speed, dx)
            elif dx < 0:
                self.rect.x -= min(self.turn_speed, -dx)
        
        self.rect.y -= self.speed
        
        if self.rect.bottom < 0:
            self.kill()

class Enemy(pygame.sprite.Sprite):
    def __init__(self, enemy_type, difficulty_multiplier=1.0):
        super().__init__()
        self.enemy_type = enemy_type
        self.config = ENEMY_TYPES[enemy_type]
        
        self.health = int(self.config["health"] * difficulty_multiplier)
        self.max_health = self.health
        self.speed = int(self.config["speed"] * min(difficulty_multiplier, 1.5))
        self.score = self.config["score"]
        self.damage = self.config["damage"]
        self.fire_rate = self.config["fire_rate"]
        self.color = self.config["color"]
        
        if enemy_type == "small":
            self.width = 30
            self.height = 30
        elif enemy_type == "medium":
            self.width = 50
            self.height = 50
        elif enemy_type == "large":
            self.width = 70
            self.height = 70
        else:
            self.width = 100
            self.height = 100
        
        self.image = create_plane_surface(self.width, self.height, self.color, is_player=False)
        self.rect = self.image.get_rect()
        
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.rect.y = -self.height
        
        self.last_fire_time = 0
        self.move_direction = random.choice([-1, 1])
        self.move_timer = 0
    
    def update(self):
        self.rect.y += self.speed
        
        self.move_timer += 1
        if self.move_timer > 60:
            self.move_timer = 0
            if random.random() < 0.3:
                self.move_direction *= -1
        
        if self.enemy_type in ["medium", "large", "boss"]:
            self.rect.x += self.move_direction * 2
            
            if self.rect.left <= 0:
                self.rect.left = 0
                self.move_direction = 1
            if self.rect.right >= SCREEN_WIDTH:
                self.rect.right = SCREEN_WIDTH
                self.move_direction = -1
        
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()
    
    def can_fire(self, current_time):
        if self.fire_rate == 0:
            return False
        if current_time - self.last_fire_time > self.fire_rate:
            self.last_fire_time = current_time
            return True
        return False
    
    def take_damage(self, damage):
        self.health -= damage
        if self.health <= 0:
            return True
        return False

class PowerUp(pygame.sprite.Sprite):
    def __init__(self, powerup_type, x, y):
        super().__init__()
        self.powerup_type = powerup_type
        self.config = POWERUP_TYPES[powerup_type]
        
        self.size = 30
        self.image = create_powerup_surface(self.size, self.config["color"], powerup_type)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        self.speed = 2
        self.effect = self.config["effect"]
        self.value = self.config["value"]
        self.duration = self.config["duration"]
    
    def update(self):
        self.rect.y += self.speed
        
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

class Explosion(pygame.sprite.Sprite):
    def __init__(self, x, y, size="small"):
        super().__init__()
        self.size = size
        self.frame_images = []
        
        if size == "small":
            self.max_size = 30
            self.frame_count = 8
        elif size == "medium":
            self.max_size = 50
            self.frame_count = 10
        else:
            self.max_size = 80
            self.frame_count = 12
        
        for i in range(self.frame_count):
            frame_size = int(self.max_size * (i + 1) / self.frame_count)
            surface = pygame.Surface((frame_size, frame_size), pygame.SRCALPHA)
            alpha = int(255 * (1 - i / self.frame_count))
            
            color = (
                min(255, 255 - i * 20),
                min(255, 150 - i * 15),
                0,
                alpha
            )
            pygame.draw.circle(surface, color, (frame_size // 2, frame_size // 2), frame_size // 2 - 2)
            pygame.draw.circle(surface, (255, 255, 255, alpha), (frame_size // 2, frame_size // 2), frame_size // 2 - 2, 1)
            
            self.frame_images.append(surface)
        
        self.current_frame = 0
        self.image = self.frame_images[0]
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        
        self.frame_rate = 50
        self.last_update = pygame.time.get_ticks()
    
    def update(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_update > self.frame_rate:
            self.last_update = current_time
            self.current_frame += 1
            
            if self.current_frame >= self.frame_count:
                self.kill()
            else:
                old_center = self.rect.center
                self.image = self.frame_images[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.center = old_center

class PlayerShield(pygame.sprite.Sprite):
    def __init__(self, player, duration, health):
        super().__init__()
        self.player = player
        self.duration = duration
        self.health = health
        self.max_health = health
        self.created_time = pygame.time.get_ticks()
        
        self.radius = player.rect.width // 2 + 10
        self.image = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.update_position()
    
    def update_position(self):
        self.rect.center = self.player.rect.center
    
    def update(self):
        self.update_position()
        
        current_time = pygame.time.get_ticks()
        if current_time - self.created_time > self.duration or self.health <= 0:
            self.kill()
        
        self.image.fill((0, 0, 0, 0))
        alpha = int(200 * (self.health / self.max_health))
        pygame.draw.circle(self.image, (0, 200, 255, alpha), (self.radius, self.radius), self.radius - 2, 3)
    
    def take_damage(self, damage):
        self.health -= damage
        if self.health <= 0:
            return True
        return False
