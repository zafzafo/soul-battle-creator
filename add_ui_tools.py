import os

EDITOR_UI_PY_UPGRADE = """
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
            "attacks": []
        }
        
        # Tool buttons
        self.btn_test = pygame.Rect(10, 10, 180, 40)
        self.btn_save = pygame.Rect(10, 60, 180, 40)
        
        self.add_btns = [
            {"label": "+ Bone", "type": "bone", "rect": pygame.Rect(10, 120, 180, 30)},
            {"label": "+ Blue Bone", "type": "blue_bone", "rect": pygame.Rect(10, 160, 180, 30)},
            {"label": "+ Orange Bone", "type": "orange_bone", "rect": pygame.Rect(10, 200, 180, 30)},
            {"label": "+ Gaster Blaster", "type": "gaster_blaster", "rect": pygame.Rect(10, 240, 180, 30)},
            {"label": "+ Gravity", "type": "gravity", "rect": pygame.Rect(10, 280, 180, 30)}
        ]
        
    def add_attack(self, atk_type):
        new_atk = {"type": atk_type, "start_time": 0.0, "duration": 3.0}
        if atk_type in ["bone", "blue_bone", "orange_bone"]:
            new_atk.update({"x": 600, "y": 300, "width": 20, "height": 100, "speed": 150, "direction": 180})
        elif atk_type == "gaster_blaster":
            new_atk.update({"x": 640, "y": 150, "head_width": 80, "head_height": 100, "direction": 270, "charge_time": 1.0, "blast_duration": 1.0})
        elif atk_type == "gravity":
            new_atk.update({"gravity_dir": "UP"})
            
        self.fight_data['attacks'].append(new_atk)
        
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
        
        # Draw Add Buttons
        for btn in self.add_btns:
            pygame.draw.rect(self.screen, (70, 70, 90), btn["rect"])
            lbl_btn = self.font.render(btn["label"], True, (255, 255, 255))
            self.screen.blit(lbl_btn, (btn["rect"].x + 5, btn["rect"].y + 5))
            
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
                            
                        # Check Add buttons
                        for btn in self.add_btns:
                            if btn["rect"].collidepoint(event.pos):
                                self.add_attack(btn["type"])
                                
            self.draw_ui()
            pygame.display.flip()
"""

with open('editor/editor_ui.py', 'w', encoding='utf-8') as f:
    f.write(EDITOR_UI_PY_UPGRADE)
print("Updated UI to allow adding attacks.")
