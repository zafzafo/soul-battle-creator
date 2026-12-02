import os

EDITOR_PY = """
import pygame
import sys
import json
import os
import math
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
            "frames": [
                [] # Frame 0 attacks
            ]
        }
        self.current_frame = 0
        
        # Tool buttons
        self.btn_test = pygame.Rect(10, 10, 180, 30)
        self.btn_preview = pygame.Rect(10, 45, 180, 30)
        self.btn_save = pygame.Rect(10, 80, 180, 30)
        
        self.btn_prev_frame = pygame.Rect(10, 120, 40, 30)
        self.btn_next_frame = pygame.Rect(150, 120, 40, 30)
        
        self.add_btns = [
            {"label": "+ Bone", "type": "bone", "rect": pygame.Rect(10, 170, 180, 30)},
            {"label": "+ Blue Bone", "type": "blue_bone", "rect": pygame.Rect(10, 210, 180, 30)},
            {"label": "+ Orange Bone", "type": "orange_bone", "rect": pygame.Rect(10, 250, 180, 30)},
            {"label": "+ Gaster Blaster", "type": "gaster_blaster", "rect": pygame.Rect(10, 290, 180, 30)},
            {"label": "+ Gravity", "type": "gravity", "rect": pygame.Rect(10, 330, 180, 30)}
        ]
        
        self.btn_delete = pygame.Rect(1090, 450, 180, 30)
        
        self.selected_attack_idx = -1
        self.dragging = False
        
    def add_attack(self, atk_type):
        new_atk = {"type": atk_type, "start_time": 0.0, "duration": 3.0}
        if atk_type in ["bone", "blue_bone", "orange_bone"]:
            new_atk.update({"x": 640, "y": 250, "width": 20, "height": 100, "speed": 150, "direction": 180})
        elif atk_type == "gaster_blaster":
            new_atk.update({"x": 640, "y": 150, "head_width": 80, "head_height": 100, "direction": 270, "charge_time": 1.0, "blast_duration": 1.0})
        elif atk_type == "gravity":
            new_atk.update({"gravity_dir": "UP"})
            
        self.fight_data['frames'][self.current_frame].append(new_atk)
        self.selected_attack_idx = len(self.fight_data['frames'][self.current_frame]) - 1
        
    def delete_selected(self):
        if self.selected_attack_idx != -1:
            self.fight_data['frames'][self.current_frame].pop(self.selected_attack_idx)
            self.selected_attack_idx = -1
            
    def draw_editor_attack(self, atk, selected):
        color = (255, 255, 255)
        if atk['type'] == 'blue_bone': color = (0, 162, 232)
        elif atk['type'] == 'orange_bone': color = (255, 127, 39)
        
        if atk['type'] in ['bone', 'blue_bone', 'orange_bone']:
            rect = pygame.Rect(atk.get('x',0), atk.get('y',0), atk.get('width',20), atk.get('height',100))
            if selected:
                pygame.draw.rect(self.screen, (255, 0, 0), rect, 2) # Highlight
            pygame.draw.rect(self.screen, color, rect)
            
            rad = math.radians(atk.get('direction', 180))
            cx, cy = rect.center
            end_x = cx + math.cos(rad) * 40
            end_y = cy - math.sin(rad) * 40
            pygame.draw.line(self.screen, (0, 255, 0), (cx, cy), (end_x, end_y), 2)
            
        elif atk['type'] == 'gaster_blaster':
            w, h = atk.get('head_width', 80), atk.get('head_height', 100)
            rect = pygame.Rect(atk.get('x',0) - w//2, atk.get('y',0) - h//2, w, h)
            if selected:
                pygame.draw.rect(self.screen, (255, 0, 0), rect, 2)
            pygame.draw.ellipse(self.screen, (200, 200, 200), rect)
            
            rad = math.radians(atk.get('direction', 270))
            end_x = atk.get('x',0) + math.cos(rad) * 60
            end_y = atk.get('y',0) - math.sin(rad) * 60
            pygame.draw.line(self.screen, (255, 0, 0), (atk.get('x',0), atk.get('y',0)), (end_x, end_y), 4)

    def draw_ui(self):
        self.screen.fill((30, 30, 30))
        
        pygame.draw.rect(self.screen, (40, 40, 40), self.ui_rects["toolbox"])
        pygame.draw.rect(self.screen, (40, 40, 40), self.ui_rects["properties"])
        pygame.draw.rect(self.screen, (50, 50, 50), self.ui_rects["timeline"])
        pygame.draw.rect(self.screen, (0, 0, 0), self.ui_rects["arena"])
        
        battle_box = pygame.Rect(0, 0, 500, 400)
        battle_box.center = self.ui_rects["arena"].center
        pygame.draw.rect(self.screen, (255, 255, 255), battle_box, 2)
        
        # Draw attacks in arena for current frame
        for i, atk in enumerate(self.fight_data['frames'][self.current_frame]):
            self.draw_editor_attack(atk, i == self.selected_attack_idx)
            
        # Draw Buttons
        pygame.draw.rect(self.screen, (100, 50, 50), self.btn_test)
        self.screen.blit(self.font.render("TEST BATTLE", True, (255, 255, 255)), (self.btn_test.x + 10, self.btn_test.y + 6))
        
        pygame.draw.rect(self.screen, (100, 100, 50), self.btn_preview)
        self.screen.blit(self.font.render("PREVIEW (NO DMG)", True, (255, 255, 255)), (self.btn_preview.x + 10, self.btn_preview.y + 6))
        
        pygame.draw.rect(self.screen, (50, 100, 50), self.btn_save)
        self.screen.blit(self.font.render("SAVE FIGHT", True, (255, 255, 255)), (self.btn_save.x + 10, self.btn_save.y + 6))
        
        # Frame Controls
        pygame.draw.rect(self.screen, (60, 60, 60), self.btn_prev_frame)
        self.screen.blit(self.font.render("<", True, (255, 255, 255)), (self.btn_prev_frame.x + 15, self.btn_prev_frame.y + 6))
        
        pygame.draw.rect(self.screen, (60, 60, 60), self.btn_next_frame)
        self.screen.blit(self.font.render(">", True, (255, 255, 255)), (self.btn_next_frame.x + 15, self.btn_next_frame.y + 6))
        
        frame_lbl = self.font.render(f"Frame {self.current_frame}", True, (255, 255, 255))
        self.screen.blit(frame_lbl, (60, 126))
        
        for btn in self.add_btns:
            pygame.draw.rect(self.screen, (70, 70, 90), btn["rect"])
            self.screen.blit(self.font.render(btn["label"], True, (255, 255, 255)), (btn["rect"].x + 5, btn["rect"].y + 5))
            
        # Timeline items for current frame
        for i, atk in enumerate(self.fight_data['frames'][self.current_frame]):
            start_x = self.ui_rects["timeline"].x + atk['start_time'] * 50
            rect = pygame.Rect(start_x, self.ui_rects["timeline"].y + 20 + i * 30, atk['duration'] * 50, 20)
            pygame.draw.rect(self.screen, (200, 200, 200) if i != self.selected_attack_idx else (255, 200, 200), rect)
            self.screen.blit(self.font.render(atk['type'], True, (0, 0, 0)), (rect.x + 5, rect.y + 2))
            
        # Draw Properties
        if self.selected_attack_idx != -1:
            atk = self.fight_data['frames'][self.current_frame][self.selected_attack_idx]
            y = 20
            self.screen.blit(self.font.render(f"Edit: {atk['type']}", True, (255, 255, 255)), (self.ui_rects["properties"].x + 10, y))
            y += 30
            self.screen.blit(self.font.render("Scroll wheel to rotate", True, (150, 150, 150)), (self.ui_rects["properties"].x + 10, y))
            y += 20
            for k, v in atk.items():
                if k not in ['type']:
                    self.screen.blit(self.font.render(f"{k}: {v}", True, (200, 200, 200)), (self.ui_rects["properties"].x + 10, y))
                    y += 25
            
            # Delete button
            pygame.draw.rect(self.screen, (200, 50, 50), self.btn_delete)
            self.screen.blit(self.font.render("DELETE ATTACK", True, (255, 255, 255)), (self.btn_delete.x + 20, self.btn_delete.y + 6))
        
    def get_attack_rect(self, atk):
        if atk['type'] in ['bone', 'blue_bone', 'orange_bone']:
            return pygame.Rect(atk.get('x',0), atk.get('y',0), atk.get('width',20), atk.get('height',100))
        elif atk['type'] == 'gaster_blaster':
            w, h = atk.get('head_width', 80), atk.get('head_height', 100)
            return pygame.Rect(atk.get('x',0) - w//2, atk.get('y',0) - h//2, w, h)
        return pygame.Rect(0,0,0,0)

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
                    if event.key == pygame.K_DELETE or event.key == pygame.K_BACKSPACE:
                        self.delete_selected()
                        
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        if self.btn_test.collidepoint(event.pos):
                            battle = BattleEngine(self.screen, self.fight_data, preview_mode=False)
                            battle.run()
                        elif self.btn_preview.collidepoint(event.pos):
                            battle = BattleEngine(self.screen, self.fight_data, preview_mode=True)
                            battle.run()
                        elif self.btn_save.collidepoint(event.pos):
                            path = os.path.join("saves", "test_fight.json")
                            os.makedirs("saves", exist_ok=True)
                            with open(path, 'w') as f:
                                json.dump(self.fight_data, f, indent=4)
                            print(f"Saved fight to {path}")
                        elif self.btn_prev_frame.collidepoint(event.pos):
                            if self.current_frame > 0:
                                self.current_frame -= 1
                                self.selected_attack_idx = -1
                        elif self.btn_next_frame.collidepoint(event.pos):
                            self.current_frame += 1
                            if self.current_frame >= len(self.fight_data['frames']):
                                self.fight_data['frames'].append([]) # Create new empty frame
                            self.selected_attack_idx = -1
                        elif self.selected_attack_idx != -1 and self.btn_delete.collidepoint(event.pos):
                            self.delete_selected()
                        else:
                            # Check Add buttons
                            handled = False
                            for btn in self.add_btns:
                                if btn["rect"].collidepoint(event.pos):
                                    self.add_attack(btn["type"])
                                    handled = True
                                    break
                            
                            # Check Arena selection
                            if not handled and self.ui_rects["arena"].collidepoint(event.pos):
                                self.selected_attack_idx = -1
                                # Iterate backwards to select top-most
                                frame_atks = self.fight_data['frames'][self.current_frame]
                                for i in range(len(frame_atks) - 1, -1, -1):
                                    atk = frame_atks[i]
                                    rect = self.get_attack_rect(atk)
                                    if rect.collidepoint(event.pos):
                                        self.selected_attack_idx = i
                                        self.dragging = True
                                        break
                                        
                if event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        self.dragging = False
                        
                if event.type == pygame.MOUSEMOTION:
                    if self.dragging and self.selected_attack_idx != -1:
                        atk = self.fight_data['frames'][self.current_frame][self.selected_attack_idx]
                        if atk['type'] in ['bone', 'blue_bone', 'orange_bone', 'gaster_blaster']:
                            if 'x' in atk and 'y' in atk:
                                atk['x'] += event.rel[0]
                                atk['y'] += event.rel[1]
                                
                if event.type == pygame.MOUSEWHEEL:
                    if self.selected_attack_idx != -1:
                        atk = self.fight_data['frames'][self.current_frame][self.selected_attack_idx]
                        if 'direction' in atk:
                            atk['direction'] = (atk['direction'] + event.y * 15) % 360
                            
            self.draw_ui()
            pygame.display.flip()
"""

