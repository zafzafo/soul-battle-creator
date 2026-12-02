import os

BATTLE_ENGINE_UPGRADE = """import pygame
import sys
import copy
from battle.soul import Soul
from attacks.attack import create_attack
from assets.graphics import BOSS_PIXELS, build_surface

class BattleEngine:
    def __init__(self, screen, fight_data=None, preview_mode=False):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 32)
        self.big_font = pygame.font.SysFont(None, 64)
        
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
        
        self.boss_surf = build_surface(BOSS_PIXELS, 6, color1=(0,0,0), color2=(255,255,255), color3=(0,100,255), color4=(50,50,50))
        self.state = "playing" # playing, player_dead, boss_dead
        self.death_timer = 0.0
        self.phase = 1
        
    def load_frame(self, idx):
        self.active_attacks = []
        self.current_time = 0.0
        if idx == 20: self.phase = 2
        if idx == 40:
            self.state = "boss_dead"
            self.death_timer = 0.0
            return
            
        if idx < len(self.frames):
            for atk_data in self.frames[idx]:
                self.active_attacks.append(create_attack(atk_data))
                
    def check_frame_complete(self):
        if not self.active_attacks:
            return True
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
                        
            if self.state == "playing":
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
                        return "menu"
                        
                if self.preview_mode:
                    self.soul.hp = self.soul.max_hp
                    
                if self.soul.hp <= 0:
                    self.state = "player_dead"
                    self.death_timer = 0.0
            else:
                self.death_timer += dt
                if self.death_timer > 4.0:
                    return "menu"
                
            self.draw()
            pygame.display.flip()
            
    def draw(self):
        self.screen.fill((0, 0, 0))
        
        if self.state == "playing":
            pygame.draw.rect(self.screen, (255, 255, 255), self.battle_box, 4)
            boss_rect = self.boss_surf.get_rect(center=(self.screen.get_width()//2, self.battle_box.top - 100))
            self.screen.blit(self.boss_surf, boss_rect.topleft)
            
            if self.phase == 2:
                p2_txt = self.font.render("PHASE 2", True, (255, 0, 0))
                self.screen.blit(p2_txt, (self.screen.get_width()//2 - 50, 20))
                
            self.soul.draw(self.screen)
            for attack in self.active_attacks:
                if attack.active:
                    attack.draw(self.screen)
            hp_text = self.font.render(f"HP {self.soul.hp}/{self.soul.max_hp} {'[PREVIEW MODE]' if self.preview_mode else ''}", True, (255, 255, 255))
            self.screen.blit(hp_text, (self.battle_box.left, self.battle_box.bottom + 20))
            
        elif self.state == "player_dead":
            # Soul shatter effect
            if self.death_timer < 1.0:
                self.soul.draw(self.screen)
            elif self.death_timer < 2.0:
                pygame.draw.circle(self.screen, (255, 0, 0), self.soul.rect.center, int((self.death_timer - 1.0) * 50), 2)
            else:
                txt = self.big_font.render("GAME OVER", True, (255, 255, 255))
                self.screen.blit(txt, (self.screen.get_width()//2 - 150, self.screen.get_height()//2 - 50))
                
        elif self.state == "boss_dead":
            txt = self.big_font.render("9999999 DAMAGE", True, (255, 0, 0))
            self.screen.blit(txt, (self.screen.get_width()//2 - 200, self.screen.get_height()//2 - 50))
"""
with open('battle/battle_engine.py', 'w', encoding='utf-8') as f:
    f.write(BATTLE_ENGINE_UPGRADE)

# Update UI to add copy/paste
with open('editor/editor_ui.py', 'r', encoding='utf-8') as f:
    ui_code = f.read()
    
COPIED_VAR = "        self.dragging = False\n        self.clipboard = None\n        self.btn_copy = pygame.Rect(1090, 400, 80, 30)\n        self.btn_paste = pygame.Rect(1180, 400, 80, 30)"
ui_code = ui_code.replace("        self.dragging = False", COPIED_VAR)

# Draw buttons
DRAW_BTNS = """            # Delete button
            pygame.draw.rect(self.screen, (200, 50, 50), self.btn_delete)
            self.screen.blit(self.font.render("DELETE", True, (255, 255, 255)), (self.btn_delete.x + 20, self.btn_delete.y + 6))
            
            # Copy Paste
            pygame.draw.rect(self.screen, (100, 100, 200), self.btn_copy)
            self.screen.blit(self.font.render("COPY", True, (255, 255, 255)), (self.btn_copy.x + 15, self.btn_copy.y + 6))
            pygame.draw.rect(self.screen, (100, 200, 100), self.btn_paste)
            self.screen.blit(self.font.render("PASTE", True, (255, 255, 255)), (self.btn_paste.x + 10, self.btn_paste.y + 6))"""
ui_code = ui_code.replace("""            # Delete button
            pygame.draw.rect(self.screen, (200, 50, 50), self.btn_delete)
            self.screen.blit(self.font.render("DELETE ATTACK", True, (255, 255, 255)), (self.btn_delete.x + 20, self.btn_delete.y + 6))""", DRAW_BTNS)

import sys
# Update keys
KEY_UPDATE = """                        elif self.selected_attack_idx != -1 and self.btn_delete.collidepoint(event.pos):
                            self.delete_selected()
                        elif self.selected_attack_idx != -1 and self.btn_copy.collidepoint(event.pos):
                            import copy
                            self.clipboard = copy.deepcopy(self.fight_data['frames'][self.current_frame][self.selected_attack_idx])
                        elif self.btn_paste.collidepoint(event.pos) and self.clipboard:
                            import copy
                            new_atk = copy.deepcopy(self.clipboard)
                            if 'x' in new_atk: new_atk['x'] += 20
                            if 'y' in new_atk: new_atk['y'] += 20
                            self.fight_data['frames'][self.current_frame].append(new_atk)
                            self.selected_attack_idx = len(self.fight_data['frames'][self.current_frame]) - 1"""
ui_code = ui_code.replace("""                        elif self.selected_attack_idx != -1 and self.btn_delete.collidepoint(event.pos):
                            self.delete_selected()""", KEY_UPDATE)

with open('editor/editor_ui.py', 'w', encoding='utf-8') as f:
    f.write(ui_code)
