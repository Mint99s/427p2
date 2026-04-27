import os
import pygame
from config import (
    HIGH_SCORE_FILE, WHITE, BLACK, RED, GREEN, BLUE, YELLOW,
    CYAN, ORANGE, GRAY, LIGHT_GRAY, DARK_GRAY
)

def load_high_score():
    if os.path.exists(HIGH_SCORE_FILE):
        try:
            with open(HIGH_SCORE_FILE, 'r') as f:
                return int(f.read().strip())
        except (ValueError, IOError):
            return 0
    return 0

def save_high_score(score):
    try:
        with open(HIGH_SCORE_FILE, 'w') as f:
            f.write(str(score))
        return True
    except IOError:
        return False

def get_chinese_font(size, bold=False):
    chinese_fonts = [
        "microsoftyahei",
        "simhei",
        "msyh",
        "simsun",
        "pingfang",
        "hiraginosansgb",
        "stkaiti",
        "stsong"
    ]
    
    for font_name in chinese_fonts:
        try:
            font = pygame.font.SysFont(font_name, size, bold=bold)
            test_surface = font.render("测试", True, (255, 255, 255))
            if test_surface.get_width() > 0:
                return font
        except:
            continue
    
    try:
        font = pygame.font.Font(None, size)
        if bold:
            font.set_bold(True)
        return font
    except:
        return pygame.font.Font(None, size)

def draw_text(surface, text, size, x, y, color, font_name=None, center=False, bold=False):
    has_chinese = any('\u4e00' <= c <= '\u9fff' for c in text)
    
    try:
        if has_chinese:
            font = get_chinese_font(size, bold=bold)
        elif font_name:
            font = pygame.font.Font(font_name, size)
            if bold:
                font.set_bold(True)
        else:
            font = pygame.font.Font(None, size)
            if bold:
                font.set_bold(True)
    except:
        font = get_chinese_font(size, bold=bold) if has_chinese else pygame.font.Font(None, size)
    
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    
    if center:
        text_rect.center = (x, y)
    else:
        text_rect.topleft = (x, y)
    
    surface.blit(text_surface, text_rect)
    return text_rect

