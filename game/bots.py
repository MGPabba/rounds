# bots.py

# import libraries
import pygame
import random

# import game modules
from .characters import Character
from .helper import dynamic_text, wrap_text
from .effects import (
    FloatingText,
    LinearProjectile,
    ChargeProjectile,
    MarkProjectile,
    PercentageProjectile,
    ShieldProjectile,
    HealProjectile,
    BounceProjectile,
    GlitchyDamageProjectile,
    GlitchyHealProjectile,
    GlitchyBlockProjectile,
    LaserProjectile,
    LightningProjectile
)

# ------------------------------
# BOT CLASSES
# ------------------------------

class Bot(Character):
    def __init__(self, x, y):
        super().__init__(x, y)

        # bot specific info
        self.real_health = 10
        self.visual_health = 10
        self.acted = False
        self.current_frame = 0
        self.character_type = "Bot"
        
        # images
        self.idle_images = []
        self.active_image = None
        self.hurt_image = None
        self.dead_image = None
    
    def load_images(self):
        # load all different bot images
        for path in self.idle_images_path:
            self.idle_images.append(pygame.image.load(path).convert_alpha())
        self.active_image = pygame.image.load(self.active_image_path).convert_alpha()
        for action in self.actions:
            action["image"] = pygame.image.load(action["image_path"]).convert_alpha()
        self.hurt_image = pygame.image.load(self.hurt_image_path).convert_alpha()
        self.dead_image = pygame.image.load(self.dead_image_path).convert_alpha()

        # randomize starting idle frame and animation timer
        self.current_frame = random.randint(0, len(self.idle_images) - 1)
        self.animation_timer = random.randint(0, self.animation_speed)

    def update_idle_animation(self):
        # update idle animation when character is alive and doing nothing
        if self.visual_health > 0 and self.frozen_rounds == 0:
            self.animation_timer += 1
            if self.animation_timer >= self.animation_speed:
                self.animation_timer = 0
                self.current_frame = (self.current_frame + 1) % len(self.idle_images)

    def check_actions(self, chosen_action):
        # set the chosen action to used
        for action in self.actions:
            if chosen_action == action["name"]:
                action["used"] = True
                break

        # check if both actions are used
        if len(self.actions) > 1:
            if self.actions[0]["used"] and self.actions[1]["used"]:
                self.acted = True
        else:
            if self.actions[0]["used"]:
                self.acted = True
    
    def reset_actions(self):
        # reset actions for the next turn
        self.acted = False
        for action in self.actions:
            action["used"] = False

    def lore_text(self, fonts, lore):
        super().lore_text(fonts, lore)

        # add bot actions name and description to lore text
        for action in self.actions:
            lore.append((f"Action: {action['name']}", "normal"))

            # add different description for gun bot left gun if aiming is unlocked
            if action["name"] == "Left Gun" and action["aiming_unlocked"]:
                action_description_lines = wrap_text("Description: An attack that fires at an enemy. The damage is based on the timing of the attack. The marker will go up and down until you attack. The damage is based on where the marker is.", fonts, 530)

            # add regular description for all other actions
            else:
                action_description_lines = wrap_text(f"Description: {action['description']}", fonts, 530)

            # add each line of the action description to the lore text
            for i, line in enumerate(action_description_lines):
                if i == len(action_description_lines) - 1:
                    lore.append((line, "normal"))
                else:
                    lore.append((line, "less"))
            self.lore_stats_text(lore, action)

    def draw(self, screen, fonts, text_cache, battle_state, active_bot, chosen_action, inspecting_character):
        # dead image
        if self.visual_health <= 0:
            current_image = self.dead_image
            current_image.set_alpha(50)

        # hurt image
        elif self.hurt_timer > 0:
            current_image = self.hurt_image

        # action chosen image
        elif self == active_bot and chosen_action:
            for action in self.actions:
                if chosen_action == action["name"]:
                    current_image = action["image"]

        # active image
        elif self == active_bot:
            current_image = self.active_image

        # idle image
        else:
            current_image = self.idle_images[self.current_frame]
            if self.acted:
                current_image.set_alpha(150)
            else:
                current_image.set_alpha(255)

        # draw bot image
        screen.blit(current_image, (self.rect.x + self.shake_x, self.rect.y))

        super().draw(screen, fonts, text_cache)

        # draw small circle next to name if inspecting bot
        if self == inspecting_character:
            pygame.draw.circle(screen, (0, 0, 255), (self.rect.x - 10, self.rect.y - 32), 5)

        # draw character status effects
        if self.visual_health > 0:

            # draw boxes for number of ice hits and how many needed
            if self.ice_hits > 0:
                for i in range(2):
                    box_rect = pygame.Rect(self.rect.right - 19 + (i * 9), self.rect.y - 11, 10, 10)
                    if i < self.ice_hits:
                        pygame.draw.rect(screen, (0, 255, 255), box_rect)
                    else:
                        pygame.draw.rect(screen, (0, 255, 255), box_rect, 1)

            # draw block barrier if having a barrier
            if self.block > 0:
                pygame.draw.rect(screen, (255, 155, 0), (self.rect.x -10, self.rect.y, 110, 110), 3)
                pygame.draw.rect(screen, (255, 155, 0), (self.rect.x, self.rect.y - 5, 105, 105), 3)
                pygame.draw.rect(screen, (255, 155, 0), (self.rect.x, self.rect.y, 120, 120), 3)

            # draw shield if having a shield
            if self.reduction_shield > 0:
                pygame.draw.circle(screen, (200, 200, 200), (self.rect.centerx, self.rect.centery), 55, 3)

        # draw highlight around bot
        mouse_pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos) and self.real_health > 0:
            if (battle_state in ["Target Bot", "Target Any"]) or (self.name == "Lazer Bot" and battle_state in ["Target Line", "Lazer Movement"]) or (self.name == "Duplo Bot" and battle_state == "Target Enemy or Self"):
                pygame.draw.rect(screen, (0, 255, 0), self.rect, 3)
            elif battle_state not in ["Lore Expanded", "Shop", "Lazer Movement", "Game Over", "Victory"] and not self.acted:
                pygame.draw.rect(screen, (0, 0, 255), self.rect, 3)

