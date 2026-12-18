# effects.py

# import libraries
import pygame
import random
import math

# import game modules
from .helper import render_text

# ------------------------------
# FLOATING TEXT CLASS
# ------------------------------

class FloatingText:
    def __init__(self, color, x, y, text):
        # floating text info
        self.color = color
        self.x = x
        self.y = y
        self.text = text
        self.timer = 120
        self.active = True
    
    def update(self):
        # move text up and decrease timer, disappear when timer runs out
        self.y -= 1
        self.timer -= 1
        if self.timer <= 0:
            self.active = False

    def draw(self, screen, fonts, text_cache):
        # draw the floating text that floats up and disappears
        floating_text = render_text(fonts, text_cache, 30, self.text, self.color)
        screen.blit(floating_text, (self.x, self.y))

# ------------------------------
# PROJECTILE CLASS
# ------------------------------

class Projectile:
    def __init__(self, color, source_char, target_char, projectile_offset, amount):
        # basic projectile info
        self.color = color
        self.source_char = source_char
        self.target_char = target_char
        self.projectile_offset = projectile_offset
        self.amount = amount
        self.active = True

        # calculate all of the projectile's movement info
        self.source_x = source_char.rect.centerx + projectile_offset[0]
        self.source_y = source_char.rect.centery + projectile_offset[1]
        self.target_x = target_char.rect.centerx
        self.target_y = target_char.rect.centery
        self.x = self.source_x
        self.y = self.source_y
        self.distance_x = self.target_x - self.source_x
        self.distance_y = self.target_y - self.source_y

# ------------------------------
# LINEAR PROJECTILE CLASSES
# ------------------------------

class LinearProjectile(Projectile):
    def __init__(self, color, source_char, target_char, projectile_offset, amount, reduction, projectile_type):
        super().__init__(color, source_char, target_char, projectile_offset, amount)

        # linear projectile specific info
        self.reduction = reduction
        self.projectile_type = projectile_type
        self.speed = 10
        self.distance = math.sqrt(self.distance_x ** 2 + self.distance_y ** 2)
        self.speed_x = self.distance_x / self.distance * self.speed
        self.speed_y = self.distance_y / self.distance * self.speed

        # sound effects
        self.nerf_sound = pygame.mixer.Sound("assets/characters/apply_nerf_sound.ogg")
    
    def update(self, player_bots, enemy_goons, active_effects):
        # move projectile towards target
        self.x += self.speed_x
        self.y += self.speed_y

        # damage or apply effect when projectile reaches
        if (self.speed_x > 0 and self.x >= self.target_x) or (self.speed_x < 0 and self.x <= self.target_x):
            self.active = False
            if self.projectile_type in ["Damage", "Spiteful Damage"]:
                self.target_char.take_damage(player_bots, enemy_goons, active_effects, self.amount, self.reduction)
            elif self.projectile_type == "Fire":
                self.target_char.apply_fire(active_effects, self.amount)
            elif self.projectile_type == "Ice":
                self.target_char.apply_ice(active_effects, self.amount)
            elif self.projectile_type == "Mark":
                self.target_char.apply_mark(active_effects, self.amount)
            elif self.projectile_type == "Nerf":
                self.target_char.nerf = self.amount
                self.target_char.nerf_rounds = 2
                self.nerf_sound.play()

    def draw(self, screen):
        # draw a projectile that moves straight towards target
        if self.projectile_type == "Damage":
            pygame.draw.rect(screen, self.color, (self.x, self.y, 10, 5))
        elif self.projectile_type == "Spiteful Damage":
            pygame.draw.ellipse(screen, self.color, (int(self.x), int(self.y), 15, 8), 3)
        elif self.projectile_type == "Nerf":
            pygame.draw.circle(screen, self.color, (self.x, self.y), 5)
        else:
            pygame.draw.ellipse(screen, self.color, (int(self.x), int(self.y), 10, 5))