def draw_rounded_rect(surface, color, rect, border_radius=0, width=0):
    try:
        pygame.draw.rect(surface, color, rect, width, border_radius=border_radius)
    except TypeError:
        x, y, w, h = rect
        if border_radius <= 0:
            pygame.draw.rect(surface, color, rect, width)
            return
        
        border_radius = min(border_radius, w // 2, h // 2)
        
        if width == 0:
            pygame.draw.rect(surface, color, (x + border_radius, y, w - 2 * border_radius, h))
            pygame.draw.rect(surface, color, (x, y + border_radius, w, h - 2 * border_radius))
            pygame.draw.circle(surface, color, (x + border_radius, y + border_radius), border_radius)
            pygame.draw.circle(surface, color, (x + w - border_radius, y + border_radius), border_radius)
            pygame.draw.circle(surface, color, (x + border_radius, y + h - border_radius), border_radius)
            pygame.draw.circle(surface, color, (x + w - border_radius, y + h - border_radius), border_radius)
        else:
            pygame.draw.rect(surface, color, rect, width)

def draw_button(surface, text, x, y, width, height, 
                bg_color=DARK_GRAY, hover_color=BLUE, text_color=WHITE,
                border_color=LIGHT_GRAY, mouse_pos=None, border_radius=8):
    button_rect = pygame.Rect(x, y, width, height)
    is_hovered = mouse_pos is not None and button_rect.collidepoint(mouse_pos)
    
    current_bg = hover_color if is_hovered else bg_color
    
    draw_rounded_rect(surface, current_bg, button_rect, border_radius)
    draw_rounded_rect(surface, border_color, button_rect, border_radius, width=2)
    
    draw_text(surface, text, 22, x + width // 2, y + height // 2, text_color, center=True)
    
    return is_hovered, button_rect

def draw_health_bar(surface, x, y, current_health, max_health, 
                     width=150, height=12, 
                     fg_color=GREEN, bg_color=RED, border_color=WHITE):
    if max_health <= 0:
        return
    
    fill_percent = max(0, current_health / max_health)
    fill_width = int(fill_percent * width)
    
    bg_rect = pygame.Rect(x, y, width, height)
    fill_rect = pygame.Rect(x, y, fill_width, height)
    
    pygame.draw.rect(surface, bg_color, bg_rect, border_radius=3)
    
    if fill_width > 0:
        pygame.draw.rect(surface, fg_color, fill_rect, border_radius=3)
    
    pygame.draw.rect(surface, border_color, bg_rect, 2, border_radius=3)
    
    percent_text = f"{int(fill_percent * 100)}%"
    draw_text(surface, percent_text, 10, x + width // 2, y + height // 2, WHITE, center=True)

def draw_cooldown_bar(surface, x, y, remaining_time, total_time,
                      width=100, height=10,
                      fg_color=BLUE, bg_color=DARK_GRAY, border_color=LIGHT_GRAY):
    if total_time <= 0:
        return
    
    elapsed = total_time - remaining_time
    fill_percent = max(0, elapsed / total_time)
    fill_width = int(fill_percent * width)
    
    bg_rect = pygame.Rect(x, y, width, height)
    fill_rect = pygame.Rect(x, y, fill_width, height)
    
    pygame.draw.rect(surface, bg_color, bg_rect, border_radius=2)
    
    if fill_width > 0:
        pygame.draw.rect(surface, fg_color, fill_rect, border_radius=2)
    
    pygame.draw.rect(surface, border_color, bg_rect, 1, border_radius=2)

def create_plane_surface(width, height, primary_color, accent_color=None, is_player=True, detail_level=2):
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    if accent_color is None:
        accent_color = tuple(min(255, c + 60) for c in primary_color)
    
    if is_player:
        cockpit_w = width * 0.25
        cockpit_h = height * 0.3
        cockpit_x = (width - cockpit_w) // 2
        cockpit_y = height * 0.15
        
        points = [
            (width // 2, 0),
            (width * 0.85, height * 0.7),
            (width, height),
            (width // 2, height * 0.8),
            (0, height),
            (width * 0.15, height * 0.7)
        ]
        pygame.draw.polygon(surface, primary_color, points)
        
        pygame.draw.polygon(surface, accent_color, [
            (width // 2, height * 0.05),
            (width * 0.75, height * 0.6),
            (width * 0.25, height * 0.6)
        ])
        
        cockpit_rect = (cockpit_x, cockpit_y, cockpit_w, cockpit_h)
        pygame.draw.ellipse(surface, CYAN, cockpit_rect)
        pygame.draw.ellipse(surface, WHITE, cockpit_rect, 1)
        
        engine_y = height * 0.85
        engine_w = width * 0.12
        engine_h = height * 0.12
        
        pygame.draw.rect(surface, ORANGE, (width * 0.2, engine_y, engine_w, engine_h), border_radius=2)
        pygame.draw.rect(surface, ORANGE, (width * 0.8 - engine_w, engine_y, engine_w, engine_h), border_radius=2)
        
        pygame.draw.polygon(surface, WHITE, points, 1)
    
    else:
        points = [
            (0, 0),
            (width * 0.3, height * 0.2),
            (width // 2, height),
            (width * 0.7, height * 0.2),
            (width, 0)
        ]
        pygame.draw.polygon(surface, primary_color, points)
        
        pygame.draw.line(surface, accent_color, 
                        (width // 2, 0), (width // 2, height * 0.6), 2)
        
        pygame.draw.polygon(surface, WHITE, points, 1)
    
    return surface

def create_bullet_surface(width, height, color, is_player=True, bullet_type="normal"):
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    if is_player:
        if bullet_type == "laser":
            pygame.draw.rect(surface, color, (0, 0, width, height), border_radius=width//2)
            pygame.draw.rect(surface, WHITE, (width//4, 0, width//2, height), border_radius=width//4)
        else:
            pygame.draw.ellipse(surface, color, (0, 0, width, height))
            pygame.draw.ellipse(surface, WHITE, (width//4, height//4, width//2, height//2))
    else:
        pygame.draw.rect(surface, color, (0, 0, width, height), border_radius=2)
        pygame.draw.rect(surface, WHITE, (1, 1, width-2, height-2), 1, border_radius=2)
    
    return surface

def create_missile_surface(width, height, color):
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    pygame.draw.ellipse(surface, color, (0, height*0.2, width, height*0.6))
    pygame.draw.polygon(surface, color, [
        (width//2, 0),
        (width*0.2, height*0.3),
        (width*0.8, height*0.3)
    ])
    pygame.draw.rect(surface, ORANGE, (width*0.3, height*0.7, width*0.4, height*0.3), border_radius=2)
    
    return surface

def create_laser_surface(width, height, color):
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    pygame.draw.rect(surface, color, (0, 0, width, height), border_radius=width//2)
    pygame.draw.rect(surface, WHITE, (width*0.3, 0, width*0.4, height), border_radius=width//4)
    
    return surface

def create_powerup_surface(size, color, icon="", pulse=True):
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    center = size // 2
    radius = size // 2 - 3
    
    if pulse:
        time = pygame.time.get_ticks()
        pulse_offset = int(2 * (1 + 0.3 * (time % 1000) / 500))
        radius += pulse_offset - 2
    
    pygame.draw.circle(surface, (*color[:3], 180), (center, center), radius)
    pygame.draw.circle(surface, WHITE, (center, center), radius, 2)
    
    if icon:
        draw_text(surface, icon, int(size * 0.6), center, center, WHITE, center=True, bold=True)
    
    return surface

def create_explosion_frame(size, progress, color1=ORANGE, color2=RED):
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    center = size // 2
    
    alpha = int(255 * (1 - progress))
    
    inner_radius = int(size * 0.2 * (1 - progress * 0.5))
    outer_radius = int(size * 0.5 * (1 + progress * 0.5))
    
    for i in range(8):
        angle = i * 45 + progress * 90
        import math
        rad = math.radians(angle)
        dist = outer_radius * (0.7 + 0.3 * ((i + progress) % 2))
        x = center + int(math.cos(rad) * dist)
        y = center + int(math.sin(rad) * dist)
        
        particle_size = int(size * 0.1 * (1 - progress))
        pygame.draw.circle(surface, (*color1[:3], alpha), (x, y), particle_size)
    
    if progress < 0.7:
        core_alpha = int(200 * (1 - progress / 0.7))
        pygame.draw.circle(surface, (*color2[:3], core_alpha), (center, center), inner_radius)
        pygame.draw.circle(surface, (*YELLOW[:3], core_alpha), (center, center), int(inner_radius * 0.6))
    
    return surface

def create_shield_surface(radius, color, health_percent=1.0):
    size = radius * 2 + 10
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    center = size // 2
    
    alpha = int(180 * health_percent)
    
    for i in range(3):
        offset_radius = radius - i * 3
        if offset_radius > 0:
            pygame.draw.circle(surface, (*color[:3], alpha - i * 40), 
                             (center, center), offset_radius, 3 - i)
    
    pygame.draw.circle(surface, (*WHITE[:3], int(100 * health_percent)), 
                     (center, center), radius, 1)
    
    return surface

class StarField:
    def __init__(self, width, height, star_count=100):
        self.width = width
        self.height = height
        self.stars = []
        
        for _ in range(star_count):
            x = float(pygame.time.get_ticks() % width + 1)
            y = float(pygame.time.get_ticks() % height + 1)
            import random
            x = random.uniform(0, width)
            y = random.uniform(0, height)
            speed = random.uniform(0.5, 3)
            size = random.randint(1, 3)
            brightness = random.uniform(0.3, 1.0)
            self.stars.append([x, y, speed, size, brightness])
    
    def update(self):
        for star in self.stars:
            star[1] += star[2]
            if star[1] > self.height:
                import random
                star[0] = random.uniform(0, self.width)
                star[1] = -5
                star[3] = random.randint(1, 3)
    
    def draw(self, surface):
        for star in self.stars:
            alpha = int(255 * star[4])
            pygame.draw.circle(surface, (alpha, alpha, alpha), 
                             (int(star[0]), int(star[1])), star[3])
