# story.py

# import libraries
import pygame
import random

# import game modules
from .adventure import (draw_hover_box,
    Party, PartyMenu, DialogueSystem, PatrolSystem, SurpriseSystem,
    ExitPlace, GearsObject, ToggleObject, ReadObject, PasswordObject, BurnObject,
    MetalObject, CheckpointRunes, ElectricCharge
)
from .bots import GunBot, HealerBot, ElectricBot
from .effects import FloatingText, LightningProjectile
from .goons import (
    DummyGoon, PatrollingGoon, SleepyPatrollingGoon,
    TankyGoon, BounceGoon, SpitefulGoon, HealingGoon,
    PowerfulGoon, PercentageGoon, BlockGoon, HealtonGoon,
    FireGoon, IceGoon, MissGoon, HybridGoon, SplitGoon
)
from .helper import wrap_text, dynamic_text, render_text
from .battle import SystemBox, Execution
from .scenes import MainMenuScene, BattleScene

# ------------------------------
# BASE SCENES
# ------------------------------

class CutScene():
    def __init__(self, fonts, font_cache, saved_data):
        # scene texts
        self.fonts = fonts
        self.font_cache = font_cache
        self.text_cache = {}

        # saved game data
        self.saved_data = saved_data
        self.all_bots = self.saved_data["story_mode"]["all_bots"]

        # scene music and sound effects
        self.music_path = "assets/story/cutscene/cutscene_music.ogg"
        self.saved_data["story_mode"]["current_scene"]["music_path"] = self.music_path
        pygame.mixer.music.load(self.music_path)
        pygame.mixer.music.play(-1)
        self.select_next_button_sound = pygame.mixer.Sound("assets/story/cutscene/select_next_button_sound.ogg")

        # scene buttons
        self.next_button_rect = pygame.Rect(920, 620, 100, 60)

        # initial variables for cutscene progression
        self.current_image = 0
        self.current_line = 0

    def handle_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.next_button_rect.collidepoint(event.pos):
                self.select_next_button_sound.play()

                # advance to the next image if the lines for this image are done
                if self.current_line >= len(self.script[self.current_image]["lines"])-1:
                    self.current_image += 1
                    self.current_line = 0

                    # advance to the next scene if the cutscene is done
                    if self.current_image >= len(self.script):
                        return self.next_scene(self.fonts, self.font_cache, self.saved_data)

                    # play sound effect if there is one for this image
                    if "sound" in self.script[self.current_image]:
                        self.script[self.current_image]["sound"].play()
                    
                # advance to the next line
                else:
                    self.current_line += 1
        
        return self

    def update(self):
        pass

    def draw(self, screen):
        # draw background
        screen.fill((0, 0, 0))
        screen.blit(self.script[self.current_image]["image"], (0, 0))

        # get current line of dialogue
        current_line = self.script[self.current_image]["lines"][self.current_line]

        # draw speaker if not a narrator
        if current_line[1]:

            # draw speaker box
            speaker_box = pygame.Rect(220, 620, 60, 60)
            pygame.draw.rect(screen, (100, 100, 255), speaker_box)
            pygame.draw.rect(screen, (255, 255, 255), speaker_box, 3)

            # draw speaker image
            bot_image = self.all_bots[current_line[1]]["image"]
            bot_image_rect = bot_image.get_rect(center=speaker_box.center)
            screen.blit(bot_image, bot_image_rect)

        # draw dialogue box
        pygame.draw.rect(screen, (100, 100, 255), (300, 620, 600, 60))
        pygame.draw.rect(screen, (255, 255, 255), (300, 620, 600, 60), 3)

        # draw dialogue text
        dialogue_lines = wrap_text(current_line[0], self.fonts, 580)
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