# ------------------------------
# STORY BOT CLASSES
# ------------------------------

class StoryBot(Bot):
    def __init__(self, x, y):
        super().__init__(x, y)

        # images
        self.mini_image = None

    def load_images(self):
        super().load_images()

        # load bot mini image
        non_mini_image = pygame.image.load(self.mini_image_path).convert_alpha()
        self.mini_image = pygame.transform.scale_by(non_mini_image, 0.5)

class GunBot(StoryBot):
    def __init__(self, x, y):
        super().__init__(x, y)

        # gun bot specific info
        self.name = "Gun Bot"
        self.description = "A bot with dual guns."

        # colors
        self.box_background_color = (50, 100, 255)
        self.button_color = (100, 150, 255)
        self.button_hover_color = (150, 200, 255)
        self.text_used_color = (150, 200, 255)

        # images
        self.idle_images_path = [
            "assets/bots/gun_bot/gun_bot_idle_1.png",
            "assets/bots/gun_bot/gun_bot_idle_2.png",
            "assets/bots/gun_bot/gun_bot_idle_3.png",
            "assets/bots/gun_bot/gun_bot_idle_4.png",
            "assets/bots/gun_bot/gun_bot_idle_5.png",
            "assets/bots/gun_bot/gun_bot_idle_4.png",
            "assets/bots/gun_bot/gun_bot_idle_3.png",
            "assets/bots/gun_bot/gun_bot_idle_2.png"
        ]
        self.active_image_path = "assets/bots/gun_bot/gun_bot_active.png"
        self.hurt_image_path = "assets/bots/gun_bot/gun_bot_hurt.png"
        self.dead_image_path = "assets/bots/gun_bot/gun_bot_dead.png"
        self.mini_image_path = "assets/bots/gun_bot/gun_bot_idle_3.png"

        # action dictionary
        self.actions = [
            {
                "name": "Left Gun",
                "damage": 1,
                "extra_damage": 0,
                "aiming_unlocked": False,
                "marker_pos": 40,
                "marker_direction": "Down",
                "marker_speed": 10,
                "zones": [],
                "extra_highest_damage_zone": 0,
                "used": False,
                "target_state": "Target Enemy",
                "image_path": "assets/bots/gun_bot/gun_bot_left_gun.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/gun_bot/gun_bot_left_gun_sound.ogg"),
                "description": "A basic attack that fires at an enemy.",
                "scroll": 65,
                "projectile_offset": (-20, -49)
            },
            {
                "name": "Right Gun",
                "damage": 1,
                "used": False,
                "target_state": "Target Enemy",
                "image_path": "assets/bots/gun_bot/gun_bot_right_gun.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/gun_bot/gun_bot_right_gun_sound.ogg"),
                "description": "A basic attack that fires at an enemy.",
                "scroll": 155,
                "aiming_scroll": 220,
                "projectile_offset": (35, -18)
            }
        ]

        # inital gun bot aiming setup
        self.reset_gun_aiming()
    
    def save_data(self, saved_data):
        # save bot action data
        saved_data["story_mode"]["checkpoint"]["player_bots"]["Gun Bot"] = {
            0: {
                "damage": self.actions[0]["damage"],
                "extra_damage": self.actions[0]["extra_damage"],
                "aiming_unlocked": self.actions[0]["aiming_unlocked"],
                "marker_speed": self.actions[0]["marker_speed"],
                "extra_highest_damage_zone": self.actions[0]["extra_highest_damage_zone"]
            },
            1: {
                "damage": self.actions[1]["damage"]
            }
        }

    def perform_action(self, active_effects, target_char, chosen_action):
        # perform action on target character based on which action is chosen
        if chosen_action == "Left Gun":

            # if aiming is unlocked, find the damage
            if self.actions[0]["aiming_unlocked"]:
                for zone in self.actions[0]["zones"]:
                    if zone["position"] <= self.actions[0]["marker_pos"] < zone["position"] + zone["height"]:
                        self.actions[0]["damage"] = zone["damage"] + self.actions[0]["extra_damage"]
                        break
                active_effects.append(FloatingText((50, 100, 255), 50, self.actions[0]["marker_pos"], f"{self.actions[0]['damage']}"))

            damage, reduction = self.damage_calculations(target_char, self.actions[0]["damage"])
            active_effects.append(LinearProjectile((0, 0, 255), self, target_char, self.actions[0]["projectile_offset"], damage, reduction, "Damage"))
            self.actions[0]["sound"].play()
            
        elif chosen_action == "Right Gun":
            damage, reduction = self.damage_calculations(target_char, self.actions[1]["damage"])
            active_effects.append(LinearProjectile((0, 0, 255), self, target_char, self.actions[1]["projectile_offset"], damage, reduction, "Damage"))
            self.actions[1]["sound"].play()

    def lore_stats_text(self, lore, action):
        # add action stats to lore text
        if action["name"] == "Left Gun":
            if action["aiming_unlocked"]:
                lore.append((f"Damage: {1 + action['extra_damage']} - {5 + action['extra_damage']}", "normal"))
                lore.append((f"Marker Speed: {action['marker_speed']}", "normal"))
            else:
                lore.append((f"Damage: {action['damage']}", "normal"))
        elif action["name"] == "Right Gun":
            lore.append((f"Damage: {action['damage']}", "normal"))

    def reset_gun_aiming(self):
        # reset damage
        self.actions[0]["damage"] = 1
        self.actions[0]["marker_pos"] = 40
        self.actions[0]["marker_direction"] = "Down"
        self.actions[0]["zones"] = []

        # randomize the position and height of the highest damage zone
        highest_height = random.randint(10 + self.actions[0]['extra_highest_damage_zone'], 20 + self.actions[0]['extra_highest_damage_zone'])
        highest_position = random.randint(60, 350)
        self.actions[0]["zones"] = [{
            "damage": 5,
            "position": highest_position,
            "height": highest_height
        }]

        # create a random damage sequence
        damage_sequence = []
        damage_sequence.append(random.randint(1, 4))
        damage_sequence.append(random.randint(3, 4))
        damage_sequence.append(random.randint(2, 4))
        damage_sequence.append(random.randint(1, 3))
        damage_sequence.append(random.randint(2, 3))
        damage_sequence.append(random.randint(1, 2))

        # create random heights for each damage zone
        zone_heights = []
        for _ in damage_sequence:
            height = random.randint(10, 50)
            zone_heights.append(height)

        # create the damage zones above the 5 damage zone
        above_zone_y = highest_position
        for i, damage in enumerate(damage_sequence):
            zone_height = zone_heights[i]
            zone_position = max(40, above_zone_y - zone_height)
            actual_zone_height = above_zone_y - zone_position

            # if the current zone and previous zone have the same damage, merge them
            if i != 0 and damage_sequence[i-1] == damage:
                self.actions[0]["zones"][-1]["position"] = zone_position
                self.actions[0]["zones"][-1]["height"] += actual_zone_height

            # create a new zone
            else:
                self.actions[0]["zones"].append({
                    "damage": damage,
                    "position": zone_position,
                    "height": actual_zone_height
                })
            above_zone_y -= zone_height
            if above_zone_y <= 40:
                break

        # fill the remaining space at the top with a 1 damage zone
        if above_zone_y > 40:
            if damage_sequence[-1] == 1:
                self.actions[0]["zones"][-1]["position"] = 40
                self.actions[0]["zones"][-1]["height"] += above_zone_y - 40
            else:
                self.actions[0]["zones"].append({
                    "damage": 1,
                    "position": 40,
                    "height": above_zone_y - 40
                })

        # create the damage zones below the 5 damage zone
        below_zone_y = highest_position + highest_height
        for i, damage in enumerate(damage_sequence):
            zone_height = zone_heights[i]
            zone_position = below_zone_y
            actual_zone_height = min(zone_height, 413 - below_zone_y)

            # if the current zone and previous zone have the same damage, merge them
            if i != 0 and damage_sequence[i-1] == damage:
                self.actions[0]["zones"][-1]["height"] += actual_zone_height

            # create a new zone
            else:
                self.actions[0]["zones"].append({
                    "damage": damage,
                    "position": zone_position,
                    "height": actual_zone_height
                })
            below_zone_y += zone_height
            if below_zone_y >= 413:
                break

        # fill the remaining space at the bottom with a 1 damage zone
        if below_zone_y < 413:
            if damage_sequence[-1] == 1:
                self.actions[0]["zones"][-1]["height"] += 413 - below_zone_y
            else:
                self.actions[0]["zones"].append({
                    "damage": 1,
                    "position": below_zone_y,
                    "height": 413 - below_zone_y
                })

    def update_gun_aiming(self, active_bot, chosen_action):
        if self == active_bot and chosen_action == "Left Gun" and self.actions[0]["aiming_unlocked"]:

            # move the marker down
            if self.actions[0]["marker_direction"] == "Down":
                self.actions[0]["marker_pos"] += self.actions[0]["marker_speed"]
                # change marker direction when it reaches the bottom
                if self.actions[0]["marker_pos"] > 413:
                    self.actions[0]["marker_pos"] = 413
                    self.actions[0]["marker_direction"] = "Up"

            # move the marker up
            elif self.actions[0]["marker_direction"] == "Up":
                self.actions[0]["marker_pos"] -= self.actions[0]["marker_speed"]
                # change marker direction when it reaches the top
                if self.actions[0]["marker_pos"] < 40:
                    self.actions[0]["marker_pos"] = 40
                    self.actions[0]["marker_direction"] = "Down"

    def draw_gun_aiming(self, screen, font_cache, text_cache, active_bot, chosen_action):
        if self == active_bot and chosen_action == "Left Gun" and self.actions[0]["aiming_unlocked"]:

            # draw aiming box background
            pygame.draw.rect(screen, self.box_background_color, (20, 20, 105, 413))
            pygame.draw.rect(screen, (255, 255, 255), (20, 20, 105, 413), 3)
    
            # colors for each damage zone
            zone_colors = {
                1: (150, 200, 255),
                2: (125, 175, 255),
                3: (100, 150, 255),
                4: (75, 125, 255),
                5: (50, 100, 255)
            }
    
            # draw each damage zone
            for zone in self.actions[0]["zones"]:
                pygame.draw.rect(screen, zone_colors[zone["damage"]], (40, zone["position"], 50, zone["height"]))
                zone_text = dynamic_text(font_cache, text_cache, f"{zone['damage'] + self.actions[0]['extra_damage']}", 50, zone["height"], (255, 255, 255))
                zone_text_rect = zone_text.get_rect(center=(100, (zone["position"] + zone["height"] // 2) + 1))
                screen.blit(zone_text, zone_text_rect)
            pygame.draw.rect(screen, (255, 255, 255), (40, 40, 50, 373), 1)
    
            # draw marker line
            pygame.draw.line(screen, (255, 255, 255), (40, self.actions[0]["marker_pos"]), (89, self.actions[0]["marker_pos"]), 3)

class HealerBot(StoryBot):
    def __init__(self, x, y):
        super().__init__(x, y)

        # healer bot specific info
        self.name = "Healer Bot"
        self.description = "A bot thats been infused with healing magic."

        # colors
        self.box_background_color = (50, 200, 50)
        self.button_color = (100, 230, 100)
        self.button_hover_color = (150, 250, 150)
        self.text_used_color = (150, 250, 150)

        # images
        self.idle_images_path = [
            "assets/bots/healer_bot/healer_bot_idle_1.png",
            "assets/bots/healer_bot/healer_bot_idle_3.png",
            "assets/bots/healer_bot/healer_bot_idle_2.png",
            "assets/bots/healer_bot/healer_bot_idle_3.png",
            "assets/bots/healer_bot/healer_bot_idle_4.png",
            "assets/bots/healer_bot/healer_bot_idle_3.png",
            "assets/bots/healer_bot/healer_bot_idle_5.png",
            "assets/bots/healer_bot/healer_bot_idle_3.png"
        ]
        self.active_image_path = "assets/bots/healer_bot/healer_bot_active.png"
        self.hurt_image_path = "assets/bots/healer_bot/healer_bot_hurt.png"
        self.dead_image_path = "assets/bots/healer_bot/healer_bot_dead.png"
        self.mini_image_path = "assets/bots/healer_bot/healer_bot_idle_3.png"

        # action dictionary
        self.actions = [
            {
                "name": "Heal",
                "heal": 1,
                "used": False,
                "target_state": "Target Bot",
                "image_path": "assets/bots/healer_bot/healer_bot_heal.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/healer_bot/healer_bot_heal_sound.ogg"),
                "description": "Heals a friendly bot.",
                "scroll": 65,
                "projectile_offset": (0, 0)
            }
        ]

    def save_data(self, saved_data):
        # save bot action data
        saved_data["story_mode"]["checkpoint"]["player_bots"]["Healer Bot"] = {
            0: {
                "heal": self.actions[0]["heal"]
            }
        }

    def perform_action(self, active_effects, target_char, chosen_action):
        # perform action on target character based on which action is chosen
        if chosen_action == "Heal":
            target_char.real_health += self.actions[0]["heal"]
            active_effects.append(HealProjectile((0, 255, 0), self, target_char, self.actions[0]["projectile_offset"], self.actions[0]["heal"], "Bot", False))
            self.actions[0]["sound"].play()

    def lore_stats_text(self, lore, action):
        # add action stats to lore text
        if action["name"] == "Heal":
            lore.append((f"Heal: {action['heal']}", "normal"))

class ElectricBot(StoryBot):
    def __init__(self, x, y):
        super().__init__(x, y)

        # electric bot specific info
        self.name = "Electric Bot"
        self.description = "A bot full of electricity."

        # colors
        self.box_background_color = (200, 200, 0)
        self.button_color = (220, 220, 50)
        self.button_hover_color = (240, 240, 100)
        self.text_used_color = (255, 240, 100)

        # images
        self.idle_images_path = [
            "assets/bots/electric_bot/electric_bot_idle_1.png",
            "assets/bots/electric_bot/electric_bot_idle_2.png"
        ]
        self.active_image_path = "assets/bots/electric_bot/electric_bot_active.png"
        self.hurt_image_path = "assets/bots/electric_bot/electric_bot_hurt.png"
        self.dead_image_path = "assets/bots/electric_bot/electric_bot_dead.png"
        self.mini_image_path = "assets/bots/electric_bot/electric_bot.png"
        self.regular_image_path = "assets/bots/electric_bot/electric_bot.png"

        # action dictionary
        self.actions = [
            {
                "name": "Lightning",
                "damage": 1,
                "chain_amount": 2,
                "used": False,
                "target_state": "Target Enemy",
                "image_path": "assets/bots/electric_bot/electric_bot_lightning.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/electric_bot/electric_bot_lightning_sound.ogg"),
                "description": "Shoots a lightning bolt that chains between enemies dealing damage.",
                "scroll": 65,
                "projectile_offset": (0, 0)
            }
        ]

    def load_images(self):
        super().load_images()

        # load bot regular image
        self.regular_image = pygame.image.load(self.regular_image_path).convert_alpha()

    def save_data(self, saved_data):
        # save bot action data
        saved_data["story_mode"]["checkpoint"]["player_bots"]["Electric Bot"] = {
            0: {
                "damage": self.actions[0]["damage"],
                "chain_amount": self.actions[0]["chain_amount"]
            }
        }

    def perform_action(self, player_bots, enemy_goons, active_effects, target_char, chosen_action):
        # perform action on target character based on which action is chosen
        if chosen_action == "Lightning":
            self.actions[0]["sound"].play()
            goons_hit = []

            # damage on target goon
            damage, reduction = self.damage_calculations(target_char, self.actions[0]["damage"])
            target_char.take_damage(player_bots, enemy_goons, active_effects, damage, reduction)
            goons_hit.append(target_char)
            active_effects.append(LightningProjectile((self.rect.centerx + self.actions[0]["projectile_offset"][0], self.rect.centery + self.actions[0]["projectile_offset"][1]), (target_char.rect.centerx, target_char.rect.centery), "Initial"))

            # chain damage on other goons
            for _ in range(self.actions[0]["chain_amount"] - 1):

                # find valid targets to damage
                valid_targets = []
                for goon in enemy_goons:
                    if goon.real_health > 0 and goon not in goons_hit:
                        valid_targets.append(goon)

                # chain to a random valid target
                if valid_targets:
                    next_target = random.choice(valid_targets)
                    damage, reduction = self.damage_calculations(next_target, self.actions[0]["damage"])
                    next_target.take_damage(player_bots, enemy_goons, active_effects, damage, reduction)
                    goons_hit.append(next_target)
                    active_effects.append(LightningProjectile((goons_hit[-2].rect.centerx, goons_hit[-2].rect.centery), (next_target.rect.centerx, next_target.rect.centery), "Chained"))

    def lore_stats_text(self, lore, action):
        # add action stats to lore text
        if action["name"] == "Lightning":
            lore.append((f"Damage: {action['damage']}", "normal"))
            lore.append((f"Chains: {action['chain_amount']}", "normal"))

# ------------------------------
# ENDLESS BOT CLASSES
# ------------------------------

class RicoBot(Bot):
    def __init__(self, x, y):
        super().__init__(x, y)

        # rico bot specific info
        self.name = "Rico Bot"
        self.description = "A bot that just loves balls."

        # colors
        self.box_background_color = (50, 200, 50)
        self.button_color = (100, 230, 100)
        self.button_hover_color = (150, 250, 150)
        self.text_used_color = (150, 250, 150)

        # images
        self.idle_images_path = [
            "assets/bots/rico_bot/rico_bot_idle_1.png",
            "assets/bots/rico_bot/rico_bot_idle_2.png",
            "assets/bots/rico_bot/rico_bot_idle_3.png",
            "assets/bots/rico_bot/rico_bot_idle_4.png",
            "assets/bots/rico_bot/rico_bot_idle_5.png",
            "assets/bots/rico_bot/rico_bot_idle_4.png",
            "assets/bots/rico_bot/rico_bot_idle_3.png",
            "assets/bots/rico_bot/rico_bot_idle_2.png"
        ]
        self.active_image_path = "assets/bots/rico_bot/rico_bot_active.png"
        self.hurt_image_path = "assets/bots/rico_bot/rico_bot_hurt.png"
        self.dead_image_path = "assets/bots/rico_bot/rico_bot_dead.png"

        # action dictionary
        self.actions = [
            {
                "name": "Heal",
                "heal": 1,
                "cleanse_unlocked": False,
                "used": False,
                "target_state": "Target Bot",
                "image_path": "assets/bots/rico_bot/rico_bot_heal.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/rico_bot/rico_bot_heal_sound.ogg"),
                "description": "Shoots a healing ball that heals a friendly bot.",
                "scroll": 65,
                "projectile_offset": (37, -21)
            },
            {
                "name": "Bounce",
                "damage": 1,
                "bounce_amount": 2,
                "used": False,
                "target_state": "Target Enemy",
                "image_path": "assets/bots/rico_bot/rico_bot_bounce.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/rico_bot/rico_bot_bounce_sound.ogg"),
                "description": "Shoots a bouncy ball that bounces between enemies dealing damage.",
                "scroll": 155,
                "projectile_offset": (35, -20)
            }
        ]
    
    def perform_action(self, active_effects, target_char, chosen_action):
        # perform action on target character based on which action is chosen
        if chosen_action == "Heal":
            target_char.real_health += self.actions[0]["heal"]
            active_effects.append(HealProjectile((0, 255, 0), self, target_char, self.actions[0]["projectile_offset"], self.actions[0]["heal"], "Bot", self.actions[0]["cleanse_unlocked"]))
            self.actions[0]["sound"].play()
        elif chosen_action == "Bounce":
            damage, reduction = self.damage_calculations(target_char, self.actions[1]["damage"])
            active_effects.append(BounceProjectile((0, 255, 0), self, target_char, self.actions[1]["projectile_offset"], damage, "Bot", reduction, self.actions[1]["damage"], self.actions[1]["bounce_amount"] - 1, []))
            self.actions[1]["sound"].play()

    def lore_stats_text(self, lore, action):
        # add action stats to lore text
        if action["name"] == "Heal":
            lore.append((f"Heal: {action['heal']}", "normal"))
            if action["cleanse_unlocked"]:
                lore.append(("Cleanse is unlocked, healing ball now also removes all negative", "less"))
                lore.append(("effects.", "normal"))
        elif action["name"] == "Bounce":
            lore.append((f"Bounces: {action['bounce_amount']}", "normal"))
            lore.append((f"Damage: {action['damage']}", "normal"))