class PercentageProjectile(LinearProjectile):
    def __init__(self, color, source_char, target_char, projectile_offset, amount, reduction, projectile_type):
        super().__init__(color, source_char, target_char, projectile_offset, amount, reduction, projectile_type)

        # percentage projectile specific info
        self.rotation_speed = 0.2

        # calculate the initial positions of one line
        self.line_one_angle = 0
        self.line_one_x1 = self.x + math.cos(self.line_one_angle) * 10
        self.line_one_y1 = self.y + math.sin(self.line_one_angle) * 10
        self.line_one_x2 = self.x - math.cos(self.line_one_angle) * 5
        self.line_one_y2 = self.y - math.sin(self.line_one_angle) * 5

        # calculate the initial positions of the other line
        self.line_two_angle = 0
        self.line_two_x1 = self.x + math.cos(self.line_two_angle) * 10
        self.line_two_y1 = self.y + math.sin(self.line_two_angle) * 5
        self.line_two_x2 = self.x - math.cos(self.line_two_angle) * 10
        self.line_two_y2 = self.y - math.sin(self.line_two_angle) * 5
    
    def update(self, player_bots, enemy_goons, active_effects):
        super().update(player_bots, enemy_goons, active_effects)

        # rotate one line clockwise as it moves towards target
        self.line_one_angle += self.rotation_speed
        self.line_one_x1 = self.x + math.cos(self.line_one_angle) * 10
        self.line_one_y1 = self.y + math.sin(self.line_one_angle) * 10
        self.line_one_x2 = self.x - math.cos(self.line_one_angle) * 5
        self.line_one_y2 = self.y - math.sin(self.line_one_angle) * 5

        # rotate the other line counterclockwise as it moves towards target
        self.line_two_angle -= self.rotation_speed
        self.line_two_x1 = self.x + math.cos(self.line_two_angle) * 10
        self.line_two_y1 = self.y + math.sin(self.line_two_angle) * 5
        self.line_two_x2 = self.x - math.cos(self.line_two_angle) * 10
        self.line_two_y2 = self.y - math.sin(self.line_two_angle) * 5

    def draw(self, screen):
        # draw two rotating lines projectile that moves straight towards target
        pygame.draw.line(screen, self.color, (self.line_one_x1, self.line_one_y1), (self.line_one_x2, self.line_one_y2), 2)
        pygame.draw.line(screen, self.color, (self.line_two_x1, self.line_two_y1), (self.line_two_x2, self.line_two_y2), 2)

class ChargeProjectile(LinearProjectile):
    def __init__(self, color, source_char, target_char, projectile_offset, amount, reduction, projectile_type, max_radius):
        super().__init__(color, source_char, target_char, projectile_offset, amount, reduction, projectile_type)

        # charge projectile specific info
        self.max_radius = max_radius
        self.current_radius = 0
        self.border = 1
        self.border_phase = "Grow"
    
    def update(self, player_bots, enemy_goons, active_effects):
        # projectile grows based on amount of charge
        if self.current_radius < self.max_radius:
            self.current_radius += 1

        else:
            super().update(player_bots, enemy_goons, active_effects)

            # border grows and shrinks as projectile moves towards target
            if self.border_phase == "Grow":
                self.border += 1
                if self.border >= self.max_radius:
                    self.border_phase = "Shrink"
            elif self.border_phase == "Shrink":
                self.border -= 1
                if self.border <= 0:
                    self.border_phase = "Grow"

    def draw(self, screen):
        # draw a circle projectile with border which changes size that moves straight towards target
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.current_radius)
        pygame.draw.circle(screen, (150, 150, 0), (int(self.x), int(self.y)), self.current_radius, self.border)

class MarkProjectile(LinearProjectile):
    def __init__(self, color, source_char, target_char, projectile_offset, amount, reduction, projectile_type):
        super().__init__(color, source_char, target_char, projectile_offset, amount, reduction, projectile_type)

        # mark projectile specific info
        self.angle = 0
        self.rotation_speed = 0.5
    
    def update(self, player_bots, enemy_goons, active_effects):
        super().update(player_bots, enemy_goons, active_effects)

        # rotate projectile as it moves towards target
        self.angle -= self.rotation_speed

    def draw(self, screen):
        # draw a rotating arc projectile that moves straight towards target
        pygame.draw.arc(screen, self.color, (self.x-5, self.y-5, 10, 10), self.angle, self.angle + 3.14, 2)

