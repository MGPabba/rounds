# adventure.py

# import libraries
import pygame
import math
import random

# import game modules
from .effects import FloatingText
from .helper import dynamic_text, render_text, wrap_text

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

    def handle_input(self, event, fonts, player_bots, all_walls, active_effects, starting_position, party_rect, party_selected, party_moving):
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
                        text_width = fonts[24].size(text)[0]
                        text_height = fonts[24].size(text)[1]
                        text_x = party_rect.centerx - text_width // 2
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
                bot_image_rect = bot.idle_images[2].get_rect(center=(bot_menu_rect.centerx, bot_menu_rect.y + 85))
                screen.blit(bot.idle_images[2], bot_image_rect)

# ------------------------------
# GAME SYSTEMS CLASSES
# ------------------------------

class DialogueSystem:
    def __init__(self, dialogue):
        # dialogue system info
        self.dialogue = dialogue

        # dialogue system state
        self.current_stage = next(iter(self.dialogue))
        self.current_line = 0
        self.action = None

        # sound effects
        self.select_next_button_sound = pygame.mixer.Sound("assets/story/cutscene/select_next_button_sound.ogg")

    def handle_input(self, event, party_moving, party_menu_openable):
        # handle dialogue lines based on the current stage
        if self.current_stage != "free_play" and self.dialogue[self.current_stage]["input_box"].collidepoint(event.pos):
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
            next_text = dynamic_text(font_cache, text_cache, "Next", 90, 50, (255, 255, 255))
            next_text_rect = next_text.get_rect(center=input_box.center)
            screen.blit(next_text, next_text_rect)

class PatrolSystem:
    def __init__(self, patrolling_goons):
        # patrolling goons info
        self.patrolling_goons = patrolling_goons

        # load images
        for goon in self.patrolling_goons:
            goon["goon"].load_images()

        # patrolling goons state
        self.discovered_goon = None

        # sound effects
        self.discovered_sound = pygame.mixer.Sound("assets/story/adventure/discovered_sound.ogg")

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

# ------------------------------
# WORLD OBJECTS CLASSES
# ------------------------------

class ExitPlace:
    def __init__(self, name, rect):
        # exit place info
        self.name = name
        self.rect = rect

        # sound effects
        self.error_sound = pygame.mixer.Sound("assets/story/adventure/error_sound.ogg")

    def handle_input(self, event, fonts, active_effects, party_rect, party_selected):
        if self.rect.collidepoint(event.pos):
        
            # check if the bots are close enough
            distance = math.hypot(party_rect.centerx - self.rect.centerx, party_rect.centery - self.rect.centery)
            if distance > 150:
                text = "Too Far"
                text_width = fonts[24].size(text)[0]
                text_x = event.pos[0] - text_width // 2
                active_effects.append(FloatingText((150, 150, 150), text_x, event.pos[1], text))
                self.error_sound.play()

            # check if all bots are selected
            elif party_selected != "All Bots":
                text = "All bots are needed to exit"
                text_width = fonts[24].size(text)[0]
                text_x = event.pos[0] - text_width // 2
                active_effects.append(FloatingText((150, 150, 150), text_x, event.pos[1], text))
                self.error_sound.play()

            # exit the scene
            else:
                return True

        return False

    def draw(self, screen, fonts, text_cache, able_to_exit):
        mouse_pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos) and able_to_exit:

            # draw exit hover box
            text_width = fonts[15].size(self.name)[0]
            hover_rect = pygame.Rect(0, 0, text_width + 10, 14)
            hover_rect.left = mouse_pos[0]
            hover_rect.bottom = mouse_pos[1]
            pygame.draw.rect(screen, (0, 0, 0), hover_rect)
            pygame.draw.rect(screen, (255, 255, 255), hover_rect, 1)

            # draw exit hover text
            hover_text = render_text(fonts, text_cache, 15, self.name, (255, 255, 255))
            hover_text_rect = hover_text.get_rect(center=hover_rect.center)
            screen.blit(hover_text, hover_text_rect)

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
        if self.rect.collidepoint(event.pos) and not self.collected:
        
            # check if the bots are close enough
            distance = math.hypot(party_rect.centerx - self.rect.centerx, party_rect.centery - self.rect.centery)
            if distance > 150:
                text = "Too Far"
                self.error_sound.play()

            # take the gears
            else:
                text = f"+{self.amount} Gears"
                gears += self.amount
                self.collected = True
                self.collect_gears_sound.play()

            # text animation
            text_width = fonts[24].size(text)[0]
            text_x = event.pos[0] - text_width // 2
            active_effects.append(FloatingText((150, 150, 150), text_x, event.pos[1], text))

        return gears

    def draw(self, screen, fonts, text_cache):
        # draw gears object collected or not if they exist
        if self.gears_image and not self.collected:
            screen.blit(self.gears_image, self.rect)
        elif self.taken_image:
            screen.blit(self.taken_image, self.rect)

        # draw hover text for gears object
        mouse_pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos):

            # draw gears object hover box
            text_width = fonts[15].size(self.name)[0]
            hover_rect = pygame.Rect(0, 0, text_width + 10, 14)
            hover_rect.left = mouse_pos[0]
            hover_rect.bottom = mouse_pos[1]
            pygame.draw.rect(screen, (0, 0, 0), hover_rect)
            pygame.draw.rect(screen, (255, 255, 255), hover_rect, 1)

            # draw gears object hover text
            hover_text = render_text(fonts, text_cache, 15, self.name, (255, 255, 255))
            hover_text_rect = hover_text.get_rect(center=hover_rect.center)
            screen.blit(hover_text, hover_text_rect)