class ModBot(Bot):
    def __init__(self, x, y):
        super().__init__(x, y)

        # mod bot specific info
        self.name = "Mod Bot"
        self.description = "A bot full of mod power."

        # colors
        self.box_background_color = (100, 100, 100)
        self.button_color = (150, 150, 150)
        self.button_hover_color = (200, 200, 200)
        self.text_used_color = (190, 190, 190)

        # images
        self.idle_images_path = [
            "assets/bots/mod_bot/mod_bot_idle_1.png",
            "assets/bots/mod_bot/mod_bot_idle_2.png",
            "assets/bots/mod_bot/mod_bot_idle_3.png",
            "assets/bots/mod_bot/mod_bot_idle_4.png",
            "assets/bots/mod_bot/mod_bot_idle_5.png",
            "assets/bots/mod_bot/mod_bot_idle_4.png",
            "assets/bots/mod_bot/mod_bot_idle_3.png",
            "assets/bots/mod_bot/mod_bot_idle_2.png"
        ]
        self.active_image_path = "assets/bots/mod_bot/mod_bot_active.png"
        self.hurt_image_path = "assets/bots/mod_bot/mod_bot_hurt.png"
        self.dead_image_path = "assets/bots/mod_bot/mod_bot_dead.png"
        
        # action dictionary
        self.actions = [
            {
                "name": "Percentage",
                "damage": 0.1,
                "used": False,
                "target_state": "Target Enemy",
                "image_path": "assets/bots/mod_bot/mod_bot_percentage.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/mod_bot/mod_bot_percentage_sound.ogg"),
                "description": "Shoots a percentage projectile that damages an enemy. The amount of damage is based on the percentage of the enemy's current health. The amount of damage is rounded down with a minimum of 1 damage.",
                "scroll": 65,
                "projectile_offset": (-22, -26)
            },
            {
                "name": "Shield",
                "shield": 0.9,
                "used": False,
                "target_state": "Target Bot",
                "image_path": "assets/bots/mod_bot/mod_bot_shield.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/mod_bot/mod_bot_shield_sound.ogg"),
                "description": "Shoots a shield projectile that creates a shield around a friendly bot. The shield reduces enemy damage for one round. The damage taken is rounded up.",
                "scroll": 215,
                "projectile_offset": (21, 19)
            }
        ]

    def perform_action(self, active_effects, target_char, chosen_action):
        # perform action on target character based on which action is chosen
        if chosen_action == "Percentage":
            percentage_damage = max(1, int(target_char.real_health * self.actions[0]["damage"]))
            damage, reduction = self.damage_calculations(target_char, percentage_damage)
            active_effects.append(PercentageProjectile((200, 200, 200), self, target_char, self.actions[0]["projectile_offset"], damage, reduction, "Damage"))
            self.actions[0]["sound"].play()
        elif chosen_action == "Shield":
            active_effects.append(ShieldProjectile((200, 200, 200), self, target_char, self.actions[1]["projectile_offset"], self.actions[1]["shield"]))
            self.actions[1]["sound"].play()

    def lore_stats_text(self, lore, action):
        # add action stats to lore text
        if action["name"] == "Percentage":
            lore.append((f"Damage: {int(action['damage'] * 100)}%", "normal"))
        elif action["name"] == "Shield":
            lore.append((f"Damage Reduction: {round((1-action['shield']) * 100)}%", "normal"))

