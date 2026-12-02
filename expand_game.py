import os
import json

def expand_file(path, content):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

ATTACKS_PY_EXPANDED = """
import pygame
import math

class Attack:
    def __init__(self, data):
        self.data = data
        self.type = data.get('type', 'base')
        self.start_time = data.get('start_time', 0.0)
        self.duration = data.get('duration', 3.0)
        self.end_time = self.start_time + self.duration
        self.active = False
        self.finished = False

    def update(self, dt, current_time):
        if self.start_time <= current_time <= self.end_time:
            self.active = True
        else:
            self.active = False
        if current_time > self.end_time:
            self.finished = True
            
    def draw(self, screen):
        pass
        
    def check_collision(self, soul):
        pass
        
    def to_dict(self):
        return self.data.copy()

class Bone(Attack):
    def __init__(self, data):
        super().__init__(data)
        self.x = data.get('x', 200)
        self.y = data.get('y', 200)
        self.width = data.get('width', 20)
        self.height = data.get('height', 100)
        self.speed = data.get('speed', 150)
        self.direction = data.get('direction', 180) # degrees
        self.damage = data.get('damage', 5)
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
    def update(self, dt, current_time):
        super().update(dt, current_time)
        if self.active:
            rad = math.radians(self.direction)
            self.x += math.cos(rad) * self.speed * dt
            self.y -= math.sin(rad) * self.speed * dt
            self.rect.x = int(self.x)
            self.rect.y = int(self.y)
            
    def draw(self, screen):
        pygame.draw.rect(screen, (255, 255, 255), self.rect)
        
    def check_collision(self, soul):
        if self.rect.colliderect(soul.rect):
            soul.take_damage(self.damage)

class BlueBone(Bone):
    def __init__(self, data):
        super().__init__(data)
        self.damage_while_moving = data.get('damage_while_moving', False)
        
    def draw(self, screen):
        pygame.draw.rect(screen, (0, 162, 232), self.rect)
        
    def check_collision(self, soul):
        if self.rect.colliderect(soul.rect):
            if self.damage_while_moving or soul.is_moving():
                soul.take_damage(self.damage)

class OrangeBone(Bone):
    def __init__(self, data):
        super().__init__(data)
        self.damage_while_moving = data.get('damage_while_moving', True)
        
    def draw(self, screen):
        pygame.draw.rect(screen, (255, 127, 39), self.rect)
        
    def check_collision(self, soul):
        if self.rect.colliderect(soul.rect):
            if not self.damage_while_moving or not soul.is_moving():
                soul.take_damage(self.damage)

class GasterBlaster(Attack):
    def __init__(self, data):
        super().__init__(data)
        self.x = data.get('x', 250)
        self.y = data.get('y', 50)
        self.head_width = data.get('head_width', 60)
        self.head_height = data.get('head_height', 80)
        self.direction = data.get('direction', 270) # 270 is down
        self.charge_time = data.get('charge_time', 1.0)
        self.blast_duration = data.get('blast_duration', 0.5)
        self.damage = data.get('damage', 10)
        
        self.beam_width = self.head_width
        self.state = "warning" # warning -> blast -> done
        
    def update(self, dt, current_time):
        super().update(dt, current_time)
        if self.active:
            elapsed = current_time - self.start_time
            if elapsed < self.charge_time:
                self.state = "warning"
            elif elapsed < self.charge_time + self.blast_duration:
                self.state = "blast"
            else:
                self.state = "done"

    def draw(self, screen):
        if self.state == "warning" or self.state == "blast":
            # Draw Head
            head_rect = pygame.Rect(self.x - self.head_width//2, self.y - self.head_height//2, self.head_width, self.head_height)
            pygame.draw.ellipse(screen, (200, 200, 200), head_rect)
            
            # Simple mathematics for the beam based on angle
            if self.state == "blast":
                rad = math.radians(self.direction)
                end_x = self.x + math.cos(rad) * 1000
                end_y = self.y - math.sin(rad) * 1000
                
                # We draw a polygon for the thick line
                perp_rad = rad + math.pi/2
                dx = math.cos(perp_rad) * (self.beam_width / 2)
                dy = -math.sin(perp_rad) * (self.beam_width / 2)
                
                p1 = (self.x + dx, self.y + dy)
                p2 = (self.x - dx, self.y - dy)
                p3 = (end_x - dx, end_y - dy)
                p4 = (end_x + dx, end_y + dy)
                
                pygame.draw.polygon(screen, (255, 255, 255), [p1, p2, p3, p4])
                
    def check_collision(self, soul):
        if self.state == "blast":
            # Simple AABB / point to line distance check would go here.
            # For simplicity, if we are shooting DOWN (270 degrees)
            if abs(self.direction - 270) < 5:
                if soul.rect.centerx >= self.x - self.beam_width//2 and soul.rect.centerx <= self.x + self.beam_width//2:
                    if soul.rect.centery >= self.y:
                        soul.take_damage(self.damage)

class GravityChange(Attack):
    def __init__(self, data):
        super().__init__(data)
        self.gravity_dir = data.get('gravity_dir', 'DOWN')
        self.applied = False
        
    def update(self, dt, current_time):
        super().update(dt, current_time)
        
    def draw(self, screen):
        pass
        
    def check_collision(self, soul):
        if self.active and not self.applied:
            soul.gravity_dir = self.gravity_dir
            soul.color = "blue"
            self.applied = True

def create_attack(data):
    t = data.get('type', 'bone')
    if t == 'bone': return Bone(data)
    elif t == 'blue_bone': return BlueBone(data)
    elif t == 'orange_bone': return OrangeBone(data)
    elif t == 'gaster_blaster': return GasterBlaster(data)
    elif t == 'gravity': return GravityChange(data)
    return Attack(data)
"""

