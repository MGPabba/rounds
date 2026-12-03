# scenes.py

# import libraries
import pygame
import random
import math

# import game modules
from .abilities import MetalObject, CheckpointRunes
from .bots import GunBot, RicoBot, ModBot, ElementalBot, LazerBot, ChaosBot, DuploBot, HealerBot
from .goons import (
    BasicGoon, TankyGoon, BounceGoon, SpitefulGoon,
    PowerfulGoon, PercentageGoon, RandomGoon, ChargeGoon,
    FireGoon, IceGoon, MarkGoon, NerfGoon,
    ReductionGoon, BlockGoon, HealingGoon, HealtonGoon,
    DummyGoon, PatrollingGoon
)
from .helper import wrap_text, dynamic_text, render_text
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
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        self.select_button_sound = pygame.mixer.Sound("assets/main_menu/select_scene_button_sound.ogg")

        # scene buttons
        self.story_button = pygame.Rect(500, 335, 200, 80)
        self.endless_button = pygame.Rect(500, 500, 200, 80)
    
    def handle_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                # if saved story mode, return to it, otherwise start a new story mode game
                if self.story_button.collidepoint(event.pos):
                    self.select_button_sound.play()
                    if self.saved_data["story_mode"]["scene"]:
                        return self.saved_data["story_mode"]["scene"]
                    else:
                        return Chapter1CutScene(self.fonts, self.font_cache)

                # if saved endless mode, return to it, otherwise start a new endless mode game
                elif self.endless_button.collidepoint(event.pos):
                    self.select_button_sound.play()
                    if self.saved_data["endless_mode"]["scene"]:
                        pygame.mixer.music.load(self.saved_data["endless_mode"]["music_path"])
                        pygame.mixer.music.set_volume(0.5)
                        pygame.mixer.music.play(-1)
                        return self.saved_data["endless_mode"]["scene"]
                    else:
                        return EndlessModeScene(self.fonts, self.font_cache, self.saved_data)
        
        return self

    def update(self):
        pass

    def draw(self, screen):
        # draw main menu background
        screen.fill((10, 10, 25))
        mouse_pos = pygame.mouse.get_pos()

        # draw title text
        welcome_text = render_text(self.fonts, self.text_cache, 24, "Welcome to", (255, 255, 255))
        title_text = render_text(self.fonts, self.text_cache, 120, "Rounds", (255, 255, 255))
        welcome_text_rect = welcome_text.get_rect(center=(600, 160))
        title_text_rect = title_text.get_rect(center=(600, 200))
        screen.blit(welcome_text, welcome_text_rect)
        screen.blit(title_text, title_text_rect)

        # draw story mode button
        if self.story_button.collidepoint(mouse_pos):
            button_color = (150, 150, 255)
        else:
            button_color = (100, 100, 255)
        pygame.draw.rect(screen, button_color, self.story_button)

        # draw story mode button text
        story_text = dynamic_text(self.font_cache, self.text_cache, "Story Mode", 180, 30, (255, 255, 255))
        story_text_rect = story_text.get_rect(center=(600, 375))
        screen.blit(story_text, story_text_rect)

        # draw endless mode button
        if self.endless_button.collidepoint(mouse_pos):
            button_color = (150, 150, 255)
        else:
            button_color = (100, 100, 255)
        pygame.draw.rect(screen, button_color, self.endless_button)

        # draw endless mode button text
        endless_text = dynamic_text(self.font_cache, self.text_cache, "Endless Mode", 180, 80, (255, 255, 255))
        endless_text_rect = endless_text.get_rect(center=(600, 540))
        screen.blit(endless_text, endless_text_rect)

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
        pygame.mixer.music.load(self.music_path)
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        self.right_click_sound = pygame.mixer.Sound("assets/characters/right_click_sound.ogg")
        self.select_button_sound = pygame.mixer.Sound("assets/main_menu/select_scene_button_sound.ogg")

        # game over buttons
        self.reset_button = pygame.Rect(450, 400, 300, 50)
        self.return_button = pygame.Rect(450, 470, 300, 50)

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
                    if self.reset_button.collidepoint(event.pos):
                        self.select_button_sound.play()
                        self.saved_data["endless_mode"]["scene"] = None
                        return EndlessModeScene(self.fonts, self.font_cache, self.saved_data)

                    # return to the main menu with saved scene
                    elif self.return_button.collidepoint(event.pos):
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
                                self.saved_data["endless_mode"]["music_path"] = self.music_path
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
            survival_text = render_text(self.fonts, self.text_cache, 40, f"Survived: {self.rounds} rounds", (255, 255, 255))
            survival_text_rect = survival_text.get_rect(center=(600, 370))
            screen.blit(survival_text, survival_text_rect)

            # draw reset button
            if self.reset_button.collidepoint(mouse_pos):
                button_color = (150, 150, 255)
            else:
                button_color = (100, 100, 255)
            pygame.draw.rect(screen, button_color, self.reset_button)
            pygame.draw.rect(screen, (255, 255, 255), self.reset_button, 3)

            # draw reset button text
            reset_text = dynamic_text(self.font_cache, self.text_cache, "Reset Endless Mode", 280, 40, (255, 255, 255))
            reset_text_rect = reset_text.get_rect(center=self.reset_button.center)
            screen.blit(reset_text, reset_text_rect)

            # draw return button
            if self.return_button.collidepoint(mouse_pos):
                button_color = (150, 150, 255)
            else:
                button_color = (100, 100, 255)
            pygame.draw.rect(screen, button_color, self.return_button)
            pygame.draw.rect(screen, (255, 255, 255), self.return_button, 3)

            # draw return button text
            return_text = dynamic_text(self.font_cache, self.text_cache, "Return to Main Menu", 280, 40, (255, 255, 255))
            return_text_rect = return_text.get_rect(center=self.return_button.center)
            screen.blit(return_text, return_text_rect)

# ------------------------------
# STORY MODE
# ------------------------------