class ElementalBot(Bot):
    def __init__(self, x, y):
        super().__init__(x, y)

        # elemental bot specific info
        self.name = "Elemental Bot"
        self.description = "A bot that can manipulate the elements."

        # colors
        self.box_background_color = (150, 0, 150)
        self.button_color = (200, 50, 200)
        self.button_hover_color = (250, 100, 250)
        self.text_used_color = (225, 100, 225)

        # images
        self.idle_images_path = [
            "assets/bots/elemental_bot/elemental_bot_idle_1.png",
            "assets/bots/elemental_bot/elemental_bot_idle_2.png",
            "assets/bots/elemental_bot/elemental_bot_idle_3.png",
            "assets/bots/elemental_bot/elemental_bot_idle_4.png",
            "assets/bots/elemental_bot/elemental_bot_idle_5.png",
            "assets/bots/elemental_bot/elemental_bot_idle_4.png",
            "assets/bots/elemental_bot/elemental_bot_idle_3.png",
            "assets/bots/elemental_bot/elemental_bot_idle_2.png"
        ]
        self.active_image_path = "assets/bots/elemental_bot/elemental_bot_active.png"
        self.hurt_image_path = "assets/bots/elemental_bot/elemental_bot_hurt.png"
        self.dead_image_path = "assets/bots/elemental_bot/elemental_bot_dead.png"

        # action dictionary
        self.actions = [
            {
                "name": "Fire",
                "damage": 1,
                "fire_rounds_amount": 2,
                "used": False,
                "target_state": "Target Enemy",
                "image_path": "assets/bots/elemental_bot/elemental_bot_fire.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/elemental_bot/elemental_bot_fire_sound.ogg"),
                "description": "Shoots a fire projectile at an enemy. Sets the enemy on fire, dealing damage over time. The fire does damage at the end of the round. Fire damage ignores effects.",
                "scroll": 65,
                "projectile_offset": (-22, 11)
            },
            {
                "name": "Ice",
                "ice_hits_needed": 3,
                "used": False,
                "target_state": "Target Enemy",
                "image_path": "assets/bots/elemental_bot/elemental_bot_ice.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/elemental_bot/elemental_bot_ice_sound.ogg"),
                "description": "Shoots an ice projectile at an enemy. After the enemy has been hit multiple times, it will be frozen and cannot attack for a round.",
                "scroll": 220,
                "projectile_offset": (10, 13)
            }
        ]
    
    def perform_action(self, active_effects, target_char, chosen_action):
        # perform action on target character based on which action is chosen
        if chosen_action == "Fire":
            active_effects.append(LinearProjectile((255, 0, 0), self, target_char, self.actions[0]["projectile_offset"], self.actions[0]["fire_rounds_amount"], 0, "Fire"))
            self.actions[0]["sound"].play()
        elif chosen_action == "Ice":
            active_effects.append(LinearProjectile((0, 255, 255), self, target_char, self.actions[1]["projectile_offset"], self.actions[1]["ice_hits_needed"], 0, "Ice"))
            self.actions[1]["sound"].play()

    def lore_stats_text(self, lore, action):
        # add action stats to lore text
        if action["name"] == "Fire":
            lore.append((f"Fire Rounds: {action['fire_rounds_amount']}", "normal"))
            lore.append((f"Damage: {action['damage']}", "normal"))
        elif action["name"] == "Ice":
            lore.append((f"Ice Hits Needed: {action['ice_hits_needed']}", "normal"))

