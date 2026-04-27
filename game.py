import pygame
import random
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    WHITE, BLACK, RED, GREEN, YELLOW, GRAY, LIGHT_GRAY, DARK_GRAY,
    GAME_STATE_PLAYING, GAME_STATE_PAUSED, GAME_STATE_GAME_OVER,
    LEVELS, MAX_LEVEL, POWERUP_TYPES
)
from utils import (
    draw_text, draw_button, draw_health_bar,
    load_high_score, save_high_score,
    SoundManager
)
from sprites import Enemy, PowerUp, Explosion, Bullet
from planes import create_plane

class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.sound_manager = SoundManager()
        
        self.reset()
    
    def reset(self):
        self.score = 0
        self.high_score = load_high_score()
        self.current_level = 1
        self.level_config = LEVELS[0]
        self.difficulty_multiplier = 1.0
        self.game_state = GAME_STATE_PLAYING
        self.player = None
        self.selected_plane_type = "lightning"
        
        self.all_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        
        self.last_enemy_spawn = 0
        self.last_powerup_spawn = 0
        self.boss_spawned = False
        
        self.paused = False
        self.game_over = False
    
    def set_plane_type(self, plane_type):
        self.selected_plane_type = plane_type
    
    def start_game(self):
        self.player = create_plane(self.selected_plane_type)
        self.game_state = GAME_STATE_PLAYING
        self.paused = False
        self.game_over = False
    
    def spawn_enemy(self, current_time):
        spawn_rate = int(self.level_config["enemy_spawn_rate"] / self.difficulty_multiplier)
        
        if current_time - self.last_enemy_spawn > spawn_rate:
            self.last_enemy_spawn = current_time
            
            if self.score >= self.level_config["boss_threshold"] and not self.boss_spawned:
                enemy = Enemy("boss", self.difficulty_multiplier)
                enemy.rect.centerx = SCREEN_WIDTH // 2
                enemy.rect.y = -enemy.height
                self.boss_spawned = True
            else:
                rand = random.random()
                if rand < 0.6:
                    enemy_type = "small"
                elif rand < 0.85:
                    enemy_type = "medium"
                else:
                    enemy_type = "large"
                enemy = Enemy(enemy_type, self.difficulty_multiplier)
            
            self.all_sprites.add(enemy)
            self.enemies.add(enemy)
    
    def spawn_powerup(self, current_time):
        if current_time - self.last_powerup_spawn > 5000:
            self.last_powerup_spawn = current_time
            
            if random.random() < 0.3:
                powerup_types = list(POWERUP_TYPES.keys())
                powerup_type = random.choice(powerup_types)
                
                x = random.randint(20, SCREEN_WIDTH - 20)
                y = -30
                
                powerup = PowerUp(powerup_type, x, y)
                self.all_sprites.add(powerup)
                self.powerups.add(powerup)
    
    def update_level(self):
        for i, level in enumerate(LEVELS):
            if self.score >= level["boss_threshold"]:
                if self.current_level < i + 2:
                    self.current_level = min(i + 2, MAX_LEVEL)
                    if self.current_level <= MAX_LEVEL:
                        self.level_config = LEVELS[self.current_level - 1]
                        self.difficulty_multiplier = self.level_config["difficulty"]
                        self.boss_spawned = False
    
    def check_collisions(self, current_time):
        hits = pygame.sprite.groupcollide(self.enemies, self.bullets, False, True)
        for enemy, bullet_list in hits.items():
            for bullet in bullet_list:
                if enemy.take_damage(bullet.damage):
                    explosion_size = "small"
                    if enemy.enemy_type == "medium":
                        explosion_size = "medium"
                    elif enemy.enemy_type in ["large", "boss"]:
                        explosion_size = "large"
                    
                    explosion = Explosion(enemy.rect.centerx, enemy.rect.centery, explosion_size)
                    self.all_sprites.add(explosion)
                    self.explosions.add(explosion)
                    
                    self.score += enemy.score
                    
                    if random.random() < 0.2:
                        powerup_types = list(POWERUP_TYPES.keys())
                        powerup_type = random.choice(powerup_types)
                        powerup = PowerUp(powerup_type, enemy.rect.centerx, enemy.rect.centery)
                        self.all_sprites.add(powerup)
                        self.powerups.add(powerup)
                    
                    enemy.kill()
                    self.sound_manager.play_sound("explosion")
                else:
                    self.sound_manager.play_sound("hit")
        
        if self.player and self.player.alive():
            hits = pygame.sprite.spritecollide(self.player, self.enemies, True, pygame.sprite.collide_circle)
            for enemy in hits:
                explosion = Explosion(enemy.rect.centerx, enemy.rect.centery, "medium")
                self.all_sprites.add(explosion)
                
                if self.player.take_damage(enemy.damage):
                    self.game_over_sequence()
                else:
                    self.sound_manager.play_sound("hit")
            
            hits = pygame.sprite.spritecollide(self.player, self.enemy_bullets, True, pygame.sprite.collide_circle)
            for bullet in hits:
                if self.player.take_damage(bullet.damage):
                    self.game_over_sequence()
                else:
                    self.sound_manager.play_sound("hit")
            
            hits = pygame.sprite.spritecollide(self.player, self.powerups, True, pygame.sprite.collide_circle)
            for powerup in hits:
                self.apply_powerup(powerup)
                self.sound_manager.play_sound("powerup")
    
    def apply_powerup(self, powerup):
        if powerup.effect == "health":
            self.player.heal(powerup.value)
        elif powerup.effect == "speed":
            self.player.boost_speed(powerup.value, powerup.duration)
        elif powerup.effect == "fire_rate":
            self.player.boost_fire_rate(powerup.value, powerup.duration)
        elif powerup.effect == "shield":
            shield = self.player.add_shield(powerup.value, powerup.duration)
            self.all_sprites.add(shield)
    
    def enemy_fire(self, current_time):
        for enemy in self.enemies:
            if enemy.can_fire(current_time):
                if enemy.enemy_type == "boss":
                    for i in range(-1, 2):
                        bullet = Bullet(
                            enemy.rect.centerx + i * 20,
                            enemy.rect.bottom,
                            speed=5,
                            damage=enemy.damage,
                            color=RED,
                            is_player=False
                        )
                        self.all_sprites.add(bullet)
                        self.enemy_bullets.add(bullet)
                else:
                    bullet = Bullet(
                        enemy.rect.centerx,
                        enemy.rect.bottom,
                        speed=5,
                        damage=enemy.damage,
                        color=RED,
                        is_player=False
                    )
                    self.all_sprites.add(bullet)
                    self.enemy_bullets.add(bullet)
    
    def player_fire(self, keys, current_time):
        if self.player and self.player.alive():
            if keys[pygame.K_SPACE] and self.player.can_fire(current_time):
                self.player.fire(self.bullets, self.all_sprites)
                self.sound_manager.play_sound("shoot")
            
            if keys[pygame.K_x] or keys[pygame.K_q]:
                skill_result = self.player.use_skill(
                    self.all_sprites, self.bullets, self.enemies,
                    self.sound_manager
                )
    
    def game_over_sequence(self):
        self.game_over = True
        self.game_state = GAME_STATE_GAME_OVER
        
        explosion = Explosion(self.player.rect.centerx, self.player.rect.centery, "large")
        self.all_sprites.add(explosion)
        
        if self.score > self.high_score:
            save_high_score(self.score)
            self.high_score = self.score
    
    def toggle_pause(self):
        if self.game_state == GAME_STATE_PLAYING:
            self.game_state = GAME_STATE_PAUSED
            self.paused = True
        elif self.game_state == GAME_STATE_PAUSED:
            self.game_state = GAME_STATE_PLAYING
            self.paused = False
    
    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                    if self.game_state in [GAME_STATE_PLAYING, GAME_STATE_PAUSED]:
                        self.toggle_pause()
    
    def update(self, current_time, keys):
        if self.game_state == GAME_STATE_PLAYING:
            self.spawn_enemy(current_time)
            self.spawn_powerup(current_time)
            self.update_level()
            self.enemy_fire(current_time)
            self.player_fire(keys, current_time)
            
            self.all_sprites.update()
            
            if self.player and self.player.alive():
                self.player.update(keys, current_time)
            
            self.check_collisions(current_time)
    
    def draw(self):
        self.screen.fill(BLACK)
        
        self.draw_background_stars()
        
        self.all_sprites.draw(self.screen)
        
        if self.player and self.player.alive():
            self.screen.blit(self.player.image, self.player.rect)
        
        self.draw_hud()
        
        if self.game_state == GAME_STATE_PAUSED:
            self.draw_pause_screen()
        
        if self.game_state == GAME_STATE_GAME_OVER:
            self.draw_game_over_screen()
    
    def draw_background_stars(self):
        if not hasattr(self, 'stars'):
            self.stars = []
            for _ in range(50):
                x = random.randint(0, SCREEN_WIDTH)
                y = random.randint(0, SCREEN_HEIGHT)
                speed = random.randint(1, 3)
                size = random.randint(1, 2)
                self.stars.append([x, y, speed, size])
        
        for star in self.stars:
            pygame.draw.circle(self.screen, WHITE, (int(star[0]), int(star[1])), star[3])
            star[1] += star[2]
            if star[1] > SCREEN_HEIGHT:
                star[0] = random.randint(0, SCREEN_WIDTH)
                star[1] = 0
    
    def draw_hud(self):
        draw_text(self.screen, f"分数: {self.score}", 20, 10, 10, WHITE)
        
        draw_text(self.screen, f"最高分: {self.high_score}", 16, 10, 35, YELLOW)
        
        draw_text(self.screen, f"第 {self.current_level} 关", 16, SCREEN_WIDTH - 100, 10, WHITE)
        
        if self.player and self.player.alive():
            draw_text(self.screen, "血量:", 16, 10, 60, WHITE)
            draw_health_bar(
                self.screen, 60, 60,
                self.player.health, self.player.max_health,
                width=150, height=15
            )
            
            skill_ready = self.player.skill_ready
            cooldown_remaining = self.player.get_skill_cooldown_remaining()
            
            draw_text(self.screen, f"技能 [{self.player.skill_name}]:", 16, 10, 85, WHITE)
            
            if skill_ready:
                draw_text(self.screen, "就绪 (按X/Q)", 16, 150, 85, GREEN)
            else:
                cooldown_percent = 1 - (cooldown_remaining / self.player.skill_cooldown)
                draw_health_bar(
                    self.screen, 150, 87,
                    cooldown_remaining, self.player.skill_cooldown,
                    width=100, height=12, color=BLUE, background_color=DARK_GRAY
                )
    
    def draw_pause_screen(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(150)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        draw_text(self.screen, "游戏暂停", 48, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50, WHITE, center=True)
        draw_text(self.screen, "按 ESC 或 P 继续", 24, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20, WHITE, center=True)
    
    def draw_game_over_screen(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        draw_text(self.screen, "游戏结束", 48, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100, RED, center=True)
        
        draw_text(self.screen, f"最终分数: {self.score}", 32, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30, WHITE, center=True)
        
        if self.score >= self.high_score:
            draw_text(self.screen, "新纪录!", 28, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10, YELLOW, center=True)
        
        draw_text(self.screen, "按 R 重新开始", 24, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60, WHITE, center=True)
        draw_text(self.screen, "按 M 返回主菜单", 24, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100, WHITE, center=True)
    
    def run(self, events, keys):
        current_time = pygame.time.get_ticks()
        
        self.handle_events(events)
        self.update(current_time, keys)
        self.draw()
        
        self.clock.tick(FPS)
        
        return self.game_state