SOUL_PY_EXPANDED = """
import pygame

class Soul:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 16, 16)
        self.color = "red"
        self.speed = 200
        self.hp = 92
        self.max_hp = 92
        
        self.velocity_x = 0
        self.velocity_y = 0
        self.gravity = 900
        self.jump_strength = -400
        self.gravity_dir = "DOWN"
        
        self.invincibility_timer = 0.0
        self.is_moving_flag = False
        
    def is_moving(self):
        return self.is_moving_flag
        
    def take_damage(self, amount):
        if self.invincibility_timer <= 0:
            self.hp -= amount
            self.invincibility_timer = 1.0 # 1 second i-frames
            if self.hp < 0: self.hp = 0
        
    def update(self, dt, keys, battle_box):
        if self.invincibility_timer > 0:
            self.invincibility_timer -= dt
            
        dx, dy = 0, 0
        self.is_moving_flag = False
        
        if self.color == "red":
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx -= self.speed * dt
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx += self.speed * dt
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                dy -= self.speed * dt
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                dy += self.speed * dt
        elif self.color == "blue":
            if self.gravity_dir == "DOWN":
                if keys[pygame.K_LEFT] or keys[pygame.K_a]: dx -= self.speed * dt
                if keys[pygame.K_RIGHT] or keys[pygame.K_d]: dx += self.speed * dt
                self.velocity_y += self.gravity * dt
                dy = self.velocity_y * dt
                if (keys[pygame.K_UP] or keys[pygame.K_w]) and self.rect.bottom >= battle_box.bottom - 4:
                    self.velocity_y = self.jump_strength
            elif self.gravity_dir == "UP":
                if keys[pygame.K_LEFT] or keys[pygame.K_a]: dx -= self.speed * dt
                if keys[pygame.K_RIGHT] or keys[pygame.K_d]: dx += self.speed * dt
                self.velocity_y -= self.gravity * dt
                dy = self.velocity_y * dt
                if (keys[pygame.K_DOWN] or keys[pygame.K_s]) and self.rect.top <= battle_box.top + 4:
                    self.velocity_y = -self.jump_strength
            elif self.gravity_dir == "LEFT":
                if keys[pygame.K_UP] or keys[pygame.K_w]: dy -= self.speed * dt
                if keys[pygame.K_DOWN] or keys[pygame.K_s]: dy += self.speed * dt
                self.velocity_x -= self.gravity * dt
                dx = self.velocity_x * dt
                if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and self.rect.left <= battle_box.left + 4:
                    self.velocity_x = -self.jump_strength
            elif self.gravity_dir == "RIGHT":
                if keys[pygame.K_UP] or keys[pygame.K_w]: dy -= self.speed * dt
                if keys[pygame.K_DOWN] or keys[pygame.K_s]: dy += self.speed * dt
                self.velocity_x += self.gravity * dt
                dx = self.velocity_x * dt
                if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and self.rect.right >= battle_box.right - 4:
                    self.velocity_x = self.jump_strength
                    
        if abs(dx) > 0 or abs(dy) > 0:
            self.is_moving_flag = True
            
        self.rect.x += dx
        self.rect.y += dy
        
        # Clamp to battle box
        if self.rect.left < battle_box.left + 4:
            self.rect.left = battle_box.left + 4
            if self.gravity_dir == "LEFT": self.velocity_x = 0
        if self.rect.right > battle_box.right - 4:
            self.rect.right = battle_box.right - 4
            if self.gravity_dir == "RIGHT": self.velocity_x = 0
        if self.rect.top < battle_box.top + 4:
            self.rect.top = battle_box.top + 4
            if self.gravity_dir == "UP": self.velocity_y = 0
        if self.rect.bottom > battle_box.bottom - 4:
            self.rect.bottom = battle_box.bottom - 4
            if self.gravity_dir == "DOWN": self.velocity_y = 0
                
    def draw(self, screen):
        color = (255, 0, 0) if self.color == "red" else (0, 0, 255)
        # Flash if invincible
        if self.invincibility_timer > 0:
            if int(self.invincibility_timer * 10) % 2 == 0:
                return # skip drawing for flashing effect
                
        pygame.draw.rect(screen, color, self.rect)
"""