class LazerBot(Bot):
    def __init__(self, x, y):
        super().__init__(x, y)

        # lazer bot specific info
        self.name = "Lazer Bot"
        self.description = "A bot with the coolest laser powers."

        # colors
        self.box_background_color = (255, 50, 200)
        self.button_color = (255, 125, 225)
        self.button_hover_color = (255, 175, 245)
        self.text_used_color = (255, 175, 225)

        # images
        self.idle_images_path = [
            "assets/bots/lazer_bot/lazer_bot_idle_1.png",
            "assets/bots/lazer_bot/lazer_bot_idle_2.png",
            "assets/bots/lazer_bot/lazer_bot_idle_3.png",
            "assets/bots/lazer_bot/lazer_bot_idle_4.png",
            "assets/bots/lazer_bot/lazer_bot_idle_5.png",
            "assets/bots/lazer_bot/lazer_bot_idle_4.png",
            "assets/bots/lazer_bot/lazer_bot_idle_3.png",
            "assets/bots/lazer_bot/lazer_bot_idle_2.png"
        ]
        self.active_image_path = "assets/bots/lazer_bot/lazer_bot_active.png"
        self.hurt_image_path = "assets/bots/lazer_bot/lazer_bot_hurt.png"
        self.dead_image_path = "assets/bots/lazer_bot/lazer_bot_dead.png"

        # action dictionary
        self.actions = [
            {
                "name": "Pierce",
                "damage": 1,
                "used": False,
                "target_state": "Target Line",
                "image_path": "assets/bots/lazer_bot/lazer_bot_pierce.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/lazer_bot/lazer_bot_pierce_sound.ogg"),
                "description": "Fires a laser beam that can pierce through multiple enemies in a straight line. The laser beam can be aimed with the mouse position. Click to fire the laser beam and all enemies in the line will take damage. You can move lazer bot up and down by dragging it. Move lazer bot to have better aim with the laser beam.",
                "scroll": 65,
                "projectile_offset": (11, -1)
            },
            {
                "name": "Barrage",
                "damage": 1,
                "barrage_charge": 0,
                "barrage_charge_needed": 20,
                "used": True,
                "target_state": "Target Enemy",
                "image_path": "assets/bots/lazer_bot/lazer_bot_barrage.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/lazer_bot/lazer_bot_barrage_sound.ogg"),
                "description": "Fires a laser beam at every enemy in the battle. This action can only be used after charging up the barrage. Each enemy hit with the Pierce action will charge up the barrage.",
                "scroll": 275,
                "projectile_offset": (-12, -8)
            }
        ]

    def reset_actions(self):
        # reset actions for the next turn
        self.acted = False
        self.actions[0]["used"] = False

        # check if barrage has enough charge and reset it also if it does
        if self.actions[1]["barrage_charge"] >= self.actions[1]["barrage_charge_needed"]:
            self.actions[1]["used"] = False

    def perform_action(self, player_bots, enemy_goons, active_effects, target_list, chosen_action, laser_end):
        # perform action on target characters based on which action is chosen
        if chosen_action == "Pierce":

            # create laser projectile and damage all enemies hit by the laser
            active_effects.append(LaserProjectile((self.rect.centerx + self.actions[0]["projectile_offset"][0], self.rect.centery + self.actions[0]["projectile_offset"][1]), laser_end))
            self.actions[0]["sound"].play()
            for enemy in target_list:
                damage, reduction = self.damage_calculations(enemy, self.actions[0]["damage"])
                enemy.take_damage(player_bots, enemy_goons, active_effects, damage, reduction)
                self.actions[1]["barrage_charge"] += 1

            # check if barrage is charged and reset used status if it is
            if self.actions[1]["barrage_charge"] >= self.actions[1]["barrage_charge_needed"] and self.actions[1]["used"]:
                self.actions[1]["used"] = False
                active_effects.append(FloatingText((255, 50, 255), self.rect.x, self.rect.top - 20, "Barrage Ready!"))
        
        elif chosen_action == "Barrage":

            # damage all enemies on the field and reset barrage charge
            self.actions[1]["barrage_charge"] -= self.actions[1]["barrage_charge_needed"]
            for enemy in target_list:
                if enemy.real_health > 0:
                    damage, reduction = self.damage_calculations(enemy, self.actions[1]["damage"])
                    enemy.take_damage(player_bots, enemy_goons, active_effects, damage, reduction)
                    active_effects.append(LaserProjectile((self.rect.centerx + self.actions[1]["projectile_offset"][0], self.rect.centery + self.actions[1]["projectile_offset"][1]), (enemy.rect.centerx, enemy.rect.centery)))
                    self.actions[1]["sound"].play()

    def lore_stats_text(self, lore, action):
        # add action stats to lore text
        if action["name"] == "Pierce":
            lore.append((f"Damage: {action['damage']}", "normal"))
        elif action["name"] == "Barrage":
            lore.append((f"Damage: {action['damage']}", "normal"))
            lore.append((f"Current Charge: {action['barrage_charge']}", "normal"))
            lore.append((f"Charge Needed: {action['barrage_charge_needed']}", "normal"))

    def draw_laser(self, screen, enemy_goons, battle_state):
        # draw the laser if lazer bot is not moving and mouse is to the right of lazer bot
        mouse_pos = pygame.mouse.get_pos()
        if battle_state == "Target Line" and mouse_pos[0] > self.rect.centerx + self.actions[0]["projectile_offset"][0]:

            # calculate the start position, end position, and direction of the laser beam based on the mouse position and lazer bot's position
            start_x = self.rect.centerx + self.actions[0]["projectile_offset"][0]
            start_y = self.rect.centery + self.actions[0]["projectile_offset"][1]
            direction_x = mouse_pos[0] - start_x
            direction_y = mouse_pos[1] - start_y
            length = (direction_x ** 2 + direction_y ** 2) ** 0.5
            end_x = start_x + direction_x / length * 1000
            end_y = start_y + direction_y / length * 1000

            # draw highlight over all enemies being hit by the laser
            for enemy in enemy_goons:
                if enemy.real_health > 0 and enemy.rect.clipline(start_x, start_y, end_x, end_y):
                    pygame.draw.rect(screen, (255, 0, 0), enemy.rect, 3)

            # draw the laser beam
            pygame.draw.line(screen, (255, 50, 255), (start_x, start_y), (end_x, end_y), 3)