class PatrolProjectile(LinearProjectile):
    def __init__(self, color, source_char, target_char, projectile_offset, amount, reduction, projectile_type):
        super().__init__(color, source_char, target_char, projectile_offset, amount, reduction, projectile_type)

        # patrol projectile specific info
        self.angle = 0
        self.orbit_radius = 5
        self.rotation_speed = 0.2

        # calculate the initial positions of the two circles
        self.red_x = self.x + math.cos(self.angle) * self.orbit_radius
        self.red_y = self.y + math.sin(self.angle) * self.orbit_radius
        self.blue_x = self.x - math.cos(self.angle) * self.orbit_radius
        self.blue_y = self.y - math.sin(self.angle) * self.orbit_radius
    
    def update(self, player_bots, enemy_goons, active_effects):
        super().update(player_bots, enemy_goons, active_effects)

        # rotate the circles counterclockwise as it moves towards target
        self.angle -= self.rotation_speed
        self.red_x = self.x + math.cos(self.angle) * self.orbit_radius
        self.red_y = self.y + math.sin(self.angle) * self.orbit_radius
        self.blue_x = self.x - math.cos(self.angle) * self.orbit_radius
        self.blue_y = self.y - math.sin(self.angle) * self.orbit_radius

    def draw(self, screen):
        # draw two rotating circles projectile that moves straight towards target
        pygame.draw.circle(screen, (255, 0, 0), (round(self.red_x), round(self.red_y)), 5)
        pygame.draw.circle(screen, (0, 0, 255), (round(self.blue_x), round(self.blue_y)), 5)

# ------------------------------
# CIRCULAR PROJECTILE CLASSES
# ------------------------------

class ShieldProjectile(Projectile):
    def __init__(self, color, source_char, target_char, projectile_offset, amount):
        super().__init__(color, source_char, target_char, projectile_offset, amount)

        # shield projectile specific info
        self.progress = 0
        if self.source_char.character_type == "Bot":
            self.control_x = 800
        else:
            self.control_x = 400
        self.control_y1 = self.source_y + (self.target_y - self.source_y) * 0.1
        self.control_y2 = self.source_y + (self.target_y - self.source_y) * 0.9

        # sound effects
        self.get_reduction_shield_sound = pygame.mixer.Sound("assets/characters/get_reduction_shield_sound.ogg")

    def update(self):
        # increase progress of projectile movement
        self.progress += 0.015

        # calculate projectile position using quadratic and cubic Bezier curve
        self.x = ((1 - self.progress) ** 2 * self.source_x
                  + 2 * (1 - self.progress) * self.progress * self.control_x
                  + self.progress ** 2 * self.target_x)
        self.y = ((1 - self.progress) ** 3 * self.source_y
                  + 3 * (1 - self.progress) ** 2 * self.progress * self.control_y1
                  + 3 * (1 - self.progress) * self.progress ** 2 * self.control_y2
                  + self.progress ** 3 * self.target_y)

        # apply shield when projectile reaches target
        if self.progress >= 1:
            self.active = False
            self.target_char.reduction_shield = self.amount
            self.get_reduction_shield_sound.play()
            if self.target_char.character_type == "Bot":
                self.target_char.reduction_shield_rounds = 1
            elif self.target_char.character_type == "Goon":
                self.target_char.reduction_shield_rounds = 2

    def draw(self, screen):
        # draw a hollow circle projectile that moves in a curve
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 5, 2)

