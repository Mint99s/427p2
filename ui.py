import pygame
import random
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    WHITE, BLACK, RED, GREEN, BLUE, YELLOW,
    CYAN, ORANGE, GRAY, LIGHT_GRAY, DARK_GRAY,
    DARK_BLUE, PURPLE,
    GAME_STATE_MENU, GAME_STATE_PLANE_SELECT,
    PLANE_TYPES
)
from utils import (
    draw_text, draw_button, draw_rounded_rect,
    load_high_score, create_plane_surface, StarField
)
from planes import create_plane

class MainMenu:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        
        self.starfield = StarField(SCREEN_WIDTH, SCREEN_HEIGHT, star_count=150)
        
        self.button_width = 220
        self.button_height = 50
        self.button_x = SCREEN_WIDTH // 2 - self.button_width // 2
        
        self.buttons = [
            {"text": "开始游戏", "y": 380, "action": "start", "color": GREEN},
            {"text": "选择飞机", "y": 445, "action": "select_plane", "color": BLUE},
            {"text": "退出游戏", "y": 510, "action": "quit", "color": RED}
        ]
        
        self.selected_plane_type = "lightning"
        
        self.title_offset = 0
        self.title_direction = 1
        self.title_pulse = 0
        
        self.high_score = load_high_score()
    
    def get_selected_plane_type(self):
        return self.selected_plane_type
    
    def set_selected_plane_type(self, plane_type):
        self.selected_plane_type = plane_type
        self.high_score = load_high_score()
    
    def draw_background(self):
        gradient_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        for y in range(SCREEN_HEIGHT):
            progress = y / SCREEN_HEIGHT
            r = int(10 + progress * 30)
            g = int(15 + progress * 40)
            b = int(30 + progress * 60)
            pygame.draw.line(gradient_surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        self.screen.blit(gradient_surface, (0, 0))
        
        self.starfield.draw(self.screen)
    
    def draw_title(self):
        self.title_pulse += 0.05
        pulse_scale = 1 + 0.05 * abs(pygame.math.Vector2(1, 0).rotate(self.title_pulse * 57.3).y)
        
        self.title_offset += self.title_direction * 0.3
        if abs(self.title_offset) > 8:
            self.title_direction *= -1
        
        title_y = 120 + self.title_offset
        
        title_size = int(72 * pulse_scale)
        draw_text(self.screen, "飞机大战", title_size, 
                  SCREEN_WIDTH // 2, title_y, CYAN, center=True, bold=True)
        
        outline_size = int(74 * pulse_scale)
        draw_text(self.screen, "飞机大战", outline_size,
                  SCREEN_WIDTH // 2, title_y, WHITE, center=True, bold=True)
        
        draw_text(self.screen, "PLANE WARS", 28,
                  SCREEN_WIDTH // 2, title_y + 85, YELLOW, center=True)
        
        pygame.draw.line(self.screen, CYAN, 
                        (SCREEN_WIDTH // 2 - 100, title_y + 110),
                        (SCREEN_WIDTH // 2 + 100, title_y + 110), 2)
    
    def draw_plane_preview(self):
        config = PLANE_TYPES[self.selected_plane_type]
        
        preview_size = 80
        plane_surface = create_plane_surface(
            preview_size, preview_size + 20,
            config["color"], config["accent_color"],
            is_player=True, detail_level=3
        )
        
        preview_x = SCREEN_WIDTH // 2
        preview_y = 280
        
        plane_rect = plane_surface.get_rect(center=(preview_x, preview_y))
        self.screen.blit(plane_surface, plane_rect)
        
        draw_text(self.screen, config["name"], 22,
                  SCREEN_WIDTH // 2, preview_y + 60, config["color"], center=True)
    
    def draw_stats(self):
        draw_text(self.screen, f"最高分: {self.high_score}", 18,
                  SCREEN_WIDTH // 2, 330, YELLOW, center=True)
    
    def draw_buttons(self, mouse_pos):
        for button in self.buttons:
            is_hovered, rect = draw_button(
                self.screen,
                button["text"],
                self.button_x, button["y"],
                self.button_width, self.button_height,
                bg_color=DARK_GRAY,
                hover_color=button["color"],
                text_color=WHITE,
                border_color=LIGHT_GRAY,
                mouse_pos=mouse_pos,
                border_radius=10
            )
    
    def handle_click(self, mouse_pos):
        for button in self.buttons:
            button_rect = pygame.Rect(
                self.button_x, button["y"],
                self.button_width, self.button_height
            )
            if button_rect.collidepoint(mouse_pos):
                return button["action"]
        return None
    
    def update(self):
        self.starfield.update()
    
    def draw(self, mouse_pos):
        self.draw_background()
        self.draw_title()
        self.draw_plane_preview()
        self.draw_stats()
        self.draw_buttons(mouse_pos)
    
    def run(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                action = self.handle_click(mouse_pos)
                if action == "start_game":
                    return "start_game"
                elif action == "select_plane":
                    return "plane_select"
                elif action == "quit":
                    return "quit"
        
        self.update()
        self.draw(mouse_pos)
        self.clock.tick(FPS)
        
        return "menu"

class PlaneSelectScreen:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        
        self.starfield = StarField(SCREEN_WIDTH, SCREEN_HEIGHT, star_count=100)
        
        self.plane_types = list(PLANE_TYPES.keys())
        self.current_selection = 0
        
        self.button_width = 140
        self.button_height = 45
        
        self.buttons = [
            {"text": "◀ 上一架", "x": 30, "y": 550, "action": "prev", "color": BLUE},
            {"text": "下一架 ▶", "x": 200, "y": 550, "action": "next", "color": BLUE},
            {"text": "✓ 确认选择", "x": SCREEN_WIDTH - 320, "y": 550, "action": "confirm", "color": GREEN},
            {"text": "✕ 返回", "x": SCREEN_WIDTH - 160, "y": 620, "action": "back", "color": GRAY}
        ]
        
        self.preview_scale = 1.0
        self.preview_pulse = 0
    
    def get_selected_plane_type(self):
        return self.plane_types[self.current_selection]
    
    def draw_background(self):
        gradient_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        for y in range(SCREEN_HEIGHT):
            progress = y / SCREEN_HEIGHT
            r = int(15 + progress * 25)
            g = int(10 + progress * 20)
            b = int(40 + progress * 50)
            pygame.draw.line(gradient_surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        self.screen.blit(gradient_surface, (0, 0))
        self.starfield.draw(self.screen)
    
    def draw_title(self):
        draw_text(self.screen, "选择你的战机", 40,
                  SCREEN_WIDTH // 2, 40, WHITE, center=True, bold=True)
        
        pygame.draw.line(self.screen, CYAN,
                        (SCREEN_WIDTH // 2 - 120, 75),
                        (SCREEN_WIDTH // 2 + 120, 75), 2)
    
    def draw_selector(self):
        total = len(self.plane_types)
        current = self.current_selection + 1
        
        dot_radius = 8
        dot_spacing = 25
        start_x = SCREEN_WIDTH // 2 - ((total - 1) * dot_spacing) // 2
        
        for i in range(total):
            x = start_x + i * dot_spacing
            y = 105
            
            if i == self.current_selection:
                pygame.draw.circle(self.screen, CYAN, (x, y), dot_radius)
                pygame.draw.circle(self.screen, WHITE, (x, y), dot_radius, 2)
            else:
                pygame.draw.circle(self.screen, DARK_GRAY, (x, y), dot_radius - 2)
        
        draw_text(self.screen, f"{current} / {total}", 18,
                  SCREEN_WIDTH // 2, 135, LIGHT_GRAY, center=True)
    
    def draw_large_preview(self):
        config = PLANE_TYPES[self.plane_types[self.current_selection]]
        
        self.preview_pulse += 0.03
        self.preview_scale = 1 + 0.08 * abs(pygame.math.Vector2(1, 0).rotate(self.preview_pulse * 57.3).y)
        
        preview_size = int(120 * self.preview_scale)
        plane_surface = create_plane_surface(
            preview_size, preview_size + 30,
            config["color"], config["accent_color"],
            is_player=True, detail_level=3
        )
        
        preview_x = SCREEN_WIDTH // 3
        preview_y = 280
        
        glow_surface = pygame.Surface((preview_size + 40, preview_size + 70), pygame.SRCALPHA)
        pygame.draw.ellipse(glow_surface, (*config["color"][:3], 30),
                           (20, 20, preview_size, preview_size + 30))
        self.screen.blit(glow_surface, 
                        (preview_x - preview_size // 2 - 20, preview_y - (preview_size + 30) // 2 - 35))
        
        plane_rect = plane_surface.get_rect(center=(preview_x, preview_y))
        self.screen.blit(plane_surface, plane_rect)
    
    def draw_plane_info(self):
        plane_type = self.plane_types[self.current_selection]
        config = PLANE_TYPES[plane_type]
        
        info_x = SCREEN_WIDTH // 2 + 40
        info_y = 170
        
        name_rect = draw_text(self.screen, config["name"], 28,
                              info_x, info_y, config["color"], bold=True)
        
        draw_text(self.screen, config["description"], 16,
                  info_x, info_y + 35, LIGHT_GRAY)
        
        stats_y = info_y + 75
        line_height = 32
        
        draw_text(self.screen, "【基础属性】", 18, info_x, stats_y, YELLOW, bold=True)
        stats_y += line_height
        
        draw_text(self.screen, f"血量: {config['health']}", 18, info_x, stats_y, WHITE)
        stats_y += line_height
        
        draw_text(self.screen, f"速度: {config['speed']}", 18, info_x, stats_y, WHITE)
        stats_y += line_height
        
        draw_text(self.screen, f"攻击力: {config['damage']}", 18, info_x, stats_y, WHITE)
        stats_y += line_height
        
        fire_rate = 1000 / config['fire_rate']
        draw_text(self.screen, f"射速: {fire_rate:.1f} 发/秒", 18, info_x, stats_y, WHITE)
        stats_y += line_height + 10
        
        draw_text(self.screen, "【专属技能】", 18, info_x, stats_y, ORANGE, bold=True)
        stats_y += line_height
        
        draw_text(self.screen, f"技能: {config['skill']}", 18, info_x, stats_y, CYAN)
        stats_y += line_height
        
        cooldown_sec = config['skill_cooldown'] / 1000
        draw_text(self.screen, f"冷却时间: {cooldown_sec:.1f} 秒", 16, info_x, stats_y, GRAY)
        
        if config.get('bullet_count', 1) >= 2:
            stats_y += line_height + 10
            draw_text(self.screen, "【特殊能力】", 18, info_x, stats_y, PURPLE, bold=True)
            stats_y += line_height
            draw_text(self.screen, "双发子弹", 18, info_x, stats_y, PURPLE)
    
    def draw_buttons(self, mouse_pos):
        for button in self.buttons:
            is_hovered, rect = draw_button(
                self.screen,
                button["text"],
                button["x"], button["y"],
                self.button_width, self.button_height,
                bg_color=DARK_GRAY,
                hover_color=button["color"],
                text_color=WHITE,
                border_color=LIGHT_GRAY,
                mouse_pos=mouse_pos,
                border_radius=8
            )
    
    def handle_click(self, mouse_pos):
        for button in self.buttons:
            button_rect = pygame.Rect(
                button["x"], button["y"],
                self.button_width, self.button_height
            )
            if button_rect.collidepoint(mouse_pos):
                return button["action"]
        return None
    
    def next_plane(self):
        self.current_selection = (self.current_selection + 1) % len(self.plane_types)
    
    def prev_plane(self):
        self.current_selection = (self.current_selection - 1) % len(self.plane_types)
    
    def update(self):
        self.starfield.update()
    
    def draw(self, mouse_pos):
        self.draw_background()
        self.draw_title()
        self.draw_selector()
        self.draw_large_preview()
        self.draw_plane_info()
        self.draw_buttons(mouse_pos)
    
    def run(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                action = self.handle_click(mouse_pos)
                if action == "prev":
                    self.prev_plane()
                elif action == "next":
                    self.next_plane()
                elif action == "confirm":
                    return "confirm"
                elif action == "back":
                    return "back"
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.prev_plane()
                elif event.key == pygame.K_RIGHT:
                    self.next_plane()
                elif event.key == pygame.K_RETURN:
                    return "confirm"
                elif event.key == pygame.K_ESCAPE:
                    return "back"
        
        self.update()
        self.draw(mouse_pos)
        self.clock.tick(FPS)
        
        return "selecting"