BATTLE_ENGINE_PY = """
import pygame
import sys
from battle.soul import Soul
from attacks.attack import create_attack

class BattleEngine:
    def __init__(self, screen, fight_data=None, preview_mode=False):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 32)
        
        self.battle_box = pygame.Rect(0, 0, 500, 400)
        self.battle_box.center = (screen.get_width()//2, screen.get_height()//2)
        self.soul = Soul(self.battle_box.centerx, self.battle_box.centery)
        
        self.fight_data = fight_data
        self.frames = fight_data.get('frames', [[]]) if fight_data else [[]]
        self.current_frame_idx = 0
        
        self.active_attacks = []
        self.current_time = 0.0
        self.preview_mode = preview_mode
        self.load_frame(self.current_frame_idx)
        
    def load_frame(self, idx):
        self.active_attacks = []
        self.current_time = 0.0
        if idx < len(self.frames):
            for atk_data in self.frames[idx]:
                self.active_attacks.append(create_attack(atk_data))
                
    def check_frame_complete(self):
        if not self.active_attacks:
            return True
        # Check if all attacks are finished
        for atk in self.active_attacks:
            if not atk.finished:
                return False
        return True
            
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
            
            for attack in self.active_attacks:
                attack.update(dt, self.current_time)
                if attack.active:
                    attack.check_collision(self.soul)
                    
            if self.check_frame_complete():
                self.current_frame_idx += 1
                if self.current_frame_idx < len(self.frames):
                    self.load_frame(self.current_frame_idx)
                else:
                    return "menu" # Fight finished
                    
            if self.preview_mode:
                self.soul.hp = self.soul.max_hp
                
            self.draw()
            pygame.display.flip()
            
    def draw(self):
        self.screen.fill((0, 0, 0))
        pygame.draw.rect(self.screen, (255, 255, 255), self.battle_box, 4)
        self.soul.draw(self.screen)
        
        for attack in self.active_attacks:
            if attack.active:
                attack.draw(self.screen)
                
        hp_text = self.font.render(f"HP {self.soul.hp}/{self.soul.max_hp} {'[PREVIEW MODE]' if self.preview_mode else ''}", True, (255, 255, 255))
        self.screen.blit(hp_text, (self.battle_box.left, self.battle_box.bottom + 20))
"""

with open('editor/editor_ui.py', 'w', encoding='utf-8') as f:
    f.write(EDITOR_PY)
with open('battle/battle_engine.py', 'w', encoding='utf-8') as f:
    f.write(BATTLE_ENGINE_PY)
print("Added Frames and Delete button.")