class Chapter1CutScene():
    def __init__(self, fonts, font_cache):
        # scene texts
        self.fonts = fonts
        self.font_cache = font_cache
        self.text_cache = {}

        # scene buttons
        self.next_button_rect = pygame.Rect(920, 620, 100, 60)

        # script for the cutscene with images and dialogue lines
        self.script = [
            {
                "image_path": "assets/chapter1/cutscenes/scene1.png",
                "lines": [
                    "Long ago ... ",
                    "... like two months ago ...",
                    "... the earth was just there."
                ]
            },
            {
                "image_path": "assets/chapter1/cutscenes/scene2.png",
                "lines": [
                    "But then the aliens attacked!",
                    "Aliens robots with technology much more advanced than humans."
                ]
            },
            {
                "image_path": "assets/chapter1/cutscenes/scene3.png",
                "lines": [
                    "They destroyed many cities and caused much chaos.",
                    "But all hope was not lost ..."
                ]
            },
            {
                "image_path": "assets/chapter1/cutscenes/scene4.png",
                "lines": [
                    "... as the humans have discovered magic!"
                ]
            },
            {
                "image_path": "assets/chapter1/cutscenes/scene5.png",
                "lines": [
                    "Scientists and engineers have studied and discovered how to infuse magic into technology.",
                    "With this new technology, humans can create something powerful to fight back!"
                ]
            }
        ]

        # initial variables for cutscene progression
        self.current_image = 0
        self.current_line = 0

        # load and scale images for the cutscene
        self.images = []
        for scene in self.script:
            image = pygame.image.load(scene["image_path"]).convert_alpha()
            scaled_image = pygame.transform.scale_by(image, 2)
            self.images.append(scaled_image)

    def handle_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.next_button_rect.collidepoint(event.pos):

                    # advance to the next image if the lines for this image are done
                    if self.current_line >= len(self.script[self.current_image]["lines"])-1:
                        self.current_image += 1
                        self.current_line = 0

                        # advance to the next scene if the cutscene is done
                        if self.current_image >= len(self.script):
                            return TutorialBattleScene(self.fonts, self.font_cache)
                        
                    # advance to the next line
                    else:
                        self.current_line += 1
        return self

    def update(self):
        pass

    def draw(self, screen):
        # draw background
        screen.fill((0, 0, 0))
        screen.blit(self.images[self.current_image], (0, 0))

        # draw dialogue box
        pygame.draw.rect(screen, (100, 100, 255), (300, 620, 600, 60))
        pygame.draw.rect(screen, (255, 255, 255), (300, 620, 600, 60), 3)

        # draw dialogue text
        dialogue_lines = wrap_text(self.script[self.current_image]["lines"][self.current_line], self.fonts, 580)
        for i, line in enumerate(dialogue_lines):
            dialogue_text = render_text(self.fonts, self.text_cache, 24, line, (255, 255, 255))
            screen.blit(dialogue_text, (310, 630 + i * 25))

        # draw next button
        mouse_pos = pygame.mouse.get_pos()
        if self.next_button_rect.collidepoint(mouse_pos):
            button_color = (150, 150, 255)
        else:
            button_color = (100, 100, 255)
        pygame.draw.rect(screen, button_color, self.next_button_rect)
        pygame.draw.rect(screen, (255, 255, 255), self.next_button_rect, 3)

        # draw next button text
        next_text = dynamic_text(self.font_cache, self.text_cache, "Next", 90, 50, (255, 255, 255))
        next_text_rect = next_text.get_rect(center=self.next_button_rect.center)
        screen.blit(next_text, next_text_rect)

