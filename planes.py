import pygame
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    PLANE_TYPES, BLUE, GREEN, RED, CYAN, ORANGE
)
from utils import create_plane_surface
from sprites import Bullet, LaserBeam, Missile, PlayerShield

class PlayerPlane(pygame.sprite.Sprite):
    def __init__(self, plane_type):
        super().__init__()
        self.plane_type = plane_type
        self.config = PLANE_TYPES[plane_type]
        
        self.base_health = self.config["health"]
        self.health = self.base_health
        self.max_health = self.base_health
        self.base_speed = self.config["speed"]
        self.speed = self.base_speed
        self.base_fire_rate = self.config["fire_rate"]
        self.fire_rate = self.base_fire_rate
        self.damage = self.config["damage"]
        self.skill_name = self.config["skill"]
        self.skill_cooldown = self.config["skill_cooldown"]
        self.color = self.config["color"]
        self.accent_color = self.config["accent_color"]
        self.bullet_count = self.config.get("bullet_count", 1)
        
        self.width = 55
        self.height = 70
        
        self.image = create_plane_surface(
            self.width, self.height, 
            self.color, self.accent_color, 
            is_player=True, detail_level=3
        )
        self.rect = self.image.get_rect()
        
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 30
        
        self.radius = min(self.width, self.height) // 3
        
        self.last_fire_time = 0
        self.last_skill_time = 0
        self.skill_ready = True
        
        self.speed_boost = 0
        self.speed_boost_end = 0
        
        self.fire_rate_boost = 0
        self.fire_rate_boost_end = 0
        
        self.shield = None
        self.invincible = False
        self.invincible_end = 0
        
        self.invincible_blink = 0
    
    def update(self, keys=None, current_time=None):
        if current_time is None:
            current_time = pygame.time.get_ticks()
        
        if self.speed_boost > 0 and current_time > self.speed_boost_end:
            self.speed_boost = 0
            self.speed = self.base_speed
        
        if self.fire_rate_boost > 0 and current_time > self.fire_rate_boost_end:
            self.fire_rate_boost = 0
            self.fire_rate = self.base_fire_rate
        
        if self.invincible and current_time > self.invincible_end:
            self.invincible = False
        
        if not self.skill_ready and current_time - self.last_skill_time > self.skill_cooldown:
            self.skill_ready = True
        
        if keys is not None:
            dx, dy = 0, 0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx = -self.speed
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx = self.speed
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                dy = -self.speed
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                dy = self.speed
            
            self.rect.x += dx
            self.rect.y += dy
            
            if self.rect.left < 0:
                self.rect.left = 0
            if self.rect.right > SCREEN_WIDTH:
                self.rect.right = SCREEN_WIDTH
            if self.rect.top < 0:
                self.rect.top = 0
            if self.rect.bottom > SCREEN_HEIGHT:
                self.rect.bottom = SCREEN_HEIGHT
        
        if self.invincible:
            self.invincible_blink += 1
    
    def can_fire(self, current_time):
        if current_time - self.last_fire_time > self.fire_rate:
            self.last_fire_time = current_time
            return True
        return False
    
    def fire(self, bullet_group, all_sprites):
        if self.bullet_count >= 2:
            offset = 15
            bullet1 = Bullet(
                self.rect.centerx - offset,
                self.rect.top,
                speed=12,
                damage=self.damage,
                color=self.color,
                is_player=True
            )
            bullet2 = Bullet(
                self.rect.centerx + offset,
                self.rect.top,
                speed=12,
                damage=self.damage,
                color=self.color,
                is_player=True
            )
            bullet_group.add(bullet1, bullet2)
            all_sprites.add(bullet1, bullet2)
        else:
            bullet = Bullet(
                self.rect.centerx,
                self.rect.top,
                speed=12,
                damage=self.damage,
                color=self.color,
                is_player=True
            )
            bullet_group.add(bullet)
            all_sprites.add(bullet)
    
    def use_skill(self, all_sprites, bullet_group, enemy_group, sound_manager=None):
        if not self.skill_ready:
            return None
        
        self.skill_ready = False
        self.last_skill_time = pygame.time.get_ticks()
        
        if sound_manager:
            pass
        
        return self._execute_skill(all_sprites, bullet_group, enemy_group)
    
    def _execute_skill(self, all_sprites, bullet_group, enemy_group):
        return None
    
    def take_damage(self, damage):
        if self.invincible:
            return False
        
        if self.shield and self.shield.alive():
            if self.shield.take_damage(damage):
                self.shield = None
            return False
        
        self.health -= damage
        
        self.invincible = True
        self.invincible_end = pygame.time.get_ticks() + 1500
        
        if self.health <= 0:
            self.health = 0
            return True
        return False
    
    def heal(self, amount):
        self.health = min(self.health + amount, self.max_health)
    
    def boost_speed(self, amount, duration):
        self.speed_boost = amount
        self.speed = self.base_speed + amount
        self.speed_boost_end = pygame.time.get_ticks() + duration
    
    def boost_fire_rate(self, amount, duration):
        self.fire_rate_boost = amount
        self.fire_rate = max(50, self.base_fire_rate - amount)
        self.fire_rate_boost_end = pygame.time.get_ticks() + duration
    
    def add_shield(self, health, duration):
        if self.shield and self.shield.alive():
            self.shield.kill()
        
        self.shield = PlayerShield(self, duration, health)
        return self.shield
    
    def get_skill_cooldown_remaining(self):
        if self.skill_ready:
            return 0
        remaining = self.skill_cooldown - (pygame.time.get_ticks() - self.last_skill_time)
        return max(0, remaining)
    
    def draw(self, surface):
        if self.invincible:
            if self.invincible_blink % 10 < 5:
                surface.blit(self.image, self.rect)
        else:
            surface.blit(self.image, self.rect)

class LightningPlane(PlayerPlane):
    def __init__(self):
        super().__init__("lightning")
    
    def _execute_skill(self, all_sprites, bullet_group, enemy_group):
        laser = LaserBeam(self.rect.centerx, 0, self.damage * 4)
        all_sprites.add(laser)
        bullet_group.add(laser)
        return laser

class WarriorPlane(PlayerPlane):
    def __init__(self):
        super().__init__("warrior")
    
    def _execute_skill(self, all_sprites, bullet_group, enemy_group):
        shield = self.add_shield(150, 10000)
        all_sprites.add(shield)
        return shield

class PhoenixPlane(PlayerPlane):
    def __init__(self):
        super().__init__("phoenix")
    
    def _execute_skill(self, all_sprites, bullet_group, enemy_group):
        missiles = []
        for i in range(3):
            offset_x = (i - 1) * 25
            missile = Missile(
                self.rect.centerx + offset_x,
                self.rect.top,
                self.damage * 3,
                enemy_group
            )
            missiles.append(missile)
            all_sprites.add(missile)
            bullet_group.add(missile)
        return missiles

def create_plane(plane_type):
    if plane_type == "lightning":
        return LightningPlane()
    elif plane_type == "warrior":
        return WarriorPlane()
    elif plane_type == "phoenix":
        return PhoenixPlane()
    else:
        return LightningPlane()
