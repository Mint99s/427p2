import pygame
import random
import math
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    ENEMY_TYPES, POWERUP_TYPES,
    RED, GREEN, YELLOW, CYAN, ORANGE, WHITE
)
from utils import (
    create_plane_surface, create_bullet_surface,
    create_missile_surface, create_laser_surface,
    create_powerup_surface, create_explosion_frame,
    create_shield_surface
)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, speed, damage, color, is_player=True, bullet_type="normal"):
        super().__init__()
        self.is_player = is_player
        self.damage = damage
        self.speed = speed
        self.bullet_type = bullet_type
        
        if is_player:
            if bullet_type == "laser":
                self.width = 8
                self.height = 25
            else:
                self.width = 6
                self.height = 16
        else:
            self.width = 8
            self.height = 10
        
        self.image = create_bullet_surface(self.width, self.height, color, is_player, bullet_type)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        self.radius = min(self.width, self.height) // 2
    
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
        self.damage = damage
        
        self.width = 24
        self.height = SCREEN_HEIGHT
        self.image = create_laser_surface(self.width, self.height, CYAN)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.top = y
        
        self.radius = self.width // 2
        self.lifetime = 400
        self.created_time = pygame.time.get_ticks()
    
    def update(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.created_time > self.lifetime:
            self.kill()

class Missile(pygame.sprite.Sprite):
    def __init__(self, x, y, damage, target_group=None):
        super().__init__()
        self.damage = damage
        self.speed = 12
        self.target_group = target_group
        self.target = None
        self.turn_speed = 4
        
        self.width = 10
        self.height = 20
        self.image = create_missile_surface(self.width, self.height, ORANGE)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        
        self.radius = min(self.width, self.height) // 2
    
    def update(self):
        if not self.target or not self.target.alive():
            if self.target_group:
                closest = None
                min_dist_sq = float('inf')
                for enemy in self.target_group:
                    dx = enemy.rect.centerx - self.rect.centerx
                    dy = enemy.rect.centery - self.rect.centery
                    dist_sq = dx * dx + dy * dy
                    if dist_sq < min_dist_sq:
                        min_dist_sq = dist_sq
                        closest = enemy
                self.target = closest
        
        if self.target and self.target.alive():
            target_dx = self.target.rect.centerx - self.rect.centerx
            if abs(target_dx) > 2:
                if target_dx > 0:
                    self.rect.x += min(self.turn_speed, target_dx)
                else:
                    self.rect.x -= min(self.turn_speed, -target_dx)
        
        self.rect.y -= self.speed
        
        if self.rect.bottom < 0:
            self.kill()

class Enemy(pygame.sprite.Sprite):
    def __init__(self, enemy_type, difficulty_multiplier=1.0):
        super().__init__()
        self.enemy_type = enemy_type
        self.config = ENEMY_TYPES[enemy_type]
        
        self.base_health = self.config["health"]
        self.health = int(self.base_health * difficulty_multiplier)
        self.max_health = self.health
        self.base_speed = self.config["speed"]
        self.speed = int(self.base_speed * min(difficulty_multiplier, 1.8))
        self.score = self.config["score"]
        self.damage = self.config["damage"]
        self.fire_rate = self.config["fire_rate"]
        self.color = self.config["color"]
        self.size = self.config["size"]
        
        self.width = self.size[0]
        self.height = self.size[1]
        
        self.image = create_plane_surface(self.width, self.height, self.color, is_player=False)
        self.rect = self.image.get_rect()
        
        self.rect.x = random.randint(0, max(0, SCREEN_WIDTH - self.width))
        self.rect.y = -self.height
        
        self.last_fire_time = 0
        self.move_direction = random.choice([-1, 1])
        self.move_timer = 0
        self.target_x = self.rect.x
        
        self.radius = min(self.width, self.height) // 3
    
    def update(self):
        self.rect.y += self.speed
        
        if self.enemy_type in ["medium", "large", "boss"]:
            self.move_timer += 1
            if self.move_timer > 90:
                self.move_timer = 0
                if random.random() < 0.4:
                    self.move_direction *= -1
                    self.target_x = self.rect.x + self.move_direction * random.randint(50, 150)
            
            dx = self.target_x - self.rect.x
            if abs(dx) > 1:
                move_amount = min(abs(dx), self.speed * 2)
                if dx > 0:
                    self.rect.x += move_amount
                else:
                    self.rect.x -= move_amount
            
            if self.rect.left <= 0:
                self.rect.left = 0
                self.move_direction = 1
                self.target_x = random.randint(0, SCREEN_WIDTH - self.width)
            if self.rect.right >= SCREEN_WIDTH:
                self.rect.right = SCREEN_WIDTH
                self.move_direction = -1
                self.target_x = random.randint(0, SCREEN_WIDTH - self.width)
        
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
        
        self.size = 32
        self.color = self.config["color"]
        self.icon = self.config["icon"]
        
        self.image = create_powerup_surface(self.size, self.color, self.icon, pulse=False)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        self.speed = 2
        self.effect = self.config["effect"]
        self.value = self.config["value"]
        self.duration = self.config["duration"]
        
        self.radius = self.size // 2
        self.pulse_timer = 0
    
    def update(self):
        self.rect.y += self.speed
        
        self.pulse_timer += 1
        if self.pulse_timer % 10 == 0:
            self.image = create_powerup_surface(self.size, self.color, self.icon, pulse=True)
        
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

class Explosion(pygame.sprite.Sprite):
    def __init__(self, x, y, size="small"):
        super().__init__()
        
        if size == "small":
            self.max_size = 35
            self.frame_count = 10
        elif size == "medium":
            self.max_size = 55
            self.frame_count = 12
        else:
            self.max_size = 90
            self.frame_count = 15
        
        self.current_frame = 0
        self.frame_rate = 40
        self.last_update = pygame.time.get_ticks()
        
        self.x = x
        self.y = y
        
        self._update_image()
    
    def _update_image(self):
        progress = self.current_frame / self.frame_count
        size = int(self.max_size * (0.5 + progress * 0.5))
        self.image = create_explosion_frame(size, progress)
        self.rect = self.image.get_rect(center=(self.x, self.y))
    
    def update(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_update > self.frame_rate:
            self.last_update = current_time
            self.current_frame += 1
            
            if self.current_frame >= self.frame_count:
                self.kill()
            else:
                self._update_image()

class PlayerShield(pygame.sprite.Sprite):
    def __init__(self, player, duration, health):
        super().__init__()
        self.player = player
        self.duration = duration
        self.health = health
        self.max_health = health
        self.created_time = pygame.time.get_ticks()
        
        self.radius = player.rect.width // 2 + 12
        self._update_image()
        
        self.radius = int(self.radius * 0.7)
    
    def _update_image(self):
        health_percent = self.health / self.max_health if self.max_health > 0 else 0
        self.image = create_shield_surface(int(self.radius * 1.5), CYAN, health_percent)
        self.rect = self.image.get_rect()
        self.rect.center = self.player.rect.center
    
    def update(self):
        self.rect.center = self.player.rect.center
        
        current_time = pygame.time.get_ticks()
        if current_time - self.created_time > self.duration or self.health <= 0:
            self.kill()
        
        self._update_image()
    
    def take_damage(self, damage):
        self.health -= damage
        if self.health <= 0:
            return True
        return False