class ArcProjectile(Projectile):
    def __init__(self, color, source_char, target_char, projectile_offset, amount, source_char_type):
        super().__init__(color, source_char, target_char, projectile_offset, amount)
        self.source_char_type = source_char_type

        # arc projectile specific info
        self.frames = 80
        self.current_frame = 0
        self.arc = 150
    
    def update(self):
        # move projectile in an arc towards target
        self.current_frame += 1
        self.progress = self.current_frame / self.frames
        self.base_x = self.source_x + self.distance_x * self.progress
        self.base_y = self.source_y + self.distance_y * self.progress
        self.curve_y = math.sin(self.progress * math.pi) * self.arc

    def draw(self, screen):
        # draw a circle projectile that moves in an arc
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 5)

class HealProjectile(ArcProjectile):
    def __init__(self, color, source_char, target_char, projectile_offset, amount, source_char_type, cleanse_unlocked):
        super().__init__(color, source_char, target_char, projectile_offset, amount, source_char_type)

        # heal projectile specific info
        self.cleanse_unlocked = cleanse_unlocked

    def update(self, active_effects):
        # move projectile in an arc towards target
        super().update()

        # move projectile in a different arc if target is self
        if self.target_char == self.source_char:
            self.y = self.base_y - self.curve_y
            max_x = math.sin(self.progress * math.pi) * (self.arc*0.5)
            curve_x = math.sin((self.progress**2) * math.pi) * (self.arc*0.5)
            if self.source_char_type == "Bot":
                self.x = self.base_x + (max_x + (max_x - curve_x))
            else:
                self.x = self.base_x - (max_x + (max_x - curve_x))

        # move projectile in an arc
        else:
            self.y = self.base_y - self.curve_y
            if self.source_char_type == "Bot":
                self.x = self.base_x + self.curve_y
            else:
                self.x = self.base_x - self.curve_y

        # heal when projectile reaches
        if self.current_frame >= self.frames:
            self.active = False
            self.target_char.take_heal(active_effects, self.amount)

            # cleanse all negative effects on target if cleanse is unlocked
            if self.cleanse_unlocked:

                # if the target is frozen, unfreeze it
                if self.target_char.frozen_rounds > 0 and (not self.target_char.actions[0]["used"] or (len(self.target_char.actions) > 1 and not self.target_char.actions[1]["used"])):
                    self.target_char.acted = False

                # reset all negative effects on target
                self.target_char.fire_rounds = 0
                self.target_char.ice_hits = 0
                self.target_char.frozen_rounds = 0
                self.target_char.mark_hits = 0
                self.target_char.marked_rounds = 0
                self.target_char.nerf = 0
                self.target_char.nerf_rounds = 0

class BounceProjectile(ArcProjectile):
    def __init__(self, color, source_char, target_char, projectile_offset, amount, source_char_type, reduction, base_amount, bounce_amount, characters_hit):
        super().__init__(color, source_char, target_char, projectile_offset, amount, source_char_type)

        # bounce projectile specific info
        self.reduction = reduction
        self.base_amount = base_amount
        self.bounce_amount = bounce_amount
        self.characters_hit = characters_hit

        # sound effects
        self.bounce_sound = pygame.mixer.Sound("assets/bots/rico_bot/rico_bot_bounce_sound.ogg")
    
    def update(self, player_bots, enemy_goons, active_effects):
        # move projectile in an arc towards target
        super().update()
        if len(self.characters_hit) == 0:
            self.x = self.base_x + self.curve_y
            self.y = self.base_y - self.curve_y
        else:
            self.x = self.base_x - self.curve_y
            self.y = self.base_y - self.curve_y
        
        # damage when projectile reaches and bounce again if valid
        if self.current_frame >= self.frames:

            # damage the character and mark it as hit
            self.target_char.take_damage(player_bots, enemy_goons, active_effects, self.amount, self.reduction)
            self.active = False
            self.characters_hit.append(self.target_char)

            # bounce again if it can still bounce
            if self.bounce_amount > 0:

                # find valid targets to hit
                valid_targets = []
                if self.source_char_type == "Bot":
                    characters = enemy_goons
                else:
                    characters = player_bots
                for char in characters:
                    if char.real_health > 0 and char not in self.characters_hit:
                        valid_targets.append(char)

                # bounce to a random valid target
                if valid_targets:
                    next_target = random.choice(valid_targets)
                    damage, reduction = self.source_char.damage_calculations(next_target, self.base_amount)
                    active_effects.append(BounceProjectile(self.color, self.target_char, next_target, (0, 0), damage, self.source_char_type, reduction, self.base_amount, self.bounce_amount - 1, self.characters_hit))
                    self.bounce_sound.play()

