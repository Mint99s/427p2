import os
import pygame
from config import DATA_DIR, HIGH_SCORE_FILE, IMAGES_DIR, SOUNDS_DIR

def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

def load_high_score():
    ensure_data_dir()
    file_path = os.path.join(DATA_DIR, HIGH_SCORE_FILE)
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r') as f:
                score = int(f.read().strip())
                return score
        except (ValueError, IOError):
            return 0
    return 0

def save_high_score(score):
    ensure_data_dir()
    file_path = os.path.join(DATA_DIR, HIGH_SCORE_FILE)
    try:
        with open(file_path, 'w') as f:
            f.write(str(score))
        return True
    except IOError:
        return False

def draw_text(surface, text, size, x, y, color, font_name=None, center=False):
    font = pygame.font.Font(font_name, size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    if center:
        text_rect.center = (x, y)
    else:
        text_rect.topleft = (x, y)
    surface.blit(text_surface, text_rect)

def draw_button(surface, text, x, y, width, height, color, hover_color, text_color, mouse_pos, action=None):
    button_rect = pygame.Rect(x, y, width, height)
    is_hovered = button_rect.collidepoint(mouse_pos)
    
    current_color = hover_color if is_hovered else color
    pygame.draw.rect(surface, current_color, button_rect, border_radius=5)
    pygame.draw.rect(surface, (255, 255, 255), button_rect, 2, border_radius=5)
    
    draw_text(surface, text, 24, x + width // 2, y + height // 2, text_color, center=True)
    
    return is_hovered

def draw_health_bar(surface, x, y, current_health, max_health, width=100, height=10, color=(0, 255, 0), background_color=(255, 0, 0)):
    fill = (current_health / max_health) * width
    outline_rect = pygame.Rect(x, y, width, height)
    fill_rect = pygame.Rect(x, y, fill, height)
    
    pygame.draw.rect(surface, background_color, outline_rect)
    pygame.draw.rect(surface, color, fill_rect)
    pygame.draw.rect(surface, (255, 255, 255), outline_rect, 2)

def create_plane_surface(width, height, color, is_player=True):
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    if is_player:
        points = [
            (width // 2, 0),
            (width, height),
            (width // 2, height * 0.75),
            (0, height)
        ]
    else:
        points = [
            (0, 0),
            (width // 2, height),
            (width, 0),
            (width // 2, height * 0.25)
        ]
    
    pygame.draw.polygon(surface, color, points)
    pygame.draw.polygon(surface, (255, 255, 255), points, 2)
    
    return surface

def create_bullet_surface(width, height, color, is_player=True):
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    if is_player:
        pygame.draw.ellipse(surface, color, (0, 0, width, height))
        pygame.draw.ellipse(surface, (255, 255, 255), (0, 0, width, height), 1)
    else:
        pygame.draw.rect(surface, color, (0, 0, width, height))
        pygame.draw.rect(surface, (255, 255, 255), (0, 0, width, height), 1)
    
    return surface

def create_powerup_surface(size, color, powerup_type):
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    center = size // 2
    radius = size // 2 - 2
    
    pygame.draw.circle(surface, color, (center, center), radius)
    pygame.draw.circle(surface, (255, 255, 255), (center, center), radius, 2)
    
    if powerup_type == "health":
        pygame.draw.line(surface, (255, 255, 255), (center - 5, center), (center + 5, center), 2)
        pygame.draw.line(surface, (255, 255, 255), (center, center - 5), (center, center + 5), 2)
    elif powerup_type == "speed":
        pygame.draw.polygon(surface, (255, 255, 255), [(center - 6, center + 4), (center, center - 4), (center + 6, center + 4)], 2)
    elif powerup_type == "fire_rate":
        pygame.draw.rect(surface, (255, 255, 255), (center - 3, center - 6, 6, 12), 2)
    elif powerup_type == "shield":
        pygame.draw.arc(surface, (255, 255, 255), (center - 6, center - 6, 12, 12), 0, 3.14, 2)
    
    return surface

class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.music_playing = False
        self.sound_enabled = True
        self.music_enabled = True
    
    def create_sound_effect(self, sound_type):
        try:
            sample_rate = 44100
            duration = 0.1 if sound_type == "shoot" else 0.3
            frequency = 800 if sound_type == "shoot" else 200
            amplitude = 32767
            
            num_samples = int(sample_rate * duration)
            sound_array = []
            
            for i in range(num_samples):
                t = i / sample_rate
                if sound_type == "shoot":
                    value = int(amplitude * (0.5 - abs(t - duration/2) * 2 / duration) * (1 if i % 2 == 0 else -1))
                elif sound_type == "explosion":
                    value = int(amplitude * (0.5 - abs(t - duration/2) * 2 / duration) * (hash(i) % 2 * 2 - 1))
                elif sound_type == "powerup":
                    value = int(amplitude * (0.5 + 0.5 * (duration - t) / duration) * (1 if i % 4 < 2 else -1))
                elif sound_type == "hit":
                    value = int(amplitude * 0.5 * (1 if i % 2 == 0 else -1))
                else:
                    value = 0
                sound_array.append(value)
            
            pygame.mixer.init()
            sound = pygame.mixer.Sound(buffer=bytes([b for s in sound_array for b in [s & 0xFF, (s >> 8) & 0xFF]]))
            return sound
        except:
            return None
    
    def play_sound(self, sound_type):
        if not self.sound_enabled:
            return
        
        if sound_type not in self.sounds:
            self.sounds[sound_type] = self.create_sound_effect(sound_type)
        
        if self.sounds[sound_type]:
            try:
                self.sounds[sound_type].play()
            except:
                pass
