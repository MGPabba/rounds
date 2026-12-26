# adventure.py

# import libraries
import pygame
import math
import random

# import game modules
from .effects import FloatingText
from .helper import dynamic_text, render_text, wrap_text

# ------------------------------
# HELPER FUNCTIONS
# ------------------------------

def check_interaction(event, fonts, active_effects, party_rect, party_selected, party_needed, self_rect, text1, text2, error_sound):
    # check if the bots are close enough
    distance = math.hypot(party_rect.centerx - self_rect.centerx, party_rect.centery - self_rect.centery)
    if distance > 150:
        text = "Too Far"
        text_width = fonts[30].size(text)[0]
        text_x = max(5, min(1195 - text_width, event.pos[0] - text_width // 2))
        active_effects.append(FloatingText((150, 150, 150), text_x, self_rect.bottom, text))
        error_sound.play()
        return False

    # check if the correct bot is selected
    elif party_needed and party_selected != party_needed:
        text_width1 = fonts[30].size(text1)[0]
        text_width2 = fonts[30].size(text2)[0]
        text_x1 = max(5, min(1195 - text_width1, event.pos[0] - text_width1 // 2))
        text_x2 = max(5, min(1195 - text_width2, event.pos[0] - text_width2 // 2))
        active_effects.append(FloatingText((150, 150, 150), text_x1, self_rect.bottom, text1))
        active_effects.append(FloatingText((150, 150, 150), text_x2, self_rect.bottom + 20, text2))
        error_sound.play()
        return False

    return True

def draw_hover_box(screen, fonts, text_cache, rect, text):
    mouse_pos = pygame.mouse.get_pos()
    if rect.collidepoint(mouse_pos):
    
        # draw hover box
        text_width = fonts[15].size(text)[0]
        hover_rect = pygame.Rect(0, 0, text_width + 10, 14)
        hover_rect.left = min(1200 - hover_rect.width, mouse_pos[0])
        hover_rect.bottom = max(hover_rect.height, mouse_pos[1])
        pygame.draw.rect(screen, (0, 0, 0), hover_rect)
        pygame.draw.rect(screen, (255, 255, 255), hover_rect, 1)

        # draw hover text
        hover_text = render_text(fonts, text_cache, 15, text, (255, 255, 255))
        hover_text_rect = hover_text.get_rect(center=hover_rect.center)
        screen.blit(hover_text, hover_text_rect)

# ------------------------------
# PARTY CLASSES
# ------------------------------

class Party:
    def __init__(self, starting_position):
        # party info
        self.starting_position = starting_position
        self.rect = pygame.Rect(starting_position[0], starting_position[1], 100, 50)

        # party state
        self.selected = "All Bots"
        self.moving = False

    def update(self, all_walls):
        # calculate movement towards mouse position
        mouse_pos = pygame.mouse.get_pos()
        dx = mouse_pos[0] - self.rect.centerx
        dy = mouse_pos[1] - self.rect.centery
        distance = math.hypot(dx, dy)
        speed = min(5, distance)

        # move the bots towards the mouse position when moving is enabled
        if self.moving and distance > 0:
            move_x = round(dx / distance * speed)
            move_y = round(dy / distance * speed)
            
            # check for wall collisions and adjust position accordingly for x
            self.rect.x += move_x
            for wall in all_walls:
                if self.rect.clipline(wall):
                    self.rect.x -= move_x
                    break

            # check for wall collisions and adjust position accordingly for y
            self.rect.y += move_y
            for wall in all_walls:
                if self.rect.clipline(wall):
                    self.rect.y -= move_y
                    break
    
    def draw(self, screen, all_bots):
        # draw all bots if it is selected
        if self.selected == "All Bots":
            bot_image_1 = all_bots["Gun Bot"]["image"]
            bot_image_2 = all_bots["Healer Bot"]["image"]

            # include Electric Bot if it is unlocked
            if all_bots["Electric Bot"]["unlocked"]:
                bot_image_3 = all_bots["Electric Bot"]["image"]
                bot_image_rect_1 = bot_image_1.get_rect(center=(self.rect.centerx - 30, self.rect.centery))
                bot_image_rect_2 = bot_image_2.get_rect(center=(self.rect.centerx, self.rect.centery))
                bot_image_rect_3 = bot_image_3.get_rect(center=(self.rect.centerx + 30, self.rect.centery))
                screen.blit(bot_image_1, bot_image_rect_1)
                screen.blit(bot_image_2, bot_image_rect_2)
                screen.blit(bot_image_3, bot_image_rect_3)

            # draw only starter bots
            else:
                bot_image_rect_1 = bot_image_1.get_rect(center=(self.rect.centerx - 25, self.rect.centery))
                bot_image_rect_2 = bot_image_2.get_rect(center=(self.rect.centerx + 25, self.rect.centery))
                screen.blit(bot_image_1, bot_image_rect_1)
                screen.blit(bot_image_2, bot_image_rect_2)

        # draw individual bot based on the selected bot
        else:
            bot_image = all_bots[self.selected]["image"]
            bot_image_rect = bot_image.get_rect(center=self.rect.center)
            screen.blit(bot_image, bot_image_rect)

class PartyMenu:
    def __init__(self):
        # party menu state
        self.open = False
        self.openable = False
        self.clicked = False

        # all bots menu rectangle
        self.all_bots_menu_rect = pygame.Rect(330, 200, 120, 150)

        # sound effects
        self.click_party_menu_sound = pygame.mixer.Sound("assets/story/adventure/click_party_menu_sound.ogg")
        self.right_click_sound = pygame.mixer.Sound("assets/characters/right_click_sound.ogg")

    def handle_input(self, event, fonts, player_bots, all_walls, active_effects, starting_position, party_rect, party_selected, party_moving):
        if event.button == 1:

            # handle party menu selection
            if self.open:

                # handle selection of All Bots
                if self.all_bots_menu_rect.collidepoint(event.pos):
                    party_selected = "All Bots"
                    party_rect.width = 100
                    party_moving = True
                    self.open = False
                    self.clicked = True
                    self.click_party_menu_sound.play()

                    # check if the bots are stuck in a wall and move them left a bit
                    for wall in all_walls:
                        if party_rect.clipline(wall):
                            party_rect.x -= 50
                            break

                    # check if the bots are still stuck in a wall and reset their position
                    for wall in all_walls:
                        if party_rect.clipline(wall):
                            party_rect.topleft = starting_position

                            # text animation to let the player know the bots were stuck
                            text = "Stuck! Resetting position!"
                            text_width = fonts[30].size(text)[0]
                            text_height = fonts[30].size(text)[1]
                            text_x = max(5, min(1195 - text_width, party_rect.centerx - text_width // 2))
                            text_y = party_rect.centery - text_height // 2
                            active_effects.append(FloatingText((255, 150, 150), text_x, text_y, text))
                            break
                
                # handle selection of individual bots
                for i, bot in enumerate(player_bots):
                    bot_menu_rect = pygame.Rect(470 + i * 140, 200, 120, 150)
                    if bot_menu_rect.collidepoint(event.pos):
                        party_selected = bot.name
                        party_rect.width = 50
                        party_moving = True
                        self.open = False
                        self.clicked = True
                        self.click_party_menu_sound.play()
                        break

            # open party menu when clicked on the bots
            elif self.openable and party_rect.collidepoint(event.pos):
                party_moving = False
                self.open = True
                self.clicked = True
                self.click_party_menu_sound.play()

        # close party menu with right click
        elif event.button == 3 and self.open:
            self.right_click_sound.play()
            party_moving = True
            self.open = False

        return party_rect, party_selected, party_moving

    def draw(self, screen, font_cache, text_cache, player_bots):
        if self.open:
            mouse_pos = pygame.mouse.get_pos()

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
            menu_text = dynamic_text(font_cache, text_cache, "All Bots", 100, 30, (255, 255, 255))
            menu_text_rect = menu_text.get_rect(center=(self.all_bots_menu_rect.centerx, self.all_bots_menu_rect.y + 25))
            screen.blit(menu_text, menu_text_rect)

            # draw all bots images
            if len(player_bots) == 3:
                bot_image_rect_1 = player_bots[0].mini_image.get_rect(center=(self.all_bots_menu_rect.centerx - 30, self.all_bots_menu_rect.y + 85))
                bot_image_rect_2 = player_bots[1].mini_image.get_rect(center=(self.all_bots_menu_rect.centerx, self.all_bots_menu_rect.y + 85))
                bot_image_rect_3 = player_bots[2].mini_image.get_rect(center=(self.all_bots_menu_rect.centerx + 30, self.all_bots_menu_rect.y + 85))
                screen.blit(player_bots[0].mini_image, bot_image_rect_1)
                screen.blit(player_bots[1].mini_image, bot_image_rect_2)
                screen.blit(player_bots[2].mini_image, bot_image_rect_3)
            else:
                bot_image_rect_1 = player_bots[0].mini_image.get_rect(center=(self.all_bots_menu_rect.centerx - 20, self.all_bots_menu_rect.y + 85))
                bot_image_rect_2 = player_bots[1].mini_image.get_rect(center=(self.all_bots_menu_rect.centerx + 20, self.all_bots_menu_rect.y + 85))
                screen.blit(player_bots[0].mini_image, bot_image_rect_1)
                screen.blit(player_bots[1].mini_image, bot_image_rect_2)

            # draw individual bot menu boxes
            for i, bot in enumerate(player_bots):

                # draw bot menu box
                bot_menu_rect = pygame.Rect(470 + i * 140, 200, 120, 150)
                if bot_menu_rect.collidepoint(mouse_pos):
                    menu_color = bot.button_hover_color
                else:
                    menu_color = bot.button_color
                pygame.draw.rect(screen, menu_color, bot_menu_rect, 0, 10)
                pygame.draw.rect(screen, (5, 220, 255), bot_menu_rect, 3, 10)

                # draw bot menu text
                bot_text = dynamic_text(font_cache, text_cache, bot.name, 100, 30, (255, 255, 255))
                bot_text_rect = bot_text.get_rect(center=(bot_menu_rect.centerx, bot_menu_rect.y + 25))
                screen.blit(bot_text, bot_text_rect)

                # draw bot image
                if bot.name == "Electric Bot":
                    bot_image = bot.regular_image
                else:
                    bot_image = bot.idle_images[2]
                bot_image_rect = bot_image.get_rect(center=(bot_menu_rect.centerx, bot_menu_rect.y + 85))
                screen.blit(bot_image, bot_image_rect)

# ------------------------------
# GAME SYSTEMS
# ------------------------------

class DialogueSystem:
    def __init__(self, dialogue):
        # dialogue system info
        self.dialogue = dialogue

        # add input boxes based on the draw boxes for each stage
        for stage in self.dialogue.values():
            stage["input_box"] = pygame.Rect(stage["draw_box"].right + 10, stage["draw_box"].y, 100, 60)

        # dialogue system state
        self.current_stage = next(iter(self.dialogue))
        self.current_line = 0
        self.action = None

        # sound effects
        self.select_next_button_sound = pygame.mixer.Sound("assets/story/cutscene/select_next_button_sound.ogg")

    def handle_input(self, event, party_moving, party_menu_openable):
        # handle dialogue lines based on the current stage
        if event.button == 1 and self.current_stage != "free_play" and self.dialogue[self.current_stage]["input_box"].collidepoint(event.pos):
            self.select_next_button_sound.play()
            
            # advance to the next line
            self.current_line += 1

            # advance to next stage if the lines for this stage are done
            if self.current_line >= len(self.dialogue[self.current_stage]["lines"]):
                self.current_line = 0
                if "action" in self.dialogue[self.current_stage]:
                    self.action = self.dialogue[self.current_stage]["action"]
                self.current_stage = self.dialogue[self.current_stage]["next_stage"]
                if self.current_stage == "free_play":
                    party_moving = True
                    party_menu_openable = True
        
        return party_moving, party_menu_openable

    def draw(self, screen, fonts, font_cache, text_cache, all_bots):
        # draw dialogue system if in a dialogue stage
        if self.current_stage != "free_play":
            draw_box = self.dialogue[self.current_stage]["draw_box"]
            current_line = self.dialogue[self.current_stage]["lines"][self.current_line]

            # draw speaker if not a narrator
            if current_line[1]:

                # draw speaker box
                speaker_box = pygame.Rect(draw_box.x - draw_box.height - 10, draw_box.y, draw_box.height, draw_box.height)
                pygame.draw.rect(screen, (100, 100, 255), speaker_box)
                pygame.draw.rect(screen, (255, 255, 255), speaker_box, 3)

                # draw speaker image
                bot_image = all_bots[current_line[1]]["image"]
                bot_image_rect = bot_image.get_rect(center=speaker_box.center)
                screen.blit(bot_image, bot_image_rect)

            # draw dialogue box
            pygame.draw.rect(screen, (100, 100, 255), draw_box)
            pygame.draw.rect(screen, (255, 255, 255), draw_box, 3)

            # draw dialogue text
            dialogue_lines = wrap_text(current_line[0], fonts, draw_box.width - 20)
            for i, line in enumerate(dialogue_lines):
                dialogue_text = render_text(fonts, text_cache, 24, line, (255, 255, 255))
                screen.blit(dialogue_text, (draw_box.x + 10, draw_box.y + 10 + i * 25))
    
            # draw next button
            mouse_pos = pygame.mouse.get_pos()
            input_box = self.dialogue[self.current_stage]["input_box"]
            if input_box.collidepoint(mouse_pos):
                button_color = (150, 150, 255)
            else:
                button_color = (100, 100, 255)
            pygame.draw.rect(screen, button_color, input_box)
            pygame.draw.rect(screen, (255, 255, 255), input_box, 3)

            # draw next button text
            if "input_text" in self.dialogue[self.current_stage]:
                text = self.dialogue[self.current_stage]["input_text"]
            else:
                text = "Next"
            next_text = dynamic_text(font_cache, text_cache, text, 90, 50, (255, 255, 255))
            next_text_rect = next_text.get_rect(center=input_box.center)
            screen.blit(next_text, next_text_rect)

class PatrolSystem:
    def __init__(self, patrolling_goons):
        # patrolling goons info
        self.patrolling_goons = patrolling_goons

        # initialize patrolling goons state
        for goon in self.patrolling_goons:

            # load the goon images
            goon["goon"].load_images()

            # set initial state
            goon["destroyed"] = False
            goon["discovered"] = False
            goon["direction"] = 1

        # patrolling goons state
        self.discovered_goon = None

        # sound effects
        self.discovered_sound = pygame.mixer.Sound("assets/story/adventure/discovered_sound.ogg")

    def handle_input(self, event):
        # get ready to fight discovered goon
        if event.button == 1 and self.discovered_goon:
            box_x = max(0, min(1150, self.discovered_goon["rect"].centerx + 10))
            box_y = max(0, self.discovered_goon["rect"].centery - 50)
            fight_box = pygame.Rect(box_x, box_y, 50, 30)
            if fight_box.collidepoint(event.pos):
                return True

        return False

    def update(self, party_rect, party_moving, party_menu_open, party_menu_openable):
        for goon in self.patrolling_goons:
            if not goon["destroyed"] and not goon["discovered"]:

                # calculate movement towards the target position
                if goon["direction"] == 1:
                    target = goon["starting"]
                else:
                    target = goon["ending"]
                dx = target[0] - goon["rect"].centerx
                dy = target[1] - goon["rect"].centery
                distance = math.hypot(dx, dy)
                speed = min(goon["speed"], distance)

                # move goon towards the target position
                if distance > 0:
                    goon["rect"].x += round((dx) / distance * speed)
                    goon["rect"].y += round((dy) / distance * speed)
                else:
                    goon["direction"] *= -1

                # check if the bots are within patrol goon detection range
                distance = math.hypot(goon["rect"].centerx - party_rect.centerx, goon["rect"].centery - party_rect.centery)
                if distance < goon["range"]:
                    goon["discovered"] = True
                    self.discovered_goon = goon
                    party_moving = False
                    party_menu_open = False
                    party_menu_openable = False
                    self.discovered_sound.play()

        return party_moving, party_menu_open, party_menu_openable

    def draw(self, screen, fonts, text_cache):
        for goon in self.patrolling_goons:

            # draw the patrolling goon and its detection range
            if not goon["destroyed"]:
                red_circle = pygame.Surface((goon["range"] * 2, goon["range"] * 2), pygame.SRCALPHA)
                pygame.draw.circle(red_circle, (255, 0, 0, 50), (goon["range"], goon["range"]), goon["range"])
                screen.blit(red_circle, (goon["rect"].centerx - goon["range"], goon["rect"].centery - goon["range"]))
                screen.blit(goon["goon"].mini_image, goon["rect"])

        # draw an indicator when the player is discovered
        if self.discovered_goon:
            exclamation_text = render_text(fonts, text_cache, 24, "!!", (255, 0, 0))
            screen.blit(exclamation_text, (self.discovered_goon["rect"].centerx - 10, self.discovered_goon["rect"].centery - 30))

            # draw fight button
            mouse_pos = pygame.mouse.get_pos()
            box_x = max(0, min(1150, self.discovered_goon["rect"].centerx + 10))
            box_y = max(0, self.discovered_goon["rect"].centery - 50)
            fight_box = pygame.Rect(box_x, box_y, 50, 30)
            if fight_box.collidepoint(mouse_pos):
                button_color = (150, 150, 255)
            else:
                button_color = (100, 100, 255)
            pygame.draw.rect(screen, button_color, fight_box)
            pygame.draw.rect(screen, (255, 255, 255), fight_box, 1)

            # draw fight button text
            fight_text = render_text(fonts, text_cache, 22, "Fight", (255, 255, 255))
            fight_text_rect = fight_text.get_rect(center=fight_box.center)
            screen.blit(fight_text, fight_text_rect)

class SurpriseSystem:
    def __init__(self, surprise_goons):
        # surprise goons info
        self.surprise_goons = surprise_goons

        # initialize surprise goons state
        self.active_batch = None
        for batch in self.surprise_goons.values():

            # set initial state
            batch["entered"] = False
            batch["defeated"] = False

            # load the goon images
            for goon in batch["goon_types"]:
                goon["goon"].load_images()

        # sound effects
        self.discovered_sound = pygame.mixer.Sound("assets/story/adventure/discovered_sound.ogg")

    def handle_input(self, event):
        # get ready to fight surprise goons
        if event.button == 1 and self.active_batch and self.active_batch["entered"] and not self.active_batch["defeated"] and self.active_batch["fight_rect"].collidepoint(event.pos):
            return True

        return False

    def update(self, party_rect, party_moving, party_menu_openable):
        # check if the bots are within the goons trigger area
        for batch in self.surprise_goons.values():
            if not batch["entered"] and batch["trigger_rect"].colliderect(party_rect):
                self.active_batch = batch
                batch["entered"] = True
                party_moving = False
                party_menu_openable = False
                self.discovered_sound.play()

        return party_moving, party_menu_openable

    def draw(self, screen, fonts, text_cache):
        # draw goons if they have entered and not defeated
        if self.active_batch and self.active_batch["entered"] and not self.active_batch["defeated"]:
            mouse_pos = pygame.mouse.get_pos()

            # draw goon mini images
            for goon in self.active_batch["goon_types"]:
                screen.blit(goon["goon"].mini_image, goon["mini_image_pos"])

            # draw fight button
            if self.active_batch["fight_rect"].collidepoint(mouse_pos):
                button_color = (150, 150, 255)
            else:
                button_color = (100, 100, 255)
            pygame.draw.rect(screen, button_color, self.active_batch["fight_rect"])
            pygame.draw.rect(screen, (255, 255, 255), self.active_batch["fight_rect"], 1)

            # draw fight button text
            fight_text = render_text(fonts, text_cache, 22, "Fight", (255, 255, 255))
            fight_text_rect = fight_text.get_rect(center=self.active_batch["fight_rect"].center)
            screen.blit(fight_text, fight_text_rect)

# ------------------------------
# WORLD OBJECTS
# ------------------------------

class ExitPlace:
    def __init__(self, name, rect):
        # exit place info
        self.name = name
        self.rect = rect

        # sound effects
        self.error_sound = pygame.mixer.Sound("assets/story/adventure/error_sound.ogg")

    def handle_input(self, event, fonts, active_effects, party_rect, party_selected):
        if event.button == 1 and self.rect.collidepoint(event.pos):
        
            # check if correct bot and close enough
            valid_interaction = check_interaction(event, fonts, active_effects, party_rect, party_selected, "All Bots", self.rect, "All bots are needed", "to exit the area", self.error_sound)

            # exit the scene
            if valid_interaction:
                return True

        return False

    def draw(self, screen, fonts, text_cache):
        # draw exit hover box
        draw_hover_box(screen, fonts, text_cache, self.rect, self.name)

class GearsObject:
    def __init__(self, name, rect, amount, gears_image, taken_image):
        # gears object info
        self.name = name
        self.rect = rect
        self.amount = amount
        self.gears_image = gears_image
        self.taken_image = taken_image

        # gears object state
        self.collected = False

        # sound effects
        self.collect_gears_sound = pygame.mixer.Sound("assets/story/adventure/collect_gears_sound.ogg")
        self.error_sound = pygame.mixer.Sound("assets/story/adventure/error_sound.ogg")

    def handle_input(self, event, fonts, gears, active_effects, party_rect):
        if event.button == 1 and not self.collected and self.rect.collidepoint(event.pos):
        
            # check if the bots are close enough
            valid_interaction = check_interaction(event, fonts, active_effects, party_rect, None, None, self.rect, None, None, self.error_sound)

            # take the gears
            if valid_interaction:
                self.collect_gears_sound.play()
                gears += self.amount
                self.collected = True
                text = f"+{self.amount} Gears"
                text_width = fonts[30].size(text)[0]
                text_x = max(5, min(1195 - text_width, event.pos[0] - text_width // 2))
                active_effects.append(FloatingText((150, 150, 150), text_x, event.pos[1], text))

        return gears

    def draw(self, screen, fonts, text_cache):
        # draw gears object collected or not if they exist
        if self.gears_image and not self.collected:
            screen.blit(self.gears_image, self.rect)
        elif self.taken_image:
            screen.blit(self.taken_image, self.rect)

        # draw gears object hover box
        if not self.collected:
            draw_hover_box(screen, fonts, text_cache, self.rect, self.name)

class ToggleObject:
    def __init__(self, name, rect, sound, closed_image, opened_image):
        # toggle object info
        self.name = name
        self.rect = rect
        self.sound = sound
        self.closed_image = closed_image
        self.opened_image = opened_image

        # toggle object state
        self.open = False
        self.clicked = False

        # sound effects
        self.error_sound = pygame.mixer.Sound("assets/story/adventure/error_sound.ogg")

    def handle_input(self, event, fonts, active_effects, party_rect):
        if event.button == 1 and self.rect.collidepoint(event.pos):

            # check if the bots are close enough
            valid_interaction = check_interaction(event, fonts, active_effects, party_rect, None, None, self.rect, None, None, self.error_sound)

            # toggle the object
            if valid_interaction:
                self.open = not self.open
                self.clicked = True
                self.sound.play()

    def draw(self, screen, fonts, text_cache):
        # draw toggle object
        if self.opened_image and self.open:
            screen.blit(self.opened_image, self.rect)
        elif self.closed_image:
            screen.blit(self.closed_image, self.rect)
        draw_hover_box(screen, fonts, text_cache, self.rect, self.name)

class ReadObject:
    def __init__(self, name, rect, text, image):
        # read object info
        self.name = name
        self.rect = rect
        self.text = text
        self.image = image

        # read object state
        self.open = False

        # sound effects
        self.error_sound = pygame.mixer.Sound("assets/story/adventure/error_sound.ogg")
        self.click_note_sound = pygame.mixer.Sound("assets/story/adventure/click_note_sound.ogg")
        self.click_computer_sound = pygame.mixer.Sound("assets/story/adventure/click_computer_sound.ogg")
        self.right_click_sound = pygame.mixer.Sound("assets/characters/right_click_sound.ogg")

    def handle_input(self, event, fonts, active_effects, party_rect, party_moving, party_menu_openable):
        if event.button == 1 and not self.open and self.rect.collidepoint(event.pos):

            # check if the bots are close enough
            valid_interaction = check_interaction(event, fonts, active_effects, party_rect, None, None, self.rect, None, None, self.error_sound)

            # open the read object
            if valid_interaction:
                self.open = True
                party_moving = False
                party_menu_openable = False
                if self.name == "Note":
                    self.click_note_sound.play()
                elif self.name == "Computer":
                    self.click_computer_sound.play()

        # close the read object with right click
        elif event.button == 3 and self.open:
            self.open = False
            party_moving = True
            party_menu_openable = True
            self.right_click_sound.play()

        return party_moving, party_menu_openable

    def draw(self, screen, fonts, text_cache):
        # draw read object
        screen.blit(self.image, self.rect)
        draw_hover_box(screen, fonts, text_cache, self.rect, f"Read {self.name}")

        # draw read object content
        if self.open:

            # draw the note
            if self.name == "Note":

                # draw the note background
                note_box = pygame.Rect(500, 250, 200, 200)
                pygame.draw.rect(screen, (255, 255, 100), note_box)
                pygame.draw.rect(screen, (0, 0, 0), note_box, 2)

                # draw the note text
                note_text = render_text(fonts, text_cache, 30, self.text, (0, 0, 0))
                note_text_rect = note_text.get_rect(center=note_box.center)
                screen.blit(note_text, note_text_rect)

            # draw the computer
            elif self.name == "Computer":

                # draw the computer background
                computer_box = pygame.Rect(350, 200, 500, 300)
                pygame.draw.rect(screen, (100, 255, 255), computer_box)
                pygame.draw.rect(screen, (255, 255, 255), computer_box, 10)
                pygame.draw.rect(screen, (255, 255, 255), (computer_box.centerx - 10, computer_box.bottom, 20, 50))
                pygame.draw.rect(screen, (255, 255, 255), (computer_box.centerx - 100, computer_box.bottom + 50, 200, 10))

                # draw the computer text
                y_offset = 15
                for text in self.text:
                    computer_lines = wrap_text(text, fonts, computer_box.width - 30)
                    for line in computer_lines:
                        computer_text = render_text(fonts, text_cache, 24, line, (0, 0, 0))
                        screen.blit(computer_text, (computer_box.x + 15, computer_box.y + y_offset))
                        y_offset += 20
                    y_offset += 10

class PasswordObject:
    def __init__(self, rect, password, image):
        # password object info
        self.rect = rect
        self.password = password
        self.image = image

        # password object state
        self.open = False
        self.unlocked = False

        # password rectangles
        self.numbers = [
            {
                "rect": pygame.Rect(480, 280, 60, 70),
                "value": 0
            },
            {
                "rect": pygame.Rect(570, 280, 60, 70),
                "value": 0
            },
            {
                "rect": pygame.Rect(660, 280, 60, 70),
                "value": 0
            }
        ]
        self.enter_rect = pygame.Rect(550, 380, 100, 50)

        # sound effects
        self.error_sound = pygame.mixer.Sound("assets/story/adventure/error_sound.ogg")
        self.password_sound = pygame.mixer.Sound("assets/story/adventure/password_sound.ogg")
        self.password_success_sound = pygame.mixer.Sound("assets/story/adventure/password_success_sound.ogg")
        self.right_click_sound = pygame.mixer.Sound("assets/characters/right_click_sound.ogg")

    def handle_input(self, event, fonts, active_effects, party_rect, party_moving, party_menu_openable):
        if event.button == 1:

            # handle password object input
            if not self.open and not self.unlocked and self.rect.collidepoint(event.pos):

                # check if the bots are close enough
                valid_interaction = check_interaction(event, fonts, active_effects, party_rect, None, None, self.rect, None, None, self.error_sound)

                # open the password object
                if valid_interaction:
                    self.open = True
                    party_moving = False
                    party_menu_openable = False
                    self.password_sound.play()

            # check if the entered password is correct
            if self.open and self.enter_rect.collidepoint(event.pos):
                for i, num in enumerate(self.numbers):
                    if num["value"] != int(self.password[i]):
                        self.error_sound.play()
                        break
                else:
                    self.unlocked = True
                    self.open = False
                    party_moving = True
                    party_menu_openable = True
                    self.password_success_sound.play()

        # handle input when open
        if self.open:

            # close the password object with right click
            if event.button == 3:
                self.open = False
                party_moving = True
                party_menu_openable = True
                self.right_click_sound.play()

            # switch the numbers with mouse wheel
            for num in self.numbers:
                if num["rect"].collidepoint(event.pos):
                    if event.button == 4:
                        num["value"] = (num["value"] + 1) % 10
                        self.password_sound.play()
                    elif event.button == 5:
                        num["value"] = (num["value"] - 1) % 10
                        self.password_sound.play()

        return party_moving, party_menu_openable

    def draw(self, screen, fonts, text_cache):
        # draw password object when locked
        if not self.unlocked:
            screen.blit(self.image, self.rect)
            draw_hover_box(screen, fonts, text_cache, self.rect, "Enter Password")

        # draw password input box when open
        if self.open:
            mouse_pos = pygame.mouse.get_pos()

            # draw the password box
            password_box = pygame.Rect(450, 250, 300, 210)
            pygame.draw.rect(screen, (0, 0, 0), password_box, 0, 10)
            pygame.draw.rect(screen, (200, 200, 200), password_box, 3, 10)

            # draw enter button
            if self.enter_rect.collidepoint(mouse_pos):
                button_color = (100, 255, 100)
            else:
                button_color = (0, 255, 0)
            pygame.draw.rect(screen, button_color, self.enter_rect, 0, 10)
            pygame.draw.rect(screen, (200, 200, 200), self.enter_rect, 3, 10)

            # draw enter button text
            enter_text = render_text(fonts, text_cache, 30, "Enter", (255, 255, 255))
            enter_text_rect = enter_text.get_rect(center=self.enter_rect.center)
            screen.blit(enter_text, enter_text_rect)

            # draw the password number rectangles
            for num in self.numbers:

                # draw the number buttons
                if num["rect"].collidepoint(mouse_pos):
                    button_color = (150, 150, 150)
                else:
                    button_color = (100, 100, 100)
                pygame.draw.rect(screen, button_color, num["rect"], 0, 10)
                pygame.draw.rect(screen, (200, 200, 200), num["rect"], 3, 10)

                # draw the number text
                number_text = render_text(fonts, text_cache, 50, str(num["value"]), (255, 255, 255))
                number_text_rect = number_text.get_rect(center=num["rect"].center)
                screen.blit(number_text, number_text_rect)

class BurnObject:
    def __init__(self, name, rect, image):
        # burn object info
        self.name = name
        self.rect = rect
        self.image = image

        # burn object state
        self.burning = False
        self.burned = False
        self.timer = 0
        self.max_timer = 300
        self.particles = []

        # sound effects
        self.burning_sound = pygame.mixer.Sound("assets/story/adventure/burning_sound.ogg")

    def update(self):
        # update burn object state
        if self.burning and not self.burned:

            # update the burn timer
            self.timer += 1
            if self.timer >= self.max_timer:
                self.burning = False
                self.burned = True

            # create particles
            if self.timer % 10 == 0:
                self.particles.append({
                    "x": random.randint(self.rect.left, self.rect.right),
                    "y": random.randint(self.rect.top, self.rect.bottom),
                    "color": (255, random.randint(0, 255), 0),
                    "life": 30
                })
                self.burning_sound.play()

        # update particles
        for particle in self.particles[:]:
            particle["y"] -= 1
            particle["life"] -= 1
            if particle["life"] <= 0:
                self.particles.remove(particle)

    def draw(self, screen, fonts, text_cache):
        # draw burn object with burning effect
        if not self.burned:
            image = self.image.copy()
            image.fill((int(255 * (self.timer / self.max_timer)), 0, 0), special_flags=pygame.BLEND_RGB_ADD)
            screen.blit(image, self.rect)
            draw_hover_box(screen, fonts, text_cache, self.rect, self.name)

        # draw particles
        for particle in self.particles:
            pygame.draw.rect(screen, particle["color"], (particle["x"], particle["y"], 2, 2))

# ------------------------------
# BOTS ABILITIES
# ------------------------------

class MetalObject:
    def __init__(self, name, rect, health, images):
        # metal object info
        self.name = name
        self.rect = rect
        self.health = health
        self.images = images

        # metal object state
        self.current_image = 0
        self.destroyed = False
        self.just_destroyed = False

        # sound effects
        self.click_metal_sound = pygame.mixer.Sound("assets/story/adventure/click_metal_sound.ogg")
        self.error_sound = pygame.mixer.Sound("assets/story/adventure/error_sound.ogg")

    def handle_input(self, event, fonts, active_effects, party_rect, party_selected):
        if event.button == 1 and not self.destroyed and self.rect.collidepoint(event.pos):

            # check if correct bot and close enough
            valid_interaction = check_interaction(event, fonts, active_effects, party_rect, party_selected, "Gun Bot", self.rect, "You need a bot that", "can destroy metal", self.error_sound)

            # break the door
            if valid_interaction:
                self.click_metal_sound.play()
                self.current_image += 1
                self.health -= 1
                if self.health == 0:
                    self.destroyed = True
                    self.just_destroyed = True

    def draw(self, screen, fonts, text_cache):
        # draw metal object if not destroyed
        if not self.destroyed:
            screen.blit(self.images[self.current_image], self.rect)
            draw_hover_box(screen, fonts, text_cache, self.rect, self.name)

class CheckpointRunes:
    def __init__(self, rect):
        # checkpoint runes info
        self.rect = rect

        # checkpoint runes state
        self.open = False
        self.activated = False
        self.save_completed = False

        # sound effects
        self.click_rune_sound = pygame.mixer.Sound("assets/story/adventure/click_rune_sound.ogg")
        self.checkpoint_activated_sound = pygame.mixer.Sound("assets/story/adventure/checkpoint_activated_sound.ogg")
        self.error_sound = pygame.mixer.Sound("assets/story/adventure/error_sound.ogg")
        self.right_click_sound = pygame.mixer.Sound("assets/characters/right_click_sound.ogg")

        # runes corners
        self.corners = [
            { # top-left corner
                "rect": pygame.Rect(400, 165, 50, 50),
                "line_offset": (-10, -10),
                "orientation": random.choice([1, 2, 3]),
                "target": 0
            },
            { # top-right corner
                "rect": pygame.Rect(750, 165, 50, 50),
                "line_offset": (10, 10),
                "orientation": random.choice([0, 2, 3]),
                "target": 1
            },
            { # bottom-right corner
                "rect": pygame.Rect(750, 515, 50, 50),
                "line_offset": (-10, -10),
                "orientation": random.choice([0, 1, 3]),
                "target": 2
            },
            { # bottom-left corner
                "rect": pygame.Rect(400, 515, 50, 50),
                "line_offset": (10, 10),
                "orientation": random.choice([0, 1, 2]),
                "target": 3
            }
        ]

    def handle_input(self, event, fonts, active_effects, party_rect, party_selected, party_moving, party_menu_openable):
        if event.button == 1:

            # handle input for opening the puzzle window
            if not self.open and not self.activated and self.rect.collidepoint(event.pos):

                # check if correct bot and close enough
                valid_interaction = check_interaction(event, fonts, active_effects, party_rect, party_selected, "Healer Bot", self.rect, "You need a bot that", "can activate runes", self.error_sound)

                # open puzzle window
                if valid_interaction:
                    self.open = True
                    party_moving = False
                    party_menu_openable = False
                    self.click_rune_sound.play()

            # handle input for interacting with the puzzle window
            elif self.open and not self.activated:
                for corner in self.corners:
                    if corner["rect"].collidepoint(event.pos):

                        # rotate the corner orientation
                        corner["orientation"] = (corner["orientation"] + 1) % 4
                        self.click_rune_sound.play()

                        # check if all corners are correctly oriented
                        for corner in self.corners:
                            if corner["orientation"] != corner["target"]:
                                break
                        else:
                            self.activated = True
                            text = "Checkpoint Activated!"
                            text_width = fonts[30].size(text)[0]
                            text_x = 600 - text_width // 2
                            active_effects.append(FloatingText((0, 255, 0), text_x, 365, text))
                            self.checkpoint_activated_sound.play()

        # close the puzzle window with right click
        elif event.button == 3 and self.open and not self.activated:
            self.right_click_sound.play()
            self.open = False
            party_moving = True
            party_menu_openable = True

        return party_moving, party_menu_openable

    def update(self, active_effects, party_moving, party_menu_openable):
        # close the puzzle window once its completed and the text has disappeared
        if self.open and self.activated and not active_effects:
            self.open = False
            party_moving = True
            party_menu_openable = True

        return party_moving, party_menu_openable

    def draw(self, screen, fonts, text_cache):
        mouse_pos = pygame.mouse.get_pos()

        # draw a indicator that the rune has been activated
        if self.activated:
            pygame.draw.rect(screen, (0, 255, 0), (self.rect.centerx - 10, self.rect.centery - 10, 20, 20))

        # draw puzzle window when its open
        if self.open:

            # draw puzzle window box
            window_box = pygame.Rect(350, 115, 500, 500)
            pygame.draw.rect(screen, (0, 0, 0), window_box, 0, 10)
            pygame.draw.rect(screen, (55, 255, 20), window_box, 3, 10)

            # set the clipping area to the puzzle window
            screen.set_clip(window_box.inflate(-6, -6))

            # draw the corners lines based on their orientation
            for corner in self.corners:
                start_pos = (corner["rect"].centerx + corner["line_offset"][0], corner["rect"].centery + corner["line_offset"][1])
                if corner["orientation"] == 0:
                    pygame.draw.line(screen, (255, 255, 255), start_pos, (corner["rect"].centerx + 350 + corner["line_offset"][0], corner["rect"].centery + corner["line_offset"][1]), 10)
                    pygame.draw.line(screen, (255, 255, 255), start_pos, (corner["rect"].centerx + corner["line_offset"][0], corner["rect"].centery + 350 + corner["line_offset"][1]), 10)
                elif corner["orientation"] == 1:
                    pygame.draw.line(screen, (255, 255, 255), start_pos, (corner["rect"].centerx - 350 + corner["line_offset"][0], corner["rect"].centery + corner["line_offset"][1]), 10)
                    pygame.draw.line(screen, (255, 255, 255), start_pos, (corner["rect"].centerx + corner["line_offset"][0], corner["rect"].centery + 350 + corner["line_offset"][1]), 10)
                elif corner["orientation"] == 2:
                    pygame.draw.line(screen, (255, 255, 255), start_pos, (corner["rect"].centerx - 350 + corner["line_offset"][0], corner["rect"].centery + corner["line_offset"][1]), 10)
                    pygame.draw.line(screen, (255, 255, 255), start_pos, (corner["rect"].centerx + corner["line_offset"][0], corner["rect"].centery - 350 + corner["line_offset"][1]), 10)  
                elif corner["orientation"] == 3:
                    pygame.draw.line(screen, (255, 255, 255), start_pos, (corner["rect"].centerx + 350 + corner["line_offset"][0], corner["rect"].centery + corner["line_offset"][1]), 10)
                    pygame.draw.line(screen, (255, 255, 255), start_pos, (corner["rect"].centerx + corner["line_offset"][0], corner["rect"].centery - 350 + corner["line_offset"][1]), 10)

            # draw the corners
            for corner in self.corners:
                if corner["rect"].collidepoint(mouse_pos) and not self.activated:
                    corner_color = (0, 255, 0)
                else:
                    corner_color = (255, 255, 255)
                pygame.draw.rect(screen, corner_color, corner["rect"])

            # reset the clipping area
            screen.set_clip(None)

        # draw checkpoint runes hover box
        else:
            draw_hover_box(screen, fonts, text_cache, self.rect, "Checkpoint Runes")

class ElectricCharge:
    def __init__(self, rect, powering_rect, powering_image):
        # electric charge info
        self.rect = rect
        self.powering_rect = powering_rect
        self.powering_image = powering_image
        self.points = []

        # electric charge state
        self.current_charge = 0
        self.max_charge = 150
        self.charging = False
        self.charged = False

        # sound effects
        self.electric_charge_sound = pygame.mixer.Sound("assets/story/adventure/electric_charge_sound.ogg")
        self.error_sound = pygame.mixer.Sound("assets/story/adventure/error_sound.ogg")

    def handle_input(self, event, fonts, active_effects, party_rect, party_selected):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.charged and self.rect.collidepoint(event.pos):

            # check if correct bot and close enough
            valid_interaction = check_interaction(event, fonts, active_effects, party_rect, party_selected, "Electric Bot", self.rect, "You need a bot that", "can charge electricity", self.error_sound)

            # start charging
            if valid_interaction:
                self.charging = True

        # stop charging
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.charging:
            self.charging = False

    def update(self, party_rect):
        # deplete charge when not charging and not fully charged
        if not self.charged and not self.charging and self.current_charge > 0:
            self.current_charge -= 1

        # charge when charging
        if self.charging:
            mouse_pos = pygame.mouse.get_pos()

            # increase the charge
            self.current_charge += 1

            # create a lightning effect
            if self.current_charge % 5 == 0:
                self.electric_charge_sound.play()
                segments = 5
                start_pos = (party_rect.centerx, party_rect.centery)
                end_pos = (mouse_pos[0], mouse_pos[1])
                self.points = [start_pos]
                dx = end_pos[0] - start_pos[0]
                dy = end_pos[1] - start_pos[1]
                for i in range(1, segments):
                    progress = i / segments
                    base_x = start_pos[0] + dx * progress
                    base_y = start_pos[1] + dy * progress
                    offset_x = random.randint(-10, 10)
                    offset_y = random.randint(-10, 10)
                    self.points.append((base_x + offset_x, base_y + offset_y))
                self.points.append(end_pos)

            # stop charging if mouse is moved away
            if not self.rect.collidepoint(mouse_pos):
                self.charging = False

            # finish charging when fully charged
            if self.current_charge >= self.max_charge:
                self.current_charge = self.max_charge
                self.charging = False
                self.charged = True
                self.points = []

    def draw(self, screen, fonts, text_cache):
        # draw object needing power image
        if self.powering_image and not self.charged:
            screen.blit(self.powering_image, self.powering_rect)

        # draw electric charge bar
        pygame.draw.rect(screen, (0, 255, 255), (self.rect.x, self.rect.y, (self.rect.width) * (self.current_charge / self.max_charge), self.rect.height))
        pygame.draw.rect(screen, (0, 255, 255), self.rect, 3)

        # draw electric charge hover box
        if not self.charged:
            draw_hover_box(screen, fonts, text_cache, self.rect, "Charge")

        # draw lightning effect when charging
        if self.points and self.charging:
            pygame.draw.lines(screen, (255, 255, 0), False, self.points, 4)
