# characters.py

# import libraries
import pygame
import random
import math

# import game modules
from .helper import wrap_text, render_text
from .effects import FloatingText

# ------------------------------
# CHARACTER CLASS
# ------------------------------

class Character:
    def __init__(self, x, y):
        # basic character info
        self.rect = pygame.Rect(x, y, 100, 100)

        # status effects
        self.fire_rounds = 0
        self.ice_hits = 0
        self.frozen_rounds = 0
        self.mark_hits = 0
        self.marked_rounds = 0
        self.marked_gears = False
        self.nerf = 0
        self.nerf_rounds = 0
        self.block = 0
        self.block_rounds = 0
        self.reduction_shield = 0
        self.reduction_shield_rounds = 0

        # animation
        self.animation_timer = 0
        self.animation_speed = 15
        self.hurt_timer = 0
        self.shake_x = 0

        # sound effects
        self.damage_sound = pygame.mixer.Sound("assets/characters/take_damage_sound.ogg")
        self.blocked_sound = pygame.mixer.Sound("assets/characters/blocked_sound.ogg")
        self.heal_sound = pygame.mixer.Sound("assets/characters/take_heal_sound.ogg")
        self.fire_sound = pygame.mixer.Sound("assets/characters/apply_fire_sound.ogg")
        self.ice_sound = pygame.mixer.Sound("assets/characters/apply_ice_sound.ogg")
        self.mark_sound = pygame.mixer.Sound("assets/characters/apply_mark_sound.ogg")

    def damage_calculations(self, target, damage):
        # calculate damage amount based on target block chance
        if target.block > 0:
            block_roll = random.randint(1, 100)
            if block_roll <= target.block:
                return 0, 0

        # calculate damage output if nerfed
        if self.nerf > 0:
            damage -= self.nerf
            if damage <= 0:
                damage = 1

        # double damage if target is marked
        if target.marked_rounds > 0:
            damage *= 2
        
        # reduce damage if target has shield active
        if target.reduction_shield > 0:
            og_damage = damage
            damage = math.ceil(damage * target.reduction_shield)
            reduction = og_damage - damage
        else:
            reduction = 0

        # reduce target real health
        target.real_health -= damage

        # spiteful goon remembers last attacker
        if target.name == "Spiteful Goon":
            target.last_attacker = self

        return damage, reduction

    def take_damage(self, player_bots, enemy_goons, active_effects, damage, reduction):
        # reduce health
        if self.real_health < 0:
            self.real_health = 0
        self.visual_health -= damage
        if self.visual_health <= 0:
            self.visual_health = 0

            # if character dies while being marked, the gears reward is doubled
            if self.marked_rounds > 0:
                for bot in player_bots:
                    if bot.name == "Duplo Bot" and bot.actions[1]["double_gears_unlocked"]:
                        self.marked_gears = True

        # text animation
        if damage == 0:
            self.blocked_sound.play()
            text = "Blocked!"
            color = (255, 155, 0)
        else:
            self.hurt_timer = 30
            self.damage_sound.play()
            text = f"-{damage}"
            color = (255, 0, 0)
        text_width = len(text) * 10
        text_x = random.randint(self.rect.left, self.rect.right - text_width)
        active_effects.append(FloatingText(color, text_x, self.rect.top + 10, text))

        # reduction text animation
        if reduction > 0:
            reduction_text = f"{reduction} reduced"
            reduction_text_width = len(reduction_text) * 10
            reduction_text_x = random.randint(self.rect.left, self.rect.right - reduction_text_width)
            active_effects.append(FloatingText((200, 200, 200), reduction_text_x, self.rect.top + 30, reduction_text))

        # if goon is dead and quantumized, perform a final attack on all targets
        if self.character_type == "Goon" and self.visual_health == 0 and self.quantumized:
            if self.target == "Bot":
                if self.name == "Spiteful Goon":
                    self.perform_attack(active_effects, self.last_attacker)
                else:
                    for bot in player_bots:
                        if bot.real_health > 0:
                            self.perform_attack(active_effects, bot)
            elif self.target == "Goon":
                for goon in enemy_goons:
                    if goon.real_health > 0:
                        self.perform_attack(active_effects, goon)

        # if goon is dead and has a death ability, perform the ability
        if self.character_type == "Goon" and self.visual_health == 0 and self.has_death_ability:
            self.has_death_ability = False
            self.perform_death_ability(enemy_goons)

    def take_heal(self, active_effects, amount):
        # increase health
        self.visual_health += amount
        self.heal_sound.play()

        # text animation
        text_x = random.randint(self.rect.left, self.rect.right - 30)
        active_effects.append(FloatingText((0, 255, 0), text_x, self.rect.top + 10, f"+{amount}"))

    def apply_fire(self, active_effects, fire_rounds_amount):
        # add fire rounds
        self.fire_rounds += fire_rounds_amount
        self.fire_sound.play()

        # text animation
        text = f"+{fire_rounds_amount} fire"
        text_width = len(text) * 10
        text_x = random.randint(self.rect.left, self.rect.right - text_width)
        active_effects.append(FloatingText((255, 100, 0), text_x, self.rect.top + 10, text))

    def apply_ice(self, active_effects, ice_hits_needed):
        # add ice hits, freeze if enough hits, and display text animation
        self.ice_hits += 1
        if self.ice_hits >= ice_hits_needed:
            if self.character_type == "Bot":
                self.frozen_rounds = 2
                self.acted = True
            elif self.character_type == "Goon":
                self.frozen_rounds = 1
            self.ice_hits = 0
            text = "Frozen!"
        else:
            text = "+1 ice"
        text_width = len(text) * 10
        text_x = random.randint(self.rect.left, self.rect.right - text_width)
        active_effects.append(FloatingText((0, 255, 255), text_x, self.rect.top + 10, text))
        self.ice_sound.play()

    def apply_mark(self, active_effects, mark_hits_needed):
        # add mark hits, mark if enough hits, and display text animation
        self.mark_hits += 1
        if self.mark_hits >= mark_hits_needed:
            if self.character_type == "Bot":
                self.marked_rounds = 2
            elif self.character_type == "Goon":
                self.marked_rounds = 1
            self.mark_hits = 0
            text = "Marked!"
        else:
            text = "+1 mark"
        text_width = len(text) * 10
        text_x = random.randint(self.rect.left, self.rect.right - text_width)
        active_effects.append(FloatingText((255, 255, 0), text_x, self.rect.top + 10, text))
        self.mark_sound.play()

    def hurt_animations(self):
        # shake character when hurt
        if self.hurt_timer > 0:
            self.hurt_timer -= 1
            self.shake_x = random.randint(-5, 5)
        else:
            self.shake_x = 0

    def update_status_effects(self):
        # update being frozen
        if self.frozen_rounds > 0:
            self.frozen_rounds -= 1

        # update being marked
        if self.marked_rounds > 0:
            self.marked_rounds -= 1

        # update being nerfed
        if self.nerf_rounds > 0:
            self.nerf_rounds -= 1
            if self.nerf_rounds == 0:
                self.nerf = 0

        # update having a block barrier
        if self.block_rounds > 0:
            self.block_rounds -= 1
            if self.block_rounds == 0:
                self.block = 0

        # update having a reduction shield
        if self.reduction_shield_rounds > 0:
            self.reduction_shield_rounds -= 1
            if self.reduction_shield_rounds == 0:
                self.reduction_shield = 0

    def lore_text(self, fonts, lore):
        # add character name and description to lore text
        lore.append((f"Name: {self.name}", "normal"))
        description_lines = wrap_text(f"Description: {self.description}", fonts, 530)
        for i, line in enumerate(description_lines):
            if i == len(description_lines) - 1:
                lore.append((line, "normal"))
            else:
                lore.append((line, "less"))

    def draw(self, screen, fonts, text_cache):
        # draw character name
        name_text = render_text(fonts, text_cache, 24, self.name, (255, 255, 255))
        screen.blit(name_text, (self.rect.x, self.rect.y - 40))

        # draw character health
        health_text = render_text(fonts, text_cache, 24, f"HP: {self.visual_health}", (255, 255, 255))
        screen.blit(health_text, (self.rect.x, self.rect.y - 20))

        # draw character status effects
        if self.visual_health > 0:

            # draw overlay on character if frozen
            if self.frozen_rounds > 0:
                overlay = pygame.Surface((100, 100), pygame.SRCALPHA)
                overlay.fill((0, 255, 255, 100))
                screen.blit(overlay, self.rect)

            # draw overlay on character if on fire
            elif self.fire_rounds > 0:
                overlay = pygame.Surface((100, 100), pygame.SRCALPHA)
                overlay.fill((255, 0, 0, 100))
                screen.blit(overlay, self.rect)

            # draw number of fire rounds at bottom left of character
            if self.fire_rounds > 0:
                fire_text = render_text(fonts, text_cache, 24, f"{self.fire_rounds}", (255, 0, 0))
                screen.blit(fire_text, (self.rect.x + 2, self.rect.bottom - 16))

            # draw "M" if marked
            if self.marked_rounds > 0:
                mark_text = render_text(fonts, text_cache, 24, "M", (255, 255, 0))
                screen.blit(mark_text, (self.rect.x - 16, self.rect.y - 20))

            # draw "N" if nerfed
            if self.nerf_rounds > 0:
                nerf_text = render_text(fonts, text_cache, 24, "N", (255, 0, 0))
                screen.blit(nerf_text, (self.rect.x - 16, self.rect.y))

        # draw "M" if having marked gears reward
        if self.marked_gears:
            mark_text = render_text(fonts, text_cache, 24, "M", (255, 255, 200))
            screen.blit(mark_text, (self.rect.x - 16, self.rect.y - 20))
