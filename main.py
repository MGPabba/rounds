# main.py

# import libraries
import asyncio
import pygame

# initialize pygame and its modules
pygame.init()
pygame.font.init()
pygame.mixer.init()
pygame.mixer.set_num_channels(32)

# override pygame.mixer.Sound to add a muted feature
class GameSound(pygame.mixer.Sound):
    muted = False
    def play(self, *args, **kwargs):
        if not GameSound.muted:
            return super().play(*args, **kwargs)
pygame.mixer.Sound = GameSound

# import game modules
from game.scenes import MainMenuScene

async def main():
    # screen settings
    screen = pygame.display.set_mode((1200, 730))

    # title
    pygame.display.set_caption("Rounds")
    
    # setup timer to control game speed
    clock = pygame.time.Clock()

    # setup fonts
    fonts = {
        15: pygame.font.SysFont(None, 15),
        20: pygame.font.SysFont(None, 20),
        22: pygame.font.SysFont(None, 22),
        24: pygame.font.SysFont(None, 24),
        26: pygame.font.SysFont(None, 26),
        28: pygame.font.SysFont(None, 28),
        30: pygame.font.SysFont(None, 30),
        35: pygame.font.SysFont(None, 35),
        40: pygame.font.SysFont(None, 40),
        50: pygame.font.SysFont(None, 50),
        120: pygame.font.SysFont(None, 120)
    }
    font_cache = {}
    for size in range(10, 31):
        font_cache[size] = pygame.font.SysFont(None, size)

    # setup saved data
    saved_data = {
        "endless_mode": {
            "scene": None,
            "music_path": None,
            "rounds_survived": 0
        },
        "story_mode": {
            "all_bots": {
                "Gun Bot": {
                    "unlocked": True,
                    "image": None
                },
                "Healer Bot": {
                    "unlocked": True,
                    "image": None
                },
                "Electric Bot": {
                    "unlocked": False,
                    "image": None
                }
            },
            "current_scene": {
                "scene": None,
                "music_path": None,
                "player_bots": [],
                "gears": 0
            },
            "previous_scene": {
                "scene": None,
                "music_path": None
            },
            "checkpoint": {
                "scene": None,
                "scene_data": {},
                "player_bots": {},
                "gears": 0
            }
        },
        "volume": {
            "music": True,
            "sound_effects": True
        }
    }

    # initalize the first scene
    current_scene = MainMenuScene(fonts, font_cache, saved_data)
    running = True

    while running:
        events = pygame.event.get()
        
        # quit game if window is closed or escape key is pressed
        for event in events:
            if (event.type == pygame.QUIT) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
                break

        # handle input, update, and draw for the current scene
        current_scene = current_scene.handle_input(events)
        current_scene.update()
        current_scene.draw(screen)
        
        # makes the game run at 60 frames per second
        clock.tick(60)

        # draws the current fps for debugging purposes
        fps = clock.get_fps()
        fps_text = fonts[24].render(f"FPS: {fps:.2f}", True, (200, 200, 200))
        screen.blit(fps_text, (20, 20))

        # keeps the game from flickering
        pygame.display.flip()

        # prevents freezing in the web
        await asyncio.sleep(0)
    
    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())