class ChaosBot(Bot):
    def __init__(self, x, y):
        super().__init__(x, y)

        # chaos bot specific info
        self.name = "Chaos Bot"
        self.description = "A bot full of powerful chaos, use carefully."

        # colors
        self.box_background_color = (255, 155, 0)
        self.button_color = (255, 205, 100)
        self.button_hover_color = (255, 230, 175)
        self.text_used_color = (255, 230, 175)

        # images
        self.idle_images_path = [
            "assets/bots/chaos_bot/chaos_bot_idle_1.png",
            "assets/bots/chaos_bot/chaos_bot_idle_2.png",
            "assets/bots/chaos_bot/chaos_bot_idle_3.png",
            "assets/bots/chaos_bot/chaos_bot_idle_4.png",
            "assets/bots/chaos_bot/chaos_bot_idle_5.png"
        ]
        self.active_image_path = "assets/bots/chaos_bot/chaos_bot_active.png"
        self.hurt_image_path = "assets/bots/chaos_bot/chaos_bot_hurt.png"
        self.dead_image_path = "assets/bots/chaos_bot/chaos_bot_dead.png"

        # action dictionary
        self.actions = [
            {
                "name": "Random",
                "min_power": 1,
                "max_power": 5,
                "used": False,
                "target_state": "Target Any",
                "image_path": "assets/bots/chaos_bot/chaos_bot_random.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/chaos_bot/chaos_bot_random_sound.ogg"),
                "description": "Shoots a glitchy projectile that can heal a friendly bot or damage an enemy. The amount of healing or damage is random.",
                "scroll": 65,
                "projectile_offset": (-6, 6)
            },
            {
                "name": "Barrier",
                "block": 10,
                "used": False,
                "target_state": "Target Bot",
                "image_path": "assets/bots/chaos_bot/chaos_bot_barrier.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/chaos_bot/chaos_bot_barrier_sound.ogg"),
                "description": "Shoots a glitchy projectile that creates a barrier around a friendly bot. The barrier has a chance to block enemy damage for one round.",
                "scroll": 200,
                "projectile_offset": (-5, 6)
            }
        ]

    def update_idle_animation(self):
        # update idle animation to be random when character is alive and doing nothing
        if self.visual_health > 0:
            self.animation_timer += 1
            if self.animation_timer >= self.animation_speed:
                self.animation_timer = 0
                self.current_frame = random.randint(0, len(self.idle_images) - 1)

    def perform_action(self, active_effects, target_char, chosen_action):
        # perform action on target character based on which action is chosen
        if chosen_action == "Random":

            # damage enemy or heal bot
            random_amount = random.randint(self.actions[0]["min_power"], self.actions[0]["max_power"])
            self.actions[0]["sound"].play()
            if isinstance(target_char, Bot):
                target_char.real_health += random_amount
                active_effects.append(GlitchyHealProjectile((255, 155, 0), self, target_char, self.actions[0]["projectile_offset"], random_amount))
            else:
                damage, reduction = self.damage_calculations(target_char, random_amount)
                active_effects.append(GlitchyDamageProjectile((255, 155, 0), self, target_char, self.actions[0]["projectile_offset"], damage, reduction))
                
        elif chosen_action == "Barrier":
            active_effects.append(GlitchyBlockProjectile((255, 155, 0), self, target_char, self.actions[1]["projectile_offset"], self.actions[1]["block"]))
            self.actions[1]["sound"].play()

    def lore_stats_text(self, lore, action):
        # add action stats to lore text
        if action["name"] == "Random":
            lore.append((f"Min Power: {action['min_power']}", "normal"))
            lore.append((f"Max Power: {action['max_power']}", "normal"))
        elif action["name"] == "Barrier":
            lore.append((f"Block Chance: {action['block']}%", "normal"))