class StoryBattleScene(BattleScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # saved game data
        self.saved_data["story_mode"]["previous_scene"]["scene"] = self.saved_data["story_mode"]["current_scene"]["scene"]
        self.saved_data["story_mode"]["previous_scene"]["music_path"] = self.saved_data["story_mode"]["current_scene"]["music_path"]
        self.saved_data["story_mode"]["current_scene"]["scene"] = self
        self.player_bots = self.saved_data["story_mode"]["current_scene"]["player_bots"]
        self.gears = self.saved_data["story_mode"]["current_scene"]["gears"]

        # scene music
        self.music_path = "assets/story/battle/battle_music.ogg"
        self.saved_data["story_mode"]["current_scene"]["music_path"] = self.music_path
        pygame.mixer.music.load(self.music_path)
        pygame.mixer.music.play(-1)

        # create game elements
        self.system_box = SystemBox("Story")
        self.execution = Execution("Story")

        # initial variables for game progression
        self.battle_over = False
        self.previous_scene = None
        self.next_scene = None

        # create variables to not crash
        self.elemental_bot = None
        self.all_bots = None
        self.bot_upgrades = None
        self.enemy_slots = None

    def handle_input(self, events):
        # dont allow any other input if the game is over
        if self.battle_state == "Game Over":
            for event in events:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.system_box.reset_button_rect.collidepoint(event.pos):
                    self.select_button_sound.play()

                    # respawn to the last checkpoint
                    if self.saved_data["story_mode"]["checkpoint"]["scene"]:

                        # create new player bots and load their images
                        gun_bot = GunBot(250, 150)
                        healer_bot = HealerBot(250, 350)
                        if len(self.saved_data["story_mode"]["checkpoint"]["player_bots"]) == 3:
                            electric_bot = ElectricBot(250, 500)
                            self.saved_data["story_mode"]["current_scene"]["player_bots"] = [gun_bot, healer_bot, electric_bot]
                        else:
                            self.saved_data["story_mode"]["current_scene"]["player_bots"] = [gun_bot, healer_bot]
                        for bot in self.saved_data["story_mode"]["current_scene"]["player_bots"]:
                            bot.load_images()
                            self.saved_data["story_mode"]["all_bots"][bot.name]["image"] = bot.mini_image

                        # restore player bots data from the checkpoint save
                        for bot in self.saved_data["story_mode"]["current_scene"]["player_bots"]:
                            for action_index, action_data in self.saved_data["story_mode"]["checkpoint"]["player_bots"][bot.name].items():
                                bot.actions[action_index].update(action_data)
                        gun_bot.reset_gun_aiming()

                        # restore gears amount from the checkpoint save
                        self.saved_data["story_mode"]["current_scene"]["gears"] = self.saved_data["story_mode"]["checkpoint"]["gears"]

                        # return to the checkpoint scene
                        return self.saved_data["story_mode"]["checkpoint"]["scene"](self.fonts, self.font_cache, self.saved_data)

                    # return to the main menu if there is no checkpoint save
                    else:
                        self.saved_data["story_mode"]["current_scene"]["scene"] = None
                        self.saved_data["story_mode"]["current_scene"]["music_path"] = None
                        self.saved_data["story_mode"]["current_scene"]["player_bots"] = []
                        self.saved_data["story_mode"]["current_scene"]["gears"] = 0
                        return MainMenuScene(self.fonts, self.font_cache, self.saved_data)
                    
            return self

        # handle confirmation popup events
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.battle_state == "Confirm Popup":

                # return to the main menu with saved scene
                if self.system_box.confirm_button_rect.collidepoint(event.pos):
                    self.select_button_sound.play()
                    self.battle_state = self.previous_battle_state
                    self.system_box.popup = None
                    return MainMenuScene(self.fonts, self.font_cache, self.saved_data)

                # return back to the game
                elif self.system_box.cancel_button_rect.collidepoint(event.pos):
                    self.select_button_sound.play()
                    self.battle_state = self.previous_battle_state
                    self.system_box.popup = None
                    return self

        # handle all other events
        super().handle_input(events)

        # if the battle is over, return to the previous or next scene
        if self.battle_over:
            self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
            if self.previous_scene:
                self.saved_data["story_mode"]["current_scene"]["scene"] = self.previous_scene
                self.saved_data["story_mode"]["current_scene"]["music_path"] = self.saved_data["story_mode"]["previous_scene"]["music_path"]
                pygame.mixer.music.load(self.saved_data["story_mode"]["current_scene"]["music_path"])
                pygame.mixer.music.play(-1)
                return self.previous_scene
            else:
                return self.next_scene(self.fonts, self.font_cache, self.saved_data)

        return self

    def update(self):
        super().update()
        
        # handle round end
        if self.battle_state == "Round End":
            self.battle_state, self.lore_scroll, self.lore_target_scroll, self.gears, self.rounds = self.execution.round_end(
                self.player_bots, self.enemy_goons, self.active_effects,
                self.battle_state,
                self.lore_scroll, self.lore_target_scroll,
                self.gears, self.rounds, None)

        # check if battle is over
        if not self.enemy_goons and not self.active_effects:
            self.battle_over = True

class PatrolBattleScene(StoryBattleScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # saved game data
        self.previous_scene = self.saved_data["story_mode"]["previous_scene"]["scene"]

        # create enemy goons
        self.patrolling_goon = self.previous_scene.patrol_system.discovered_goon["goon"]
        self.enemy_goons = [self.patrolling_goon]

    def update(self):
        super().update()

        # update the previous scene's data when the battle is over
        if self.battle_over:
            self.previous_scene.gears = self.gears
            self.previous_scene.party.moving = True
            self.previous_scene.party_menu.openable = True
            self.previous_scene.patrol_system.discovered_goon["destroyed"] = True
            self.previous_scene.patrol_system.discovered_goon = None
            for goon in self.previous_scene.patrol_system.patrolling_goons:
                if not goon["destroyed"] and goon["discovered"]:
                    goon["discovered"] = False

class SurpriseBattleScene(StoryBattleScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # saved game data
        self.previous_scene = self.saved_data["story_mode"]["previous_scene"]["scene"]

        # create enemy goons
        self.enemy_goons = []
        for goon in self.previous_scene.surprise_system.active_batch["goon_types"]:
            self.enemy_goons.append(goon["goon"])

    def update(self):
        super().update()

        # update the previous scene's data when the battle is over
        if self.battle_over:
            self.previous_scene.gears = self.gears
            self.previous_scene.party.moving = True
            self.previous_scene.party_menu.openable = True
            self.previous_scene.surprise_system.active_batch["defeated"] = True
            self.previous_scene.surprise_system.active_batch = None

class AdventureScene():
    def __init__(self, fonts, font_cache, saved_data):
        # scene texts
        self.fonts = fonts
        self.font_cache = font_cache
        self.text_cache = {}

        # saved game data
        self.saved_data = saved_data
        self.saved_data["story_mode"]["current_scene"]["scene"] = self
        self.all_bots = self.saved_data["story_mode"]["all_bots"]
        self.player_bots = self.saved_data["story_mode"]["current_scene"]["player_bots"]
        self.gears = self.saved_data["story_mode"]["current_scene"]["gears"]

        # scene music and sound effects
        self.music_path = "assets/story/adventure/adventure_music.ogg"
        if self.saved_data["story_mode"]["current_scene"]["music_path"] != self.music_path:
            self.saved_data["story_mode"]["current_scene"]["music_path"] = self.music_path
            pygame.mixer.music.load(self.music_path)
            pygame.mixer.music.play(-1)
        self.select_button_sound = pygame.mixer.Sound("assets/main_menu/select_button_sound.ogg")
        self.right_click_sound = pygame.mixer.Sound("assets/characters/right_click_sound.ogg")

        # basic walls
        self.all_walls = [

            # screen boundaries
            (0, 0, 1200, 0),        # top boundary
            (0, 0, 0, 730),         # left boundary
            (1200, 0, 1200, 730),   # right boundary
            (0, 730, 1200, 730),    # bottom boundary

            # system box boundary
            (0, 620, 80, 620),      # left boundary
            (80, 620, 80, 730)      # right boundary
        ]

        # initial list of effects
        self.active_effects = []

        # create game elements
        self.system_box = SystemBox("Story")
        self.party_menu = PartyMenu()

        # initial variables for system state
        self.battle_state = "Adventure"
        self.previous_battle_state = "Adventure"

        # load stuff for debugging
        #self.gun_bot = GunBot(250, 150)
        #self.healer_bot = HealerBot(250, 325)
        #self.electric_bot = ElectricBot(250, 500)
        #self.saved_data["story_mode"]["current_scene"]["player_bots"] = [self.gun_bot, self.healer_bot, self.electric_bot]
        #self.player_bots = self.saved_data["story_mode"]["current_scene"]["player_bots"]
        #for bot in self.player_bots:
        #    bot.load_images()
        #    self.saved_data["story_mode"]["all_bots"][bot.name]["image"] = bot.mini_image

    def handle_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:

                    # handle confirmation popup events
                    if self.battle_state == "Confirm Popup":

                        # return to the main menu with saved scene
                        if self.system_box.confirm_button_rect.collidepoint(event.pos):
                            self.select_button_sound.play()
                            self.battle_state = self.previous_battle_state
                            self.system_box.popup = None
                            self.party.moving = True
                            self.party_menu.openable = True
                            return MainMenuScene(self.fonts, self.font_cache, self.saved_data)

                        # return back to the game
                        elif self.system_box.cancel_button_rect.collidepoint(event.pos):
                            self.select_button_sound.play()
                            self.battle_state = self.previous_battle_state
                            self.system_box.popup = None
                            self.party.moving = True
                            self.party_menu.openable = True
                            return self

                    # handle system box events
                    if self.party_menu.openable and not self.party_menu.open:
                        self.battle_state, self.previous_battle_state = self.system_box.handle_event(event, self.battle_state, self.previous_battle_state)
                        if self.battle_state == "Confirm Popup":
                            self.party.moving = False
                            self.party_menu.openable = False

                # close confirmation popup with right click
                elif event.button == 3 and self.battle_state == "Confirm Popup":
                    self.right_click_sound.play()
                    self.battle_state = self.previous_battle_state
                    self.system_box.popup = None
                    self.party.moving = True
                    self.party_menu.openable = True

                # handle party menu events
                self.party.rect, self.party.selected, self.party.moving = self.party_menu.handle_input(event,
                    self.fonts, self.player_bots, self.all_walls, self.active_effects,
                    self.party.starting_position, self.party.rect, self.party.selected, self.party.moving)
                if self.party_menu.clicked:
                    self.party_menu.clicked = False
                    return self

        # handle child scene events if other windows are not open
        if self.battle_state == "Adventure" and not self.party_menu.open:
            return self.handle_child_input(events)
        else:
            return self

    def update(self):
        # update party movement
        self.party.update(self.all_walls)

        # update and remove effects
        for effect in self.active_effects[:]:
            effect.update()
            if not effect.active:
                self.active_effects.remove(effect)

    def draw(self, screen):
        # draw background
        screen.fill((0, 0, 0))
        screen.blit(self.background_image, (0, 0))

        # draw mouse position for debugging
        #mouse_pos = pygame.mouse.get_pos()
        #text = render_text(self.fonts, self.text_cache, 24, f"Mouse: {mouse_pos}", (255, 255, 255))
        #screen.blit(text, (500, 100))

        # draw game elements
        self.party.draw(screen, self.all_bots)

        # draw scene specific elements
        self.draw_child(screen)

        # draw game elements on top of the scene specific elements
        self.party_menu.draw(screen, self.font_cache, self.text_cache, self.player_bots)
        self.system_box.draw(screen, self.fonts, self.font_cache, self.text_cache, self.battle_state, None, self.gears)

        # draw all active effects
        for effect in self.active_effects:
            if isinstance(effect, FloatingText):
                effect.draw(screen, self.fonts, self.text_cache)
            else:
                effect.draw(screen)

# ------------------------------
# CHAPTER 1 SCENES
# ------------------------------

class IntroCutScene(CutScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # script for the cutscene with images and dialogue lines
        self.script = [
            {
                "image": pygame.transform.scale_by(pygame.image.load("assets/story/intro/scene_1.png").convert_alpha(), 2),
                "lines": [
                    ("Long ago ... ", None),
                    ("... like two months ago ...", None),
                    ("... the earth was just there.", None)
                ]
            },
            {
                "image": pygame.transform.scale_by(pygame.image.load("assets/story/intro/scene_2.png").convert_alpha(), 2),
                "lines": [
                    ("But then the aliens attacked!", None),
                    ("Aliens robots with technology much more advanced than humans.", None)
                ]
            },
            {
                "image": pygame.transform.scale_by(pygame.image.load("assets/story/intro/scene_3.png").convert_alpha(), 2),
                "lines": [
                    ("They destroyed many cities and caused much chaos.", None),
                    ("But all hope was not lost ...", None)
                ]
            },
            {
                "image": pygame.transform.scale_by(pygame.image.load("assets/story/intro/scene_4.png").convert_alpha(), 2),
                "lines": [
                    ("... as the humans have discovered magic!", None)
                ]
            },
            {
                "image": pygame.transform.scale_by(pygame.image.load("assets/story/intro/scene_5.png").convert_alpha(), 2),
                "lines": [
                    ("Scientists and engineers have studied and discovered how to infuse magic into technology.", None),
                    ("With this new technology, humans can create something powerful to fight back!", None)
                ]
            }
        ]

        # next scene after the cutscene is done
        self.next_scene = TutorialBattleScene

class TutorialBattleScene(StoryBattleScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # scene sound effects
        self.select_next_button_sound = pygame.mixer.Sound("assets/story/cutscene/select_next_button_sound.ogg")

        # create player bots
        self.gun_bot = GunBot(250, 150)
        self.healer_bot = HealerBot(250, 325)

        # create enemy goons
        self.dummy_goon = DummyGoon(700, 250, False, None)

        # initial list of characters
        self.saved_data["story_mode"]["current_scene"]["player_bots"] = [self.gun_bot, self.healer_bot]
        self.player_bots = self.saved_data["story_mode"]["current_scene"]["player_bots"]
        self.enemy_goons = [self.dummy_goon]

        # load initial character images
        for bot in self.player_bots:
            bot.load_images()
            self.saved_data["story_mode"]["all_bots"][bot.name]["image"] = bot.mini_image
        for goon in self.enemy_goons:
            goon.load_images()

        # load sciengineer image
        self.sciengineer_image = pygame.image.load("assets/story/tutorial/sciengineer.png").convert_alpha()

        # tutorial steps with instructions
        self.current_step = 0
        self.current_line = 0
        self.tutorial_steps = [
            { # 0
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
            { # 1
                "lines": [
                    "Click on a bot to select it. Start by clicking on gun bot."
                ],
                "draw_box": pygame.Rect(30, 150, 200, 90),
                "input_box": self.gun_bot.rect,
                "next": "select_gun_bot",
            },
            { # 2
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
            { # 3
                "lines": [
                    "Click on any action to select it."
                ],
                "draw_box": pygame.Rect(100, 540, 360, 60),
                "input_box": [self.action_box.buttons[0], self.action_box.buttons[1]],
                "next": "select_gun"
            },
            { # 4
                "lines": [
                    "Now click on the dummy goon to attack it."
                ],
                "draw_box": pygame.Rect(650, 130, 250, 60),
                "input_box": self.dummy_goon.rect,
                "next": "select_dummy_goon_attack"
            },
            { # 5
                "lines": [
                    "Now lets see what Healer Bot can do."
                ],
                "draw_box": pygame.Rect(30, 350, 200, 60),
                "input_box": self.healer_bot.rect,
                "next": "select_healer_bot"
            },
            { # 6
                "lines": [
                    "You can see the description and stats of each bot and their actions here.",
                    "You can scroll up and down to see more.",
                    "You can also expand it, which is helpful for longer descriptions."
                ],
                "draw_box": pygame.Rect(600, 540, 470, 60),
                "input_box": pygame.Rect(1080, 540, 100, 60),
                "next": "next"
            },
            { # 7
                "lines": [
                    "Click on expand to read easier."
                ],
                "draw_box": pygame.Rect(600, 540, 470, 60),
                "input_box": self.lore_box.expand_button_rect,
                "next": "select_expand"
            },
            { # 8
                "lines": [
                    "Now close it to resume the battle."
                ],
                "draw_box": pygame.Rect(600, 480, 470, 60),
                "input_box": self.lore_box.collapse_button_rect,
                "next": "select_collapse"
            },
            { # 9
                "lines": [
                    "Select the heal action."
                ],
                "draw_box": pygame.Rect(100, 540, 360, 60),
                "input_box": self.action_box.buttons[0],
                "next": "select_heal"
            },
            { # 10
                "lines": [
                    "Click on any bot to heal it."
                ],
                "draw_box": pygame.Rect(30, 250, 200, 60),
                "input_box": [self.gun_bot.rect, self.healer_bot.rect],
                "next": "select_bot"
            },
            { # 11
                "lines": [
                    "When not targeting an enemy, you can click on them to see their description and stats."
                ],
                "draw_box": pygame.Rect(650, 130, 500, 60),
                "input_box": self.dummy_goon.rect,
                "next": "select_dummy_goon_inspect"
            },
            { # 12
                "lines": [
                    "I think you got it! Now finish the round by using gun bot's other action."
                ],
                "draw_box": pygame.Rect(480, 60, 500, 60),
                "input_box": pygame.Rect(0, 0, 1200, 730),
                "next": "finish_round"
            },
            { # 13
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
            { # 14
                "lines": [
                    "Continue fighting to destroy the dummy goon."
                ],
                "draw_box": pygame.Rect(480, 60, 500, 60),
                "input_box": pygame.Rect(0, 0, 1200, 730),
                "next": "free_play"
            },
            { # 15
                "lines": [
                    "Nice, you got it!",
                    "I'm so happy that you are working properly."
                ],
                "draw_box": pygame.Rect(480, 60, 500, 60),
                "input_box": pygame.Rect(990, 60, 100, 60),
                "next": "next"
            },
            { # 16
                "lines": [
                    "After destroying an enemy, you can click on them to get some gears."
                ],
                "draw_box": pygame.Rect(650, 130, 500, 60),
                "input_box": self.dummy_goon.rect,
                "next": "harvest_gears"
            },
            { # 17
                "lines": [
                    "You can view your gears here.",
                    "You can also return to the main menu from here."
                ],
                "draw_box": pygame.Rect(20, 540, 250, 60),
                "input_box": pygame.Rect(280, 540, 100, 60),
                "next": "next"
            },
            { # 18
                "lines": [
                    "Progress gets saved automatically when you return to the main menu."
                ],
                "draw_box": pygame.Rect(20, 510, 250, 90),
                "input_box": pygame.Rect(280, 525, 100, 60),
                "next": "next"
            },
            { # 19
                "lines": [
                    "Anyway, the gears can be used in many ways like upgrading your bots for example.",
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
                            self.select_next_button_sound.play()

                            # advance to the next line
                            self.current_line += 1

                            # advance to the next step if the lines for this step are done
                            if self.current_line >= len(step["lines"]):
                                self.current_line = 0
                                self.current_step += 1

                            # advance to the next scene if tutorial is done
                            if self.current_step >= len(self.tutorial_steps):
                                self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                                return LabScene(self.fonts, self.font_cache, self.saved_data)

                        # handle lore box events for lore expanding and collapsing steps
                        elif step["next"] in ["select_expand", "select_collapse"]:
                            self.current_step += 1
                            self.battle_state, self.previous_battle_state, self.lore_scroll, self.lore_target_scroll = self.lore_box.handle_event_click(event,
                                self.battle_state, self.previous_battle_state,
                                self.inspecting_character, self.lore_height, self.lore_scroll, self.lore_target_scroll)

                        # handle player zone events for bot selecting steps
                        elif step["next"] in ["select_gun_bot", "select_healer_bot"]:
                            self.current_step += 1
                            self.battle_state, self.active_bot, self.chosen_action, self.inspecting_character, self.lore_scroll, self.lore_target_scroll = self.player_zone.handle_event(event,
                                self.player_bots,
                                self.battle_state, self.active_bot, self.chosen_action,
                                self.inspecting_character, self.lore_scroll, self.lore_target_scroll)

                        # handle enemy zone events for inspecting and harvesting steps
                        elif step["next"] in ["select_dummy_goon_inspect", "harvest_gears"]:
                            self.current_step += 1
                            self.inspecting_character, self.lore_scroll, self.lore_target_scroll, self.gears = self.enemy_zone.handle_event(event,
                                self.enemy_slots,
                                self.enemy_goons, self.active_effects,
                                self.battle_state,
                                self.inspecting_character, self.lore_scroll, self.lore_target_scroll,
                                self.gears)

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

                        # handle all events for finish round and free play steps
                        elif step["next"] in ["finish_round", "free_play"]:
                            self.battle_state, self.previous_battle_state, self.lore_scroll, self.lore_target_scroll = self.lore_box.handle_event_click(event,
                                    self.battle_state, self.previous_battle_state,
                                    self.inspecting_character, self.lore_height, self.lore_scroll, self.lore_target_scroll)
                            if self.battle_state != "Lore Expanded":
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

                    # close or delsect based on the current state once in free play step
                    if step["next"] == "free_play":
                        self.battle_state, self.previous_battle_state, self.active_bot, self.chosen_action, self.inspecting_character, self.lore_scroll, self.lore_target_scroll = self.execution.handle_right_event(
                            self.system_box,
                            self.all_bots, self.bot_upgrades,
                            self.battle_state, self.previous_battle_state, self.active_bot, self.chosen_action,
                            self.inspecting_character, self.lore_scroll, self.lore_target_scroll)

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
        screen.fill((0, 0, 0))

        # draw player zone
        self.player_zone.draw(screen, self.fonts, self.font_cache, self.text_cache, self.player_bots, self.enemy_goons, self.battle_state, self.active_bot, self.chosen_action, self.inspecting_character)

        # draw effects
        self.execution.draw_active_effects(screen, self.fonts, self.text_cache, self.active_effects)

        # draw enemy zone after its introduced
        if (self.current_step >= 1) or (self.current_step == 0 and self.current_line >= 7):
            self.enemy_zone.draw(screen, self.fonts, self.text_cache, self.enemy_goons, self.battle_state, self.inspecting_character, self.elemental_bot)

        # draw action box after its introduced
        if self.current_step >= 2:
            self.action_box.draw(screen, self.font_cache, self.text_cache, self.battle_state, self.active_bot, self.chosen_action)

        # draw lore box after its introduced
        if self.current_step >= 6:
            self.lore_height = self.lore_box.draw(screen, self.fonts, self.text_cache, self.battle_state, self.inspecting_character, self.lore_scroll)

        # draw system box after its introduced
        if self.current_step >= 17:
            self.system_box.draw(screen, self.fonts, self.font_cache, self.text_cache, self.battle_state, self.active_bot, self.gears)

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

class LabScene(AdventureScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # scene images
        self.background_image = pygame.transform.scale_by(pygame.image.load("assets/story/lab/background.png").convert_alpha(), 2)
        self.sciengineer_image = pygame.image.load("assets/story/lab/sciengineer.png").convert_alpha()

        # scene additional walls
        self.all_walls.extend([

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
        ])

        # create dialogue system for the scene
        self.dialogue_system = DialogueSystem({
            "welcome": {
                "lines": [
                    ("Welcome to my lab.", None),
                    ("I think you are ready to start your journey.", None),
                    ("Go out there, defend our world.", None),
                    ("Find more bots to help you on your journey.", None),
                    ("I'm sure other sciengineers have been working on some cool tech.", None),
                    ("I think I have some extra gears by my table at the top there.", None),
                    ("Grab them, they can help probably.", None)
                ],
                "draw_box": pygame.Rect(100, 300, 400, 60),
                "next_stage": "free_play",
                "action": "take_gears"
            },
            "break_door": {
                "lines": [
                    ("Great!", None),
                    ("You have to break the metal door to get out though.", None),
                    ("I built it so no enemies could come in here.", None),
                    ("I think gun bot is powerful enough to break it.", None),
                    ("Click on your bots and select gun bot, go near it, and break it.", None)
                ],
                "draw_box": pygame.Rect(100, 300, 400, 60),
                "next_stage": "free_play",
                "action": "break_door"
            },
            "exit": {
                "lines": [
                    ("Nice!", None),
                    ("I just realized that the aliens could have done the same thing and broken in.", None),
                    ("I guess I got lucky.", None),
                    ("But not everyone's as fortunate.", None),
                    ("Good luck!", None),
                    ("Oh and a quick tip: you can right click to close the party menu and other popups.", None)
                ],
                "draw_box": pygame.Rect(100, 300, 400, 60),
                "next_stage": "free_play",
                "action": "exit"
            },
        })

        # create game elements
        self.party = Party((400, 200))
        self.gears_box = GearsObject("Gears Box", pygame.Rect(240, 70, 50, 50), 10,
            pygame.image.load("assets/story/lab/box_gears.png").convert_alpha(),
            pygame.image.load("assets/story/lab/box_empty.png").convert_alpha())
        self.metal_door = MetalObject("Metal Door", pygame.Rect(1005, 0, 150, 50), 5, [
            pygame.image.load("assets/story/lab/door_1.png").convert_alpha(),
            pygame.image.load("assets/story/lab/door_2.png").convert_alpha(),
            pygame.image.load("assets/story/lab/door_3.png").convert_alpha(),
            pygame.image.load("assets/story/lab/door_4.png").convert_alpha(),
            pygame.image.load("assets/story/lab/door_5.png").convert_alpha()
        ])
        self.exit_place = ExitPlace("Exit Lab", pygame.Rect(1030, 0, 125, 50))
        
    def handle_child_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:

                # handle dialogue system input
                self.party.moving, self.party_menu.openable = self.dialogue_system.handle_input(event, self.party.moving, self.party_menu.openable)

                # handle tutorial steps for free play stage
                if self.dialogue_system.current_stage == "free_play":

                    # handle tutorial steps for taking gears
                    if self.dialogue_system.action == "take_gears":
                        self.gears = self.gears_box.handle_input(event, self.fonts, self.gears, self.active_effects, self.party.rect)

                        # advance to the next step if the gears box is collected
                        if self.gears_box.collected:
                            self.dialogue_system.current_stage = "break_door"
                            self.party.moving = False
                            self.party_menu.openable = False

                    # handle tutorial steps for breaking the door
                    elif self.dialogue_system.action == "break_door":
                        self.metal_door.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)

                        # advance to the next step if the door is destroyed
                        if self.metal_door.destroyed:
                            self.dialogue_system.current_stage = "exit"
                            self.party.moving = False
                            self.party_menu.openable = False

                    # handle tutorial steps for exiting the lab
                    elif self.dialogue_system.action == "exit":
                        exit = self.exit_place.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)

                        # exit the lab
                        if exit:
                            self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                            return OutsideLabScene(self.fonts, self.font_cache, self.saved_data)

        return self

    def draw_child(self, screen):
        # draw game elements
        self.dialogue_system.draw(screen, self.fonts, self.font_cache, self.text_cache, self.all_bots)
        self.gears_box.draw(screen, self.fonts, self.text_cache)
        self.metal_door.draw(screen, self.fonts, self.text_cache)
        if self.metal_door.destroyed:
            self.exit_place.draw(screen, self.fonts, self.text_cache)

        # draw sciengineer
        screen.blit(self.sciengineer_image, (100, 200))

class OutsideLabScene(AdventureScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # scene images
        self.background_image = pygame.transform.scale_by(pygame.image.load("assets/story/outside_lab/background.png").convert_alpha(), 2)

        # scene additional walls
        self.all_walls.extend([

            # building walls
            (0, 190, 880, 190),     # top buildings bottom wall
            (880, 190, 880, 0),     # top buildings right wall
            (0, 720, 1200, 715),    # bottom building top wall

            # runes sides
            (570, 570, 650, 570),   # top side
            (570, 570, 570, 640),   # left side
            (650, 570, 650, 640),   # right side
            (570, 640, 650, 640),   # bottom side

            # exit area sides
            (1150, 0, 1150, 150),   # left side
            (1150, 150, 1200, 150)  # bottom side
        ])

        # create dialogue system for the scene
        self.dialogue_system = DialogueSystem({
            "first_line": {
                "lines": [
                    ("Ready to save the world! Let's go!", "Gun Bot"),
                ],
                "draw_box": pygame.Rect(870, 575, 200, 60),
                "next_stage": "checkpoint"
            },
            "checkpoint": {
                "lines": [
                    ("Look at those runes there.", "Healer Bot"),
                    ("I can use my healing magic to activate these runes.", "Healer Bot"),
                    ("It will set a checkpoint.", "Healer Bot"),
                    ("If we die in battle, we can respawn from here.", "Healer Bot"),
                    ("I need to place them in the right orientation.", "Healer Bot"),
                    ("Then do my magic and bam!", "Healer Bot"),
                    ("Let's go!", "Gun Bot")
                ],
                "draw_box": pygame.Rect(450, 500, 300, 60),
                "next_stage": "free_play"
            },
            "discovered": {
                "lines": [
                    ("You have been discovered by a patrolling goon.", None),
                    ("Destroy it before it alerts the others.", None)
                ],
                "draw_box": pygame.Rect(370, 175, 300, 60),
                "next_stage": "free_play",
                "action": "fight"
            }
        })

        # create patrol system for the scene
        self.patrol_system = PatrolSystem([{
            "goon": PatrollingGoon(700, 250, False, None),
            "rect": pygame.Rect(700, 300, 50, 50),
            "starting": (50, 300),
            "ending": (1150, 300),
            "speed": 8,
            "range": 200
        }])

        # create game elements
        self.party = Party((950, 650))
        self.checkpoint_runes = CheckpointRunes(pygame.Rect(570, 570, 80, 70))
        self.bush_gears = GearsObject("Check Bush", pygame.Rect(40, 155, 90, 35), 5, None, None)
        self.exit_place = ExitPlace("Exit", pygame.Rect(1150, 0, 50, 150))

        # restore saved data if player respawned
        if self.saved_data["story_mode"]["checkpoint"]["scene"] == OutsideLabScene:
            self.party.rect.topleft = self.saved_data["story_mode"]["checkpoint"]["scene_data"]["party_position"]
            self.patrol_system.patrolling_goons[0]["destroyed"] = self.saved_data["story_mode"]["checkpoint"]["scene_data"]["patrol_destroyed"]
            self.bush_gears.collected = self.saved_data["story_mode"]["checkpoint"]["scene_data"]["bush_gears_collected"]
            self.party.moving = True
            self.party_menu.openable = True
            self.dialogue_system.current_stage = "free_play"
            self.checkpoint_runes.activated = True
            self.checkpoint_runes.save_completed = True

            # check if the bots are stuck in a wall and move them left a bit
            for wall in self.all_walls:
                if self.party.rect.clipline(wall):
                    self.party.rect.x -= 50
                    break

            # check if the bots are still stuck in a wall and reset their position
            for wall in self.all_walls:
                if self.party.rect.clipline(wall):
                    self.party.rect.topleft = self.party.starting_position

                    # text animation to let the player know the bots were stuck
                    text = "Stuck! Resetting position!"
                    text_width = self.fonts[30].size(text)[0]
                    text_height = self.fonts[30].size(text)[1]
                    text_x = max(5, min(1195 - text_width, self.party.rect.centerx - text_width // 2))
                    text_y = self.party.rect.centery - text_height // 2
                    self.active_effects.append(FloatingText((255, 150, 150), text_x, text_y, text))
                    break

    def handle_child_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:

                # handle dialogue system input
                self.party.moving, self.party_menu.openable = self.dialogue_system.handle_input(event, self.party.moving, self.party_menu.openable)
                if self.dialogue_system.action == "fight":
                    self.dialogue_system.action = None
                    self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                    return PatrolBattleScene(self.fonts, self.font_cache, self.saved_data)

                # handle other inputs when in free play stage
                if self.dialogue_system.current_stage == "free_play":

                    # handle checkpoint runes input
                    self.party.moving, self.party_menu.openable = self.checkpoint_runes.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected, self.party.moving, self.party_menu.openable)

                    # handle input when checkpoint puzzle is not open
                    if not self.checkpoint_runes.open:

                        # handle bush gears input
                        self.gears = self.bush_gears.handle_input(event, self.fonts, self.gears, self.active_effects, self.party.rect)

                        # handle exit place input
                        exit = self.exit_place.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)

                        # exit the scene
                        if exit:
                            self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                            return LightningCutScene(self.fonts, self.font_cache, self.saved_data)

        return self

    def update(self):
        super().update()

        # update patrol goons
        self.party.moving, self.party_menu.open, self.party_menu.openable = self.patrol_system.update(self.party.rect, self.party.moving, self.party_menu.open, self.party_menu.openable)
        if self.patrol_system.discovered_goon and not self.dialogue_system.action:
            self.dialogue_system.current_stage = "discovered"
            self.checkpoint_runes.open = False

        # update checkpoint runes
        self.party.moving, self.party_menu.openable = self.checkpoint_runes.update(self.active_effects, self.party.moving, self.party_menu.openable)

        # save current game state when checkpoint is activated
        if self.checkpoint_runes.activated and not self.checkpoint_runes.save_completed:
            self.checkpoint_runes.save_completed = True

            # save current scene and scene data
            self.saved_data["story_mode"]["checkpoint"]["scene"] = OutsideLabScene
            self.saved_data["story_mode"]["checkpoint"]["scene_data"] = {
                "party_position": self.party.rect.topleft,
                "patrol_destroyed": self.patrol_system.patrolling_goons[0]["destroyed"],
                "bush_gears_collected": self.bush_gears.collected
            }

            # save player bots data and gears amount
            for bot in self.player_bots:
                bot.save_data(self.saved_data)
            self.saved_data["story_mode"]["checkpoint"]["gears"] = self.gears

    def draw_child(self, screen):
        # draw the patrolling goon and its detection range
        for goon in self.patrol_system.patrolling_goons:
            if not goon["destroyed"]:
                red_circle = pygame.Surface((goon["range"] * 2, goon["range"] * 2), pygame.SRCALPHA)
                pygame.draw.circle(red_circle, (255, 0, 0, 50), (goon["range"], goon["range"]), goon["range"])
                screen.blit(red_circle, (goon["rect"].centerx - goon["range"], goon["rect"].centery - goon["range"]))
                screen.blit(goon["goon"].mini_image, goon["rect"])

        # draw an indicator when the player is discovered
        if self.patrol_system.discovered_goon:
            exclamation_text = render_text(self.fonts, self.text_cache, 24, "!!", (255, 0, 0))
            screen.blit(exclamation_text, (self.patrol_system.discovered_goon["rect"].centerx - 10, self.patrol_system.discovered_goon["rect"].centery - 30))

        # draw game elements
        self.bush_gears.draw(screen, self.fonts, self.text_cache)
        self.exit_place.draw(screen, self.fonts, self.text_cache)
        self.checkpoint_runes.draw(screen, self.fonts, self.text_cache)
        self.dialogue_system.draw(screen, self.fonts, self.font_cache, self.text_cache, self.all_bots)

# ------------------------------
# CHAPTER 2 SCENES
# ------------------------------

class LightningCutScene(CutScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # script for the cutscene with images and dialogue lines
        self.script = [
            {
                "image": pygame.image.load("assets/story/lightning/scene_1.png").convert_alpha(),
                "lines": [
                    ("Sooo...", "Healer Bot"),
                    ("... how exactly are we supposed to save the world?", "Healer Bot")
                ]
            },
            {
                "image": pygame.image.load("assets/story/lightning/scene_2.png").convert_alpha(),
                "sound": pygame.mixer.Sound("assets/story/lightning/lightning_sound.ogg"),
                "lines": [
                    ("I guess we could start by investigating what that was.", "Gun Bot")
                ]
            },
            {
                "image": pygame.image.load("assets/story/lightning/scene_3.png").convert_alpha(),
                "lines": [
                    ("Looks like the aliens are interested as well.", "Gun Bot"),
                    ("We have to be careful, we don't have enough power to take on them all.", "Healer Bot")
                ]
            }
        ]

        # next scene after the cutscene is done
        self.next_scene = OutsideLightningBuildingScene

class OutsideLightningBuildingScene(AdventureScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # scene images
        self.background_image = pygame.transform.scale_by(pygame.image.load("assets/story/outside_lightning_building/background.png").convert_alpha(), 2)

        # scene additional walls
        self.all_walls.extend([

            # bottom garbage sides
            (0, 460, 225, 510),     # top side
            (225, 510, 160, 540),   # inside top side
            (160, 540, 160, 670),   # inside left side
            (160, 670, 310, 680),   # inside bottom side
            (310, 680, 380, 620),   # inside right side
            (380, 620, 380, 730),   # right side

            # top left garbage sides
            (275, 0, 195, 125),     # left top side
            (195, 125, 175, 230),   # left middle side
            (175, 230, 215, 340),   # left bottom side
            (215, 340, 285, 320),   # bottom side
            (285, 320, 295, 130),   # right bottom side
            (295, 130, 345, 100),   # right middle side
            (345, 100, 285, 30),    # right top side

            # top middle garbage sides
            (630, 85, 565, 110),    # top side
            (565, 110, 495, 300),   # left top side
            (495, 300, 525, 520),   # left bottom side
            (525, 520, 610, 550),   # bottom side
            (610, 550, 660, 320),   # right bottom side
            (660, 320, 630, 85),    # right top side

            # top right garbage sides
            (920, 115, 875, 410),   # left top side
            (840, 455, 855, 500),   # left bottom side
            (855, 505, 945, 485),   # bottom side
            (945, 485, 1000, 325),  # right bottom side
            (1000, 325, 1000, 115), # right top side

            # lightning building sides
            (740, 0, 740, 115),     # left side
            (740, 115, 1200, 115)   # bottom side
        ])

        # create dialogue system for the scene
        self.dialogue_system = DialogueSystem({
            "first_line": {
                "lines": [
                    ("Dam, there's a lot of garbage here.", "Gun Bot")
                ],
                "draw_box": pygame.Rect(90, 20, 200, 60),
                "next_stage": "free_play"
            }
        })

        # create patrol system for the scene
        self.patrol_system = PatrolSystem([
            { # left row
                "goon": PatrollingGoon(700, 250, False, None),
                "rect": pygame.Rect(450, 25, 50, 50),
                "starting": (475, 50),
                "ending": (370, 425),
                "speed": 2,
                "range": 100
            },
            { # left row
                "goon": PatrollingGoon(700, 250, False, None),
                "rect": pygame.Rect(450, 25, 50, 50),
                "starting": (475, 50),
                "ending": (370, 425),
                "speed": 3,
                "range": 100
            },
            {# middle row
                "goon": PatrollingGoon(700, 250, False, None),
                "rect": pygame.Rect(760, 140, 50, 50),
                "starting": (785, 165),
                "ending": (710, 640),
                "speed": 4,
                "range": 100
            },
            { # bottom left row
                "goon": PatrollingGoon(700, 250, False, None),
                "rect": pygame.Rect(60, 340, 50, 50),
                "starting": (85, 365),
                "ending": (570, 640),
                "speed": 3,
                "range": 75
            },
            { # bottom row
                "goon": PatrollingGoon(700, 250, False, None),
                "rect": pygame.Rect(1075, 600, 50, 50),
                "starting": (1100, 635),
                "ending": (590, 635),
                "speed": 3,
                "range": 75
            },
            { # right row bottom
                "goon": SleepyPatrollingGoon(700, 250, False, None),
                "rect": pygame.Rect(1130, 460, 50, 50),
                "starting": (1155, 485),
                "ending": (1155, 485),
                "speed": 1,
                "range": 50
            },
            { # right row middle
                "goon": SleepyPatrollingGoon(700, 250, False, None),
                "rect": pygame.Rect(995, 290, 50, 50),
                "starting": (1020, 315),
                "ending": (1020, 315),
                "speed": 1,
                "range": 50
            },
            { # right row top
                "goon": SleepyPatrollingGoon(700, 250, False, None),
                "rect": pygame.Rect(1145, 155, 50, 50),
                "starting": (1170, 180),
                "ending": (1170, 180),
                "speed": 1,
                "range": 50
            }
        ])

        # create game elements
        self.party = Party((30, 100))
        self.metal_garbage = MetalObject("Metal Garbage", pygame.Rect(110, 560, 50, 100), 5, [
            pygame.image.load("assets/story/outside_lightning_building/metal_garbage_1.png").convert_alpha(),
            pygame.image.load("assets/story/outside_lightning_building/metal_garbage_2.png").convert_alpha(),
            pygame.image.load("assets/story/outside_lightning_building/metal_garbage_3.png").convert_alpha(),
            pygame.image.load("assets/story/outside_lightning_building/metal_garbage_4.png").convert_alpha(),
            pygame.image.load("assets/story/outside_lightning_building/metal_garbage_5.png").convert_alpha()
        ])
        self.garbage_gears = GearsObject("Collect Gears", pygame.Rect(110, 560, 50, 100), 5, 
            pygame.image.load("assets/story/outside_lightning_building/garbage_gears.png").convert_alpha(), None)
        self.exit_place = ExitPlace("Enter Building", pygame.Rect(1010, 65, 170, 50))

    def handle_child_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:

                # handle dialogue system input
                self.party.moving, self.party_menu.openable = self.dialogue_system.handle_input(event, self.party.moving, self.party_menu.openable)

                # handle other inputs when in free play stage
                if self.dialogue_system.current_stage == "free_play":

                    # fight patrolling goons if discovered
                    fight = self.patrol_system.handle_input(event)
                    if fight:
                        self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                        return PatrolBattleScene(self.fonts, self.font_cache, self.saved_data)

                    # destroy metal garbage
                    self.metal_garbage.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)
                    if self.metal_garbage.just_destroyed:
                        self.metal_garbage.just_destroyed = False
                        return self

                    # collect gears if metal garbage is destroyed
                    if self.metal_garbage.destroyed:
                        self.gears = self.garbage_gears.handle_input(event, self.fonts, self.gears, self.active_effects, self.party.rect)

                    # handle exit place input
                    exit = self.exit_place.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)

                    # exit the scene
                    if exit:
                        self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                        return LightningBuildingFloor1Scene(self.fonts, self.font_cache, self.saved_data)

        return self

    def update(self):
        super().update()

        # update patrol goons
        self.party.moving, self.party_menu.open, self.party_menu.openable = self.patrol_system.update(self.party.rect, self.party.moving, self.party_menu.open, self.party_menu.openable)

    def draw_child(self, screen):
        # draw game elements
        self.patrol_system.draw(screen, self.fonts, self.text_cache)
        self.metal_garbage.draw(screen, self.fonts, self.text_cache)
        if self.metal_garbage.destroyed:
            self.garbage_gears.draw(screen, self.fonts, self.text_cache)
        self.exit_place.draw(screen, self.fonts, self.text_cache)
        self.dialogue_system.draw(screen, self.fonts, self.font_cache, self.text_cache, self.all_bots)

class LightningBuildingFloor1Scene(AdventureScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # scene images
        self.background_image = pygame.transform.scale_by(pygame.image.load("assets/story/lightning_building_floor_1/background.png").convert_alpha(), 2)

        # scene additional walls
        self.all_walls.extend([

            # room walls
            (0, 12, 1200, 12),      # top wall
            (1188, 0, 1188, 730),   # right wall
            (0, 718, 1200, 718),    # bottom wall
            (12, 0, 12, 730),       # left wall

            # lab entrance sides
            (1030, 0, 1030, 195),    # left side
            (1030, 85, 1200, 85),   # bottom side

            # maze sides
            (1025, 500, 1025, 730), # right bottom
            (1025, 500, 990, 500),  # right bottom
            (830, 405, 1200, 405),  # right middle
            (855, 405, 855, 620),   # right middle
            (815, 520, 855, 520),   # right middle
            (855, 590, 890, 590),   # right middle
            (855, 620, 650, 620),   # right middle
            (650, 620, 650, 595),   # right middle
            (395, 480, 395, 620),   # middle middle
            (395, 620, 495, 620),   # middle middle
            (495, 620, 495, 475),   # middle middle
            (495, 475, 650, 475),   # middle middle
            (650, 475, 650, 120),   # middle middle
            (650, 120, 860, 120),   # middle middle
            (860, 120, 860, 200),   # middle middle
            (860, 200, 760, 200),   # middle middle
            (650, 285, 1070, 285),  # middle middle
            (1070, 285, 1070, 245), # middle middle
            (1070, 245, 1115, 245), # middle middle
            (160, 660, 160, 525),   # left bottom
            (160, 525, 105, 525),   # left bottom
            (105, 525, 105, 100),   # left bottom
            (105, 230, 165, 230),   # left bottom
            (250, 730, 250, 375),   # left bottom
            (105, 375, 495, 375),   # left bottom
            (495, 375, 495, 90),    # left bottom
            (495, 90, 335, 90),     # left bottom
            (295, 375, 295, 340),   # left bottom
            (0, 585, 80, 585),      # left bottom
            (375, 285, 375, 160),   # left top
            (405, 160, 250, 160),   # left top
            (250, 260, 250, 0),     # left top
            (250, 120, 200, 120),   # left top
            (170, 0, 170, 60)       # left top
        ])

        # create game elements
        self.party = Party((1060, 650))
        self.gears_box = GearsObject("Gears Box", pygame.Rect(95, 675, 50, 50), 5,
            pygame.image.load("assets/story/lightning_building_floor_1/box_gears.png").convert_alpha(),
            pygame.image.load("assets/story/lightning_building_floor_1/box_empty.png").convert_alpha())
        self.exit_place = ExitPlace("Enter Lab", pygame.Rect(1060, 45, 100, 40))

        # allow the player to move upon entering the scene
        self.party.moving = True
        self.party_menu.openable = True

    def handle_child_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:

                # handle gears box input
                self.gears = self.gears_box.handle_input(event, self.fonts, self.gears, self.active_effects, self.party.rect)

                # handle exit place input
                exit = self.exit_place.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)

                # exit the scene
                if exit:
                    self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                    return LightningLabScene(self.fonts, self.font_cache, self.saved_data)

        return self

    def draw_child(self, screen):
        # draw game elements
        self.gears_box.draw(screen, self.fonts, self.text_cache)
        self.exit_place.draw(screen, self.fonts, self.text_cache)

class LightningLabScene(AdventureScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # scene sound effects
        self.lightning_sound = pygame.mixer.Sound("assets/story/lightning/lightning_sound.ogg")
        self.switch_sound = pygame.mixer.Sound("assets/story/lightning_lab/switch_sound.ogg")

        # scene images
        self.background_image = pygame.transform.scale_by(pygame.image.load("assets/story/lightning_lab/background.png").convert_alpha(), 2)
        self.sciengineer_image = pygame.image.load("assets/story/lightning_lab/sciengineer.png").convert_alpha()
        self.e_bot_image = pygame.image.load("assets/bots/electric_bot/electric_bot.png").convert_alpha()

        # scene additional walls
        self.all_walls.extend([

            # lab walls
            (1180, 0, 1180, 730),   # right wall
            (0, 710, 1200, 710),    # bottom wall
            (20, 0, 20, 730),       # left wall

            # computer sides
            (130, 585, 225, 585),   # top side
            (225, 585, 225, 650),   # right side
            (225, 650, 130, 650),   # bottom side
            (130, 650, 130, 585),   # left side
            (155, 665, 195, 665),   # stand bottom side

            # other area sides
            (0, 365, 1200, 365),     # experiment bottom side
            (0, 385, 125, 385)       # charge bottom side
        ])

        # create dialogue system for the scene
        self.dialogue_system = DialogueSystem({
            "first_line": {
                "lines": [
                    ("Wha..", None),
                    ("How'd you get in here you aliens?", None),
                    ("I've placed a magic protection on every window and door in this building.", None),
                    ("It prevents anything not from this world from entering.", None),
                    ("But you're here.", None),
                    ("Which means you must be a robot, probably made by a fellow sciengineer.", None),
                    ("Yes, we are bots who come in peace.", "Healer Bot"),
                    ("We saw the giant lightning strike on this building and came to investigate.", "Gun Bot"),
                    ("Oh that, I'm trying to make a bot of my own.", None),
                    ("It can in theory harness the magic of electricity.", None),
                    ("Maybe you can help me?", None),
                    ("If we can get it to work, it can join you in your fight to defend the world.", None)
                ],
                "draw_box": pygame.Rect(660, 370, 400, 60),
                "next_stage": "free_play"
            },
            "failure": {
                "lines": [
                    ("Hello my bot!", None),
                    ("Hello?", None),
                    ("That didn't work. But you saw those sparks, right?", None),
                    ("We are close. Let's try again.", None)
                ],
                "draw_box": pygame.Rect(760, 200, 300, 60),
                "next_stage": "free_play"
            },
            "success": {
                "lines": [
                    ("Hello my bot!", None),
                    ("Sup!", "Electric Bot"),
                    ("OMG IT WORKED!!!", None),
                    ("Thank you so much for y'all help.", None),
                    ("My bot, I have made you to help defend our world.", None),
                    ("You have more power than I can think of.", None),
                    ("Use it wisely.", None)
                ],
                "draw_box": pygame.Rect(760, 200, 300, 60),
                "next_stage": "aliens",
                "action": "unlock_bot"
            },
            "aliens": {
                "lines": [
                    ("It seems our experiment has attracted a lot of attention.", None),
                    ("Look at the security cameras.", None),
                    ("The building is surrounded by aliens.", None),
                    ("You can't survive by just going out the front door.", None)
                ],
                "draw_box": pygame.Rect(50, 515, 250, 60),
                "next_stage": "escape"
            },
            "escape": {
                "lines": [
                    ("Go up the floors to the top of the building.", None),
                    ("I'll turn on my experiment again.", None),
                    ("Use that distraction to escape.", None),
                    ("But the power is fried from the successful experiment.", None),
                    ("The door is shut down.", None),
                    ("It needs power to open.", None),
                    ("My dear electric bot, you must learn to channel your power and charge it.", None),
                    ("Hold down to charge.", None)
                ],
                "draw_box": pygame.Rect(30, 400, 350, 60),
                "next_stage": "free_play"
            }
        })

        # create game elements
        self.party = Party((1060, 650))
        self.door_charge = ElectricCharge(pygame.Rect(20, 355, 100, 30), pygame.Rect(0, 386, 20, 124),
            pygame.image.load("assets/story/lightning_lab/door.png").convert_alpha())
        self.exit_place = ExitPlace("Upstairs", pygame.Rect(0, 386, 20, 124))

        # puzzle elements rectangles
        self.power_on_rect = pygame.Rect(994, 340, 20, 20)
        self.e_bot_rect = pygame.Rect(1025, 85, 100, 100)

        # puzzle state
        self.experiment_successful = False

        # create switches for puzzle
        self.switches = [
            { # column 1 row 1
                "position": (200, 148),
                "power": True,
                "target_power": True
            },
            { # column 1 row 2
                "position": (195, 190),
                "power": True,
                "target_power": False
            },
            { # column 1 row 3
                "position": (185, 228),
                "power": True,
                "target_power": True
            },
            { # column 1 row 4
                "position": (197, 265),
                "power": True,
                "target_power": False
            },
            { # column 1 row 5
                "position": (180, 325),
                "power": True,
                "target_power": True
            },
            { # column 2 row 1
                "position": (295, 155),
                "power": True,
                "target_power": True
            },
            { # column 2 row 2
                "position": (305, 195),
                "power": True,
                "target_power": True
            },
            { # column 2 row 3
                "position": (285, 227),
                "power": True,
                "target_power": False
            },
            { # column 2 row 4
                "position": (285, 285),
                "power": True,
                "target_power": False
            },
            { # column 2 row 5
                "position": (270, 315),
                "power": True,
                "target_power": True
            },
            { # column 3 row 1
                "position": (415, 133),
                "power": True,
                "target_power": True
            },
            { # column 3 row 2
                "position": (470, 180),
                "power": True,
                "target_power": False
            },
            { # column 3 row 3
                "position": (462, 200),
                "power": True,
                "target_power": True
            },
            { # column 3 row 4
                "position": (425, 230),
                "power": True,
                "target_power": True
            },
            { # column 3 row 5
                "position": (414, 311),
                "power": True,
                "target_power": False
            }
        ]

        # create tubes for puzzle
        self.tubes = [
            { # column 1 row 1
                "rect": pygame.Rect(610, 128, 10, 10),
                "type": "corner",
                "orientation": random.choice([0, 1, 2, 3]),
                "target_orientation": 0,
                "correct_path": False
            },
            { # column 1 row 2
                "rect": pygame.Rect(610, 178, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 0,
                "correct_path": False
            },
            { # column 1 row 3
                "rect": pygame.Rect(610, 228, 10, 10),
                "type": "corner",
                "orientation": random.choice([0, 1, 3]),
                "target_orientation": 2,
                "correct_path": True
            },
            { # column 1 row 4
                "rect": pygame.Rect(610, 278, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 1,
                "correct_path": True
            },
            { # column 1 row 5
                "rect": pygame.Rect(610, 328, 10, 10),
                "type": "corner",
                "orientation": random.choice([1, 2, 3]),
                "target_orientation": 0,
                "correct_path": True
            },
            { # column 1-2 row 1
                "rect": pygame.Rect(660, 128, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 0,
                "correct_path": False
            },
            { # column 1-2 row 3
                "rect": pygame.Rect(660, 228, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 0,
                "correct_path": False
            },
            { # column 1-2 row 5
                "rect": pygame.Rect(660, 328, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 0,
                "correct_path": True
            },
            { # column 2 row 1
                "rect": pygame.Rect(710, 128, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 0,
                "correct_path": False
            },
            { # column 2 row 2
                "rect": pygame.Rect(710, 178, 10, 10),
                "type": "corner",
                "orientation": random.choice([0, 1, 2, 3]),
                "target_orientation": 0,
                "correct_path": False
            },
            { # column 2 row 3
                "rect": pygame.Rect(710, 228, 10, 10),
                "type": "corner",
                "orientation": random.choice([0, 2, 3]),
                "target_orientation": 1,
                "correct_path": True
            },
            { # column 2 row 4
                "rect": pygame.Rect(710, 278, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 1,
                "correct_path": True
            },
            { # column 2 row 5
                "rect": pygame.Rect(710, 328, 10, 10),
                "type": "corner",
                "orientation": random.choice([0, 1, 2]),
                "target_orientation": 3,
                "correct_path": True
            },
            { # column 2-3 row 1
                "rect": pygame.Rect(760, 128, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 0,
                "correct_path": False
            },
            { # column 2-3 row 3
                "rect": pygame.Rect(760, 228, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 0,
                "correct_path": True
            },
            { # column 2-3 row 5
                "rect": pygame.Rect(760, 328, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 0,
                "correct_path": False
            },
            { # column 3 row 1
                "rect": pygame.Rect(810, 128, 10, 10),
                "type": "corner",
                "orientation": random.choice([0, 2, 3]),
                "target_orientation": 1,
                "correct_path": True
            },
            { # column 3 row 2
                "rect": pygame.Rect(810, 178, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 1,
                "correct_path": True
            },
            { # column 3 row 3
                "rect": pygame.Rect(810, 228, 10, 10),
                "type": "corner",
                "orientation": random.choice([0, 1, 2]),
                "target_orientation": 3,
                "correct_path": True
            },
            { # column 3 row 4
                "rect": pygame.Rect(810, 278, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 0,
                "correct_path": False
            },
            { # column 3 row 5
                "rect": pygame.Rect(810, 328, 10, 10),
                "type": "corner",
                "orientation": random.choice([0, 1, 2, 3]),
                "target_orientation": 0,
                "correct_path": False
            },
            { # column 3-4 row 1
                "rect": pygame.Rect(860, 128, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 0,
                "correct_path": True
            },
            { # column 3-4 row 3
                "rect": pygame.Rect(860, 228, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 0,
                "correct_path": False
            },
            { # column 3-4 row 5
                "rect": pygame.Rect(860, 328, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 0,
                "correct_path": False
            },
            { # column 4 row 1
                "rect": pygame.Rect(910, 128, 10, 10),
                "type": "corner",
                "orientation": random.choice([0, 1, 3]),
                "target_orientation": 2,
                "correct_path": True
            },
            { # column 4 row 2
                "rect": pygame.Rect(910, 178, 10, 10),
                "type": "line",
                "orientation": random.choice([0, 1]),
                "target_orientation": 1,
                "correct_path": True
            },
            { # column 4 row 3
                "rect": pygame.Rect(910, 228, 10, 10),
                "type": "corner",
                "orientation": random.choice([1, 2, 3]),
                "target_orientation": 0,
                "correct_path": True
            },
            { # column 4 row 4
                "rect": pygame.Rect(910, 278, 10, 10),
                "type": "corner",
                "orientation": random.choice([0, 1, 2, 3]),
                "target_orientation": 0,
                "correct_path": False
            },
            { # column 4 row 5
                "rect": pygame.Rect(910, 328, 10, 10),
                "type": "corner",
                "orientation": random.choice([0, 1, 2, 3]),
                "target_orientation": 0,
                "correct_path": False
            }
        ]

    def handle_child_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:

                # handle dialogue system input
                self.party.moving, self.party_menu.openable = self.dialogue_system.handle_input(event, self.party.moving, self.party_menu.openable)
                if self.dialogue_system.action == "unlock_bot":
                    self.dialogue_system.action = None
                    self.all_bots[self.electric_bot.name]["unlocked"] = True

                # handle other inputs when in free play stage
                if self.dialogue_system.current_stage == "free_play":

                    # handle puzzle inputs
                    if event.button == 1 and not self.experiment_successful:

                        # handle switches input
                        for switch in self.switches:
                            switch_rect = pygame.Rect(switch["position"][0] - 5, switch["position"][1] - 5, 10, 10)
                            if switch_rect.collidepoint(event.pos):
                                self.switch_sound.play()
                                switch["power"] = not switch["power"]

                        # handle tubes input
                        for tube in self.tubes:
                            if tube["rect"].collidepoint(event.pos):
                                self.switch_sound.play()
                                if tube["type"] == "line":
                                    tube["orientation"] = (tube["orientation"] + 1) % 2
                                elif tube["type"] == "corner":
                                    tube["orientation"] = (tube["orientation"] + 1) % 4

                        # check if successful experiment
                        if self.power_on_rect.collidepoint(event.pos):

                            # create lightning effect
                            self.lightning_sound.play()
                            self.active_effects.append(LightningProjectile((random.randint(0, 400), 0), (self.e_bot_rect.centerx, self.e_bot_rect.centery), "Power"))
                            self.active_effects.append(LightningProjectile((random.randint(400, 800), 0), (self.e_bot_rect.centerx, self.e_bot_rect.centery), "Power"))
                            self.active_effects.append(LightningProjectile((random.randint(800, 1000), 0), (self.e_bot_rect.centerx, self.e_bot_rect.centery), "Power"))
                            self.active_effects.append(LightningProjectile((random.randint(1000, 1100), 0), (self.e_bot_rect.centerx, self.e_bot_rect.centery), "Power"))
                            self.active_effects.append(LightningProjectile((random.randint(1100, 1200), 0), (self.e_bot_rect.centerx, self.e_bot_rect.centery), "Power"))

                            # check if all switches and tubes are in the correct state
                            self.experiment_successful = True
                            for switch in self.switches:
                                if switch["power"] != switch["target_power"]:
                                    self.experiment_successful = False
                                    break
                            for tube in self.tubes:
                                if tube["correct_path"] and tube["orientation"] != tube["target_orientation"]:
                                    self.experiment_successful = False
                                    break

                            # enter into dialogue stage based on experiment success
                            self.party.moving = False
                            self.party_menu.openable = False
                            if not self.experiment_successful:
                                self.dialogue_system.current_stage = "failure"
                            else:
                                self.dialogue_system.current_stage = "success"

                                # unlock electric bot
                                self.electric_bot = ElectricBot(250, 500)
                                self.player_bots.append(self.electric_bot)
                                self.electric_bot.load_images()
                                self.all_bots[self.electric_bot.name]["image"] = self.electric_bot.mini_image

                    # handle exit place input
                    if self.door_charge.charged:
                        exit = self.exit_place.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)

                        # exit the scene
                        if exit:
                            self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                            return LightningBuildingFloor2Scene(self.fonts, self.font_cache, self.saved_data)

            # handle electric charge input
            if self.dialogue_system.current_stage == "free_play":
                self.door_charge.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)

        return self

    def update(self):
        super().update()

        # update electric charge
        self.door_charge.update(self.party.rect)

    def draw_child(self, screen):
        mouse_pos = pygame.mouse.get_pos()

        # draw switches for puzzle
        for switch in self.switches:
            if switch["power"]:
                switch_color = (0, 255, 0)
            else:
                switch_color = (255, 0, 0)
            pygame.draw.circle(screen, switch_color, switch["position"], 5)
            if not self.experiment_successful:
                draw_hover_box(screen, self.fonts, self.text_cache, pygame.Rect(switch["position"][0] - 5, switch["position"][1] - 5, 10, 10), "Switch")

        # draw tubes for puzzle
        for tube in self.tubes:
            if tube["rect"].collidepoint(mouse_pos) and not self.experiment_successful:
                tube_color = (0, 255, 255)
            else:
                tube_color = (255, 255, 255)
            if tube["type"] == "line":
                if tube["orientation"] == 0:
                    pygame.draw.rect(screen, tube_color, tube["rect"])
                    pygame.draw.rect(screen, tube_color, (tube["rect"].x - 10, tube["rect"].y, tube["rect"].width, tube["rect"].height))
                    pygame.draw.rect(screen, tube_color, (tube["rect"].x + 10, tube["rect"].y, tube["rect"].width, tube["rect"].height))
                elif tube["orientation"] == 1:
                    pygame.draw.rect(screen, tube_color, tube["rect"])
                    pygame.draw.rect(screen, tube_color, (tube["rect"].x, tube["rect"].y - 10, tube["rect"].width, tube["rect"].height))
                    pygame.draw.rect(screen, tube_color, (tube["rect"].x, tube["rect"].y + 10, tube["rect"].width, tube["rect"].height))
            elif tube["type"] == "corner":
                if tube["orientation"] == 0:
                    pygame.draw.rect(screen, tube_color, tube["rect"])
                    pygame.draw.rect(screen, tube_color, (tube["rect"].x, tube["rect"].y - 10, tube["rect"].width, tube["rect"].height))
                    pygame.draw.rect(screen, tube_color, (tube["rect"].x + 10, tube["rect"].y, tube["rect"].width, tube["rect"].height))
                elif tube["orientation"] == 1:
                    pygame.draw.rect(screen, tube_color, tube["rect"])
                    pygame.draw.rect(screen, tube_color, (tube["rect"].x + 10, tube["rect"].y, tube["rect"].width, tube["rect"].height))
                    pygame.draw.rect(screen, tube_color, (tube["rect"].x, tube["rect"].y + 10, tube["rect"].width, tube["rect"].height))
                elif tube["orientation"] == 2:
                    pygame.draw.rect(screen, tube_color, tube["rect"])
                    pygame.draw.rect(screen, tube_color, (tube["rect"].x, tube["rect"].y + 10, tube["rect"].width, tube["rect"].height))
                    pygame.draw.rect(screen, tube_color, (tube["rect"].x - 10, tube["rect"].y, tube["rect"].width, tube["rect"].height))
                elif tube["orientation"] == 3:
                    pygame.draw.rect(screen, tube_color, tube["rect"])
                    pygame.draw.rect(screen, tube_color, (tube["rect"].x - 10, tube["rect"].y, tube["rect"].width, tube["rect"].height))
                    pygame.draw.rect(screen, tube_color, (tube["rect"].x, tube["rect"].y - 10, tube["rect"].width, tube["rect"].height))

        # draw path of electricity for the tubes when successful experiment
        if self.experiment_successful:
            pygame.draw.line(screen, (0, 255, 255), (615, 233), (615, 333), 3)
            pygame.draw.line(screen, (0, 255, 255), (615, 333), (715, 333), 3)
            pygame.draw.line(screen, (0, 255, 255), (715, 333), (715, 233), 3)
            pygame.draw.line(screen, (0, 255, 255), (715, 233), (815, 233), 3)
            pygame.draw.line(screen, (0, 255, 255), (815, 233), (815, 133), 3)
            pygame.draw.line(screen, (0, 255, 255), (815, 133), (915, 133), 3)
            pygame.draw.line(screen, (0, 255, 255), (915, 133), (915, 233), 3)

        # draw power button
        if self.power_on_rect.collidepoint(mouse_pos) and not self.experiment_successful:
            rect_color = (0, 255, 255)
        else:
            rect_color = (255, 255, 255)
        pygame.draw.rect(screen, rect_color, self.power_on_rect)
        if not self.experiment_successful:
            draw_hover_box(screen, self.fonts, self.text_cache, self.power_on_rect, "Power On")

        # draw sciengineer
        screen.blit(self.sciengineer_image, (1040, 250))

        # draw electric bot
        if not self.experiment_successful or self.dialogue_system.current_stage == "success":
            screen.blit(self.e_bot_image, self.e_bot_rect)

        # draw game elements
        self.door_charge.draw(screen, self.fonts, self.text_cache)
        if self.door_charge.charged:
            self.exit_place.draw(screen, self.fonts, self.text_cache)
        self.dialogue_system.draw(screen, self.fonts, self.font_cache, self.text_cache, self.all_bots)

class LightningBuildingFloor2Scene(AdventureScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # scene images
        self.background_image = pygame.transform.scale_by(pygame.image.load("assets/story/lightning_building_floor_2/background.png").convert_alpha(), 2)

        # scene additional walls
        self.all_walls.extend([
            
            # room walls
            (0, 20, 1200, 20),      # top wall
            (1180, 0, 1180, 730),   # right wall
            (0, 710, 1200, 710),    # bottom wall
            (20, 0, 20, 730),       # left wall

            # checkpoint runes area
            (715, 515, 805, 515),   # top side
            (805, 515, 805, 600),   # right side
            (805, 600, 715, 600),   # bottom side
            (715, 600, 715, 515),   # left side

            # door charge 1 area
            (230, 571, 330, 571),   # top side
            (330, 571, 330, 601),   # right side
            (330, 601, 230, 601),   # bottom side
            (230, 601, 230, 571),   # left side

            # door charge 2 area
            (432, 543, 532, 543),   # top side
            (532, 543, 532, 573),   # right side
            (532, 573, 432, 573),   # bottom side
            (432, 573, 432, 543),   # left side

            # door charge 3 area
            (862, 123, 962, 123),   # top side
            (962, 123, 962, 153),   # right side
            (962, 153, 862, 153),   # bottom side
            (862, 153, 862, 123)    # left side
        ])

        # create dialogue system for the scene
        self.dialogue_system = DialogueSystem({
            "first_line": {
                "lines": [
                    ("Oh no...", "Electric Bot"),
                    ("The lightning broke the windows!", "Electric Bot"),
                    ("That means the magic on the windows is weak?", "Healer Bot"),
                    ("I would assume so.", "Electric Bot"),
                    ("That means the aliens will soon find a way in.", "Electric Bot")
                ],
                "draw_box": pygame.Rect(515, 50, 250, 60),
                "next_stage": "free_play"
            },
            "entered": {
                "lines": [
                    ("They found the way.", "Gun Bot")
                ],
                "draw_box": pygame.Rect(620, 120, 200, 60),
                "input_text": "Fight",
                "next_stage": "free_play",
                "action": "fight"
            }
        })

        # create surprise system for the scene
        self.surprise_system = SurpriseSystem({
            "batch_1": {
                "trigger_rect": pygame.Rect(0, 0, 600, 730),
                "fight_rect": pygame.Rect(650, 130, 50, 30),
                "goon_types": [
                    {
                        "goon": TankyGoon(700, 100, False, None),
                        "mini_image_pos": (450, 100)
                    },
                    {
                        "goon": BounceGoon(700, 300, False, None),
                        "mini_image_pos": (420, 60)
                    },
                    {
                        "goon": SpitefulGoon(900, 400, False, None),
                        "mini_image_pos": (500, 80)
                    },
                    {
                        "goon": HealingGoon(900, 200, False, None),
                        "mini_image_pos": (490, 30)
                    }
                ]
            }
        })

        # create game elements
        self.party = Party((1060, 450))
        self.checkpoint_runes = CheckpointRunes(pygame.Rect(715, 515, 90, 85))
        self.door_charge_1 = ElectricCharge(pygame.Rect(230, 571, 100, 30), None, None)
        self.door_charge_2 = ElectricCharge(pygame.Rect(432, 543, 100, 30), pygame.Rect(0, 65, 20, 123),
            pygame.image.load("assets/story/lightning_building_floor_2/door.png").convert_alpha())
        self.door_charge_3 = ElectricCharge(pygame.Rect(863, 123, 100, 30), None, None)
        self.exit_place = ExitPlace("Upstairs", pygame.Rect(0, 65, 20, 123))

        # restore saved data if player respawned
        if self.saved_data["story_mode"]["checkpoint"]["scene"] == LightningBuildingFloor2Scene:
            self.party.rect.topleft = self.saved_data["story_mode"]["checkpoint"]["scene_data"]["party_position"]
            self.door_charge_1.current_charge = self.saved_data["story_mode"]["checkpoint"]["scene_data"]["door_charge_1_current_charge"]
            self.door_charge_1.charged = self.saved_data["story_mode"]["checkpoint"]["scene_data"]["door_charge_1_charged"]
            self.door_charge_2.current_charge = self.saved_data["story_mode"]["checkpoint"]["scene_data"]["door_charge_2_current_charge"]
            self.door_charge_2.charged = self.saved_data["story_mode"]["checkpoint"]["scene_data"]["door_charge_2_charged"]
            self.door_charge_3.current_charge = self.saved_data["story_mode"]["checkpoint"]["scene_data"]["door_charge_3_current_charge"]
            self.door_charge_3.charged = self.saved_data["story_mode"]["checkpoint"]["scene_data"]["door_charge_3_charged"]
            self.surprise_system.surprise_goons["batch_1"]["entered"] = self.saved_data["story_mode"]["checkpoint"]["scene_data"]["goons_entered"]
            self.surprise_system.surprise_goons["batch_1"]["defeated"] = self.saved_data["story_mode"]["checkpoint"]["scene_data"]["goons_defeated"]
            self.party.moving = True
            self.party_menu.openable = True
            self.dialogue_system.current_stage = "free_play"
            self.checkpoint_runes.activated = True
            self.checkpoint_runes.save_completed = True

            # check if the bots are stuck in a wall and move them left a bit
            for wall in self.all_walls:
                if self.party.rect.clipline(wall):
                    self.party.rect.x -= 50
                    break

            # check if the bots are still stuck in a wall and reset their position
            for wall in self.all_walls:
                if self.party.rect.clipline(wall):
                    self.party.rect.topleft = self.party.starting_position

                    # text animation to let the player know the bots were stuck
                    text = "Stuck! Resetting position!"
                    text_width = self.fonts[30].size(text)[0]
                    text_height = self.fonts[30].size(text)[1]
                    text_x = max(5, min(1195 - text_width, self.party.rect.centerx - text_width // 2))
                    text_y = self.party.rect.centery - text_height // 2
                    self.active_effects.append(FloatingText((255, 150, 150), text_x, text_y, text))
                    break

    def handle_child_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:

                # handle dialogue system input
                self.party.moving, self.party_menu.openable = self.dialogue_system.handle_input(event, self.party.moving, self.party_menu.openable)
                if self.dialogue_system.action == "fight":
                    self.dialogue_system.action = None
                    self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                    return SurpriseBattleScene(self.fonts, self.font_cache, self.saved_data)

                # handle other inputs when in free play stage
                if self.dialogue_system.current_stage == "free_play":

                    # handle checkpoint runes input
                    self.party.moving, self.party_menu.openable = self.checkpoint_runes.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected, self.party.moving, self.party_menu.openable)
                    
                    # handle exit place input
                    if not self.checkpoint_runes.open and self.door_charge_2.charged:
                        exit = self.exit_place.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)

                        # exit the scene
                        if exit:
                            self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                            return LightningBuildingFloor3Scene(self.fonts, self.font_cache, self.saved_data)

            # handle electric charge input
            if self.dialogue_system.current_stage == "free_play" and not self.checkpoint_runes.open:
                self.door_charge_1.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)
                self.door_charge_2.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)
                self.door_charge_3.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)

        return self

    def update(self):
        super().update()

        # check if time for goons to enter
        self.party.moving, self.party_menu.openable = self.surprise_system.update(self.party.rect, self.party.moving, self.party_menu.openable)
        if self.surprise_system.active_batch:
            self.dialogue_system.current_stage = "entered"

        # update checkpoint runes
        self.party.moving, self.party_menu.openable = self.checkpoint_runes.update(self.active_effects, self.party.moving, self.party_menu.openable)

        # save current game state when checkpoint is activated
        if self.checkpoint_runes.activated and not self.checkpoint_runes.save_completed:
            self.checkpoint_runes.save_completed = True

            # save current scene and scene data
            self.saved_data["story_mode"]["checkpoint"]["scene"] = LightningBuildingFloor2Scene
            self.saved_data["story_mode"]["checkpoint"]["scene_data"] = {
                "party_position": self.party.rect.topleft,
                "door_charge_1_current_charge": self.door_charge_1.current_charge,
                "door_charge_1_charged": self.door_charge_1.charged,
                "door_charge_2_current_charge": self.door_charge_2.current_charge,
                "door_charge_2_charged": self.door_charge_2.charged,
                "door_charge_3_current_charge": self.door_charge_3.current_charge,
                "door_charge_3_charged": self.door_charge_3.charged,
                "goons_entered": self.surprise_system.surprise_goons["batch_1"]["entered"],
                "goons_defeated": self.surprise_system.surprise_goons["batch_1"]["defeated"]
            }

            # save player bots data and gears amount
            for bot in self.player_bots:
                bot.save_data(self.saved_data)
            self.saved_data["story_mode"]["checkpoint"]["gears"] = self.gears

        # update electric charges
        self.door_charge_1.update(self.party.rect)
        self.door_charge_2.update(self.party.rect)
        self.door_charge_3.update(self.party.rect)

        # allow only one charge at a time
        if self.door_charge_1.charging:
            self.door_charge_2.current_charge = 0
            self.door_charge_3.current_charge = 0
            self.door_charge_2.charged = False
            self.door_charge_3.charged = False
        if self.door_charge_2.charging:
            self.door_charge_1.current_charge = 0
            self.door_charge_3.current_charge = 0
            self.door_charge_1.charged = False
            self.door_charge_3.charged = False
        if self.door_charge_3.charging:
            self.door_charge_1.current_charge = 0
            self.door_charge_2.current_charge = 0
            self.door_charge_1.charged = False
            self.door_charge_2.charged = False

    def draw_child(self, screen):
        # draw game elements
        self.surprise_system.draw(screen, self.fonts, self.text_cache)
        self.door_charge_1.draw(screen, self.fonts, self.text_cache)
        self.door_charge_2.draw(screen, self.fonts, self.text_cache)
        self.door_charge_3.draw(screen, self.fonts, self.text_cache)
        if self.door_charge_2.charged:
            self.exit_place.draw(screen, self.fonts, self.text_cache)
        self.checkpoint_runes.draw(screen, self.fonts, self.text_cache)
        self.dialogue_system.draw(screen, self.fonts, self.font_cache, self.text_cache, self.all_bots)

class LightningBuildingFloor3Scene(AdventureScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # scene images
        self.background_image = pygame.transform.scale_by(pygame.image.load("assets/story/lightning_building_floor_3/background.png").convert_alpha(), 2)

        # scene additional walls
        self.all_walls.extend([

            # room walls
            (0, 20, 1200, 20),      # top wall
            (1180, 0, 1180, 730),   # right wall
            (0, 710, 1200, 710),    # bottom wall
            (20, 0, 20, 730),       # left wall

            # middle wall
            (390, 340, 1200, 340),  # top side
            (390, 340, 390, 360),   # left side
            (390, 360, 1200, 360),  # bottom side

            # closet sides
            (400, 340, 400, 240),   # left side
            (400, 240, 570, 240),   # top side
            (570, 240, 570, 340),   # right side

            # computer sides
            (575, 700, 575, 650),   # left side
            (575, 650, 675, 650),   # top side
            (675, 650, 675, 700),   # right side

            # note 1 sides
            (1080, 320, 1080, 300), # left side
            (1080, 300, 1100, 300), # top side
            (1100, 300, 1100, 320), # right side

            # note 2 sides
            (100, 690, 100, 670),   # left side
            (100, 670, 120, 670),   # top side
            (120, 670, 120, 690)    # right side 
        ])

        # create surprise system for the scene
        self.surprise_system = SurpriseSystem({
            "batch_1": {
                "trigger_rect": pygame.Rect(0, 0, 400, 730),
                "fight_rect": pygame.Rect(160, 170, 50, 30),
                "goon_types": [
                    {
                        "goon": PowerfulGoon(700, 150, False, None),
                        "mini_image_pos": (140, 200)
                    },
                    {
                        "goon": PercentageGoon(700, 350, False, None),
                        "mini_image_pos": (110, 250)
                    },
                    {
                        "goon": BlockGoon(900, 400, False, None),
                        "mini_image_pos": (60, 260)
                    },
                    {
                        "goon": HealtonGoon(900, 200, False, None),
                        "mini_image_pos": (80, 210)
                    }
                ]
            },
            "batch_2": {
                "trigger_rect": pygame.Rect(750, 350, 450, 380),
                "fight_rect": pygame.Rect(820, 570, 50, 30),
                "goon_types": [
                    {
                        "goon": FireGoon(700, 200, False, None),
                        "mini_image_pos": (830, 600)
                    },
                    {
                        "goon": IceGoon(700, 350, False, None),
                        "mini_image_pos": (890, 600)
                    },
                    {
                        "goon": HybridGoon(900, 150, False, None),
                        "mini_image_pos": (860, 650)
                    },
                    {
                        "goon": MissGoon(900, 300, False, None),
                        "mini_image_pos": (920, 640)
                    }
                ]
            }
        })
        self.surprise_system.surprise_goons["batch_1"]["goon_types"][3]["goon"].max_heal = 3

        # create game elements and allow the player to move upon entering the scene
        self.party = Party((1050, 100))
        self.party.moving = True
        self.party_menu.openable = True

        # create closet elements
        self.closet_1 = ToggleObject("Closet", pygame.Rect(400, 240, 50, 100),
            pygame.mixer.Sound("assets/story/lightning_building_floor_3/closet_sound.ogg"),
            pygame.image.load("assets/story/lightning_building_floor_3/closet.png").convert_alpha(),
            pygame.image.load("assets/story/lightning_building_floor_3/closet_empty.png").convert_alpha())
        self.closet_2 = ToggleObject("Closet", pygame.Rect(460, 240, 50, 100),
            pygame.mixer.Sound("assets/story/lightning_building_floor_3/closet_sound.ogg"),
            pygame.image.load("assets/story/lightning_building_floor_3/closet.png").convert_alpha(),
            pygame.image.load("assets/story/lightning_building_floor_3/closet_empty.png").convert_alpha())
        self.closet_3 = ToggleObject("Closet", pygame.Rect(520, 240, 50, 100),
            pygame.mixer.Sound("assets/story/lightning_building_floor_3/closet_sound.ogg"),
            pygame.image.load("assets/story/lightning_building_floor_3/closet.png").convert_alpha(),
            pygame.image.load("assets/story/lightning_building_floor_3/closet_empty.png").convert_alpha())
        self.closet_gears = GearsObject("Collect Gears", pygame.Rect(460, 240, 50, 100), 5,
            pygame.image.load("assets/story/lightning_building_floor_3/closet_gears.png").convert_alpha(), None)

        # create door elements
        self.note_1 = ReadObject("Note", pygame.Rect(1080, 300, 20, 20), "6 7",
            pygame.image.load("assets/story/lightning_building_floor_3/note.png").convert_alpha())
        self.note_2 = ReadObject("Note", pygame.Rect(100,670, 20, 20), "7 1",
            pygame.image.load("assets/story/lightning_building_floor_3/note.png").convert_alpha())
        self.computer = ReadObject("Computer", pygame.Rect(575, 650, 100, 50),
            ["To: Tom",
             "From: Jack",
             "Since your stupid mind can't remember the code to the door, I've hid it in the room for you."],
            pygame.image.load("assets/story/lightning_building_floor_3/computer.png").convert_alpha())
        self.door_password = PasswordObject(pygame.Rect(1180, 475, 20, 123), "671",
            pygame.image.load("assets/story/lightning_building_floor_3/door.png").convert_alpha())
        self.exit_place = ExitPlace("Upstairs", pygame.Rect(1180, 478, 20, 126))

    def handle_child_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:

                # handle surprise battle input
                fight = self.surprise_system.handle_input(event)
                if fight:
                    self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                    return SurpriseBattleScene(self.fonts, self.font_cache, self.saved_data)

                # handle other inputs when a surprise batch is not active
                if not self.surprise_system.active_batch:

                    # handle door password input
                    if not self.note_1.open and not self.note_2.open and not self.computer.open:
                        self.party.moving, self.party_menu.openable = self.door_password.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.moving, self.party_menu.openable)

                    # handle other inputs when password is not open
                    if not self.door_password.open:

                        # handle readable objects input
                        if not self.note_2.open and not self.computer.open:
                            self.party.moving, self.party_menu.openable = self.note_1.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.moving, self.party_menu.openable)
                        if not self.note_1.open and not self.computer.open:
                            self.party.moving, self.party_menu.openable = self.note_2.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.moving, self.party_menu.openable)
                        if not self.note_1.open and not self.note_2.open:
                            self.party.moving, self.party_menu.openable = self.computer.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.moving, self.party_menu.openable)

                        # handle other inputs when readable objects are not open
                        if not self.note_1.open and not self.note_2.open and not self.computer.open:

                            # handle closet input
                            self.closet_1.handle_input(event, self.fonts, self.active_effects, self.party.rect)
                            self.closet_3.handle_input(event, self.fonts, self.active_effects, self.party.rect)
                            if not self.closet_2.open or self.closet_gears.collected:
                                self.closet_2.handle_input(event, self.fonts, self.active_effects, self.party.rect)
                            if self.closet_2.clicked:
                                self.closet_2.clicked = False
                                return self
                            if self.closet_2.open:
                                self.gears = self.closet_gears.handle_input(event, self.fonts, self.gears, self.active_effects, self.party.rect)

                            # handle exit place input
                            if self.door_password.unlocked:
                                exit = self.exit_place.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)
                                if exit:
                                    self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                                    return LightningBuildingFloor4Scene(self.fonts, self.font_cache, self.saved_data)

        return self

    def update(self):
        super().update()

        # update surprise goons
        self.party.moving, self.party_menu.openable = self.surprise_system.update(self.party.rect, self.party.moving, self.party_menu.openable)

    def draw_child(self, screen):
        # draw surprise goons elements
        self.surprise_system.draw(screen, self.fonts, self.text_cache)

        # draw closet elements
        self.closet_3.draw(screen, self.fonts, self.text_cache)
        self.closet_2.draw(screen, self.fonts, self.text_cache)
        self.closet_1.draw(screen, self.fonts, self.text_cache)
        if self.closet_2.open:
            self.closet_gears.draw(screen, self.fonts, self.text_cache)

        # draw door elements
        self.note_1.draw(screen, self.fonts, self.text_cache)
        self.note_2.draw(screen, self.fonts, self.text_cache)
        self.computer.draw(screen, self.fonts, self.text_cache)
        self.door_password.draw(screen, self.fonts, self.text_cache)
        if self.door_password.open:
            draw_hover_box(screen, self.fonts, self.text_cache, pygame.Rect(450, 250, 300, 210), "Scroll up and down to enter the code")
        if self.door_password.unlocked:
            self.exit_place.draw(screen, self.fonts, self.text_cache)

class LightningBuildingFloor4Scene(AdventureScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # scene images
        self.background_image = pygame.transform.scale_by(pygame.image.load("assets/story/lightning_building_floor_4/background.png").convert_alpha(), 2)
        self.sunlight_image = pygame.image.load("assets/story/lightning_building_floor_4/sunlight.png").convert_alpha()

        # scene additional walls
        self.all_walls.extend([

            # room walls
            (0, 20, 1200, 20),      # top wall
            (1180, 0, 1180, 730),   # right wall
            (0, 710, 1200, 710),    # bottom wall
            (20, 0, 20, 730),       # left wall

            # wood sides
            (100, 130, 150, 130),   # top side
            (150, 130, 150, 180),   # right side
            (150, 180, 100, 180),   # bottom side
            (100, 180, 100, 130)    # left side
        ])

        # store wood sides
        self.wood_sides = [
            (100, 130, 150, 130),   # top side
            (150, 130, 150, 180),   # right side
            (150, 180, 100, 180),   # bottom side
            (100, 180, 100, 130)    # left side
        ]

        # create surprise system for the scene
        self.surprise_system = SurpriseSystem({
            "boss": {
                "trigger_rect": pygame.Rect(500, 0, 700, 730),
                "fight_rect": pygame.Rect(550, 200, 50, 30),
                "goon_types": [
                    {
                        "goon": SplitGoon(800, 300, False, None),
                        "mini_image_pos": (550, 150)
                    }
                ]
            }
        })

        # create game elements
        self.party = Party((50, 480))
        self.party.moving = True
        self.party_menu.openable = True
        self.window = ToggleObject("Window", pygame.Rect(0, 100, 20, 100),
            pygame.mixer.Sound("assets/story/lightning_building_floor_4/window_sound.ogg"),
            pygame.image.load("assets/story/lightning_building_floor_4/window_closed.png").convert_alpha(),
            pygame.image.load("assets/story/lightning_building_floor_4/window_open.png").convert_alpha())
        self.wood = BurnObject("Wood", pygame.Rect(100, 130, 50, 50),
            pygame.image.load("assets/story/lightning_building_floor_4/wood.png").convert_alpha())
        self.wood_gears = GearsObject("Collect Gears", pygame.Rect(100, 130, 50, 50), 5,
            pygame.image.load("assets/story/lightning_building_floor_4/wood_gears.png").convert_alpha(), None)
        self.exit_place = ExitPlace("Upstairs", pygame.Rect(1180, 85, 20, 120))

    def handle_child_input(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:

                # handle surprise battle input
                fight = self.surprise_system.handle_input(event)
                if fight:
                    self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                    return SurpriseBattleScene(self.fonts, self.font_cache, self.saved_data)

                # handle other inputs when a surprise batch is not active
                if not self.surprise_system.active_batch:

                    # handle window input
                    self.window.handle_input(event, self.fonts, self.active_effects, self.party.rect)
                    if self.wood.burned:
                        self.gears = self.wood_gears.handle_input(event, self.fonts, self.gears, self.active_effects, self.party.rect)
                        if self.wood_gears.collected:
                            for side in self.wood_sides:
                                if side in self.all_walls:
                                    self.all_walls.remove(side)

                    # handle exit place input
                    exit = self.exit_place.handle_input(event, self.fonts, self.active_effects, self.party.rect, self.party.selected)
                    if exit:
                        self.saved_data["story_mode"]["current_scene"]["gears"] = self.gears
                        return BlankScene(self.fonts, self.font_cache, self.saved_data)

        return self

    def update(self):
        super().update()
        
        # update game elements
        self.party.moving, self.party_menu.openable = self.surprise_system.update(self.party.rect, self.party.moving, self.party_menu.openable)
        self.wood.burning = self.window.open
        self.wood.update()

    def draw_child(self, screen):
        # draw game elements
        self.surprise_system.draw(screen, self.fonts, self.text_cache)
        self.window.draw(screen, self.fonts, self.text_cache)
        if self.window.open:
            screen.blit(self.sunlight_image, (20, 100))
        self.wood.draw(screen, self.fonts, self.text_cache)
        if self.wood.burned:
            self.wood_gears.draw(screen, self.fonts, self.text_cache)
        self.exit_place.draw(screen, self.fonts, self.text_cache)

# ------------------------------
# TEMP SCENES
# ------------------------------

class BlankScene():
    def __init__(self, fonts, font_cache, saved_data):
        # scene texts
        self.fonts = fonts
        self.font_cache = font_cache
        self.text_cache = {}

        # saved game data
        self.saved_data = saved_data
        self.saved_data["story_mode"]["current_scene"]["scene"] = self

        # scene music and sound effects
        self.music_path = "assets/main_menu/main_menu_music.ogg"
        self.saved_data["story_mode"]["current_scene"]["music_path"] = self.music_path
        pygame.mixer.music.load(self.music_path)
        pygame.mixer.music.play(-1)
        self.select_button_sound = pygame.mixer.Sound("assets/main_menu/select_button_sound.ogg")

        # scene buttons
        self.return_button_rect = pygame.Rect(200, 200, 250, 50)

    def handle_input(self, events):
        for event in events:

            # return to main menu
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.return_button_rect.collidepoint(event.pos):
                self.select_button_sound.play()
                return MainMenuScene(self.fonts, self.font_cache, self.saved_data)
            
        return self

    def update(self):
        pass

    def draw(self, screen):
        screen.fill((0, 0, 0))

        # draw more text
        more_text = render_text(self.fonts, self.text_cache, 28, "More Coming Soon...", (255, 255, 255))
        more_text_rect = more_text.get_rect(center=(250, 150))
        screen.blit(more_text, more_text_rect)

        # draw return button
        mouse_pos = pygame.mouse.get_pos()
        if self.return_button_rect.collidepoint(mouse_pos):
            button_color = (150, 150, 255)
        else:
            button_color = (100, 100, 255)
        pygame.draw.rect(screen, button_color, self.return_button_rect, 0, 10)
        pygame.draw.rect(screen, (200, 200, 255), self.return_button_rect, 3, 10)

        # draw return button text
        return_text = render_text(self.fonts, self.text_cache, 28, "Return to Main Menu", (255, 255, 255))
        return_text_rect = return_text.get_rect(center=self.return_button_rect.center)
        screen.blit(return_text, return_text_rect)

class TestBattleScene(StoryBattleScene):
    def __init__(self, fonts, font_cache, saved_data):
        super().__init__(fonts, font_cache, saved_data)

        # create player bots
        self.gun_bot = GunBot(250, 150)
        self.healer_bot = HealerBot(250, 325)
        self.electric_bot = ElectricBot(250, 500)

        # create enemy goons
        self.goon1 = DummyGoon(700, 100, False, None)
        self.goon2 = DummyGoon(700, 300, False, None)
        self.goon3 = DummyGoon(700, 500, False, None)

        # list of characters
        self.player_bots = [self.gun_bot, self.healer_bot, self.electric_bot]
        self.enemy_goons = [self.goon1, self.goon2, self.goon3]

        # load character images
        for bot in self.player_bots:
            bot.load_images()
        for goon in self.enemy_goons:
            goon.load_images()

    def update(self):
        super().update()

        # stay in the testing scene
        self.battle_over = False