# ------------------------------
# GLITCHY PROJECTILE CLASSES
# ------------------------------

class GlitchyProjectile(Projectile):
    def __init__(self, color, source_char, target_char, projectile_offset, amount):
        super().__init__(color, source_char, target_char, projectile_offset, amount)

        # glitchy projectile specific info
        self.shake_x = 0
        self.shake_y = 0

    def update(self):
        # randomly shake projectile
        shake_roll = random.randint(1, 100)
        if shake_roll <= 20:
            self.shake_x = random.randint(-10, 10)
            self.shake_y = random.randint(-10, 10)

class GlitchyDamageProjectile(GlitchyProjectile):
    def __init__(self, color, source_char, target_char, projectile_offset, amount, reduction):
        super().__init__(color, source_char, target_char, projectile_offset, amount)

        # glitchy damage projectile specific info
        self.reduction = reduction
        self.speed = 10
        self.distance = math.sqrt(self.distance_x ** 2 + self.distance_y ** 2)
        self.speed_x = self.distance_x / self.distance * self.speed
        self.speed_y = self.distance_y / self.distance * self.speed

    def update(self, player_bots, enemy_goons, active_effects):
        super().update()
        
        # move projectile towards target
        self.x += self.speed_x
        self.y += self.speed_y

        # damage when projectile reaches
        if (self.speed_x > 0 and self.x >= self.target_x) or (self.speed_x < 0 and self.x <= self.target_x):
            self.active = False
            self.target_char.take_damage(player_bots, enemy_goons, active_effects, self.amount, self.reduction)

    def draw(self, screen):
        # draw a rectangle projectile that shakes
        pygame.draw.rect(screen, self.color, (self.x + self.shake_x, self.y + self.shake_y, 10, 10))

class GlitchyHealProjectile(GlitchyProjectile):
    def __init__(self, color, source_char, target_char, projectile_offset, amount):
        super().__init__(color, source_char, target_char, projectile_offset, amount)

        # glitchy heal projectile specific info
        self.movement = "Forward"
        self.speed = 7

    def update(self, active_effects):
        super().update()

        # move projectile forward
        if self.movement == "Forward":
            if self.source_char.character_type == "Bot":
                self.x += self.speed
                if self.x >= 600:
                    if self.target_y < self.y:
                        self.movement = "Upward"
                    else:
                        self.movement = "Downward"
            else:
                self.x -= self.speed
                if self.x <= 600:
                    if self.target_y < self.y:
                        self.movement = "Upward"
                    else:
                        self.movement = "Downward"

        # move projectile upward or downward towards target
        elif self.movement == "Upward":
            self.y -= self.speed
            if self.y <= self.target_y:
                self.movement = "Backward"
        elif self.movement == "Downward":
            self.y += self.speed
            if self.y >= self.target_y:
                self.movement = "Backward"

        # move projectile backward towards target and heal when projectile reaches target
        elif self.movement == "Backward":
            if self.source_char.character_type == "Bot":
                self.x -= self.speed
                if self.x <= self.target_x:
                    self.active = False
                    self.target_char.take_heal(active_effects, self.amount)
            else:
                self.x += self.speed
                if self.x >= self.target_x:
                    self.active = False
                    self.target_char.take_heal(active_effects, self.amount)

    def draw(self, screen):
        # draw a rectangle projectile that shakes
        pygame.draw.rect(screen, self.color, (self.x + self.shake_x, self.y + self.shake_y, 10, 10))