class DuploBot(Bot):
    def __init__(self, x, y):
        super().__init__(x, y)

        # duplo bot specific info
        self.name = "Duplo Bot"
        self.description = "A bot made of doubling power."

        # colors
        self.box_background_color = (200, 200, 0)
        self.button_color = (220, 220, 50)
        self.button_hover_color = (240, 240, 100)
        self.text_used_color = (255, 240, 100)

        # images
        self.idle_images_path = [
            "assets/bots/duplo_bot/duplo_bot_idle_1.png",
            "assets/bots/duplo_bot/duplo_bot_idle_2.png",
            "assets/bots/duplo_bot/duplo_bot_idle_3.png",
            "assets/bots/duplo_bot/duplo_bot_idle_4.png",
            "assets/bots/duplo_bot/duplo_bot_idle_5.png"
        ]
        self.active_image_path = "assets/bots/duplo_bot/duplo_bot_active.png"
        self.hurt_image_path = "assets/bots/duplo_bot/duplo_bot_hurt.png"
        self.dead_image_path = "assets/bots/duplo_bot/duplo_bot_dead.png"

        # action dictionary
        self.actions = [
            {
                "name": "Charge",
                "damage": 1,
                "projectile_radius": 2,
                "used": False,
                "target_state": "Target Enemy or Self",
                "image_path": "assets/bots/duplo_bot/duplo_bot_charge.png",
                "image": None,
                "sound_charge": pygame.mixer.Sound("assets/bots/duplo_bot/duplo_bot_charge_charge_sound.ogg"),
                "sound_attack": pygame.mixer.Sound("assets/bots/duplo_bot/duplo_bot_charge_attack_sound.ogg"),
                "description": "Charge or attack. Click on Duplo Bot to charge. Charging doubles the damage. Click on an enemy to attack. The damage will reset to 1 after attacking.",
                "scroll": 65,
                "projectile_offset": (26, -28)
            },
            {
                "name": "Mark",
                "mark_hits_needed": 2,
                "double_gears_unlocked": False,
                "used": False,
                "target_state": "Target Enemy",
                "image_path": "assets/bots/duplo_bot/duplo_bot_mark.png",
                "image": None,
                "sound": pygame.mixer.Sound("assets/bots/duplo_bot/duplo_bot_mark_sound.ogg"),
                "description": "Shoots a marker at an enemy. After the enemy has been hit multiple times, it will be marked and take double damage from all sources for a round.",
                "scroll": 195,
                "projectile_offset": (26, -28)
            }
        ]

    def perform_action(self, active_effects, target_char, chosen_action):
        # perform action on target character based on which action is chosen
        if chosen_action == "Charge":

            # if target character is self, increase damage
            if target_char == self:
                self.actions[0]["damage"] *= 2
                self.actions[0]["projectile_radius"] += 2
                text = "Charged!"
                text_width = len(text) * 10
                text_x = random.randint(self.rect.left, self.rect.right - text_width)
                active_effects.append(FloatingText((255, 255, 0), text_x, self.rect.top + 10, text))
                self.actions[0]["sound_charge"].play()

            # if target character is an enemy, deal damage and reset damage
            else:
                damage, reduction = self.damage_calculations(target_char, self.actions[0]["damage"])
                active_effects.append(ChargeProjectile((255, 255, 0), self, target_char, self.actions[0]["projectile_offset"], damage, reduction, "Damage", self.actions[0]["projectile_radius"]))
                self.actions[0]["sound_attack"].play()
                self.actions[0]["damage"] = 1
                self.actions[0]["projectile_radius"] = 2

        elif chosen_action == "Mark":
            active_effects.append(MarkProjectile((255, 255, 0), self, target_char, self.actions[1]["projectile_offset"], self.actions[1]["mark_hits_needed"], 0, "Mark"))
            self.actions[1]["sound"].play()

    def lore_stats_text(self, lore, action):
        # add action stats to lore text
        if action["name"] == "Charge":
            lore.append((f"Damage: {action['damage']}", "normal"))
        elif action["name"] == "Mark":
            lore.append((f"Mark Hits Needed: {action['mark_hits_needed']}", "normal"))
            if action["double_gears_unlocked"]:
                lore.append(("Double Gears is unlocked, marked goons will drop double gears.", "normal"))
