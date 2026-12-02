import os
import pygame

def replace_in_file(path, old, new):
    with open(path, 'r', encoding='utf-8') as f:
        code = f.read()
    code = code.replace(old, new)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(code)

# 1. Update soul.py
SOUL_OLD = """    def draw(self, screen):
        color = (255, 0, 0) if self.color == "red" else (0, 0, 255)
        # Flash if invincible
        if self.invincibility_timer > 0:
            if int(self.invincibility_timer * 10) % 2 == 0:
                return # skip drawing for flashing effect
                
        pygame.draw.rect(screen, color, self.rect)"""

SOUL_NEW = """    def draw(self, screen):
        from assets.graphics import HEART_PIXELS, build_surface
        # Build surface on the fly or cache it
        if not hasattr(self, 'red_surf'):
            self.red_surf = build_surface(HEART_PIXELS, 2, color1=(255,0,0), color2=(255,0,0))
            self.blue_surf = build_surface(HEART_PIXELS, 2, color1=(0,162,232), color2=(0,162,232))
            
        # Flash if invincible
        if self.invincibility_timer > 0:
            if int(self.invincibility_timer * 10) % 2 == 0:
                return # skip drawing for flashing effect
                
        surf = self.red_surf if self.color == "red" else self.blue_surf
        # Center the heart on the hitbox
        screen.blit(surf, (self.rect.centerx - surf.get_width()//2, self.rect.centery - surf.get_height()//2))"""

replace_in_file('battle/soul.py', SOUL_OLD, SOUL_NEW)

# 2. Update attack.py (Bones & Blasters)
with open('attacks/attack.py', 'r', encoding='utf-8') as f:
    attack_code = f.read()

# Add graphics import at the top
attack_code = attack_code.replace('import math\n', 'import math\nfrom assets.graphics import build_surface, create_bone_surface, BLASTER_PIXELS\n')

# Bone Draw
BONE_DRAW_OLD = """    def draw(self, screen):
        pygame.draw.rect(screen, (255, 255, 255), self.rect)"""
BONE_DRAW_NEW = """    def draw(self, screen):
        if not hasattr(self, 'surf'):
            self.surf = create_bone_surface(self.width, self.height, (255,255,255))
        # Rotate bone surface
        rotated = pygame.transform.rotate(self.surf, self.direction - 90)
        new_rect = rotated.get_rect(center=self.rect.center)
        screen.blit(rotated, new_rect.topleft)"""
attack_code = attack_code.replace(BONE_DRAW_OLD, BONE_DRAW_NEW)

BLUE_BONE_DRAW_OLD = """    def draw(self, screen):
        pygame.draw.rect(screen, (0, 162, 232), self.rect)"""
BLUE_BONE_DRAW_NEW = """    def draw(self, screen):
        if not hasattr(self, 'surf'):
            self.surf = create_bone_surface(self.width, self.height, (0,162,232))
        rotated = pygame.transform.rotate(self.surf, self.direction - 90)
        new_rect = rotated.get_rect(center=self.rect.center)
        screen.blit(rotated, new_rect.topleft)"""
attack_code = attack_code.replace(BLUE_BONE_DRAW_OLD, BLUE_BONE_DRAW_NEW)

ORANGE_BONE_DRAW_OLD = """    def draw(self, screen):
        pygame.draw.rect(screen, (255, 127, 39), self.rect)"""
ORANGE_BONE_DRAW_NEW = """    def draw(self, screen):
        if not hasattr(self, 'surf'):
            self.surf = create_bone_surface(self.width, self.height, (255,127,39))
        rotated = pygame.transform.rotate(self.surf, self.direction - 90)
        new_rect = rotated.get_rect(center=self.rect.center)
        screen.blit(rotated, new_rect.topleft)"""
attack_code = attack_code.replace(ORANGE_BONE_DRAW_OLD, ORANGE_BONE_DRAW_NEW)

# Blaster Draw
BLASTER_DRAW_OLD = """    def draw(self, screen):
        if self.state == "warning" or self.state == "blast":
            # Draw Head
            head_rect = pygame.Rect(self.x - self.head_width//2, self.y - self.head_height//2, self.head_width, self.head_height)
            pygame.draw.ellipse(screen, (200, 200, 200), head_rect)"""
BLASTER_DRAW_NEW = """    def draw(self, screen):
        if self.state == "warning" or self.state == "blast":
            # Draw Head
            if not hasattr(self, 'head_surf'):
                raw_surf = build_surface(BLASTER_PIXELS, 1, color1=(0,0,0), color2=(255,255,255))
                self.head_surf = pygame.transform.scale(raw_surf, (self.head_width, self.head_height))
            
            rotated = pygame.transform.rotate(self.head_surf, self.direction - 270)
            rect = rotated.get_rect(center=(self.x, self.y))
            screen.blit(rotated, rect.topleft)"""
attack_code = attack_code.replace(BLASTER_DRAW_OLD, BLASTER_DRAW_NEW)

with open('attacks/attack.py', 'w', encoding='utf-8') as f:
    f.write(attack_code)


# 3. Add Boss sprite to battle_engine.py
with open('battle/battle_engine.py', 'r', encoding='utf-8') as f:
    eng = f.read()
    
BOSS_OLD = """        pygame.draw.rect(self.screen, (255, 255, 255), self.battle_box, 4)
        self.soul.draw(self.screen)"""
BOSS_NEW = """        pygame.draw.rect(self.screen, (255, 255, 255), self.battle_box, 4)
        
        # Draw Boss
        from assets.graphics import BOSS_PIXELS, build_surface
        if not hasattr(self, 'boss_surf'):
            self.boss_surf = build_surface(BOSS_PIXELS, 6, color1=(0,0,0), color2=(255,255,255), color3=(0,100,255), color4=(50,50,50))
            
        boss_rect = self.boss_surf.get_rect(center=(self.screen.get_width()//2, self.battle_box.top - 100))
        self.screen.blit(self.boss_surf, boss_rect.topleft)
        
        self.soul.draw(self.screen)"""
eng = eng.replace(BOSS_OLD, BOSS_NEW)

with open('battle/battle_engine.py', 'w', encoding='utf-8') as f:
    f.write(eng)