# ------------------------------
# BOTS ABILITIES CLASSES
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

        # sound effects
        self.click_metal_sound = pygame.mixer.Sound("assets/story/adventure/click_metal_sound.ogg")
        self.error_sound = pygame.mixer.Sound("assets/story/adventure/error_sound.ogg")

    def handle_input(self, event, fonts, active_effects, party_rect, party_selected):
        if self.rect.collidepoint(event.pos) and not self.destroyed:

            # check if the bots are close enough
            distance = math.hypot(party_rect.centerx - self.rect.centerx, party_rect.centery - self.rect.centery)
            if distance > 150:
                text = "Too Far"
                text_width = fonts[24].size(text)[0]
                text_x = event.pos[0] - text_width // 2
                active_effects.append(FloatingText((150, 150, 150), text_x, self.rect.bottom, text))
                self.error_sound.play()

            # check if gun bot is selected
            elif party_selected != "Gun Bot":
                text1 = "You need a bot that"
                text2 = "can destroy metal"
                text_width1 = fonts[24].size(text1)[0]
                text_width2 = fonts[24].size(text2)[0]
                text_x1 = event.pos[0] - text_width1 // 2
                text_x2 = event.pos[0] - text_width2 // 2
                active_effects.append(FloatingText((150, 150, 150), text_x1, self.rect.bottom, text1))
                active_effects.append(FloatingText((150, 150, 150), text_x2, self.rect.bottom + 20, text2))
                self.error_sound.play()

            # break the door
            else:
                self.click_metal_sound.play()
                self.current_image += 1
                self.health -= 1
                if self.health == 0:
                    self.destroyed = True

    def draw(self, screen, fonts, text_cache):
        # draw metal object if not destroyed
        if not self.destroyed:
            screen.blit(self.images[self.current_image], self.rect)

        # draw hover text for metal object
        mouse_pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos) and not self.destroyed:

            # draw metal object hover box
            text_width = fonts[15].size(self.name)[0]
            hover_rect = pygame.Rect(0, 0, text_width + 10, 14)
            hover_rect.left = mouse_pos[0]
            hover_rect.bottom = mouse_pos[1]
            pygame.draw.rect(screen, (0, 0, 0), hover_rect)
            pygame.draw.rect(screen, (255, 255, 255), hover_rect, 1)

            # draw metal object hover text
            hover_text = render_text(fonts, text_cache, 15, self.name, (255, 255, 255))
            hover_text_rect = hover_text.get_rect(center=hover_rect.center)
            screen.blit(hover_text, hover_text_rect)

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
        # handle input for opening the puzzle window
        if self.rect.collidepoint(event.pos) and not self.open and not self.activated:
            
            # check if the bots are close enough
            distance = math.hypot(party_rect.centerx - self.rect.centerx, party_rect.centery - self.rect.centery)
            if distance > 150:
                text = "Too Far"
                text_width = fonts[24].size(text)[0]
                text_x = event.pos[0] - text_width // 2
                active_effects.append(FloatingText((255, 255, 255), text_x, self.rect.bottom, text))
                self.error_sound.play()

            # check if healer bot is selected
            elif party_selected != "Healer Bot":
                text1 = "You need a bot that"
                text2 = "can activate runes"
                text_width1 = fonts[24].size(text1)[0]
                text_width2 = fonts[24].size(text2)[0]
                text_x1 = event.pos[0] - text_width1 // 2
                text_x2 = event.pos[0] - text_width2 // 2
                active_effects.append(FloatingText((255, 255, 255), text_x1, self.rect.bottom, text1))
                active_effects.append(FloatingText((255, 255, 255), text_x2, self.rect.bottom + 20, text2))
                self.error_sound.play()

            # open puzzle window
            else:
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
                        text_width = fonts[24].size(text)[0]
                        text_x = 580 - text_width // 2
                        active_effects.append(FloatingText((0, 255, 0), text_x, 365, text))
                        self.checkpoint_activated_sound.play()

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

        # draw hover text for the checkpoint runes
        else:
            if self.rect.collidepoint(mouse_pos):
                text = "Checkpoint Runes"

                # draw checkpoint runes hover box
                text_width = fonts[15].size(text)[0]
                hover_rect = pygame.Rect(0, 0, text_width + 10, 14)
                hover_rect.left = mouse_pos[0]
                hover_rect.bottom = mouse_pos[1]
                pygame.draw.rect(screen, (0, 0, 0), hover_rect)
                pygame.draw.rect(screen, (255, 255, 255), hover_rect, 1)

                # draw checkpoint runes hover text
                hover_text = render_text(fonts, text_cache, 15, text, (255, 255, 255))
                hover_text_rect = hover_text.get_rect(center=hover_rect.center)
                screen.blit(hover_text, hover_text_rect)