BATTLE_ENGINE_PY_EXPANDED = """
import pygame
import sys
from battle.soul import Soul
from attacks.attack import create_attack
import json
import os

class BattleEngine:
    def __init__(self, screen, fight_data=None):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 32)
        
        self.battle_box = pygame.Rect(0, 0, 500, 400)
        self.battle_box.center = (screen.get_width()//2, screen.get_height()//2)
        self.soul = Soul(self.battle_box.centerx, self.battle_box.centery)
        self.attacks = []
        self.current_time = 0.0
        
        if fight_data:
            self.load_fight(fight_data)
            
    def load_fight(self, data):
        for atk_data in data.get('attacks', []):
            self.attacks.append(create_attack(atk_data))
            
    def save_fight(self, path, name):
        data = {
            "name": name,
            "battle_box": {"width": self.battle_box.width, "height": self.battle_box.height},
            "attacks": [a.to_dict() for a in self.attacks]
        }
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            json.dump(data, f, indent=4)
        
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(60) / 1000.0
            self.current_time += dt
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "menu"
                        
            keys = pygame.key.get_pressed()
            self.soul.update(dt, keys, self.battle_box)
            
            for attack in self.attacks:
                attack.update(dt, self.current_time)
                if attack.active:
                    attack.check_collision(self.soul)
                    
            self.draw()
            pygame.display.flip()
            
    def draw(self):
        self.screen.fill((0, 0, 0))
        pygame.draw.rect(self.screen, (255, 255, 255), self.battle_box, 4)
        self.soul.draw(self.screen)
        
        for attack in self.attacks:
            if attack.active:
                attack.draw(self.screen)
                
        hp_text = self.font.render(f"HP {self.soul.hp}/{self.soul.max_hp}", True, (255, 255, 255))
        self.screen.blit(hp_text, (self.battle_box.left, self.battle_box.bottom + 20))
"""

