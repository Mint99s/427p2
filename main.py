import pygame
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    GAME_STATE_MENU, GAME_STATE_PLANE_SELECT,
    GAME_STATE_PLAYING, GAME_STATE_PAUSED, GAME_STATE_GAME_OVER
)
from ui import MainMenu, PlaneSelectScreen
from game import Game

def main():
    pygame.init()
    
    try:
        pygame.mixer.init()
        mixer_available = True
    except:
        mixer_available = False
    
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("飞机大战 - Plane Wars")
    
    icon_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.polygon(icon_surface, (60, 150, 255), [
        (16, 2), (28, 22), (32, 30), (16, 26), (0, 30), (4, 22)
    ])
    pygame.display.set_icon(icon_surface)
    
    clock = pygame.time.Clock()
    
    main_menu = MainMenu(screen)
    plane_select = PlaneSelectScreen(screen)
    game = Game(screen)
    
    current_state = GAME_STATE_MENU
    selected_plane_type = "lightning"
    
    running = True
    
    while running:
        events = pygame.event.get()
        keys = pygame.key.get_pressed()
        
        for event in events:
            if event.type == pygame.QUIT:
                running = False
                break
            
            if current_state == GAME_STATE_GAME_OVER:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        game.reset()
                        game.set_plane_type(selected_plane_type)
                        game.start_game()
                        current_state = GAME_STATE_PLAYING
                    elif event.key == pygame.K_m:
                        game.reset()
                        current_state = GAME_STATE_MENU
        
        if not running:
            break
        
        if current_state == GAME_STATE_MENU:
            main_menu.set_selected_plane_type(selected_plane_type)
            result = main_menu.run(events)
            
            if result == "start_game":
                game.reset()
                game.set_plane_type(selected_plane_type)
                game.start_game()
                current_state = GAME_STATE_PLAYING
            elif result == "plane_select":
                current_state = GAME_STATE_PLANE_SELECT
            elif result == "quit":
                running = False
        
        elif current_state == GAME_STATE_PLANE_SELECT:
            result = plane_select.run(events)
            
            if result == "confirm":
                selected_plane_type = plane_select.get_selected_plane_type()
                current_state = GAME_STATE_MENU
            elif result == "back":
                selected_plane_type = plane_select.get_selected_plane_type()
                current_state = GAME_STATE_MENU
        
        elif current_state in [GAME_STATE_PLAYING, GAME_STATE_PAUSED, GAME_STATE_GAME_OVER]:
            game_state = game.run(events, keys)
            
            if game_state == GAME_STATE_GAME_OVER:
                current_state = GAME_STATE_GAME_OVER
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()

if __name__ == "__main__":
    main()
