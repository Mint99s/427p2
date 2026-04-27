import pygame
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    WHITE, BLACK, RED, GREEN, BLUE, YELLOW, GRAY, LIGHT_GRAY, DARK_GRAY,
    GAME_STATE_MENU, GAME_STATE_PLANE_SELECT,
    PLANE_TYPES
)
from utils import draw_text, draw_button, load_high_score, create_plane_surface

class MainMenu:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.high_score = load_high_score()
        
        self.button_width = 200
        self.button_height = 50
        self.button_x = SCREEN_WIDTH // 2 - self.button_width // 2
        
        self.buttons = [
            {"text": "开始游戏", "y": 300, "action": "start"},
            {"text": "选择飞机", "y": 370, "action": "select_plane"},
            {"text": "退出游戏", "y": 440, "action": "quit"}
        ]
        
        self.selected_plane_type = "lightning"
        
        self.title_animation_offset = 0
        self.title_animation_direction = 1
    
    def get_selected_plane_type(self):
        return self.selected_plane_type
    
    def set_selected_plane_type(self, plane_type):
        self.selected_plane_type = plane_type
    
    def draw_background_stars(self):
        if not hasattr(self, 'stars'):
            self.stars = []
            for _ in range(50):
                x = pygame.time.get_ticks() % SCREEN_WIDTH + 1
                y = pygame.time.get_ticks() % SCREEN_HEIGHT + 1
                import random
                x = random.randint(0, SCREEN_WIDTH)
                y = random.randint(0, SCREEN_HEIGHT)
                speed = random.randint(1, 3)
                size = random.randint(1, 2)
                self.stars.append([x, y, speed, size])
        
        for star in self.stars:
            pygame.draw.circle(self.screen, WHITE, (int(star[0]), int(star[1])), star[3])
            star[1] += star[2]
            if star[1] > SCREEN_HEIGHT:
                import random
                star[0] = random.randint(0, SCREEN_WIDTH)
                star[1] = 0
    
    def draw(self, mouse_pos):
        self.screen.fill(BLACK)
        
        self.draw_background_stars()
        
        self.title_animation_offset += self.title_animation_direction * 0.5
        if abs(self.title_animation_offset) > 10:
            self.title_animation_direction *= -1
        
        title_y = 150 + self.title_animation_offset
        draw_text(self.screen, "飞机大战", 64, SCREEN_WIDTH // 2, title_y, WHITE, center=True)
        draw_text(self.screen, "PLANE WARS", 24, SCREEN_WIDTH // 2, title_y + 60, YELLOW, center=True)
        
        draw_text(self.screen, f"最高分: {self.high_score}", 20, SCREEN_WIDTH // 2, title_y + 100, YELLOW, center=True)
        
        plane_config = PLANE_TYPES[self.selected_plane_type]
        draw_text(self.screen, f"当前飞机: {plane_config['name']}", 18, SCREEN_WIDTH // 2, title_y + 130, plane_config['color'], center=True)
        
        for button in self.buttons:
            is_hovered = draw_button(
                self.screen,
                button["text"],
                self.button_x, button["y"],
                self.button_width, self.button_height,
                DARK_GRAY, BLUE, WHITE,
                mouse_pos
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
    
    def run(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                action = self.handle_click(mouse_pos)
                if action == "start":
                    return "start_game"
                elif action == "select_plane":
                    return "plane_select"
                elif action == "quit":
                    return "quit"
        
        self.draw(mouse_pos)
        self.clock.tick(FPS)
        
        return "menu"

class PlaneSelectScreen:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        
        self.plane_types = list(PLANE_TYPES.keys())
        self.current_selection = 0
        
        self.button_width = 150
        self.button_height = 40
        
        self.buttons = [
            {"text": "上一个", "x": 80, "y": 500, "action": "prev"},
            {"text": "下一个", "x": 250, "y": 500, "action": "next"},
            {"text": "确认选择", "x": SCREEN_WIDTH - 230, "y": 500, "action": "confirm"},
            {"text": "返回", "x": SCREEN_WIDTH - 80, "y": 560, "action": "back"}
        ]
    
    def get_selected_plane_type(self):
        return self.plane_types[self.current_selection]
    
    def draw_plane_preview(self, plane_type, x, y):
        config = PLANE_TYPES[plane_type]
        
        preview_size = 150
        plane_surface = create_plane_surface(80, 100, config["color"], is_player=True)
        scaled_plane = pygame.transform.scale(plane_surface, (preview_size, preview_size * 1.25))
        
        plane_rect = scaled_plane.get_rect(center=(x, y))
        self.screen.blit(scaled_plane, plane_rect)
    
    def draw_plane_info(self, plane_type, x, y):
        config = PLANE_TYPES[plane_type]
        
        draw_text(self.screen, f"{config['name']}", 32, x, y, config["color"])
        
        line_height = 30
        current_y = y + 40
        
        draw_text(self.screen, f"血量: {config['health']}", 20, x, current_y, WHITE)
        current_y += line_height
        
        draw_text(self.screen, f"速度: {config['speed']}", 20, x, current_y, WHITE)
        current_y += line_height
        
        draw_text(self.screen, f"攻击力: {config['damage']}", 20, x, current_y, WHITE)
        current_y += line_height
        
        fire_rate_text = f"射速: {1000 / config['fire_rate']:.1f} 发/秒"
        draw_text(self.screen, fire_rate_text, 20, x, current_y, WHITE)
        current_y += line_height
        
        draw_text(self.screen, f"技能: {config['skill']}", 20, x, current_y, YELLOW)
        current_y += line_height
        
        cooldown_seconds = config['skill_cooldown'] / 1000
        draw_text(self.screen, f"技能冷却: {cooldown_seconds:.1f} 秒", 16, x, current_y, GRAY)
        current_y += line_height + 10
        
        draw_text(self.screen, "描述:", 18, x, current_y, WHITE)
        current_y += 25
        draw_text(self.screen, config['description'], 16, x, current_y, LIGHT_GRAY)
    
    def draw_selection_indicator(self):
        total = len(self.plane_types)
        current = self.current_selection + 1
        
        indicator_text = f"{current} / {total}"
        draw_text(self.screen, indicator_text, 20, SCREEN_WIDTH // 2, 80, WHITE, center=True)
        
        dot_radius = 6
        dot_spacing = 20
        start_x = SCREEN_WIDTH // 2 - ((total - 1) * dot_spacing) // 2
        
        for i in range(total):
            x = start_x + i * dot_spacing
            y = 120
            if i == self.current_selection:
                pygame.draw.circle(self.screen, YELLOW, (x, y), dot_radius)
            else:
                pygame.draw.circle(self.screen, DARK_GRAY, (x, y), dot_radius)
    
    def draw(self, mouse_pos):
        self.screen.fill(BLACK)
        
        draw_text(self.screen, "选择你的战机", 40, SCREEN_WIDTH // 2, 30, WHITE, center=True)
        
        self.draw_selection_indicator()
        
        plane_type = self.plane_types[self.current_selection]
        
        self.draw_plane_preview(plane_type, SCREEN_WIDTH // 4, 300)
        
        self.draw_plane_info(plane_type, SCREEN_WIDTH // 2, 180)
        
        for button in self.buttons:
            is_hovered = draw_button(
                self.screen,
                button["text"],
                button["x"], button["y"],
                self.button_width, self.button_height,
                DARK_GRAY, BLUE, WHITE,
                mouse_pos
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
        
        self.draw(mouse_pos)
        self.clock.tick(FPS)
        
        return "selecting"