EDITOR_UI_PY_EXPANDED = """
import pygame
import sys
import json
import os
from battle.battle_engine import BattleEngine

class Editor:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 24)
        
        self.ui_rects = {
            "toolbox": pygame.Rect(0, 0, 200, 500),
            "properties": pygame.Rect(1080, 0, 200, 500),
            "timeline": pygame.Rect(0, 500, 1280, 220),
            "arena": pygame.Rect(200, 0, 880, 500)
        }
        
        self.fight_data = {
            "name": "New Fight",
            "attacks": [
                {"type": "bone", "start_time": 1.0, "duration": 4.0, "x": 600, "y": 300, "width": 20, "height": 100, "speed": 150, "direction": 180},
                {"type": "blue_bone", "start_time": 2.0, "duration": 4.0, "x": 600, "y": 300, "width": 20, "height": 100, "speed": 150, "direction": 180},
                {"type": "gravity", "start_time": 3.0, "duration": 5.0, "gravity_dir": "UP"},
                {"type": "gaster_blaster", "start_time": 5.0, "duration": 2.0, "x": 640, "y": 150, "head_width": 80, "head_height": 100, "direction": 270, "charge_time": 1.0, "blast_duration": 1.0}
            ]
        }
        
        self.btn_test = pygame.Rect(10, 10, 180, 40)
        self.btn_save = pygame.Rect(10, 60, 180, 40)
        
    def draw_ui(self):
        self.screen.fill((30, 30, 30))
        
        pygame.draw.rect(self.screen, (40, 40, 40), self.ui_rects["toolbox"])
        pygame.draw.rect(self.screen, (40, 40, 40), self.ui_rects["properties"])
        pygame.draw.rect(self.screen, (50, 50, 50), self.ui_rects["timeline"])
        pygame.draw.rect(self.screen, (0, 0, 0), self.ui_rects["arena"])
        
        battle_box = pygame.Rect(0, 0, 500, 400)
        battle_box.center = self.ui_rects["arena"].center
        pygame.draw.rect(self.screen, (255, 255, 255), battle_box, 2)
        
        pygame.draw.rect(self.screen, (100, 50, 50), self.btn_test)
        lbl = self.font.render("TEST BATTLE", True, (255, 255, 255))
        self.screen.blit(lbl, (self.btn_test.x + 10, self.btn_test.y + 10))
        
        pygame.draw.rect(self.screen, (50, 100, 50), self.btn_save)
        lbl_save = self.font.render("SAVE FIGHT", True, (255, 255, 255))
        self.screen.blit(lbl_save, (self.btn_save.x + 10, self.btn_save.y + 10))
        
        # Timeline items
        for i, atk in enumerate(self.fight_data['attacks']):
            start_x = self.ui_rects["timeline"].x + atk['start_time'] * 50
            rect = pygame.Rect(start_x, self.ui_rects["timeline"].y + 20 + i * 30, atk['duration'] * 50, 20)
            pygame.draw.rect(self.screen, (200, 200, 200), rect)
            type_lbl = self.font.render(atk['type'], True, (0, 0, 0))
            self.screen.blit(type_lbl, (rect.x + 5, rect.y + 2))
        
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(60) / 1000.0
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "menu"
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        if self.btn_test.collidepoint(event.pos):
                            battle = BattleEngine(self.screen, self.fight_data)
                            battle.run()
                        if self.btn_save.collidepoint(event.pos):
                            path = os.path.join("saves", "test_fight.json")
                            os.makedirs("saves", exist_ok=True)
                            with open(path, 'w') as f:
                                json.dump(self.fight_data, f, indent=4)
                            print(f"Saved fight to {path}")
                            
            self.draw_ui()
            pygame.display.flip()
"""

expand_file("attacks/attack.py", ATTACKS_PY_EXPANDED)
expand_file("battle/soul.py", SOUL_PY_EXPANDED)
expand_file("battle/battle_engine.py", BATTLE_ENGINE_PY_EXPANDED)
expand_file("editor/editor_ui.py", EDITOR_UI_PY_EXPANDED)
print("Expanded game features successfully.")
