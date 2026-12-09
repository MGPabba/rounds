# scenes.py

# import libraries
import pygame
import random

# import game modules
from .bots import GunBot, RicoBot, ModBot, ElementalBot, LazerBot, ChaosBot, DuploBot
from .goons import (
    BasicGoon, TankyGoon, BounceGoon, SpitefulGoon,
    PowerfulGoon, PercentageGoon, RandomGoon, ChargeGoon,
    FireGoon, IceGoon, MarkGoon, NerfGoon,
    ReductionGoon, BlockGoon, HealingGoon, HealtonGoon
)
from .helper import dynamic_text, render_text
from .battle import SystemBox, ActionBox, LoreBox, ShopBox, ShopBar, ShopMenu, PlayerZone, EnemyZone, Execution
from .effects import FloatingText, ShieldProjectile, GlitchyBlockProjectile, LaserProjectile, HealProjectile, GlitchyHealProjectile

# ------------------------------
# MAIN MENU
# ------------------------------

class MainMenuScene():
    def __init__(self, fonts, font_cache, saved_data):
        # scene texts
        self.fonts = fonts
        self.font_cache = font_cache
        self.text_cache = {}

        # saved game data
        self.saved_data = saved_data

        # scene music and sound effects
        pygame.mixer.music.load("assets/main_menu/main_menu_music.ogg")
        if self.saved_data["volume"]["music"]:
            pygame.mixer.music.set_volume(0.5)
            music_status = "Playing"
        else:
            pygame.mixer.music.set_volume(0)
            music_status = "Muted"
        if self.saved_data["volume"]["sound_effects"]:
            sound_effects_status = "Playing"
            pygame.mixer.Sound.muted = False
        else:
            sound_effects_status = "Muted"
            pygame.mixer.Sound.muted = True
        pygame.mixer.music.play(-1)
        self.select_button_sound = pygame.mixer.Sound("assets/main_menu/select_button_sound.ogg")

        # scene images
        self.story_mode_hover_background = pygame.image.load("assets/main_menu/story_mode_hover_background.png")
        self.endless_mode_hover_background = pygame.image.load("assets/main_menu/endless_mode_hover_background.png")

        # scene buttons
        self.buttons = {
            "story": {
                "rect": pygame.Rect(500, 200, 200, 80),
                "color": (100, 100, 255),
                "hover_color": (150, 150, 255),
                "text": "Story Mode",
                "text_size": 35
            },
            "endless": {
                "rect": pygame.Rect(500, 300, 200, 80),
                "color": (100, 100, 255),
                "hover_color": (150, 150, 255),
                "text": "Endless Mode",
                "text_size": 35
            },
            "lane_endless": {
                "rect": pygame.Rect(500, 400, 200, 80),
                "color": (100, 100, 100),
                "hover_color": (100, 100, 100),
                "text": "Lane Endless Mode",
                "text_size": 28
            },
            "music": {
                "rect": pygame.Rect(530, 580, 60, 30),
                "color": (100, 100, 200),
                "hover_color": (150, 150, 200),
                "text": music_status,
                "text_size": 22
            },
            "sound_effects": {
                "rect": pygame.Rect(610, 580, 60, 30),
                "color": (100, 100, 200),
                "hover_color": (150, 150, 200),
                "text": sound_effects_status,
                "text_size": 22
            },
            "restart": {
                "rect": pygame.Rect(520, 640, 160, 40),
                "color": (100, 100, 200),
                "hover_color": (150, 150, 200),
                "text": "Restart Game",
                "text_size": 30,
                "confirm": False
            },
            "cancel_restart": {
                "rect": pygame.Rect(710, 630, 80, 40),
                "color": (100, 100, 200),
                "hover_color": (150, 150, 200),
                "text": "Cancel",
                "text_size": 26
            },
            "confirm_restart": {
                "rect": pygame.Rect(800, 630, 80, 40),
                "color": (100, 100, 200),
                "hover_color": (150, 150, 200),
                "text": "Confirm",
                "text_size": 26
            }
        }
    
    def handle_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                # handle main menu button clicks if confirmation box is not open
                if not self.buttons["restart"]["confirm"]:

                    # if saved story mode, return to it, otherwise start a new story mode game
                    if self.buttons["story"]["rect"].collidepoint(event.pos):
                        self.select_button_sound.play()
                        if self.saved_data["story_mode"]["current_scene"]["scene"]:
                            pygame.mixer.music.load(self.saved_data["story_mode"]["current_scene"]["music_path"])
                            pygame.mixer.music.play(-1)
                            return self.saved_data["story_mode"]["current_scene"]["scene"]
                        else:
                            from .story import IntroCutScene
                            return IntroCutScene(self.fonts, self.font_cache, self.saved_data)

                    # if saved endless mode, return to it, otherwise start a new endless mode game
                    elif self.buttons["endless"]["rect"].collidepoint(event.pos):
                        self.select_button_sound.play()
                        if self.saved_data["endless_mode"]["scene"]:
                            pygame.mixer.music.load(self.saved_data["endless_mode"]["music_path"])
                            pygame.mixer.music.play(-1)
                            return self.saved_data["endless_mode"]["scene"]
                        else:
                            return EndlessModeScene(self.fonts, self.font_cache, self.saved_data)

                    # mute or unmute music
                    if self.buttons["music"]["rect"].collidepoint(event.pos):
                        self.select_button_sound.play()
                        if self.saved_data["volume"]["music"]:
                            self.saved_data["volume"]["music"] = False
                            self.buttons["music"]["text"] = "Muted"
                            pygame.mixer.music.set_volume(0)
                        else:
                            self.saved_data["volume"]["music"] = True
                            self.buttons["music"]["text"] = "Playing"
                            pygame.mixer.music.set_volume(0.5)

                    # mute or unmute sound effects
                    if self.buttons["sound_effects"]["rect"].collidepoint(event.pos):
                        if self.saved_data["volume"]["sound_effects"]:
                            self.saved_data["volume"]["sound_effects"] = False
                            self.buttons["sound_effects"]["text"] = "Muted"
                            pygame.mixer.Sound.muted = True
                        else:
                            self.saved_data["volume"]["sound_effects"] = True
                            self.buttons["sound_effects"]["text"] = "Playing"
                            pygame.mixer.Sound.muted = False
                            self.select_button_sound.play()

                    # open confirmation box
                    if self.buttons["restart"]["rect"].collidepoint(event.pos):
                        self.select_button_sound.play()
                        self.buttons["restart"]["confirm"] = True
                        self.buttons["restart"]["text"] = "Confirm ->"

                # handle confirmation box button clicks if confirmation box is open
                else:

                    # cancel restart and close confirmation box
                    if self.buttons["cancel_restart"]["rect"].collidepoint(event.pos):
                        self.select_button_sound.play()
                        self.buttons["restart"]["confirm"] = False
                        self.buttons["restart"]["text"] = "Restart Game"

                    # confirm restart and reset all saved data
                    elif self.buttons["confirm_restart"]["rect"].collidepoint(event.pos):
                        self.select_button_sound.play()
                        self.buttons["restart"]["confirm"] = False
                        self.buttons["restart"]["text"] = "Restart Game"
                        self.saved_data["endless_mode"]["scene"] = None
                        self.saved_data["endless_mode"]["music_path"] = None
                        self.saved_data["endless_mode"]["rounds_survived"] = 0
                        self.saved_data["story_mode"]["current_scene"]["scene"] = None
                        self.saved_data["story_mode"]["current_scene"]["music_path"] = None
                        self.saved_data["story_mode"]["current_scene"]["player_bots"] = []
                        self.saved_data["story_mode"]["current_scene"]["gears"] = 0
                        self.saved_data["story_mode"]["previous_scene"]["scene"] = None
                        self.saved_data["story_mode"]["previous_scene"]["music_path"] = None
                        self.saved_data["story_mode"]["checkpoint"]["scene"] = None
                        self.saved_data["story_mode"]["checkpoint"]["music_path"] = None
                        self.saved_data["story_mode"]["checkpoint"]["player_bots"] = []
                        self.saved_data["story_mode"]["checkpoint"]["gears"] = 0
                        self.saved_data["volume"]["music"] = True
                        self.saved_data["volume"]["sound_effects"] = True
                        self.buttons["music"]["text"] = "Playing"
                        self.buttons["sound_effects"]["text"] = "Playing"
                        pygame.mixer.music.set_volume(0.5)
                        pygame.mixer.Sound.muted = False
        
        return self

    def update(self):
        pass

    def draw(self, screen):
        # draw main menu background
        screen.fill((10, 10, 25))
        mouse_pos = pygame.mouse.get_pos()
        if not self.buttons["restart"]["confirm"]:
            if self.buttons["story"]["rect"].collidepoint(mouse_pos):
                screen.blit(self.story_mode_hover_background, (0, 0))
            elif self.buttons["endless"]["rect"].collidepoint(mouse_pos):
                screen.blit(self.endless_mode_hover_background, (0, 0))

        # draw title text
        welcome_text = render_text(self.fonts, self.text_cache, 24, "Welcome to", (255, 255, 255))
        title_text = render_text(self.fonts, self.text_cache, 120, "Rounds", (255, 255, 255))
        welcome_text_rect = welcome_text.get_rect(center=(600, 80))
        title_text_rect = title_text.get_rect(center=(600, 120))
        screen.blit(welcome_text, welcome_text_rect)
        screen.blit(title_text, title_text_rect)

        # draw volume settings box
        volume_box_rect = pygame.Rect(520, 530, 160, 90)
        pygame.draw.rect(screen, (50, 50, 100), volume_box_rect)
        pygame.draw.rect(screen, (255, 255, 255), volume_box_rect, 2)
        pygame.draw.line(screen, (255, 255, 255), (volume_box_rect.left, volume_box_rect.centery - 20), (volume_box_rect.right - 1, volume_box_rect.centery - 20), 2)
        pygame.draw.line(screen, (255, 255, 255), (volume_box_rect.centerx, volume_box_rect.top + 25), (volume_box_rect.centerx, volume_box_rect.bottom - 1), 2)

        # draw volume settings text
        volume_settings_text = render_text(self.fonts, self.text_cache, 24, "Volume Settings", (255, 255, 255))
        volume_settings_text_rect = volume_settings_text.get_rect(center=(volume_box_rect.centerx, volume_box_rect.centery - 30))
        screen.blit(volume_settings_text, volume_settings_text_rect)
        music_text = render_text(self.fonts, self.text_cache, 24, "Music:", (255, 255, 255))
        music_text_rect = music_text.get_rect(center=(self.buttons["music"]["rect"].centerx, self.buttons["music"]["rect"].centery - 25))
        screen.blit(music_text, music_text_rect)
        sound_effects_text = render_text(self.fonts, self.text_cache, 24, "SFX:", (255, 255, 255))
        sound_effects_text_rect = sound_effects_text.get_rect(center=(self.buttons["sound_effects"]["rect"].centerx, self.buttons["sound_effects"]["rect"].centery - 25))
        screen.blit(sound_effects_text, sound_effects_text_rect)

        # draw restart confirmation box if restart is pressed
        if self.buttons["restart"]["confirm"]:

            # draw confirmation box
            confirm_rect = pygame.Rect(700, 580, 190, 100)
            pygame.draw.rect(screen, (100, 50, 50), confirm_rect)
            pygame.draw.rect(screen, (255, 255, 255), confirm_rect, 2)

            # draw confirmation text
            confirm_text = render_text(self.fonts, self.text_cache, 30, "Confirm Restart", (255, 255, 255))
            confirm_text_rect = confirm_text.get_rect(center=(confirm_rect.centerx, confirm_rect.top + 25))
            screen.blit(confirm_text, confirm_text_rect)

        # draw highest rounds survived text when hovering over endless mode
        if self.buttons["endless"]["rect"].collidepoint(mouse_pos) and not self.buttons["restart"]["confirm"]:
            rounds_survived_text = render_text(self.fonts, self.text_cache, 30, "Highest Rounds Survived:", (255, 255, 255))
            screen.blit(rounds_survived_text, (200, 285))
            rounds_number_text = render_text(self.fonts, self.text_cache, 40, f"{self.saved_data['endless_mode']['rounds_survived']}", (255, 255, 255))
            screen.blit(rounds_number_text, (310, 315))

        # draw buttons
        for button in self.buttons.values():

            # dont draw confirm buttons if restart is not pressed
            if button["text"] in ["Cancel", "Confirm"] and not self.buttons["restart"]["confirm"]:
                continue

            # draw button
            if button["rect"].collidepoint(mouse_pos) and (not self.buttons["restart"]["confirm"] or (self.buttons["restart"]["confirm"] and button["text"] in ["Cancel", "Confirm"])):
                button_color = button["hover_color"]
            else:
                button_color = button["color"]
            pygame.draw.rect(screen, button_color, button["rect"])

            # draw button text
            button_text = render_text(self.fonts, self.text_cache, button["text_size"], button["text"], (255, 255, 255))
            button_text_rect = button_text.get_rect(center=button["rect"].center)
            screen.blit(button_text, button_text_rect)

        # draw lane endless mode coming soon text
        lane_coming_soon_text = render_text(self.fonts, self.text_cache, 24, "(Coming Soon)", (255, 255, 255))
        lane_coming_soon_text_rect = lane_coming_soon_text.get_rect(center=(self.buttons["lane_endless"]["rect"].centerx, self.buttons["lane_endless"]["rect"].centery + 30))
        screen.blit(lane_coming_soon_text, lane_coming_soon_text_rect)