class GlitchyBlockProjectile(GlitchyProjectile):
    def __init__(self, color, source_char, target_char, projectile_offset, amount):
        super().__init__(color, source_char, target_char, projectile_offset, amount)
        
        # glitchy block projectile specific info
        self.movement = "Forward"
        self.speed = 20

         # sound effects
        self.get_block_sound = pygame.mixer.Sound("assets/characters/get_block_sound.ogg")

    def update(self):
        super().update()

        # move projectile forward
        if self.movement == "Forward":
            if self.source_char.character_type == "Bot":
                self.x += 5
            else:
                self.x -= 5
            if (self.source_char.character_type == "Bot" and self.x >= 600) or (self.source_char.character_type == "Goon" and self.x <= 600):
                self.movement = "Backward"
                self.distance_x = self.target_x - self.x
                self.distance_y = self.target_y - self.y
                self.distance = math.sqrt(self.distance_x ** 2 + self.distance_y ** 2)
                self.speed_x = self.distance_x / self.distance * self.speed
                self.speed_y = self.distance_y / self.distance * self.speed

        # move projectile towards target
        elif self.movement == "Backward":
            self.x += self.speed_x
            self.y += self.speed_y

            # apply block when projectile reaches target
            if (self.speed_x > 0 and self.x >= self.target_x) or (self.speed_x < 0 and self.x <= self.target_x):
                self.active = False
                self.target_char.block = self.amount
                self.get_block_sound.play()
                if self.target_char.character_type == "Bot":
                    self.target_char.block_rounds = 1
                elif self.target_char.character_type == "Goon":
                    self.target_char.block_rounds = 2

    def draw(self, screen):
        # draw a hollow rectangle projectile that shakes
        pygame.draw.rect(screen, self.color, (self.x + self.shake_x, self.y + self.shake_y, 10, 10), 2)

# ------------------------------
# LINE PROJECTILE CLASSES
# ------------------------------

class LaserProjectile():
    def __init__(self, start_pos, end_pos):
        # basic laser projectile info
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.timer = 40
        self.alpha = 255
        self.active = True

    def update(self):
        # decrease timer and alpha, disappear when timer runs out
        self.timer -= 1
        if self.timer < 20:
            self.alpha = int((self.timer / 20) * 255)
        if self.timer <= 0:
            self.active = False

    def draw(self, screen):
        # draw a laser beam with fading effect
        laser_surface = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        if self.timer > 20:
            pygame.draw.line(laser_surface, (255, 50, 255, 255), self.start_pos, self.end_pos, 7)
        else:
            pygame.draw.line(laser_surface, (255, 50, 255, self.alpha), self.start_pos, self.end_pos, 3)
        screen.blit(laser_surface, (0, 0))

class LightningProjectile():
    def __init__(self, start_pos, end_pos, pathway_type):
        # basic lightning projectile info
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.pathway_type = pathway_type
        self.timer = 50
        self.alpha = 255
        self.active = True

        # generate random points for lightning effect
        if self.pathway_type == "Initial":
            self.segments = 40
        else:
            self.segments = 20
        self.points = [self.start_pos]
        dx = self.end_pos[0] - self.start_pos[0]
        dy = self.end_pos[1] - self.start_pos[1]
        for i in range(1, self.segments):
            progress = i / self.segments
            base_x = self.start_pos[0] + dx * progress
            base_y = self.start_pos[1] + dy * progress
            offset_x = random.randint(-10, 10)
            offset_y = random.randint(-10, 10)
            self.points.append((base_x + offset_x, base_y + offset_y))
        self.points.append(self.end_pos)

    def update(self):
        # decrease timer and alpha, disappear when timer runs out
        self.timer -= 1
        if self.timer < 20:
            self.alpha = int((self.timer / 20) * 255)
        if self.timer <= 0:
            self.active = False

    def draw(self, screen):
        # draw a lightning with fading effect
        lightning_surface = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        if self.timer > 20:
            line_color = (255, 255, 0, 255)
        else:
            line_color = (255, 255, 0, self.alpha)
        pygame.draw.lines(lightning_surface, line_color, False, self.points, 4)
        screen.blit(lightning_surface, (0, 0))