class BattleScene():
    def __init__(self, fonts, font_cache):
        # scene texts
        self.fonts = fonts
        self.font_cache = font_cache
        self.text_cache = {}

        # create game elements
        self.action_box = ActionBox()
        self.lore_box = LoreBox()
        self.player_zone = PlayerZone()
        self.enemy_zone = EnemyZone()
        self.execution = Execution()

        # create player bots to not crash
        self.elemental_bot = ElementalBot(0, 0)

        # initial list of effects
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
    
        # initial variables for game progression
        self.gears = 0
        self.rounds = 1

    def handle_input(self, events):
        # dont allow any input if the game is over
        if self.battle_state == "Game Over":
            return self

        for event in events:

            # handles mouse clicks
            if event.type == pygame.MOUSEBUTTONDOWN:

                # update target scroll based on mouse scroll
                self.lore_target_scroll = self.lore_box.handle_event_scroll(event, self.lore_height, self.lore_target_scroll)

                # handle left mouse clicks
                if event.button == 1:

                    # handle lore box events
                    self.battle_state, self.previous_battle_state, self.lore_scroll, self.lore_target_scroll = self.lore_box.handle_event_click(event,
                        self.battle_state, self.previous_battle_state,
                        self.inspecting_character, self.lore_height, self.lore_scroll, self.lore_target_scroll)

                    # handle other events when lore isn't active
                    if self.battle_state != "Lore Expanded":

                        # handle player zone, enemy zone, and action box events
                        self.inspecting_character, self.lore_scroll, self.lore_target_scroll, self.gears = self.enemy_zone.handle_event(event, None,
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

                    # close lore box
                    if self.battle_state == "Lore Expanded":
                        self.battle_state = self.previous_battle_state
                        self.lore_scroll = 0
                        self.lore_target_scroll = 0

                    # deselect action, bot, or inspected character
                    elif self.battle_state != "Lazer Movement":
                        if self.chosen_action:
                            self.chosen_action = None
                            self.battle_state = "Player Turn"
                        elif self.active_bot:
                            self.inspecting_character = None
                            self.active_bot = None
                        elif self.inspecting_character:
                            self.inspecting_character = None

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
                if self.battle_state not in ["Lore Expanded", "Lazer Movement"]:
                    self.battle_state, self.chosen_action, self.inspecting_character, self.lore_scroll, self.lore_target_scroll = self.action_box.handle_event(event,
                        self.battle_state, self.active_bot, self.chosen_action,
                        self.inspecting_character, self.lore_scroll, self.lore_target_scroll)

        return self

    def update(self):
        # change to victory if all enemies are dead
        if self.battle_state != "Victory":
            enemies_alive = False
            for enemy in self.enemy_goons:
                if enemy.real_health > 0:
                    enemies_alive = True
                    break
            if not enemies_alive:
                self.battle_state = "Victory"
                self.active_effects.append(FloatingText((255, 255, 255), 460, 300, "Victory!"))
                for bot in self.player_bots:
                    bot.reset_actions()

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

        # handle round end
        if self.battle_state == "Round End":
            self.battle_state, self.gears, self.rounds = self.execution.round_end(self.player_bots, self.enemy_goons, self.active_effects, self.battle_state, self.gears, self.rounds, self.gun_bot, self.elemental_bot)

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

    def draw(self, screen):
        # background color
        screen.fill((0, 0, 0))

        # draw player and enemy zones
        self.player_zone.draw(screen, self.fonts, self.text_cache, self.player_bots, self.battle_state, self.active_bot, self.chosen_action, self.inspecting_character)
        self.enemy_zone.draw(screen, self.fonts, self.text_cache, self.enemy_goons, self.battle_state, self.inspecting_character, self.elemental_bot)

        # draw bottom boxes
        self.action_box.draw(screen, self.font_cache, self.text_cache, self.battle_state, self.active_bot, self.chosen_action)
        self.lore_height = self.lore_box.draw(screen, self.fonts, self.text_cache, self.battle_state, self.inspecting_character, self.lore_scroll)

        # draw all active effects
        for effect in self.active_effects:
            if isinstance(effect, FloatingText):
                effect.draw(screen, self.fonts, self.text_cache)
            else:
                effect.draw(screen)

        # temp box
        if self.active_bot:
            temp_box_color = self.active_bot.box_background_color
        else:
            temp_box_color = (50, 50, 50)
        pygame.draw.rect(screen, temp_box_color, (20, 620, 60, 90))
        pygame.draw.rect(screen, (255, 255, 255), (20, 620, 60, 90), 3)

class TutorialBattleScene(BattleScene):
    def __init__(self, fonts, font_cache):
        super().__init__(fonts, font_cache)

        # create player bots
        self.gun_bot = GunBot(250, 150)
        self.healer_bot = HealerBot(250, 350)

        # create enemy goons
        self.dummy_goon = DummyGoon(700, 250)

        # initial list of characters
        self.player_bots = [self.gun_bot, self.healer_bot]
        self.enemy_goons = [self.dummy_goon]

        # load initial character images
        for bot in self.player_bots:
            bot.load_images()
        for goon in self.enemy_goons:
            goon.load_images()

        # load sciengineer image
        self.sciengineer_image = pygame.image.load("assets/chapter1/tutorial/sciengineer.png").convert_alpha()

        # tutorial steps with instructions
        self.current_step = 0
        self.current_line = 0
        self.tutorial_steps = [
            {
                "lines": [
                    "Hello there! Welcome to the world my fellow bots!",
                    "I am a scientist and a engineer, or sciengineer I guess.",
                    "I've been working with magic infused technology trying to make something to help defend our world.",
                    "And I think you bots are it!",
                    "And the fact that you can hear me now means that I think I have succeeded in my creation!",
                    "With the power you have that I think you have, we might be able to finally have a chance!",
                    "Lets test you out to see if you are completely working.",
                    "Here is a dummy robot I made.",
                    "If you can destroy this, then you are ready!"
                ],
                "draw_box": pygame.Rect(480, 60, 500, 60),
                "input_box": pygame.Rect(990, 60, 100, 60),
                "next": "next"
            },
            {
                "lines": [
                    "Click on a bot to select it. Start by clicking on gun bot"
                ],
                "draw_box": pygame.Rect(30, 150, 200, 90),
                "input_box": self.gun_bot.rect,
                "next": "select_gun_bot",
            },
            {
                "lines": [
                    "Each bot will have unique actions you can perform.",
                    "Some will start with 2, some with 1.",
                    "Some are for attacking and some are for support.",
                    "You can use each action once per round."
                ],
                "draw_box": pygame.Rect(100, 540, 360, 60),
                "input_box": pygame.Rect(470, 540, 100, 60),
                "next": "next"
            },
            {
                "lines": [
                    "Click on any action to select it.."
                ],
                "draw_box": pygame.Rect(100, 540, 360, 60),
                "input_box": [pygame.Rect(120, 640, 150, 50), pygame.Rect(290, 640, 150, 50)],
                "next": "select_gun"
            },
            {
                "lines": [
                    "Now click on the dummy goon to attack it."
                ],
                "draw_box": pygame.Rect(650, 130, 250, 60),
                "input_box": self.dummy_goon.rect,
                "next": "select_dummy_goon_attack"
            },
            {
                "lines": [
                    "Now lets see what Healer Bot can do."
                ],
                "draw_box": pygame.Rect(30, 350, 200, 60),
                "input_box": self.healer_bot.rect,
                "next": "select_healer_bot"
            },
            {
                "lines": [
                    "You can see the description and stats of each bot and their actions here.",
                    "You can scroll up and down to see more."
                ],
                "draw_box": pygame.Rect(600, 540, 400, 60),
                "input_box": pygame.Rect(1010, 540, 100, 60),
                "next": "next"
            },
            {
                "lines": [
                    "Select the heal action."
                ],
                "draw_box": pygame.Rect(100, 540, 360, 60),
                "input_box": pygame.Rect(120, 640, 150, 50),
                "next": "select_heal"
            },
            {
                "lines": [
                    "Click on any bot to heal it."
                ],
                "draw_box": pygame.Rect(30, 250, 200, 60),
                "input_box": [self.gun_bot.rect, self.healer_bot.rect],
                "next": "select_bot"
            },
            {
                "lines": [
                    "When not targeting an enemy, you can click on them to see their description and stats."
                ],
                "draw_box": pygame.Rect(650, 130, 500, 60),
                "input_box": self.dummy_goon.rect,
                "next": "select_dummy_goon_inspect"
            },
            {
                "lines": [
                    "I think you got it! Now finish the round by using gun bot's other action"
                ],
                "draw_box": pygame.Rect(480, 60, 500, 60),
                "input_box": pygame.Rect(0, 0, 1200, 730),
                "next": "finish_round"
            },
            {
                "lines": [
                    "Now the enemy will attack you.",
                    "Now a new round starts and you can use your actions again.",
                    "Once you select a bot or an action, you can click on the same bot or action to deselect it.",
                    "You can also right click to deselect an action, bot, or inspected character."
                ],
                "draw_box": pygame.Rect(480, 60, 500, 60),
                "input_box": pygame.Rect(990, 60, 100, 60),
                "next": "next"
            },
            {
                "lines": [
                    "Continue fighting to destroy the dummy goon."
                ],
                "draw_box": pygame.Rect(480, 60, 500, 60),
                "input_box": pygame.Rect(0, 0, 1200, 730),
                "next": "free_play"
            },
            {
                "lines": [
                    "Nice, you got it!",
                    "I'm so happy that you are working properly."
                ],
                "draw_box": pygame.Rect(480, 60, 500, 60),
                "input_box": pygame.Rect(990, 60, 100, 60),
                "next": "next"
            },
            {
                "lines": [
                    "After destroying an enemy, you can click on them to get some gears."
                ],
                "draw_box": pygame.Rect(650, 130, 500, 60),
                "input_box": self.dummy_goon.rect,
                "next": "harvest_gears"
            },
            {
                "lines": [
                    "Gears can be used in many ways like upgrading your bots for example.",
                    "How exactly? I don't know, but I'm sure other sciengineers will help you out there.",
                    "I think you are ready!"
                ],
                "draw_box": pygame.Rect(480, 60, 500, 60),
                "input_box": pygame.Rect(990, 60, 100, 60),
                "next": "next"
            }
        ]

    def handle_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:

                # get current tutorial step
                step = self.tutorial_steps[self.current_step]

                # update target scroll based on mouse scroll
                self.lore_target_scroll = self.lore_box.handle_event_scroll(event, self.lore_height, self.lore_target_scroll)

                # handle left mouse clicks
                if event.button == 1:

                    # handle tutorial steps for steps with multiple input boxes
                    if isinstance(step["input_box"], list):
                        for box in step["input_box"]:
                            if box.collidepoint(event.pos):

                                # handle action box events for action selecting step
                                if step["next"] == "select_gun":
                                    self.current_step += 1
                                    self.battle_state, self.chosen_action, self.inspecting_character, self.lore_scroll, self.lore_target_scroll = self.action_box.handle_event(event,
                                        self.battle_state, self.active_bot, self.chosen_action,
                                        self.inspecting_character, self.lore_scroll, self.lore_target_scroll)

                                # handle player zone events for bot healing step
                                if step["next"] == "select_bot":
                                    self.current_step += 1
                                    self.battle_state, self.active_bot, self.chosen_action, self.inspecting_character = self.execution.execute_action(event,
                                        self.player_bots, self.enemy_goons, self.active_effects,
                                        self.battle_state, self.active_bot, self.chosen_action,
                                        self.inspecting_character)

                    # handle tutorial steps for steps with a single input box
                    elif step["input_box"].collidepoint(event.pos):

                        # handle tutorial steps based on the next action
                        if step["next"] == "next":

                            # advance to the next line
                            self.current_line += 1

                            # advance to the next step if the lines for this step are done
                            if self.current_line >= len(step["lines"]):
                                self.current_line = 0
                                self.current_step += 1

                            # advance to the next scene if tutorial is done
                            if self.current_step >= len(self.tutorial_steps):
                                return LabScene(self.fonts, self.font_cache, self.player_bots, self.gears)

                        # handle player zone events for bot selecting steps
                        elif step["next"] in ["select_gun_bot", "select_healer_bot"]:
                            self.current_step += 1
                            self.battle_state, self.active_bot, self.chosen_action, self.inspecting_character, self.lore_scroll, self.lore_target_scroll = self.player_zone.handle_event(event,
                                self.player_bots,
                                self.battle_state, self.active_bot, self.chosen_action,
                                self.inspecting_character, self.lore_scroll, self.lore_target_scroll)

                        # handle action box events for action selecting step
                        elif step["next"] == "select_heal":
                            self.current_step += 1
                            self.battle_state, self.chosen_action, self.inspecting_character, self.lore_scroll, self.lore_target_scroll = self.action_box.handle_event(event,
                                self.battle_state, self.active_bot, self.chosen_action,
                                self.inspecting_character, self.lore_scroll, self.lore_target_scroll)

                        # handle action execution events for attacking step
                        elif step["next"] == "select_dummy_goon_attack":
                            self.current_step += 1
                            self.battle_state, self.active_bot, self.chosen_action, self.inspecting_character = self.execution.execute_action(event,
                                self.player_bots, self.enemy_goons, self.active_effects,
                                self.battle_state, self.active_bot, self.chosen_action,
                                self.inspecting_character)

                        # handle enemy zone events for inspecting and harvesting steps
                        elif step["next"] in ["select_dummy_goon_inspect", "harvest_gears"]:
                            self.current_step += 1
                            self.inspecting_character, self.lore_scroll, self.lore_target_scroll, self.gears = self.enemy_zone.handle_event(event,
                                self.enemy_slots,
                                self.enemy_goons, self.active_effects,
                                self.battle_state,
                                self.inspecting_character, self.lore_scroll, self.lore_target_scroll,
                                self.gears)

                        # handle all events for finish round and free play steps
                        elif step["next"] in ["finish_round", "free_play"]:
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
                            self.battle_state, self.active_bot, self.chosen_action, self.inspecting_character = self.execution.execute_action(event,
                                self.player_bots, self.enemy_goons, self.active_effects,
                                self.battle_state, self.active_bot, self.chosen_action,
                                self.inspecting_character)

                # handle right mouse clicks
                elif event.button == 3:

                    # deselect action, bot, or inspected character once in free play step
                    if step["next"] == "free_play":
                        if self.chosen_action:
                            self.chosen_action = None
                            self.battle_state = "Player Turn"
                        elif self.active_bot:
                            self.inspecting_character = None
                            self.active_bot = None
                        elif self.inspecting_character:
                            self.inspecting_character = None

        return self

    def update(self):
        super().update()

        # get current tutorial step
        step = self.tutorial_steps[self.current_step]

        # advance to the next step if the round is finished in the finish round step
        if step["next"] == "finish_round" and self.battle_state == "Player Turn Over":
            self.current_step += 1

        # advance to the next step if the dummy goon is destroyed in the free play step
        if step["next"] == "free_play" and self.dummy_goon.visual_health <= 0:
            self.current_step += 1

    def draw(self, screen):
        # draw everything once in free play step
        if self.current_step >= 12:
            super().draw(screen)

        # introduce the drawings based on the tutorial steps
        else:
            screen.fill((0, 0, 0))

            # draw player zone
            self.player_zone.draw(screen, self.fonts, self.text_cache, self.player_bots, self.battle_state, self.active_bot, self.chosen_action, self.inspecting_character)

            # draw all active effects
            for effect in self.active_effects:
                if isinstance(effect, FloatingText):
                    effect.draw(screen, self.fonts, self.text_cache)
                else:
                    effect.draw(screen)

            # draw enemy zone after its introduced
            if (self.current_step >= 1) or (self.current_step == 0 and self.current_line >= 7):
                self.enemy_zone.draw(screen, self.fonts, self.text_cache, self.enemy_goons, self.battle_state, self.inspecting_character, self.elemental_bot)

            # draw action box after its introduced
            if self.current_step >= 2:
                self.action_box.draw(screen, self.font_cache, self.text_cache, self.battle_state, self.active_bot, self.chosen_action)

            # draw lore box after its introduced
            if self.current_step >= 6:
                self.lore_height = self.lore_box.draw(screen, self.fonts, self.text_cache, self.battle_state, self.inspecting_character, self.lore_scroll)

        # draw the sciengineer image
        screen.blit(self.sciengineer_image, (400, 80))

        # get current tutorial step
        step = self.tutorial_steps[self.current_step]

        # draw dialogue box
        pygame.draw.rect(screen, (100, 100, 255), step["draw_box"])
        pygame.draw.rect(screen, (255, 255, 255), step["draw_box"], 3)

        # draw dialogue text
        dialogue_lines = wrap_text(step["lines"][self.current_line], self.fonts, step["draw_box"].width - 20)
        for i, line in enumerate(dialogue_lines):
            dialogue_text = render_text(self.fonts, self.text_cache, 24, line, (255, 255, 255))
            screen.blit(dialogue_text, (step["draw_box"].x + 10, step["draw_box"].y + 10 + i * 25))

        # draw next button if the step is a next step
        if step["next"] == "next":

            # draw next button
            mouse_pos = pygame.mouse.get_pos()
            if step["input_box"].collidepoint(mouse_pos):
                button_color = (150, 150, 255)
            else:
                button_color = (100, 100, 255)
            pygame.draw.rect(screen, button_color, step["input_box"])
            pygame.draw.rect(screen, (255, 255, 255), step["input_box"], 3)

            # draw next button text
            next_text = dynamic_text(self.font_cache, self.text_cache, "Next", 90, 50, (255, 255, 255))
            next_text_rect = next_text.get_rect(center=step["input_box"].center)
            screen.blit(next_text, next_text_rect)

class AdventureScene():
    def __init__(self, fonts, font_cache, player_bots, gears):
        # scene texts
        self.fonts = fonts
        self.font_cache = font_cache
        self.text_cache = {}

        # get player bots and gears from previous scene
        self.player_bots = player_bots
        self.gears = gears

        # initial list of effects
        self.active_effects = []

        # initial variables for party selection
        self.party_selected = "All Bots"
        self.party_menu_open = False

        # initial variables for bots movement
        self.speed = 5
        self.moving = False

        # all bots menu rectangle
        self.all_bots_menu_rect = pygame.Rect(330, 200, 120, 150)

        # load stuff for debugging
        #self.gun_bot = GunBot(250, 150)
        #self.healer_bot = HealerBot(250, 350)
        #self.player_bots = [self.gun_bot, self.healer_bot]
        #for bot in self.player_bots:
        #    bot.load_images()

    def handle_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                # handle party menu selection
                if self.party_menu_open:

                    # handle selection of All Bots
                    if self.all_bots_menu_rect.collidepoint(event.pos):
                        self.party_selected = "All Bots"
                        self.party_rect.width = 100
                        self.party_menu_open = False
                        self.moving = True

                        # check if the bots are stuck in a wall and move them left a bit
                        for wall in self.walls:
                            if self.party_rect.clipline(wall):
                                self.party_rect.x -= 50
                                break

                        # check if the bots are still stuck in a wall and reset their position
                        for wall in self.walls:
                            if self.party_rect.clipline(wall):
                                self.party_rect.topleft = self.starting_position

                                # text animation to let the player know the bots were stuck
                                text = "Stuck! Resetting position!"
                                text_width = self.fonts[24].size(text)[0]
                                text_height = self.fonts[24].size(text)[1]
                                text_x = self.party_rect.centerx - text_width // 2
                                text_y = self.party_rect.centery - text_height // 2
                                self.active_effects.append(FloatingText((255, 150, 150), text_x, text_y, text))
                                break

                        return True
                    
                    # handle selection of individual bots
                    for i, bot in enumerate(self.player_bots):
                        bot_menu_rect = pygame.Rect(470 + i * 140, 200, 120, 150)
                        if bot_menu_rect.collidepoint(event.pos):
                            self.party_selected = bot.name
                            self.party_rect.width = 50
                            self.party_menu_open = False
                            self.moving = True
                            return True

                # open part menu when clicked on the bots
                elif self.party_rect.collidepoint(event.pos):
                    self.party_menu_open = True
                    self.moving = False
                    return True
            
        return False

    def update(self):
        # calculate movement towards mouse position
        mouse_pos = pygame.mouse.get_pos()
        dx = mouse_pos[0] - self.party_rect.centerx
        dy = mouse_pos[1] - self.party_rect.centery
        distance = math.hypot(dx, dy)
        speed = min(self.speed, distance)

        # move the bots towards the mouse position when moving is enabled
        if self.moving and distance > 0:
            move_x = round(dx / distance * speed)
            move_y = round(dy / distance * speed)
            
            # check for wall collisions and adjust position accordingly for x
            self.party_rect.x += move_x
            for wall in self.walls:
                if self.party_rect.clipline(wall):
                    self.party_rect.x -= move_x
                    break

            # check for wall collisions and adjust position accordingly for y
            self.party_rect.y += move_y
            for wall in self.walls:
                if self.party_rect.clipline(wall):
                    self.party_rect.y -= move_y
                    break

        # update and remove effects
        for effect in self.active_effects[:]:
            effect.update()
            if not effect.active:
                self.active_effects.remove(effect)

    def draw(self, screen):
        mouse_pos = pygame.mouse.get_pos()

        # draw mouse position for debugging
        #text = render_text(self.fonts, self.text_cache, 24, f"Mouse: {mouse_pos}", (255, 255, 255))
        #screen.blit(text, (500, 100))

        # draw all bots if it is selected
        if self.party_selected == "All Bots":
            bot_image_rect_1 = self.player_bots[0].mini_image.get_rect(center=(self.party_rect.centerx - 25, self.party_rect.centery))
            bot_image_rect_2 = self.player_bots[1].mini_image.get_rect(center=(self.party_rect.centerx + 25, self.party_rect.centery))
            screen.blit(self.player_bots[0].mini_image, bot_image_rect_1)
            screen.blit(self.player_bots[1].mini_image, bot_image_rect_2)

        # draw individual bot based on the selected bot
        else:
            for bot in self.player_bots:
                if bot.name == self.party_selected:
                    bot_image_rect = bot.mini_image.get_rect(center=self.party_rect.center)
                    screen.blit(bot.mini_image, bot_image_rect)
                    break

        # draw party menu if it is open
        if self.party_menu_open:

            # draw party menu box
            pygame.draw.rect(screen, (0, 0, 0), (310, 180, 580, 360), 0, 10)
            pygame.draw.rect(screen, (5, 220, 255), (310, 180, 580, 360), 3, 10)

            # draw all bots menu box
            if self.all_bots_menu_rect.collidepoint(mouse_pos):
                menu_color = (100, 100, 100)
            else:
                menu_color = (50, 50, 50)
            pygame.draw.rect(screen, menu_color, self.all_bots_menu_rect, 0, 10)
            pygame.draw.rect(screen, (5, 220, 255), self.all_bots_menu_rect, 3, 10)

            # draw all bots menu text
            menu_text = dynamic_text(self.font_cache, self.text_cache, "All Bots", 100, 30, (255, 255, 255))
            menu_text_rect = menu_text.get_rect(center=(self.all_bots_menu_rect.centerx, self.all_bots_menu_rect.y + 25))
            screen.blit(menu_text, menu_text_rect)

            # draw all bots images
            bot_image_rect_1 = self.player_bots[0].mini_image.get_rect(center=(self.all_bots_menu_rect.centerx - 20, self.all_bots_menu_rect.y + 85))
            bot_image_rect_2 = self.player_bots[1].mini_image.get_rect(center=(self.all_bots_menu_rect.centerx + 20, self.all_bots_menu_rect.y + 85))
            screen.blit(self.player_bots[0].mini_image, bot_image_rect_1)
            screen.blit(self.player_bots[1].mini_image, bot_image_rect_2)

            # draw individual bot menu boxes
            for i, bot in enumerate(self.player_bots):

                # draw bot menu box
                bot_menu_rect = pygame.Rect(470 + i * 140, 200, 120, 150)
                if bot_menu_rect.collidepoint(mouse_pos):
                    menu_color = bot.button_hover_color
                else:
                    menu_color = bot.button_color
                pygame.draw.rect(screen, menu_color, bot_menu_rect, 0, 10)
                pygame.draw.rect(screen, (5, 220, 255), bot_menu_rect, 3, 10)

                # draw bot menu text
                bot_text = dynamic_text(self.font_cache, self.text_cache, bot.name, 100, 30, (255, 255, 255))
                bot_text_rect = bot_text.get_rect(center=(bot_menu_rect.centerx, bot_menu_rect.y + 25))
                screen.blit(bot_text, bot_text_rect)

                # draw bot image
                bot_image_rect = bot.idle_images[2].get_rect(center=(bot_menu_rect.centerx, bot_menu_rect.y + 85))
                screen.blit(bot.idle_images[2], bot_image_rect)

class LabScene(AdventureScene):
    def __init__(self, fonts, font_cache, player_bots, gears):
        super().__init__(fonts, font_cache, player_bots, gears)

        # load images for the lab scene
        self.background_image = pygame.image.load("assets/chapter1/lab/background.png").convert_alpha()
        self.background_image = pygame.transform.scale_by(self.background_image, 2)
        self.sciengineer_image = pygame.image.load("assets/chapter1/lab/sciengineer.png").convert_alpha()
        self.box_gears_image = pygame.image.load("assets/chapter1/lab/box_gears.png").convert_alpha()
        self.box_empty_image = pygame.image.load("assets/chapter1/lab/box_empty.png").convert_alpha()

        # bots movement rectangle
        self.party_rect = pygame.Rect(400, 200, 100, 50)
        self.starting_position = (400, 200)

        # create walls for the lab scene to prevent the player from moving through them
        self.walls = [
            # (x1, y1, x2, y2)

            # room walls
            (0, 45, 1200, 45),      # top wall
            (0, 680, 1200, 680),    # bottom wall
            (35, 0, 35, 730),       # left wall
            (1155, 0, 1155, 730),   # right wall

            # bottom left table sides
            (135, 460, 380, 470),   # top side
            (115, 560, 355, 565),   # bottom side
            (135, 460, 115, 560),   # left side
            (380, 470, 355, 565),   # right side
            (375, 490, 375, 550),   # right top leg
            (345, 565, 345, 625),   # right bottom leg
            (155, 565, 155, 580),   # left top leg
            (125, 565, 125, 615),   # left bottom leg

            # bottom right table sides
            (520, 470, 1125, 475),  # top side
            (500, 580, 1130, 595),  # bottom side
            (520, 470, 500, 580),   # left side
            (1125, 475, 1130, 595), # right side
            (1105, 595, 1125, 605), # right top leg
            (1130, 595, 1125, 660), # right bottom leg
            (540, 580, 540, 595),   # left top leg
            (515, 580, 500, 640),   # left bottom leg

            # top left table sides
            (120, 75, 320, 75),     # top side
            (95, 140, 295, 140),    # bottom side
            (120, 75, 95, 140),     # left side
            (320, 75, 295, 140),    # right side
            (315, 90, 320, 135),    # right top leg
            (285, 140, 285, 180),   # right bottom leg
            (130, 135, 130, 150),   # left top leg
            (105, 140, 105, 185)    # left bottom leg
        ]

        # gears box rectangle and state
        self.gears_box_rect = pygame.Rect(240, 70, 50, 50)
        self.box_gears_taken = False

        # metal door rectangle and health
        self.door = MetalObject(pygame.Rect(1005, 0, 150, 50), "Metal Door", 5, [
            "assets/chapter1/lab/door_1.png",
            "assets/chapter1/lab/door_2.png",
            "assets/chapter1/lab/door_3.png",
            "assets/chapter1/lab/door_4.png",
            "assets/chapter1/lab/door_5.png"
        ])

        # tutorial steps rectangles
        self.dialogue_box_rect = pygame.Rect(100, 300, 400, 60)
        self.next_button_rect = pygame.Rect(510, 300, 100, 60)

        # initial variables for tutorial steps
        self.current_step = 0
        self.current_line = 0

        # tutorial steps with instructions
        self.tutorial_steps = [
            {
                "lines": [
                    "Welcome to my lab.",
                    "I think you are ready to start your journey.",
                    "Go out there, defend our world.",
                    "Find more bots to help you on your journey.",
                    "I'm sure other sciengineers have been working on some cool tech.",
                    "I think I have some extra gears by my table."
                ],
                "next": "next"
            },
            {
                "lines": [
                    "Grab them, they can help probably."
                ],
                "next": "take_gears"
            },
            {
                "lines": [
                    "Great!",
                    "You have to break the metal door to get out though.",
                    "I built it so no enemies could come in here.",
                    "I think gun bot is powerful enough to break it."
                ],
                "next": "next"
            },
            {
                "lines": [
                    "Click on your bots and select gun bot, go near it, and break it."
                ],
                "next": "break_door"
            },
            {
                "lines": [
                    "Nice!",
                    "I just realized that the aliens could have done the same thing and broken in.",
                    "I guess I got lucky.",
                    "But not everyone's as fortunate."
                ],
                "next": "next"
            },
            {
                "lines": [
                    "Good luck!"
                ],
                "next": "exit"
            }
        ]

    def handle_input(self, events):
        # get current tutorial step
        step = self.tutorial_steps[self.current_step]

        # if parent class handles input, don't handle the input here
        if step["next"] in ["take_gears", "break_door", "exit"]:
            clicked = super().handle_input(events)
            if clicked:
                return self

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.party_menu_open:

                # handle tutorial steps based on the next action
                if self.next_button_rect.collidepoint(event.pos) and step["next"] == "next":
                    
                    # advance to the next line
                    self.current_line += 1

                    # advance to the next step if the lines for this step are done
                    if self.current_line >= len(step["lines"]):
                        self.current_line = 0
                        self.current_step += 1
                        self.moving = True

                # handle tutorial steps for taking gears
                elif self.gears_box_rect.collidepoint(event.pos) and step["next"] == "take_gears":

                    # check if the bots are close enough
                    distance = math.hypot(self.party_rect.centerx - self.gears_box_rect.centerx, self.party_rect.centery - self.gears_box_rect.centery)
                    if distance > 150:
                        text = "Too Far"

                    # take the gears
                    else:
                        text = "+10 Gears"
                        self.gears += 10
                        self.box_gears_taken = True
                        self.current_step += 1
                        self.moving = False

                    # text animation
                    text_width = self.fonts[24].size(text)[0]
                    text_x = event.pos[0] - text_width // 2
                    self.active_effects.append(FloatingText((150, 150, 150), text_x, event.pos[1], text))

                # handle tutorial steps for breaking the door
                elif self.door.rect.collidepoint(event.pos) and step["next"] == "break_door":
                    self.door.take_damage(self.fonts, self.party_rect, self.party_selected, self.active_effects)

                    # advance to the next step if the door is destroyed
                    if self.door.destroyed:
                        self.current_step += 1
                        self.moving = False

                # handle tutorial steps for exiting the lab
                elif self.door.rect.collidepoint(event.pos) and step["next"] == "exit":

                    # check if the bots are close enough
                    distance = math.hypot(self.party_rect.centerx - self.door.rect.centerx, self.party_rect.centery - self.door.rect.centery)
                    if distance > 150:
                        text = "Too Far"
                        text_width = self.fonts[24].size(text)[0]
                        text_x = event.pos[0] - text_width // 2
                        self.active_effects.append(FloatingText((150, 150, 150), text_x, event.pos[1], text))

                    # check if all bots are selected
                    elif self.party_selected != "All Bots":
                        text = "All bots are needed to exit"
                        text_width = self.fonts[24].size(text)[0]
                        text_x = event.pos[0] - text_width // 2
                        self.active_effects.append(FloatingText((150, 150, 150), text_x, event.pos[1], text))

                    # exit the lab
                    else:
                        return OutsideLabScene(self.fonts, self.font_cache, self.player_bots, self.gears)

        return self

    def draw(self, screen):
        # draw background
        screen.fill((0, 0, 0))
        screen.blit(self.background_image, (0, 0))
        mouse_pos = pygame.mouse.get_pos()

        # draw box with gears taken or empty
        if not self.box_gears_taken:
            screen.blit(self.box_gears_image, self.gears_box_rect)
        else:
            screen.blit(self.box_empty_image, self.gears_box_rect)

        # draw hover text for gears box
        if self.gears_box_rect.collidepoint(mouse_pos):
            text = "Gears Box"

            # draw gears box hover box
            text_width = self.fonts[15].size(text)[0]
            hover_rect = pygame.Rect(0, 0, text_width + 10, 14)
            hover_rect.left = mouse_pos[0]
            hover_rect.bottom = mouse_pos[1]
            pygame.draw.rect(screen, (0, 0, 0), hover_rect)
            pygame.draw.rect(screen, (255, 255, 255), hover_rect, 1)

            # draw gears box hover text
            hover_text = render_text(self.fonts, self.text_cache, 15, text, (255, 255, 255))
            hover_text_rect = hover_text.get_rect(center=hover_rect.center)
            screen.blit(hover_text, hover_text_rect)

        # draw door
        self.door.draw(screen, self.fonts, self.text_cache)

        # draw hover text for exit
        if self.door.rect.collidepoint(mouse_pos) and self.door.destroyed:
            text = "Exit"

            # draw door hover box
            text_width = self.fonts[15].size(text)[0]
            hover_rect = pygame.Rect(0, 0, text_width + 10, 14)
            hover_rect.left = mouse_pos[0]
            hover_rect.bottom = mouse_pos[1]
            pygame.draw.rect(screen, (0, 0, 0), hover_rect)
            pygame.draw.rect(screen, (255, 255, 255), hover_rect, 1)

            # draw door hover text
            hover_text = render_text(self.fonts, self.text_cache, 15, text, (255, 255, 255))
            hover_text_rect = hover_text.get_rect(center=hover_rect.center)
            screen.blit(hover_text, hover_text_rect)

        # draw sciengineer
        screen.blit(self.sciengineer_image, (100, 200))

        # draw dialogue box
        pygame.draw.rect(screen, (100, 100, 255), self.dialogue_box_rect)
        pygame.draw.rect(screen, (255, 255, 255), self.dialogue_box_rect, 3)

        # get current tutorial step
        step = self.tutorial_steps[self.current_step]
        
        # draw dialogue text
        dialogue_lines = wrap_text(step["lines"][self.current_line], self.fonts, self.dialogue_box_rect.width - 20)
        for i, line in enumerate(dialogue_lines):
            dialogue_text = render_text(self.fonts, self.text_cache, 24, line, (255, 255, 255))
            screen.blit(dialogue_text, (self.dialogue_box_rect.x + 10, self.dialogue_box_rect.y + 10 + i * 25))

        # draw next button if the step is a next step
        if step["next"] == "next":

            # draw next button
            if self.next_button_rect.collidepoint(mouse_pos):
                button_color = (150, 150, 255)
            else:
                button_color = (100, 100, 255)
            pygame.draw.rect(screen, button_color, self.next_button_rect)
            pygame.draw.rect(screen, (255, 255, 255), self.next_button_rect, 3)

            # draw next button text
            next_text = dynamic_text(self.font_cache, self.text_cache, "Next", 90, 50, (255, 255, 255))
            next_text_rect = next_text.get_rect(center=self.next_button_rect.center)
            screen.blit(next_text, next_text_rect)

        super().draw(screen)

        # draw all active effects
        for effect in self.active_effects:
            effect.draw(screen, self.fonts, self.text_cache)

class OutsideLabScene(AdventureScene):
    def __init__(self, fonts, font_cache, player_bots, gears):
        super().__init__(fonts, font_cache, player_bots, gears)

        # load images for the outside lab scene
        self.background_image = pygame.image.load("assets/chapter1/outside_lab/background.png").convert_alpha()
        self.background_image = pygame.transform.scale_by(self.background_image, 2)

        # bots movement rectangle
        self.party_rect = pygame.Rect(950, 650, 100, 50)
        self.starting_position = (950, 650)

        # assign player bots to instance variables
        self.gun_bot = player_bots[0]
        self.healer_bot = player_bots[1]

        # create walls for the outside lab scene to prevent the player from moving through them
        self.walls = [
            # (x1, y1, x2, y2)

            # screen boundaries
            (0, 0, 1200, 0),        # top boundary
            (0, 0, 0, 730),         # left boundary
            (1200, 0, 1200, 730),   # right boundary
            (0, 730, 1200, 730),    # bottom boundary

            # building walls
            (0, 150, 325, 155),     # top left building bottom wall
            (365, 155, 880, 155),   # top right building bottom wall
            (880, 155, 880, 0),     # top right building right wall
            (0, 720, 1200, 715),    # bottom building top wall

            # runes sides
            (570, 570, 650, 570),   # top side
            (570, 570, 570, 640),   # left side
            (650, 570, 650, 640),   # right side
            (570, 640, 650, 640)    # bottom side
        ]

        # initial variables for the dialogue system
        self.current_stage = "first_line"
        self.current_line = 0

        # dialogue lines for each stage
        self.dialogue_lines = {
            "first_line": {
                "lines": [
                    ("Ready to save the world! Let's go!", self.gun_bot)
                ],
                "draw_box": pygame.Rect(780, 575, 300, 60),
                "input_box": pygame.Rect(1090, 575, 100, 60)
            },
            "checkpoint": {
                "lines": [
                    ("Look at those runes there.", self.healer_bot),
                    ("I can use my healing magic to activate these runes.", self.healer_bot),
                    ("It will set a checkpoint.", self.healer_bot),
                    ("If we die in battle, we can respawn from here.", self.healer_bot),
                    ("I need to place them in the right orientation.", self.healer_bot),
                    ("Then do my magic and bam!", self.healer_bot),
                    ("Let's go!", self.gun_bot)
                ],
                "draw_box": pygame.Rect(450, 500, 400, 60),
                "input_box": pygame.Rect(860, 500, 100, 60)
            },
            "discovered": {
                "lines": [
                    ("You have been discovered by a patrolling goon.", None),
                    ("Destroy it before it alerts the others.", None)
                ],
                "draw_box": pygame.Rect(350, 175, 400, 60),
                "input_box": pygame.Rect(760, 175, 100, 60)
            }
        }

        # checkpoint runes and state
        self.checkpoint_runes = CheckpointRunes(pygame.Rect(570, 570, 80, 70))
        self.checkpoint_activated = False

        # create patrolling goon
        self.patrolling_goon = PatrollingGoon(700, 250)
        self.patrolling_goon.load_images()
        self.patrol_rect = pygame.Rect(700, 300, 50, 50)
        self.patrol_destroyed = False
        self.patrol_moving = True
        self.patrol_direction = 1
        self.patrol_speed = 8
        self.patrol_range = 200

    def handle_input(self, events):
        # handle input for the checkpoint runes if they are open
        if self.checkpoint_runes.open:
            for event in events:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.moving, self.checkpoint_activated = self.checkpoint_runes.handle_input(event, self.fonts, self.active_effects, self.party_rect, self.party_selected, self.moving)
            return self

        # if parent class handles input, don't handle the input here
        if self.current_stage == "free_play":
            clicked = super().handle_input(events)
            if clicked:
                return self

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.party_menu_open:

                # handle dialogue lines based on the current stage
                if self.current_stage in ["first_line", "checkpoint", "discovered"] and self.dialogue_lines[self.current_stage]["input_box"].collidepoint(event.pos):
                    
                    # advance to the next line
                    self.current_line += 1

                    # advance to next stage if the lines for this stage are done
                    if self.current_line >= len(self.dialogue_lines[self.current_stage]["lines"]):
                        self.current_line = 0
                        if self.current_stage == "first_line":
                            self.current_stage = "checkpoint"
                        elif self.current_stage == "discovered":
                            return OutsideLabBattleScene(self.fonts, self.font_cache, self.player_bots, self.gears, self)
                        else:
                            self.current_stage = "free_play"
                            self.moving = True

                # handle input for the checkpoint runes if in free play stage
                elif self.current_stage == "free_play":
                    self.moving, self.checkpoint_activated = self.checkpoint_runes.handle_input(event, self.fonts, self.active_effects, self.party_rect, self.party_selected, self.moving)

        return self

    def update(self):
        super().update()

        # update the checkpoint runes state
        self.moving = self.checkpoint_runes.update(self.active_effects, self.moving)

        # update the patrolling goon
        if not self.patrol_destroyed and self.patrol_moving:
            self.patrol_rect.x += self.patrol_direction * self.patrol_speed
            if self.patrol_rect.x <= 1 or self.patrol_rect.x >= 1150:
                self.patrol_direction *= -1

            # check if the bots are withing patrol goon detection range
            distance = math.hypot(self.patrol_rect.centerx - self.party_rect.centerx, self.patrol_rect.centery - self.party_rect.centery)
            if distance < self.patrol_range and not self.checkpoint_runes.open:
                self.moving = False
                self.party_menu_open = False
                self.patrol_moving = False
                self.current_stage = "discovered"

    def draw(self, screen):
        # draw background
        screen.fill((0, 0, 0))
        screen.blit(self.background_image, (0, 0))

        # draw the patrolling goon and its detection range
        if not self.patrol_destroyed:
            red_circle = pygame.Surface((self.patrol_range * 2, self.patrol_range * 2), pygame.SRCALPHA)
            pygame.draw.circle(red_circle, (255, 0, 0, 50), (self.patrol_range, self.patrol_range), self.patrol_range)
            screen.blit(red_circle, (self.patrol_rect.centerx - self.patrol_range, self.patrol_rect.centery - self.patrol_range))
            screen.blit(self.patrolling_goon.mini_image, self.patrol_rect)

        # draw an indicator when the player is discovered
        if self.current_stage == "discovered":
            exclamation_text = render_text(self.fonts, self.text_cache, 24, "!!", (255, 0, 0))
            screen.blit(exclamation_text, (self.patrol_rect.centerx - 10, self.patrol_rect.centery - 30))

        # draw dialogue system if in a dialogue stage
        if self.current_stage in ["first_line", "checkpoint", "discovered"]:
            draw_box = self.dialogue_lines[self.current_stage]["draw_box"]
            curr_line = self.dialogue_lines[self.current_stage]["lines"][self.current_line]

            # draw speaker if not a narrator
            if curr_line[1] != None:

                # draw speaker box
                speaker_box = pygame.Rect(draw_box.x - draw_box.height - 10, draw_box.y, draw_box.height, draw_box.height)
                pygame.draw.rect(screen, (100, 100, 255), speaker_box)
                pygame.draw.rect(screen, (255, 255, 255), speaker_box, 3)

                # draw speaker image
                bot_image_rect = curr_line[1].mini_image.get_rect(center=speaker_box.center)
                screen.blit(curr_line[1].mini_image, bot_image_rect)

            # draw dialogue box
            pygame.draw.rect(screen, (100, 100, 255), draw_box)
            pygame.draw.rect(screen, (255, 255, 255), draw_box, 3)

            # draw dialogue text
            dialogue_lines = wrap_text(curr_line[0], self.fonts, draw_box.width - 20)
            for i, line in enumerate(dialogue_lines):
                dialogue_text = render_text(self.fonts, self.text_cache, 24, line, (255, 255, 255))
                screen.blit(dialogue_text, (draw_box.x + 10, draw_box.y + 10 + i * 25))
    
            # draw next button
            mouse_pos = pygame.mouse.get_pos()
            input_box = self.dialogue_lines[self.current_stage]["input_box"]
            if input_box.collidepoint(mouse_pos):
                button_color = (150, 150, 255)
            else:
                button_color = (100, 100, 255)
            pygame.draw.rect(screen, button_color, input_box)
            pygame.draw.rect(screen, (255, 255, 255), input_box, 3)

            # draw next button text
            next_text = dynamic_text(self.font_cache, self.text_cache, "Next", 90, 50, (255, 255, 255))
            next_text_rect = next_text.get_rect(center=input_box.center)
            screen.blit(next_text, next_text_rect)

        super().draw(screen)

        # draw checkpoint runes
        self.checkpoint_runes.draw(screen, self.fonts, self.text_cache)

        # draw all active effects
        for effect in self.active_effects:
            effect.draw(screen, self.fonts, self.text_cache)

class OutsideLabBattleScene(BattleScene):
    def __init__(self, fonts, font_cache, player_bots, gears, main_scene):
        super().__init__(fonts, font_cache)

        # get the player bots, gears, and main scene from the previous scene
        self.player_bots = player_bots
        self.gears = gears
        self.main_scene = main_scene
        self.gun_bot = player_bots[0]
        self.healer_bot = player_bots[1]

        # create enemy goons
        self.patrolling_goon = PatrollingGoon(700, 200)
        self.patrolling_goon.load_images()
        self.enemy_goons = [self.patrolling_goon]

    def handle_input(self, events):
        super().handle_input(events)

        # check if battle is over, update, and return to the main scene
        if not self.enemy_goons and not self.active_effects:
            self.main_scene.patrol_destroyed = True
            self.main_scene.moving = True
            self.main_scene.current_stage = "free_play"
            self.main_scene.gears = self.gears
            return self.main_scene

        return self

# ------------------------------
# BLANK SCENE
# ------------------------------

class BlankScene():
    def __init__(self, fonts, font_cache):
        # scene texts
        self.fonts = fonts
        self.font_cache = font_cache
        self.text_cache = {}

    def handle_input(self, events):
        return self

    def update(self):
        pass

    def draw(self, screen):
        # blank background with text saying more to be added
        screen.fill((0, 0, 0))
        text = render_text(self.fonts, self.text_cache, 24, "More To Be Added", (255, 255, 255))
        screen.blit(text, (200, 200))