# ------------------------------
# ENDLESS MODE
# ------------------------------

class EndlessModeScene():
    def __init__(self, fonts, font_cache, saved_data):
        # scene texts
        self.fonts = fonts
        self.font_cache = font_cache
        self.text_cache = {}

        # saved game data
        self.saved_data = saved_data

        # scene music and sound effects
        self.music_path = "assets/endless/endless_music.ogg"
        self.saved_data["endless_mode"]["music_path"] = self.music_path
        pygame.mixer.music.load(self.music_path)
        pygame.mixer.music.play(-1)
        self.right_click_sound = pygame.mixer.Sound("assets/characters/right_click_sound.ogg")
        self.select_button_sound = pygame.mixer.Sound("assets/main_menu/select_button_sound.ogg")

        # game over buttons
        self.reset_button_rect = pygame.Rect(450, 400, 300, 50)
        self.return_button_rect = pygame.Rect(450, 470, 300, 50)

        # create game elements
        self.system_box = SystemBox()
        self.action_box = ActionBox()
        self.lore_box = LoreBox()
        self.shop_box = ShopBox()
        self.shop_bar = ShopBar()
        self.shop_menu = ShopMenu()
        self.player_zone = PlayerZone()
        self.enemy_zone = EnemyZone()
        self.execution = Execution()

        # create player bots
        self.gun_bot = GunBot(200, 100)
        self.rico_bot = RicoBot(200, 275)
        self.mod_bot = ModBot(350, 100)
        self.elemental_bot = ElementalBot(200, 450)
        self.lazer_bot = LazerBot(480, 300)
        self.chaos_bot = ChaosBot(350, 275)
        self.duplo_bot = DuploBot(350, 450)

        # all bots and their unlock conditions
        self.all_bots = [
            {"bot": self.gun_bot,        "cost": 0,  "round": 1, "confirm": False, "unlocked": True},
            {"bot": self.rico_bot,       "cost": 0,  "round": 1, "confirm": False, "unlocked": True},
            {"bot": self.mod_bot,        "cost": 10, "round": 6, "confirm": False, "unlocked": False},
            {"bot": self.lazer_bot,      "cost": 20, "round": 11, "confirm": False, "unlocked": False},
            {"bot": self.chaos_bot,      "cost": 30, "round": 21, "confirm": False, "unlocked": False},
            {"bot": self.elemental_bot,  "cost": 40, "round": 31, "confirm": False, "unlocked": False},
            {"bot": self.duplo_bot,      "cost": 50, "round": 41, "confirm": False, "unlocked": False}
        ]

        # all bot upgrades and their costs
        self.bot_upgrades = {
            "Gun Bot": [
                {
                    "action": "Left Gun",
                    "action_number": 0,
                    "stat": "aiming_unlocked",
                    "level": 0,
                    "buff_desc_1": "Unlock Aiming",
                    "buff_desc_2": ["Locked -> Unlocked"],
                    "amount": [True],
                    "cost": [25],
                    "confirm": False
                },
                {
                    "action": "Left Gun",
                    "action_number": 0,
                    "stat": "extra_damage",
                    "level": 0,
                    "buff_desc_1": "+1 damage to all zones",
                    "buff_desc_2": ["Damage: +0 -> +1", "Damage: +1 -> +2", "Damage: +2 -> +3", "Damage: +3 -> +4", "Damage: +4 -> +5"],
                    "amount": [1, 2, 3, 4, 5],
                    "cost": [15, 30, 45, 60, 75],
                    "confirm": False
                },
                {
                    "action": "Left Gun",
                    "action_number": 0,
                    "stat": "marker_speed",
                    "level": 0,
                    "buff_desc_1": "-1 marker speed",
                    "buff_desc_2": ["Speed: 10 -> 9", "Speed: 9 -> 8", "Speed: 8 -> 7", "Speed: 7 -> 6", "Speed: 6 -> 5"],
                    "amount": [9, 8, 7, 6, 5],
                    "cost": [15, 30, 45, 60, 75],
                    "confirm": False
                },
                {
                    "action": "Left Gun",
                    "action_number": 0,
                    "stat": "extra_highest_damage_zone",
                    "level": 0,
                    "buff_desc_1": "+5 highest damage zone",
                    "buff_desc_2": ["Height: +0 -> +5", "Height: +5 -> +10", "Height: +10 -> +15", "Height: +15 -> +20"],
                    "amount": [5, 10, 15, 20],
                    "cost": [25, 50, 75, 100],
                    "confirm": False
                },
                {
                    "action": "Right Gun",
                    "action_number": 1,
                    "stat": "damage",
                    "level": 0,
                    "buff_desc_1": "+1 damage",
                    "buff_desc_2": ["Damage: 1 -> 2", "Damage: 2 -> 3", "Damage: 3 -> 4", "Damage: 4 -> 5"],
                    "amount": [2, 3, 4, 5],
                    "cost": [5, 10, 15, 20],
                    "confirm": False
                }
            ],
            "Rico Bot": [
                {
                    "action": "Heal",
                    "action_number": 0,
                    "stat": "heal",
                    "level": 0,
                    "buff_desc_1": "+1 heal",
                    "buff_desc_2": ["Heal: 1 -> 2", "Heal: 2 -> 3", "Heal: 3 -> 4", "Heal: 4 -> 5"],
                    "amount": [2, 3, 4, 5],
                    "cost": [5, 10, 15, 20],
                    "confirm": False
                },
                {
                    "action": "Heal",
                    "action_number": 0,
                    "stat": "cleanse_unlocked",
                    "level": 0,
                    "buff_desc_1": "Unlock Cleanse",
                    "buff_desc_2": ["Locked -> Unlocked"],
                    "amount": [True],
                    "cost": [50],
                    "confirm": False
                },
                {
                    "action": "Bounce",
                    "action_number": 1,
                    "stat": "damage",
                    "level": 0,
                    "buff_desc_1": "+1 damage",
                    "buff_desc_2": ["Damage: 1 -> 2", "Damage: 2 -> 3", "Damage: 3 -> 4", "Damage: 4 -> 5"],
                    "amount": [2, 3, 4, 5],
                    "cost": [10, 20, 35, 50],
                    "confirm": False
                },
                {
                    "action": "Bounce",
                    "action_number": 1,
                    "stat": "bounce_amount",
                    "level": 0,
                    "buff_desc_1": "+1 bounce",
                    "buff_desc_2": ["Bounces: 2 -> 3", "Bounces: 3 -> 4", "Bounces: 4 -> 5", "Bounces: 5 -> 6"],
                    "amount": [3, 4, 5, 6],
                    "cost": [10, 20, 35, 50],
                    "confirm": False
                }
            ],
            "Mod Bot": [
                {
                    "action": "Percentage",
                    "action_number": 0,
                    "stat": "damage",
                    "level": 0,
                    "buff_desc_1": "+10% damage",
                    "buff_desc_2": ["Damage: 10% -> 20%", "Damage: 20% -> 30%", "Damage: 30% -> 40%", "Damage: 40% -> 50%"],
                    "amount": [0.2, 0.3, 0.4, 0.5],
                    "cost": [5, 10, 25, 50],
                    "confirm": False
                },
                {
                    "action": "Shield",
                    "action_number": 1,
                    "stat": "shield",
                    "level": 0,
                    "buff_desc_1": "+10% reduction",
                    "buff_desc_2": ["Reduction: 10% -> 20%", "Reduction: 20% -> 30%", "Reduction: 30% -> 40%", "Reduction: 40% -> 50%"],
                    "amount": [0.8, 0.7, 0.6, 0.5],
                    "cost": [5, 10, 15, 20],
                    "confirm": False
                }
            ],
            "Lazer Bot": [
                {
                    "action": "Pierce",
                    "action_number": 0,
                    "stat": "damage",
                    "level": 0,
                    "buff_desc_1": "+1 damage",
                    "buff_desc_2": ["Damage: 1 -> 2", "Damage: 2 -> 3", "Damage: 3 -> 4", "Damage: 4 -> 5"],
                    "amount": [2, 3, 4, 5],
                    "cost": [20, 30, 40, 50],
                    "confirm": False
                },
                {
                    "action": "Barrage",
                    "action_number": 1,
                    "stat": "damage",
                    "level": 0,
                    "buff_desc_1": "+1 damage",
                    "buff_desc_2": ["Damage: 1 -> 2", "Damage: 2 -> 3", "Damage: 3 -> 4", "Damage: 4 -> 5"],
                    "amount": [2, 3, 4, 5],
                    "cost": [20, 30, 40, 50],
                    "confirm": False
                },
                {
                    "action": "Barrage",
                    "action_number": 1,
                    "stat": "barrage_charge_needed",
                    "level": 0,
                    "buff_desc_1": "-5 barrage charge",
                    "buff_desc_2": ["Charge Needed: 20 -> 15", "Charge Needed: 15 -> 10", "Charge Needed: 10 -> 5"],
                    "amount": [15, 10, 5],
                    "cost": [10, 30, 50],
                    "confirm": False
                }
            ],
            "Chaos Bot": [
                {
                    "action": "Random",
                    "action_number": 0,
                    "stat": "min_power",
                    "level": 0,
                    "buff_desc_1": "+1 min power",
                    "buff_desc_2": ["Min Power: 1 -> 2", "Min Power: 2 -> 3", "Min Power: 3 -> 4", "Min Power: 4 -> 5"],
                    "amount": [2, 3, 4, 5],
                    "cost": [20, 30, 40, 50],
                    "confirm": False
                },
                {
                    "action": "Random",
                    "action_number": 0,
                    "stat": "max_power",
                    "level": 0,
                    "buff_desc_1": "+1 max power",
                    "buff_desc_2": ["Max Power: 5 -> 6", "Max Power: 6 -> 7", "Max Power: 7 -> 8", "Max Power: 8 -> 9", "Max Power: 9 -> 10"],
                    "amount": [6, 7, 8, 9, 10],
                    "cost": [20, 30, 40, 50, 60],
                    "confirm": False
                },
                {
                    "action": "Barrier",
                    "action_number": 1,
                    "stat": "block",
                    "level": 0,
                    "buff_desc_1": "+10% block",
                    "buff_desc_2": ["Block: 10% -> 20%", "Block: 20% -> 30%", "Block: 30% -> 40%", "Block: 40% -> 50%"],
                    "amount": [20, 30, 40, 50],
                    "cost": [5, 10, 15, 20],
                    "confirm": False
                }
            ],
            "Elemental Bot": [
                {
                    "action": "Fire",
                    "action_number": 0,
                    "stat": "damage",
                    "level": 0,
                    "buff_desc_1": "+1 damage",
                    "buff_desc_2": ["Damage: 1 -> 2", "Damage: 2 -> 3", "Damage: 3 -> 4", "Damage: 4 -> 5"],
                    "amount": [2, 3, 4, 5],
                    "cost": [10, 20, 30, 40],
                    "confirm": False
                },
                {
                    "action": "Fire",
                    "action_number": 0,
                    "stat": "fire_rounds_amount",
                    "level": 0,
                    "buff_desc_1": "+1 round",
                    "buff_desc_2": ["Round: 2 -> 3", "Round: 3 -> 4", "Round: 4 -> 5"],
                    "amount": [3, 4, 5],
                    "cost": [10, 20, 30],
                    "confirm": False
                },
                {
                    "action": "Ice",
                    "action_number": 1,
                    "stat": "ice_hits_needed",
                    "level": 0,
                    "buff_desc_1": "-1 freeze hit needed",
                    "buff_desc_2": ["Hits Needed: 3 -> 2", "Hits Needed: 2 -> 1"],
                    "amount": [2, 1],
                    "cost": [15, 30],
                    "confirm": False
                }
            ],
            "Duplo Bot": [
                {
                    "action": "Mark",
                    "action_number": 1,
                    "stat": "mark_hits_needed",
                    "level": 0,
                    "buff_desc_1": "-1 mark hit needed",
                    "buff_desc_2": ["Hits Needed: 2 -> 1"],
                    "amount": [1],
                    "cost": [25],
                    "confirm": False
                },
                {
                    "action": "Mark",
                    "action_number": 1,
                    "stat": "double_gears_unlocked",
                    "level": 0,
                    "buff_desc_1": "Unlock Double Gears",
                    "buff_desc_2": ["Locked -> Unlocked"],
                    "amount": [True],
                    "cost": [25],
                    "confirm": False
                }
            ]
        }

        # slots for enemies to spawn in
        self.enemy_slots = [
            {"x": 600, "y": 0, "occupied": False}, # front, top
            {"x": 600, "y": 200, "occupied": False}, # front, middle
            {"x": 600, "y": 400, "occupied": False}, # front, bottom
            {"x": 800, "y": 0, "occupied": False}, # middle, top
            {"x": 800, "y": 200, "occupied": False}, # middle, middle
            {"x": 800, "y": 400, "occupied": False}, # middle, bottom
            {"x": 1000, "y": 0, "occupied": False}, # back, top
            {"x": 1000, "y": 200, "occupied": False}, # back, middle
            {"x": 1000, "y": 400, "occupied": False} # back, bottom
        ]

        # different types of goons and their spawn conditions
        self.goon_types = [
            {"goon": BasicGoon, "round": 1, "weight": 4},
            {"goon": TankyGoon, "round": 1, "weight": 3},
            {"goon": BounceGoon, "round": 1, "weight": 3},
            {"goon": SpitefulGoon, "round": 1, "weight": 3},

            {"goon": PowerfulGoon, "round": 5, "weight": 2},
            {"goon": PercentageGoon, "round": 5, "weight": 2},
            {"goon": RandomGoon, "round": 10, "weight": 2},
            {"goon": ChargeGoon, "round": 10, "weight": 1},

            {"goon": FireGoon, "round": 5, "weight": 2},
            {"goon": IceGoon, "round": 10, "weight": 1},
            {"goon": MarkGoon, "round": 10, "weight": 1},
            {"goon": NerfGoon, "round": 10, "weight": 1},

            {"goon": ReductionGoon, "round": 5, "weight": 2},
            {"goon": BlockGoon, "round": 5, "weight": 2},
            {"goon": HealingGoon, "round": 1, "weight": 3},
            {"goon": HealtonGoon, "round": 10, "weight": 2}
        ]

        # initial list of characters and effects
        self.player_bots = [self.gun_bot, self.rico_bot]
        self.enemy_goons = []
        self.active_effects = []
    
        # initial variables for player turn
        self.battle_state = "Player Turn"
        self.previous_battle_state = "Player Turn"
        self.active_bot = None
        self.chosen_action = None
    
        # initial variables related to lore box
        self.inspecting_character = None
        self.lore_height = 0
        self.lore_scroll = 0.0
        self.lore_target_scroll = 0.0
    
        # initial variables related to shop
        self.menu_height = 0
        self.menu_scroll = 0.0
        self.menu_target_scroll = 0.0
    
        # initial variables for game progression
        self.gears = 0
        self.rounds = 1

        # load initial character images
        for bot in self.all_bots:
            bot["bot"].load_images()
        for goon in self.goon_types:
            goon["goon"].load_images()

        # inital gun bot aiming setup
        self.gun_bot.reset_gun_aiming()

        # spawn two basic goons at the start of the game in random empty slots
        for _ in range(2):

            # find empty slots
            empty_slots = []
            for i, slot in enumerate(self.enemy_slots):
                if not slot["occupied"]:
                    empty_slots.append(i)

            # choose a random empty slot
            slot_id = random.choice(empty_slots)
            slot = self.enemy_slots[slot_id]
            slot["occupied"] = True

            # random offsets for the goon spawn position
            x_offset = random.randint(0, 100)
            y_offset = random.randint(40, 100)

            # spawn a basic goon
            new_goon = BasicGoon(
                slot["x"] + x_offset,
                slot["y"] + y_offset,
                slot_id, False)
            self.enemy_goons.append(new_goon)

    def handle_input(self, events):
        # dont allow any other input if the game is over
        if self.battle_state == "Game Over":
            for event in events:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                    # reset the endless mode
                    if self.reset_button_rect.collidepoint(event.pos):
                        self.select_button_sound.play()
                        self.saved_data["endless_mode"]["scene"] = None
                        return EndlessModeScene(self.fonts, self.font_cache, self.saved_data)

                    # return to the main menu with saved scene
                    elif self.return_button_rect.collidepoint(event.pos):
                        self.select_button_sound.play()
                        self.saved_data["endless_mode"]["scene"] = None
                        return MainMenuScene(self.fonts, self.font_cache, self.saved_data)
                    
            return self

        for event in events:

            # handles mouse clicks
            if event.type == pygame.MOUSEBUTTONDOWN:

                # update target scroll based on mouse scroll
                self.lore_target_scroll = self.lore_box.handle_event_scroll(event, self.lore_height, self.lore_target_scroll)
                self.menu_target_scroll = self.shop_menu.handle_event_scroll(event, self.battle_state, self.menu_height, self.menu_target_scroll)

                # handle left mouse clicks
                if event.button == 1:

                    # handle system box events
                    self.battle_state, self.previous_battle_state = self.system_box.handle_event(event, self.battle_state, self.previous_battle_state)

                    # handle confirmation popup events
                    if self.battle_state == "Confirm Popup":

                        # handle confirmation popup button clicks
                        if self.system_box.confirm_button_rect.collidepoint(event.pos):
                            self.select_button_sound.play()

                            # reset the endless mode
                            if self.system_box.popup == "reset":
                                self.saved_data["endless_mode"]["scene"] = None
                                return EndlessModeScene(self.fonts, self.font_cache, self.saved_data)

                            # return to the main menu with saved scene
                            elif self.system_box.popup == "return":
                                self.battle_state = self.previous_battle_state
                                self.system_box.popup = None
                                self.saved_data["endless_mode"]["scene"] = self
                                return MainMenuScene(self.fonts, self.font_cache, self.saved_data)

                        # return back to the game
                        elif self.system_box.cancel_button_rect.collidepoint(event.pos):
                            self.select_button_sound.play()
                            self.battle_state = self.previous_battle_state
                            self.system_box.popup = None
                            return self

                    # handle lore box events
                    self.battle_state, self.previous_battle_state, self.lore_scroll, self.lore_target_scroll = self.lore_box.handle_event_click(event,
                        self.battle_state, self.previous_battle_state,
                        self.inspecting_character, self.lore_height, self.lore_scroll, self.lore_target_scroll)

                    # handle shop box events
                    self.battle_state, self.previous_battle_state = self.shop_box.handle_event(event, self.all_bots, self.bot_upgrades, self.battle_state, self.previous_battle_state)

                    # handle shop bar and menu events when shop is open
                    if self.battle_state == "Shop":
                        self.menu_target_scroll = self.shop_bar.handle_event(event, self.all_bots, self.bot_upgrades, self.menu_height, self.menu_target_scroll)
                        self.previous_battle_state, self.gears = self.shop_menu.handle_event_click(event,
                            self.all_bots, self.bot_upgrades,
                            self.player_bots, self.enemy_goons, self.active_effects,
                            self.previous_battle_state,
                            self.menu_scroll,
                            self.gears, self.rounds)

                    # handle other events when lore and shop aren't active
                    elif self.battle_state not in ["Lore Expanded", "Shop", "Confirm Popup"]:

                        # handle player zone, enemy zone, and action box events
                        self.inspecting_character, self.lore_scroll, self.lore_target_scroll, self.gears = self.enemy_zone.handle_event(event,
                            self.enemy_slots,
                            self.enemy_goons, self.active_effects,
                            self.battle_state,
                            self.inspecting_character, self.lore_scroll, self.lore_target_scroll,
                            self.gears)
                        self.battle_state, self.active_bot, self.chosen_action, self.inspecting_character, self.lore_scroll, self.lore_target_scroll = self.player_zone.handle_event(event,
                            self.player_bots,
                            self.battle_state, self.active_bot, self.chosen_action,
                            self.inspecting_character, self.lore_scroll, self.lore_target_scroll)
                        self.battle_state, self.chosen_action, self.inspecting_character, self.lore_scroll, self.lore_target_scroll = self.action_box.handle_event(event,
                            self.battle_state, self.active_bot, self.chosen_action,
                            self.inspecting_character, self.lore_scroll, self.lore_target_scroll)

                        # execute the chosen action
                        self.battle_state, self.active_bot, self.chosen_action, self.inspecting_character = self.execution.execute_action(event,
                            self.player_bots, self.enemy_goons, self.active_effects,
                            self.battle_state, self.active_bot, self.chosen_action,
                            self.inspecting_character)
                        self.battle_state, self.active_bot, self.chosen_action, self.inspecting_character = self.execution.execute_laser_action(event,
                            self.player_bots, self.enemy_goons, self.active_effects,
                            self.battle_state, self.active_bot, self.chosen_action,
                            self.inspecting_character)

                # handle right mouse clicks
                elif event.button == 3:

                    # close shop
                    if self.battle_state == "Shop":
                        self.battle_state = self.previous_battle_state
                        self.right_click_sound.play()

                        # reset all unlock and upgrades confirmations
                        for b in self.all_bots:
                            b["confirm"] = False
                            for u in self.bot_upgrades[b["bot"].name]:
                                u["confirm"] = False

                    # close lore box
                    elif self.battle_state == "Lore Expanded":
                        self.battle_state = self.previous_battle_state
                        self.lore_scroll = 0
                        self.lore_target_scroll = 0
                        self.right_click_sound.play()

                    # close confirmation popup
                    elif self.battle_state == "Confirm Popup":
                        self.battle_state = self.previous_battle_state
                        self.system_box.popup = None
                        self.right_click_sound.play()

                    # deselect action, bot, or inspected character
                    elif self.battle_state != "Lazer Movement":
                        if self.chosen_action:
                            self.chosen_action = None
                            self.battle_state = "Player Turn"
                            self.right_click_sound.play()
                        elif self.active_bot:
                            self.inspecting_character = None
                            self.active_bot = None
                            self.right_click_sound.play()
                        elif self.inspecting_character:
                            self.inspecting_character = None
                            self.right_click_sound.play()

            # handles mouse release
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:

                # release lazer bot movement
                self.battle_state, self.active_bot, self.chosen_action, self.inspecting_character = self.execution.execute_laser_action(event,
                    self.player_bots, self.enemy_goons, self.active_effects,
                    self.battle_state, self.active_bot, self.chosen_action,
                    self.inspecting_character)

            # handles key presses
            elif event.type == pygame.KEYDOWN:

                # handle action box events
                if self.battle_state not in ["Lore Expanded", "Shop", "Confirm Popup", "Lazer Movement"]:
                    self.battle_state, self.chosen_action, self.inspecting_character, self.lore_scroll, self.lore_target_scroll = self.action_box.handle_event(event,
                        self.battle_state, self.active_bot, self.chosen_action,
                        self.inspecting_character, self.lore_scroll, self.lore_target_scroll)

        return self

    def update(self):
        # change to player turn over if all enemies are dead
        enemies_alive = False
        for enemy in self.enemy_goons:
            if enemy.real_health > 0:
                enemies_alive = True
                break
        if not enemies_alive:
            self.battle_state = "Player Turn Over"
            for bot in self.player_bots:
                bot.acted = True
                for action in bot.actions:
                    action["used"] = True

        # reset active bot if it is dead
        if self.active_bot and (self.active_bot.real_health <= 0 or self.active_bot.frozen_rounds > 0):
            self.active_bot = None
            self.chosen_action = None
            self.inspecting_character = None
            if self.battle_state not in ["Shop", "Confirm Popup", "Lore Expanded", "Game Over"]:
                self.battle_state = "Player Turn"

        # change to player turn over if all player bots finished their actions
        if self.battle_state == "Player Turn":
            bots_finished = True
            for bot in self.player_bots:
                if bot.real_health > 0 and not bot.acted:
                    bots_finished = False
                    break
            if bots_finished:
                self.battle_state = "Player Turn Over"
        
        # change to enemy turn if player turn is over and all projectiles have reached their target
        if self.battle_state == "Player Turn Over":
            projectiles_effects_active = False
            for effect in self.active_effects:
                if not isinstance(effect, FloatingText):
                    projectiles_effects_active = True
                    break
            if not projectiles_effects_active:
                self.battle_state = "Enemy Turn"

        # execute enemy attacks
        self.battle_state = self.execution.execute_enemy_attacks(self.player_bots, self.enemy_goons, self.active_effects, self.battle_state)

        # change to round end if enemy turn is over and all projectiles have reached their target
        if self.battle_state == "Enemy Turn Over":
            projectiles_effects_active = False
            for effect in self.active_effects:
                if not isinstance(effect, FloatingText):
                    projectiles_effects_active = True
                    break
            if not projectiles_effects_active:
                self.battle_state = "Round End"

        # handle round end and spawn new goons
        if self.battle_state == "Round End":
            if self.rounds > self.saved_data["endless_mode"]["rounds_survived"]:
                self.saved_data["endless_mode"]["rounds_survived"] = self.rounds
            self.battle_state, self.gears, self.rounds = self.execution.round_end(self.player_bots, self.enemy_goons, self.active_effects, self.battle_state, self.gears, self.rounds, self.gun_bot, self.elemental_bot)
            self.gears = self.enemy_zone.spawn_goons(self.enemy_slots, self.goon_types, self.enemy_goons, self.active_effects, self.gears, self.rounds)

        # check if game is over
        game_end = True
        for bot in self.player_bots:
            if bot.real_health > 0:
                game_end = False
                break
        if game_end:
            self.lore_target_scroll = 0
            self.lore_scroll = 0
            self.battle_state = "Game Over"

        # update character animations
        self.player_zone.update(self.player_bots, self.battle_state, self.active_bot, self.chosen_action)
        self.enemy_zone.update(self.enemy_goons)

        # update and remove effects
        for effect in self.active_effects[:]:
            if isinstance(effect, (FloatingText, ShieldProjectile, GlitchyBlockProjectile, LaserProjectile)):
                effect.update()
            elif isinstance(effect, (HealProjectile, GlitchyHealProjectile)):
                effect.update(self.active_effects)
            else:
                effect.update(self.player_bots, self.enemy_goons, self.active_effects)
            if not effect.active:
                self.active_effects.remove(effect)

        # update scrolling positions
        self.lore_scroll = self.lore_box.update(self.lore_scroll, self.lore_target_scroll)
        self.menu_scroll = self.shop_menu.update(self.menu_scroll, self.menu_target_scroll)

    def draw(self, screen):
        # background color
        screen.fill((0, 0, 0))

        # draw player and enemy zones
        self.player_zone.draw(screen, self.fonts, self.text_cache, self.player_bots, self.battle_state, self.active_bot, self.chosen_action, self.inspecting_character)
        self.enemy_zone.draw(screen, self.fonts, self.text_cache, self.enemy_goons, self.battle_state, self.inspecting_character, self.elemental_bot)

        # draw shop stuff
        self.shop_box.draw(screen, self.fonts, self.font_cache, self.text_cache, self.battle_state, self.active_bot, self.gears, self.rounds)
        self.shop_bar.draw(screen, self.fonts, self.text_cache, self.all_bots, self.battle_state)
        self.menu_height = self.shop_menu.draw(screen, self.fonts, self.font_cache, self.text_cache, self.all_bots, self.bot_upgrades, self.battle_state, self.menu_height, self.menu_scroll, self.gears, self.rounds)

        # draw bottom boxes
        self.system_box.draw(screen, self.fonts, self.font_cache, self.text_cache, self.battle_state, self.active_bot)
        self.action_box.draw(screen, self.font_cache, self.text_cache, self.battle_state, self.active_bot, self.chosen_action)
        self.lore_height = self.lore_box.draw(screen, self.fonts, self.text_cache, self.battle_state, self.inspecting_character, self.lore_scroll)

        # draw all active effects
        for effect in self.active_effects:
            if isinstance(effect, FloatingText):
                effect.draw(screen, self.fonts, self.text_cache)
            else:
                effect.draw(screen)

        # draw bot action indicators if active
        self.gun_bot.draw_gun_aiming(screen, self.font_cache, self.text_cache, self.active_bot, self.chosen_action)
        self.lazer_bot.draw_laser(screen, self.enemy_goons, self.battle_state)

        # draw game over box if the game is over
        if self.battle_state == "Game Over":
            mouse_pos = pygame.mouse.get_pos()

            # draw game over box background
            pygame.draw.rect(screen, (25, 25, 50), (430, 300, 340, 240))
            pygame.draw.rect(screen, (255, 255, 255), (430, 300, 340, 240), 3)

            # draw game over text
            game_over_text = render_text(self.fonts, self.text_cache, 40, "Game Over", (255, 255, 255))
            game_over_text_rect = game_over_text.get_rect(center=(600, 330))
            screen.blit(game_over_text, game_over_text_rect)

            # draw survival rounds text
            survival_text = render_text(self.fonts, self.text_cache, 40, f"Survived: {self.rounds - 1} rounds", (255, 255, 255))
            survival_text_rect = survival_text.get_rect(center=(600, 370))
            screen.blit(survival_text, survival_text_rect)

            # draw reset button
            if self.reset_button_rect.collidepoint(mouse_pos):
                button_color = (150, 150, 255)
            else:
                button_color = (100, 100, 255)
            pygame.draw.rect(screen, button_color, self.reset_button_rect)
            pygame.draw.rect(screen, (255, 255, 255), self.reset_button_rect, 3)

            # draw reset button text
            reset_text = dynamic_text(self.font_cache, self.text_cache, "Reset Endless Mode", 280, 40, (255, 255, 255))
            reset_text_rect = reset_text.get_rect(center=self.reset_button_rect.center)
            screen.blit(reset_text, reset_text_rect)

            # draw return button
            if self.return_button_rect.collidepoint(mouse_pos):
                button_color = (150, 150, 255)
            else:
                button_color = (100, 100, 255)
            pygame.draw.rect(screen, button_color, self.return_button_rect)
            pygame.draw.rect(screen, (255, 255, 255), self.return_button_rect, 3)

            # draw return button text
            return_text = dynamic_text(self.font_cache, self.text_cache, "Return to Main Menu", 280, 40, (255, 255, 255))
            return_text_rect = return_text.get_rect(center=self.return_button_rect.center)
            screen.blit(return_text, return_text_rect)
