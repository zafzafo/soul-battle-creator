import os
import json

script_dir = os.path.dirname(os.path.abspath(__file__))
battle_engine_path = os.path.join(script_dir, "battle", "battle_engine.py")
editor_ui_path = os.path.join(script_dir, "editor", "editor_ui.py")

# ==================== 1. UPDATE BATTLE ENGINE ====================
with open(battle_engine_path, "r", encoding="utf-8") as f:
    be_text = f.read()

# Add more healing items to default_items
old_items_code = '''        self.default_items = [
            {"name": "Butterscotch Pie", "desc": "* Butterscotch Pie (Max HP)", "amount": 92},
            {"name": "Steak", "desc": "* Steak (+60 HP)", "amount": 60},
            {"name": "Legendary Hero", "desc": "* Legendary Hero (+40 HP)", "amount": 40},
            {"name": "Sea Tea", "desc": "* Sea Tea (+20 HP)", "amount": 20}
        ]'''

new_items_code = '''        self.default_items = [
            {"name": "Butterscotch Pie", "desc": "* Butterscotch Pie (Max HP)", "amount": 92},
            {"name": "Face Steak", "desc": "* Face Steak (+60 HP)", "amount": 60},
            {"name": "Snowman Piece", "desc": "* Snowman Piece (+45 HP)", "amount": 45},
            {"name": "Legendary Hero", "desc": "* Legendary Hero (+40 HP)", "amount": 40},
            {"name": "Glamburger", "desc": "* Glamburger (+27 HP)", "amount": 27},
            {"name": "Cinna Bunny", "desc": "* Cinna Bunny (+22 HP)", "amount": 22},
            {"name": "Astronaut Food", "desc": "* Astronaut Food (+21 HP)", "amount": 21},
            {"name": "Sea Tea", "desc": "* Sea Tea (+20 HP)", "amount": 20}
        ]'''

if old_items_code in be_text:
    be_text = be_text.replace(old_items_code, new_items_code)
    print("Updated default_items in battle_engine.py")
else:
    print("Warning: old_items_code not found in battle_engine.py")

# Ensure fight ends at frame 40 (if idx == 40: self.state = "boss_dead")
if "if idx == 30:" in be_text:
    be_text = be_text.replace("if idx == 30:", "if idx == 40:")
    print("Replaced idx == 30 with idx == 40 in battle_engine.py")

with open(battle_engine_path, "w", encoding="utf-8") as f:
    f.write(be_text)


# ==================== 2. UPDATE EDITOR UI ====================
with open(editor_ui_path, "r", encoding="utf-8") as f:
    ed_text = f.read()

# Replace mode buttons in __init__
old_mode_btns = '''        # Mode selector: "fight" or "hb1", "hb2", "hb3"
        self.edit_mode = "fight"
        self.btn_mode_fight = pygame.Rect(10, 94, 88, 22)
        self.btn_mode_hb = pygame.Rect(102, 94, 88, 22)'''

new_mode_btns = '''        # Mode selector: "fight", "hb1", "hb2", "hb3"
        self.edit_mode = "fight"
        self.btn_mode_fight = pygame.Rect(10, 94, 56, 22)
        self.btn_mode_hb1 = pygame.Rect(70, 94, 38, 22)
        self.btn_mode_hb2 = pygame.Rect(112, 94, 38, 22)
        self.btn_mode_hb3 = pygame.Rect(154, 94, 38, 22)'''

if old_mode_btns in ed_text:
    ed_text = ed_text.replace(old_mode_btns, new_mode_btns)
    print("Updated mode buttons in editor_ui.py")
else:
    print("Warning: old_mode_btns not found in editor_ui.py")

# Add get_active_frames and update get_frame_duration & set_frame_duration
old_dur_methods = '''    def get_frame_duration(self, frame_idx):
        self.ensure_frame_durations()
        if frame_idx < len(self.fight_data['frame_durations']):
            return float(self.fight_data['frame_durations'][frame_idx])
        return 3.0
        
    def set_frame_duration(self, frame_idx, dur):
        self.ensure_frame_durations()
        if frame_idx < len(self.fight_data['frame_durations']):
            self.fight_data['frame_durations'][frame_idx] = round(max(0.5, float(dur)), 1)'''

new_dur_methods = '''    def get_active_frames(self):
        self.ensure_frame_durations()
        if self.edit_mode == "hb1":
            return self.fight_data['heal_blockers'][0]
        elif self.edit_mode == "hb2":
            return self.fight_data['heal_blockers'][1]
        elif self.edit_mode == "hb3":
            return self.fight_data['heal_blockers'][2]
        return self.fight_data['frames']

    def get_frame_duration(self, frame_idx):
        self.ensure_frame_durations()
        if self.edit_mode.startswith("hb"):
            frames = self.get_active_frames()
            if frame_idx < len(frames) and frames[frame_idx]:
                max_d = max((float(atk.get('start_time', 0.0)) + float(atk.get('duration', 3.0)) for atk in frames[frame_idx]), default=3.0)
                return round(max(0.5, max_d), 1)
            return 3.0
        if frame_idx < len(self.fight_data['frame_durations']):
            return float(self.fight_data['frame_durations'][frame_idx])
        return 3.0
        
    def set_frame_duration(self, frame_idx, dur):
        self.ensure_frame_durations()
        if not self.edit_mode.startswith("hb"):
            if frame_idx < len(self.fight_data['frame_durations']):
                self.fight_data['frame_durations'][frame_idx] = round(max(0.5, float(dur)), 1)'''

if old_dur_methods in ed_text:
    ed_text = ed_text.replace(old_dur_methods, new_dur_methods)
    print("Updated duration & active frames methods in editor_ui.py")
else:
    print("Warning: old_dur_methods not found in editor_ui.py")

# Update add_attack, delete_selected, add_frame, delete_current_frame
old_frame_ops = '''        self.fight_data['frames'][self.current_frame].append(new_atk)
        self.selected_attack_idx = len(self.fight_data['frames'][self.current_frame]) - 1
        
    def delete_selected(self):
        if self.selected_attack_idx != -1 and self.selected_attack_idx < len(self.fight_data['frames'][self.current_frame]):
            self.fight_data['frames'][self.current_frame].pop(self.selected_attack_idx)
            self.selected_attack_idx = -1
            
    def add_frame(self):
        self.current_frame += 1
        self.fight_data['frames'].insert(self.current_frame, [])
        self.fight_data['frame_durations'].insert(self.current_frame, 3.0)
        cur_w, cur_h = self.get_current_box_size()
        cur_rot = self.get_current_camera_rotation()
        self.fight_data['frame_box_sizes'].insert(self.current_frame, [cur_w, cur_h])
        self.fight_data['frame_camera_rotations'].insert(self.current_frame, cur_rot)
        self.selected_attack_idx = -1
        
    def delete_current_frame(self):
        if len(self.fight_data['frames']) > 1:
            self.fight_data['frames'].pop(self.current_frame)
            self.fight_data['frame_durations'].pop(self.current_frame)
            if 'frame_box_sizes' in self.fight_data and self.current_frame < len(self.fight_data['frame_box_sizes']):
                self.fight_data['frame_box_sizes'].pop(self.current_frame)
            if 'frame_camera_rotations' in self.fight_data and self.current_frame < len(self.fight_data['frame_camera_rotations']):
                self.fight_data['frame_camera_rotations'].pop(self.current_frame)
            if self.current_frame >= len(self.fight_data['frames']):
                self.current_frame = len(self.fight_data['frames']) - 1
            self.selected_attack_idx = -1'''

new_frame_ops = '''        active_frames = self.get_active_frames()
        if self.current_frame < len(active_frames):
            active_frames[self.current_frame].append(new_atk)
            self.selected_attack_idx = len(active_frames[self.current_frame]) - 1
        
    def delete_selected(self):
        active_frames = self.get_active_frames()
        if self.current_frame < len(active_frames):
            if self.selected_attack_idx != -1 and self.selected_attack_idx < len(active_frames[self.current_frame]):
                active_frames[self.current_frame].pop(self.selected_attack_idx)
                self.selected_attack_idx = -1
            
    def add_frame(self):
        if self.edit_mode.startswith("hb"):
            return
        self.current_frame += 1
        self.fight_data['frames'].insert(self.current_frame, [])
        self.fight_data['frame_durations'].insert(self.current_frame, 3.0)
        cur_w, cur_h = self.get_current_box_size()
        cur_rot = self.get_current_camera_rotation()
        self.fight_data['frame_box_sizes'].insert(self.current_frame, [cur_w, cur_h])
        self.fight_data['frame_camera_rotations'].insert(self.current_frame, cur_rot)
        self.selected_attack_idx = -1
        
    def delete_current_frame(self):
        if self.edit_mode.startswith("hb"):
            return
        if len(self.fight_data['frames']) > 1:
            self.fight_data['frames'].pop(self.current_frame)
            self.fight_data['frame_durations'].pop(self.current_frame)
            if 'frame_box_sizes' in self.fight_data and self.current_frame < len(self.fight_data['frame_box_sizes']):
                self.fight_data['frame_box_sizes'].pop(self.current_frame)
            if 'frame_camera_rotations' in self.fight_data and self.current_frame < len(self.fight_data['frame_camera_rotations']):
                self.fight_data['frame_camera_rotations'].pop(self.current_frame)
            if self.current_frame >= len(self.fight_data['frames']):
                self.current_frame = len(self.fight_data['frames']) - 1
            self.selected_attack_idx = -1'''

if old_frame_ops in ed_text:
    ed_text = ed_text.replace(old_frame_ops, new_frame_ops)
    print("Updated frame operations in editor_ui.py")
else:
    print("Warning: old_frame_ops not found in editor_ui.py")

# Update draw_ui in editor_ui.py
old_draw_ui_section = '''        # Draw current frame attacks in arena
        current_attacks = self.fight_data['frames'][self.current_frame]
        for i, atk in enumerate(current_attacks):
            self.draw_editor_attack(atk, i == self.selected_attack_idx)
            
        # Top Tool Buttons
        pygame.draw.rect(self.screen, (160, 40, 40), self.btn_test, border_radius=4)
        t_lbl = self.font.render("TEST BATTLE", True, (255, 255, 255))
        self.screen.blit(t_lbl, (self.btn_test.centerx - t_lbl.get_width()//2, self.btn_test.centery - t_lbl.get_height()//2))
        
        pygame.draw.rect(self.screen, (150, 110, 30), self.btn_preview, border_radius=4)
        p_lbl = self.font.render("PREVIEW (NO DMG)", True, (255, 255, 255))
        self.screen.blit(p_lbl, (self.btn_preview.centerx - p_lbl.get_width()//2, self.btn_preview.centery - p_lbl.get_height()//2))
        
        pygame.draw.rect(self.screen, (40, 120, 50), self.btn_save, border_radius=4)
        s_lbl = self.font.render("SAVE", True, (255, 255, 255))
        self.screen.blit(s_lbl, (self.btn_save.centerx - s_lbl.get_width()//2, self.btn_save.centery - s_lbl.get_height()//2))
        
        pygame.draw.rect(self.screen, (50, 90, 140), self.btn_load, border_radius=4)
        l_lbl = self.font.render("LOAD", True, (255, 255, 255))
        self.screen.blit(l_lbl, (self.btn_load.centerx - l_lbl.get_width()//2, self.btn_load.centery - l_lbl.get_height()//2))
        
        # Frame Navigation
        pygame.draw.rect(self.screen, (60, 60, 75), self.btn_prev_frame, border_radius=3)
        self.screen.blit(self.font.render("<", True, (255, 255, 255)), (self.btn_prev_frame.x + 13, self.btn_prev_frame.y + 3))
        
        pygame.draw.rect(self.screen, (60, 60, 75), self.btn_next_frame, border_radius=3)
        self.screen.blit(self.font.render(">", True, (255, 255, 255)), (self.btn_next_frame.x + 13, self.btn_next_frame.y + 3))
        
        frame_str = f"Frame {self.current_frame + 1}/{len(self.fight_data['frames'])}"
        f_lbl = self.font.render(frame_str, True, (255, 255, 255))
        self.screen.blit(f_lbl, (self.ui_rects["toolbox"].centerx - f_lbl.get_width()//2, 100))
        
        # Editable Frame Duration controls
        cur_frame_dur = self.get_frame_duration(self.current_frame)
        pygame.draw.rect(self.screen, (75, 50, 90), self.btn_frame_len_down, border_radius=3)
        self.screen.blit(self.font.render("-0.5", True, (255, 255, 255)), (self.btn_frame_len_down.x + 7, self.btn_frame_len_down.y + 2))
        
        pygame.draw.rect(self.screen, (75, 50, 90), self.btn_frame_len_up, border_radius=3)
        self.screen.blit(self.font.render("+0.5", True, (255, 255, 255)), (self.btn_frame_len_up.x + 7, self.btn_frame_len_up.y + 2))
        
        dur_str = f"Len: {cur_frame_dur:.1f}s"
        d_lbl = self.font.render(dur_str, True, (255, 220, 150))
        self.screen.blit(d_lbl, (self.ui_rects["toolbox"].centerx - d_lbl.get_width()//2, 126))
        
        # Add / Delete Frame buttons
        pygame.draw.rect(self.screen, (50, 70, 90), self.btn_add_frame, border_radius=3)
        af_lbl = self.small_font.render("+ New Frame", True, (255, 255, 255))
        self.screen.blit(af_lbl, (self.btn_add_frame.centerx - af_lbl.get_width()//2, self.btn_add_frame.centery - af_lbl.get_height()//2))
        
        pygame.draw.rect(self.screen, (90, 50, 50), self.btn_del_frame, border_radius=3)
        df_lbl = self.small_font.render("- Del Frame", True, (255, 255, 255))
        self.screen.blit(df_lbl, (self.btn_del_frame.centerx - df_lbl.get_width()//2, self.btn_del_frame.centery - df_lbl.get_height()//2))'''

new_draw_ui_section = '''        # Draw current frame attacks in arena
        active_frames = self.get_active_frames()
        current_attacks = active_frames[self.current_frame] if self.current_frame < len(active_frames) else []
        for i, atk in enumerate(current_attacks):
            self.draw_editor_attack(atk, i == self.selected_attack_idx)
            
        # Top Tool Buttons
        pygame.draw.rect(self.screen, (160, 40, 40), self.btn_test, border_radius=4)
        t_lbl = self.font.render("TEST BATTLE", True, (255, 255, 255))
        self.screen.blit(t_lbl, (self.btn_test.centerx - t_lbl.get_width()//2, self.btn_test.centery - t_lbl.get_height()//2))
        
        pygame.draw.rect(self.screen, (150, 110, 30), self.btn_preview, border_radius=4)
        p_lbl = self.font.render("PREVIEW (NO DMG)", True, (255, 255, 255))
        self.screen.blit(p_lbl, (self.btn_preview.centerx - p_lbl.get_width()//2, self.btn_preview.centery - p_lbl.get_height()//2))
        
        pygame.draw.rect(self.screen, (40, 120, 50), self.btn_save, border_radius=4)
        s_lbl = self.font.render("SAVE", True, (255, 255, 255))
        self.screen.blit(s_lbl, (self.btn_save.centerx - s_lbl.get_width()//2, self.btn_save.centery - s_lbl.get_height()//2))
        
        pygame.draw.rect(self.screen, (50, 90, 140), self.btn_load, border_radius=4)
        l_lbl = self.font.render("LOAD", True, (255, 255, 255))
        self.screen.blit(l_lbl, (self.btn_load.centerx - l_lbl.get_width()//2, self.btn_load.centery - l_lbl.get_height()//2))

        # Mode Selector Buttons: FIGHT vs HB1, HB2, HB3
        col_fight = (0, 150, 180) if self.edit_mode == "fight" else (50, 50, 65)
        col_hb1 = (180, 80, 40) if self.edit_mode == "hb1" else (60, 50, 50)
        col_hb2 = (180, 80, 40) if self.edit_mode == "hb2" else (60, 50, 50)
        col_hb3 = (180, 80, 40) if self.edit_mode == "hb3" else (60, 50, 50)

        pygame.draw.rect(self.screen, col_fight, self.btn_mode_fight, border_radius=3)
        self.screen.blit(self.small_font.render("FIGHT", True, (255, 255, 255)), (self.btn_mode_fight.x + 9, self.btn_mode_fight.y + 4))

        pygame.draw.rect(self.screen, col_hb1, self.btn_mode_hb1, border_radius=3)
        self.screen.blit(self.small_font.render("HB1", True, (255, 255, 255)), (self.btn_mode_hb1.x + 8, self.btn_mode_hb1.y + 4))

        pygame.draw.rect(self.screen, col_hb2, self.btn_mode_hb2, border_radius=3)
        self.screen.blit(self.small_font.render("HB2", True, (255, 255, 255)), (self.btn_mode_hb2.x + 8, self.btn_mode_hb2.y + 4))

        pygame.draw.rect(self.screen, col_hb3, self.btn_mode_hb3, border_radius=3)
        self.screen.blit(self.small_font.render("HB3", True, (255, 255, 255)), (self.btn_mode_hb3.x + 8, self.btn_mode_hb3.y + 4))

        if self.edit_mode == "fight":
            pygame.draw.rect(self.screen, (255, 255, 255), self.btn_mode_fight, width=1, border_radius=3)
        elif self.edit_mode == "hb1":
            pygame.draw.rect(self.screen, (255, 255, 255), self.btn_mode_hb1, width=1, border_radius=3)
        elif self.edit_mode == "hb2":
            pygame.draw.rect(self.screen, (255, 255, 255), self.btn_mode_hb2, width=1, border_radius=3)
        elif self.edit_mode == "hb3":
            pygame.draw.rect(self.screen, (255, 255, 255), self.btn_mode_hb3, width=1, border_radius=3)
        
        # Frame Navigation
        pygame.draw.rect(self.screen, (60, 60, 75), self.btn_prev_frame, border_radius=3)
        self.screen.blit(self.font.render("<", True, (255, 255, 255)), (self.btn_prev_frame.x + 13, self.btn_prev_frame.y + 3))
        
        pygame.draw.rect(self.screen, (60, 60, 75), self.btn_next_frame, border_radius=3)
        self.screen.blit(self.font.render(">", True, (255, 255, 255)), (self.btn_next_frame.x + 13, self.btn_next_frame.y + 3))
        
        total_frames = len(active_frames)
        mode_prefix = "HB " if self.edit_mode.startswith("hb") else "Frame "
        frame_str = f"{mode_prefix}{self.current_frame + 1}/{total_frames}"
        f_lbl = self.font.render(frame_str, True, (255, 255, 255))
        self.screen.blit(f_lbl, (self.ui_rects["toolbox"].centerx - f_lbl.get_width()//2, 126))
        
        # Editable Frame Duration controls
        cur_frame_dur = self.get_frame_duration(self.current_frame)
        pygame.draw.rect(self.screen, (75, 50, 90), self.btn_frame_len_down, border_radius=3)
        self.screen.blit(self.font.render("-0.5", True, (255, 255, 255)), (self.btn_frame_len_down.x + 7, self.btn_frame_len_down.y + 2))
        
        pygame.draw.rect(self.screen, (75, 50, 90), self.btn_frame_len_up, border_radius=3)
        self.screen.blit(self.font.render("+0.5", True, (255, 255, 255)), (self.btn_frame_len_up.x + 7, self.btn_frame_len_up.y + 2))
        
        dur_str = f"Len: {cur_frame_dur:.1f}s"
        d_lbl = self.font.render(dur_str, True, (255, 220, 150))
        self.screen.blit(d_lbl, (self.ui_rects["toolbox"].centerx - d_lbl.get_width()//2, 152))
        
        # Add / Delete Frame buttons (Disabled visual in HB mode since HB has fixed 3 frames)
        if not self.edit_mode.startswith("hb"):
            pygame.draw.rect(self.screen, (50, 70, 90), self.btn_add_frame, border_radius=3)
            af_lbl = self.small_font.render("+ New Frame", True, (255, 255, 255))
            self.screen.blit(af_lbl, (self.btn_add_frame.centerx - af_lbl.get_width()//2, self.btn_add_frame.centery - af_lbl.get_height()//2))
            
            pygame.draw.rect(self.screen, (90, 50, 50), self.btn_del_frame, border_radius=3)
            df_lbl = self.small_font.render("- Del Frame", True, (255, 255, 255))
            self.screen.blit(df_lbl, (self.btn_del_frame.centerx - df_lbl.get_width()//2, self.btn_del_frame.centery - df_lbl.get_height()//2))
        else:
            hb_label = self.small_font.render("[Heal Blocker: 3 Frames]", True, (255, 180, 100))
            self.screen.blit(hb_label, (self.ui_rects["toolbox"].centerx - hb_label.get_width()//2, 180))'''

if old_draw_ui_section in ed_text:
    ed_text = ed_text.replace(old_draw_ui_section, new_draw_ui_section)
    print("Updated draw_ui in editor_ui.py")
else:
    print("Warning: old_draw_ui_section not found in editor_ui.py")

# Update event loop in editor_ui.py
old_event_loop = '''                    if self.selected_attack_idx != -1 and self.selected_attack_idx < len(self.fight_data['frames'][self.current_frame]):
                        atk = self.fight_data['frames'][self.current_frame][self.selected_attack_idx]
                        if event.key == pygame.K_LEFTBRACKET and 'speed' in atk: # '['
                            atk['speed'] = max(-1000, atk['speed'] - 25)
                        elif event.key == pygame.K_RIGHTBRACKET and 'speed' in atk: # ']'
                            atk['speed'] = min(1000, atk['speed'] + 25)
                        elif event.key == pygame.K_s and 'speed' in atk: # 's' cycles presets
                            presets = [0, 75, 150, 250, 400]
                            cur = atk.get('speed', 150)
                            next_val = presets[0]
                            for p in presets:
                                if p > cur:
                                    next_val = p
                                    break
                            atk['speed'] = next_val
                        elif atk.get('type') in ['gravity', 'slam']:
                            dir_key = 'slam_dir' if atk.get('type') == 'slam' else 'gravity_dir'
                            if event.key == pygame.K_UP: atk[dir_key] = 'UP'
                            elif event.key == pygame.K_DOWN: atk[dir_key] = 'DOWN'
                            elif event.key == pygame.K_LEFT: atk[dir_key] = 'LEFT'
                            elif event.key == pygame.K_RIGHT: atk[dir_key] = 'RIGHT'

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        # Top tool buttons
                        if self.btn_test.collidepoint(event.pos):
                            self.save_fight(self.save_path)
                            battle = BattleEngine(self.screen, self.fight_data, preview_mode=False)
                            await battle.run()
                        elif self.btn_preview.collidepoint(event.pos):
                            battle = BattleEngine(self.screen, self.fight_data, preview_mode=True)
                            await battle.run()
                        elif self.btn_save.collidepoint(event.pos):
                            self.save_fight(self.save_path)
                        elif self.btn_load.collidepoint(event.pos):
                            self.load_fight(self.save_path)
                            
                        # Frame navigation
                        elif self.btn_prev_frame.collidepoint(event.pos):
                            if self.current_frame > 0:
                                self.current_frame -= 1
                                self.selected_attack_idx = -1
                        elif self.btn_next_frame.collidepoint(event.pos):
                            self.current_frame += 1
                            if self.current_frame >= len(self.fight_data['frames']):
                                self.fight_data['frames'].append([])
                                self.fight_data['frame_durations'].append(3.0)
                                self.fight_data['frame_box_sizes'].append([420, 300])
                                self.fight_data['frame_camera_rotations'].append(0)
                            self.selected_attack_idx = -1
                            
                        # Frame length adjustment
                        elif self.btn_frame_len_down.collidepoint(event.pos) or self.btn_tl_len_down.collidepoint(event.pos):
                            cur_d = self.get_frame_duration(self.current_frame)
                            self.set_frame_duration(self.current_frame, round(cur_d - 0.5, 1))
                        elif self.btn_frame_len_up.collidepoint(event.pos) or self.btn_tl_len_up.collidepoint(event.pos):
                            cur_d = self.get_frame_duration(self.current_frame)
                            self.set_frame_duration(self.current_frame, round(cur_d + 0.5, 1))
                            
                        # Frame add / del
                        elif self.btn_add_frame.collidepoint(event.pos):
                            self.add_frame()
                        elif self.btn_del_frame.collidepoint(event.pos):
                            self.delete_current_frame()
                            
                        # Frame Camera Rotation buttons in Toolbox
                        elif any(cbtn["rect"].collidepoint(event.pos) for cbtn in self.cam_buttons):
                            for cbtn in self.cam_buttons:
                                if cbtn["rect"].collidepoint(event.pos):
                                    self.set_current_camera_rotation(cbtn["angle"])
                                    break
                                    
                        # Box Size buttons in Toolbox
                        elif self.btn_box_w_down.collidepoint(event.pos):
                            bw, bh = self.get_current_box_size()
                            self.set_current_box_size(bw - 20, bh)
                        elif self.btn_box_w_up.collidepoint(event.pos):
                            bw, bh = self.get_current_box_size()
                            self.set_current_box_size(bw + 20, bh)
                        elif self.btn_box_h_down.collidepoint(event.pos):
                            bw, bh = self.get_current_box_size()
                            self.set_current_box_size(bw, bh - 20)
                        elif self.btn_box_h_up.collidepoint(event.pos):
                            bw, bh = self.get_current_box_size()
                            self.set_current_box_size(bw, bh + 20)
                        elif any(pbtn["rect"].collidepoint(event.pos) for pbtn in self.box_preset_btns):
                            for pbtn in self.box_preset_btns:
                                if pbtn["rect"].collidepoint(event.pos):
                                    self.set_current_box_size(pbtn["w"], pbtn["h"])
                                    break
                                    
                        # Frame End Marker drag on timeline
                        elif self.btn_frame_end_handle.collidepoint(event.pos) or (
                            self.ui_rects["timeline"].collidepoint(event.pos) and abs(event.pos[0] - self.get_frame_duration(self.current_frame) * 50) < 8
                        ):
                            self.dragging_frame_end = True
                            
                        # Properties panel buttons
                        elif self.selected_attack_idx != -1 and self.btn_delete.collidepoint(event.pos):
                            self.delete_selected()
                        elif self.selected_attack_idx != -1 and self.btn_copy.collidepoint(event.pos):
                            self.clipboard = copy.deepcopy(self.fight_data['frames'][self.current_frame][self.selected_attack_idx])
                        elif self.btn_paste.collidepoint(event.pos) and self.clipboard:
                            new_atk = copy.deepcopy(self.clipboard)
                            if 'x' in new_atk: new_atk['x'] += 20
                            if 'y' in new_atk: new_atk['y'] += 20
                            self.fight_data['frames'][self.current_frame].append(new_atk)
                            self.selected_attack_idx = len(self.fight_data['frames'][self.current_frame]) - 1
                        else:
                            # Speed presets buttons
                            speed_handled = False
                            if self.selected_attack_idx != -1:
                                atk = self.fight_data['frames'][self.current_frame][self.selected_attack_idx]
                                for spd_btn in self.speed_preset_buttons:
                                    if spd_btn["rect"].collidepoint(event.pos):
                                        atk['speed'] = spd_btn["val"]
                                        speed_handled = True
                                        break
                                        
                            # Property buttons (+ / - / toggle)
                            prop_handled = False
                            if not speed_handled and self.selected_attack_idx != -1:
                                atk = self.fight_data['frames'][self.current_frame][self.selected_attack_idx]
                                mods = pygame.key.get_mods()
                                is_shift = bool(mods & pygame.KMOD_SHIFT)
                                for pbtn in self.prop_buttons:
                                    if pbtn["rect"].collidepoint(event.pos):
                                        delta = pbtn["delta"]
                                        if is_shift and pbtn["key"] in ['spin_speed', 'speed', 'direction']:
                                            delta *= 3
                                        self.adjust_property(atk, pbtn["key"], delta, pbtn["min"], pbtn["max"])
                                        prop_handled = True
                                        break
                                        
                            if not speed_handled and not prop_handled:
                                # Add attack buttons
                                add_handled = False
                                for abtn in self.add_btns:
                                    if abtn["rect"].collidepoint(event.pos):
                                        self.add_attack(abtn["type"])
                                        add_handled = True
                                        break
                                        
                                if not add_handled:
                                    # Timeline attack selection & drag
                                    tl_handled = False
                                    if self.ui_rects["timeline"].collidepoint(event.pos):
                                        for blk_rect, atk_idx in reversed(self.timeline_attack_rects):
                                            if blk_rect.collidepoint(event.pos):
                                                self.selected_attack_idx = atk_idx
                                                atk = self.fight_data['frames'][self.current_frame][atk_idx]
                                                self.drag_tl_start_x = event.pos[0]
                                                if event.pos[0] >= blk_rect.right - 8:
                                                    self.dragging_tl_edge = atk_idx
                                                    self.orig_tl_val = float(atk.get('duration', 3.0))
                                                else:
                                                    self.dragging_tl_attack = atk_idx
                                                    self.orig_tl_val = float(atk.get('start_time', 0.0))
                                                tl_handled = True
                                                break
                                                
                                    if not tl_handled and self.ui_rects["arena"].collidepoint(event.pos):
                                        # Check box resize handles
                                        if hasattr(self, 'handle_br') and self.handle_br.collidepoint(event.pos):
                                            self.dragging_box_handle = 'br'
                                            self.box_drag_orig_size = self.get_current_box_size()
                                            self.box_drag_start_pos = event.pos
                                        elif hasattr(self, 'handle_right') and self.handle_right.collidepoint(event.pos):
                                            self.dragging_box_handle = 'right'
                                            self.box_drag_orig_size = self.get_current_box_size()
                                            self.box_drag_start_pos = event.pos
                                        elif hasattr(self, 'handle_bottom') and self.handle_bottom.collidepoint(event.pos):
                                            self.dragging_box_handle = 'bottom'
                                            self.box_drag_orig_size = self.get_current_box_size()
                                            self.box_drag_start_pos = event.pos
                                        else:
                                            # Arena attack selection & drag
                                            self.selected_attack_idx = -1
                                            frame_atks = self.fight_data['frames'][self.current_frame]
                                            for i in range(len(frame_atks) - 1, -1, -1):
                                                atk = frame_atks[i]
                                                rect = self.get_attack_rect(atk)
                                                if rect.collidepoint(event.pos):
                                                    self.selected_attack_idx = i
                                                    self.dragging_arena = True
                                                    break
                                                
                if event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        self.dragging_arena = False
                        self.dragging_frame_end = False
                        self.dragging_tl_attack = -1
                        self.dragging_tl_edge = -1
                        self.dragging_box_handle = None
                        
                if event.type == pygame.MOUSEMOTION:
                    # Dragging box resize handles
                    if self.dragging_box_handle:
                        orig_w, orig_h = self.box_drag_orig_size
                        dx = event.pos[0] - self.box_drag_start_pos[0]
                        dy = event.pos[1] - self.box_drag_start_pos[1]
                        new_w, new_h = orig_w, orig_h
                        if 'right' in self.dragging_box_handle or 'br' in self.dragging_box_handle:
                            new_w = orig_w + dx * 2 # symmetric around center
                        if 'bottom' in self.dragging_box_handle or 'br' in self.dragging_box_handle:
                            new_h = orig_h + dy * 2
                        self.set_current_box_size(new_w, new_h)
                        
                    # Dragging in arena
                    elif self.dragging_arena and self.selected_attack_idx != -1:
                        atk = self.fight_data['frames'][self.current_frame][self.selected_attack_idx]
                        if 'x' in atk and 'y' in atk:
                            atk['x'] += event.rel[0]
                            atk['y'] += event.rel[1]
                            
                    # Dragging frame end marker in timeline
                    elif self.dragging_frame_end:
                        new_dur = max(0.5, round(event.pos[0] / 50.0, 1))
                        self.set_frame_duration(self.current_frame, new_dur)
                        
                    # Dragging attack start_time in timeline
                    elif self.dragging_tl_attack != -1:
                        atk = self.fight_data['frames'][self.current_frame][self.dragging_tl_attack]
                        dx = event.pos[0] - self.drag_tl_start_x
                        new_start = max(0.0, round(self.orig_tl_val + dx / 50.0, 2))
                        atk['start_time'] = new_start
                        
                    # Dragging attack duration in timeline
                    elif self.dragging_tl_edge != -1:
                        atk = self.fight_data['frames'][self.current_frame][self.dragging_tl_edge]
                        dx = event.pos[0] - self.drag_tl_start_x
                        new_dur = max(0.2, round(self.orig_tl_val + dx / 50.0, 2))
                        atk['duration'] = new_dur
                        
                if event.type == pygame.MOUSEWHEEL:
                    mods = pygame.key.get_mods()
                    is_shift = bool(mods & pygame.KMOD_SHIFT)
                    is_ctrl = bool(mods & pygame.KMOD_CTRL)
                    mouse_pos = pygame.mouse.get_pos()
                    
                    # Hovering over properties panel
                    if self.ui_rects["properties"].collidepoint(mouse_pos) and self.selected_attack_idx != -1:
                        atk = self.fight_data['frames'][self.current_frame][self.selected_attack_idx]
                        for pbtn in self.prop_buttons:
                            if pbtn.get("row_rect") and pbtn["row_rect"].collidepoint(mouse_pos):
                                delta = abs(pbtn["delta"]) * event.y
                                if is_shift and pbtn["key"] in ['spin_speed', 'speed', 'direction']:
                                    delta *= 3
                                self.adjust_property(atk, pbtn["key"], delta, pbtn["min"], pbtn["max"])
                                break
                    # Hovering over timeline
                    elif self.ui_rects["timeline"].collidepoint(mouse_pos):
                        cur_d = self.get_frame_duration(self.current_frame)
                        self.set_frame_duration(self.current_frame, round(cur_d + event.y * 0.5, 1))
                    # Hovering over arena
                    elif self.selected_attack_idx != -1:
                        atk = self.fight_data['frames'][self.current_frame][self.selected_attack_idx]
                        if is_ctrl and 'speed' in atk:
                            # Adjust bone speed with Ctrl+Wheel!
                            self.adjust_property(atk, 'speed', event.y * 25, -1000, 1000)
                        elif is_shift:
                            # Adjust spin speed
                            self.adjust_property(atk, 'spin_speed', event.y * 15, -720, 720)
                        else:
                            # Adjust direction
                            self.adjust_property(atk, 'direction', event.y * 15, 0, 360)'''

new_event_loop = '''                    if self.selected_attack_idx != -1:
                        active_frames = self.get_active_frames()
                        if self.current_frame < len(active_frames) and self.selected_attack_idx < len(active_frames[self.current_frame]):
                            atk = active_frames[self.current_frame][self.selected_attack_idx]
                            if event.key == pygame.K_LEFTBRACKET and 'speed' in atk: # '['
                                atk['speed'] = max(-1000, atk['speed'] - 25)
                            elif event.key == pygame.K_RIGHTBRACKET and 'speed' in atk: # ']'
                                atk['speed'] = min(1000, atk['speed'] + 25)
                            elif event.key == pygame.K_s and 'speed' in atk: # 's' cycles presets
                                presets = [0, 75, 150, 250, 400]
                                cur = atk.get('speed', 150)
                                next_val = presets[0]
                                for p in presets:
                                    if p > cur:
                                        next_val = p
                                        break
                                atk['speed'] = next_val
                            elif atk.get('type') in ['gravity', 'slam']:
                                dir_key = 'slam_dir' if atk.get('type') == 'slam' else 'gravity_dir'
                                if event.key == pygame.K_UP: atk[dir_key] = 'UP'
                                elif event.key == pygame.K_DOWN: atk[dir_key] = 'DOWN'
                                elif event.key == pygame.K_LEFT: atk[dir_key] = 'LEFT'
                                elif event.key == pygame.K_RIGHT: atk[dir_key] = 'RIGHT'

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        # Top tool buttons
                        if self.btn_test.collidepoint(event.pos):
                            self.save_fight(self.save_path)
                            battle = BattleEngine(self.screen, self.fight_data, preview_mode=False)
                            await battle.run()
                        elif self.btn_preview.collidepoint(event.pos):
                            battle = BattleEngine(self.screen, self.fight_data, preview_mode=True)
                            await battle.run()
                        elif self.btn_save.collidepoint(event.pos):
                            self.save_fight(self.save_path)
                        elif self.btn_load.collidepoint(event.pos):
                            self.load_fight(self.save_path)

                        # Mode switcher buttons (FIGHT, HB1, HB2, HB3)
                        elif self.btn_mode_fight.collidepoint(event.pos):
                            self.edit_mode = "fight"
                            self.current_frame = 0
                            self.selected_attack_idx = -1
                        elif self.btn_mode_hb1.collidepoint(event.pos):
                            self.edit_mode = "hb1"
                            self.current_frame = 0
                            self.selected_attack_idx = -1
                        elif self.btn_mode_hb2.collidepoint(event.pos):
                            self.edit_mode = "hb2"
                            self.current_frame = 0
                            self.selected_attack_idx = -1
                        elif self.btn_mode_hb3.collidepoint(event.pos):
                            self.edit_mode = "hb3"
                            self.current_frame = 0
                            self.selected_attack_idx = -1
                            
                        # Frame navigation
                        elif self.btn_prev_frame.collidepoint(event.pos):
                            if self.current_frame > 0:
                                self.current_frame -= 1
                                self.selected_attack_idx = -1
                        elif self.btn_next_frame.collidepoint(event.pos):
                            active_frames = self.get_active_frames()
                            if self.edit_mode.startswith("hb"):
                                if self.current_frame < len(active_frames) - 1:
                                    self.current_frame += 1
                                    self.selected_attack_idx = -1
                            else:
                                self.current_frame += 1
                                if self.current_frame >= len(self.fight_data['frames']):
                                    self.fight_data['frames'].append([])
                                    self.fight_data['frame_durations'].append(3.0)
                                    self.fight_data['frame_box_sizes'].append([420, 300])
                                    self.fight_data['frame_camera_rotations'].append(0)
                                self.selected_attack_idx = -1
                            
                        # Frame length adjustment
                        elif self.btn_frame_len_down.collidepoint(event.pos) or self.btn_tl_len_down.collidepoint(event.pos):
                            cur_d = self.get_frame_duration(self.current_frame)
                            self.set_frame_duration(self.current_frame, round(cur_d - 0.5, 1))
                        elif self.btn_frame_len_up.collidepoint(event.pos) or self.btn_tl_len_up.collidepoint(event.pos):
                            cur_d = self.get_frame_duration(self.current_frame)
                            self.set_frame_duration(self.current_frame, round(cur_d + 0.5, 1))
                            
                        # Frame add / del
                        elif self.btn_add_frame.collidepoint(event.pos):
                            self.add_frame()
                        elif self.btn_del_frame.collidepoint(event.pos):
                            self.delete_current_frame()
                            
                        # Frame Camera Rotation buttons in Toolbox
                        elif any(cbtn["rect"].collidepoint(event.pos) for cbtn in self.cam_buttons):
                            for cbtn in self.cam_buttons:
                                if cbtn["rect"].collidepoint(event.pos):
                                    self.set_current_camera_rotation(cbtn["angle"])
                                    break
                                    
                        # Box Size buttons in Toolbox
                        elif self.btn_box_w_down.collidepoint(event.pos):
                            bw, bh = self.get_current_box_size()
                            self.set_current_box_size(bw - 20, bh)
                        elif self.btn_box_w_up.collidepoint(event.pos):
                            bw, bh = self.get_current_box_size()
                            self.set_current_box_size(bw + 20, bh)
                        elif self.btn_box_h_down.collidepoint(event.pos):
                            bw, bh = self.get_current_box_size()
                            self.set_current_box_size(bw, bh - 20)
                        elif self.btn_box_h_up.collidepoint(event.pos):
                            bw, bh = self.get_current_box_size()
                            self.set_current_box_size(bw, bh + 20)
                        elif any(pbtn["rect"].collidepoint(event.pos) for pbtn in self.box_preset_btns):
                            for pbtn in self.box_preset_btns:
                                if pbtn["rect"].collidepoint(event.pos):
                                    self.set_current_box_size(pbtn["w"], pbtn["h"])
                                    break
                                    
                        # Frame End Marker drag on timeline
                        elif self.btn_frame_end_handle.collidepoint(event.pos) or (
                            self.ui_rects["timeline"].collidepoint(event.pos) and abs(event.pos[0] - self.get_frame_duration(self.current_frame) * 50) < 8
                        ):
                            self.dragging_frame_end = True
                            
                        # Properties panel buttons
                        elif self.selected_attack_idx != -1 and self.btn_delete.collidepoint(event.pos):
                            self.delete_selected()
                        elif self.selected_attack_idx != -1 and self.btn_copy.collidepoint(event.pos):
                            active_frames = self.get_active_frames()
                            if self.current_frame < len(active_frames) and self.selected_attack_idx < len(active_frames[self.current_frame]):
                                self.clipboard = copy.deepcopy(active_frames[self.current_frame][self.selected_attack_idx])
                        elif self.btn_paste.collidepoint(event.pos) and self.clipboard:
                            new_atk = copy.deepcopy(self.clipboard)
                            if 'x' in new_atk: new_atk['x'] += 20
                            if 'y' in new_atk: new_atk['y'] += 20
                            active_frames = self.get_active_frames()
                            if self.current_frame < len(active_frames):
                                active_frames[self.current_frame].append(new_atk)
                                self.selected_attack_idx = len(active_frames[self.current_frame]) - 1
                        else:
                            # Speed presets buttons
                            speed_handled = False
                            active_frames = self.get_active_frames()
                            if self.selected_attack_idx != -1 and self.current_frame < len(active_frames) and self.selected_attack_idx < len(active_frames[self.current_frame]):
                                atk = active_frames[self.current_frame][self.selected_attack_idx]
                                for spd_btn in self.speed_preset_buttons:
                                    if spd_btn["rect"].collidepoint(event.pos):
                                        atk['speed'] = spd_btn["val"]
                                        speed_handled = True
                                        break
                                        
                            # Property buttons (+ / - / toggle)
                            prop_handled = False
                            if not speed_handled and self.selected_attack_idx != -1 and self.current_frame < len(active_frames) and self.selected_attack_idx < len(active_frames[self.current_frame]):
                                atk = active_frames[self.current_frame][self.selected_attack_idx]
                                mods = pygame.key.get_mods()
                                is_shift = bool(mods & pygame.KMOD_SHIFT)
                                for pbtn in self.prop_buttons:
                                    if pbtn["rect"].collidepoint(event.pos):
                                        delta = pbtn["delta"]
                                        if is_shift and pbtn["key"] in ['spin_speed', 'speed', 'direction']:
                                            delta *= 3
                                        self.adjust_property(atk, pbtn["key"], delta, pbtn["min"], pbtn["max"])
                                        prop_handled = True
                                        break
                                        
                            if not speed_handled and not prop_handled:
                                # Add attack buttons
                                add_handled = False
                                for abtn in self.add_btns:
                                    if abtn["rect"].collidepoint(event.pos):
                                        self.add_attack(abtn["type"])
                                        add_handled = True
                                        break
                                        
                                if not add_handled:
                                    # Timeline attack selection & drag
                                    tl_handled = False
                                    if self.ui_rects["timeline"].collidepoint(event.pos):
                                        for blk_rect, atk_idx in reversed(self.timeline_attack_rects):
                                            if blk_rect.collidepoint(event.pos):
                                                self.selected_attack_idx = atk_idx
                                                active_frames = self.get_active_frames()
                                                if self.current_frame < len(active_frames) and atk_idx < len(active_frames[self.current_frame]):
                                                    atk = active_frames[self.current_frame][atk_idx]
                                                    self.drag_tl_start_x = event.pos[0]
                                                    if event.pos[0] >= blk_rect.right - 8:
                                                        self.dragging_tl_edge = atk_idx
                                                        self.orig_tl_val = float(atk.get('duration', 3.0))
                                                    else:
                                                        self.dragging_tl_attack = atk_idx
                                                        self.orig_tl_val = float(atk.get('start_time', 0.0))
                                                    tl_handled = True
                                                    break
                                                
                                    if not tl_handled and self.ui_rects["arena"].collidepoint(event.pos):
                                        # Check box resize handles
                                        if hasattr(self, 'handle_br') and self.handle_br.collidepoint(event.pos):
                                            self.dragging_box_handle = 'br'
                                            self.box_drag_orig_size = self.get_current_box_size()
                                            self.box_drag_start_pos = event.pos
                                        elif hasattr(self, 'handle_right') and self.handle_right.collidepoint(event.pos):
                                            self.dragging_box_handle = 'right'
                                            self.box_drag_orig_size = self.get_current_box_size()
                                            self.box_drag_start_pos = event.pos
                                        elif hasattr(self, 'handle_bottom') and self.handle_bottom.collidepoint(event.pos):
                                            self.dragging_box_handle = 'bottom'
                                            self.box_drag_orig_size = self.get_current_box_size()
                                            self.box_drag_start_pos = event.pos
                                        else:
                                            # Arena attack selection & drag
                                            self.selected_attack_idx = -1
                                            active_frames = self.get_active_frames()
                                            if self.current_frame < len(active_frames):
                                                frame_atks = active_frames[self.current_frame]
                                                for i in range(len(frame_atks) - 1, -1, -1):
                                                    atk = frame_atks[i]
                                                    rect = self.get_attack_rect(atk)
                                                    if rect.collidepoint(event.pos):
                                                        self.selected_attack_idx = i
                                                        self.dragging_arena = True
                                                        break
                                                
                if event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        self.dragging_arena = False
                        self.dragging_frame_end = False
                        self.dragging_tl_attack = -1
                        self.dragging_tl_edge = -1
                        self.dragging_box_handle = None
                        
                if event.type == pygame.MOUSEMOTION:
                    # Dragging box resize handles
                    if self.dragging_box_handle:
                        orig_w, orig_h = self.box_drag_orig_size
                        dx = event.pos[0] - self.box_drag_start_pos[0]
                        dy = event.pos[1] - self.box_drag_start_pos[1]
                        new_w, new_h = orig_w, orig_h
                        if 'right' in self.dragging_box_handle or 'br' in self.dragging_box_handle:
                            new_w = orig_w + dx * 2 # symmetric around center
                        if 'bottom' in self.dragging_box_handle or 'br' in self.dragging_box_handle:
                            new_h = orig_h + dy * 2
                        self.set_current_box_size(new_w, new_h)
                        
                    # Dragging in arena
                    elif self.dragging_arena and self.selected_attack_idx != -1:
                        active_frames = self.get_active_frames()
                        if self.current_frame < len(active_frames) and self.selected_attack_idx < len(active_frames[self.current_frame]):
                            atk = active_frames[self.current_frame][self.selected_attack_idx]
                            if 'x' in atk and 'y' in atk:
                                atk['x'] += event.rel[0]
                                atk['y'] += event.rel[1]
                            
                    # Dragging frame end marker in timeline
                    elif self.dragging_frame_end:
                        new_dur = max(0.5, round(event.pos[0] / 50.0, 1))
                        self.set_frame_duration(self.current_frame, new_dur)
                        
                    # Dragging attack start_time in timeline
                    elif self.dragging_tl_attack != -1:
                        active_frames = self.get_active_frames()
                        if self.current_frame < len(active_frames) and self.dragging_tl_attack < len(active_frames[self.current_frame]):
                            atk = active_frames[self.current_frame][self.dragging_tl_attack]
                            dx = event.pos[0] - self.drag_tl_start_x
                            new_start = max(0.0, round(self.orig_tl_val + dx / 50.0, 2))
                            atk['start_time'] = new_start
                        
                    # Dragging attack duration in timeline
                    elif self.dragging_tl_edge != -1:
                        active_frames = self.get_active_frames()
                        if self.current_frame < len(active_frames) and self.dragging_tl_edge < len(active_frames[self.current_frame]):
                            atk = active_frames[self.current_frame][self.dragging_tl_edge]
                            dx = event.pos[0] - self.drag_tl_start_x
                            new_dur = max(0.2, round(self.orig_tl_val + dx / 50.0, 2))
                            atk['duration'] = new_dur
                        
                if event.type == pygame.MOUSEWHEEL:
                    mods = pygame.key.get_mods()
                    is_shift = bool(mods & pygame.KMOD_SHIFT)
                    is_ctrl = bool(mods & pygame.KMOD_CTRL)
                    mouse_pos = pygame.mouse.get_pos()
                    
                    # Hovering over properties panel
                    active_frames = self.get_active_frames()
                    if self.ui_rects["properties"].collidepoint(mouse_pos) and self.selected_attack_idx != -1 and self.current_frame < len(active_frames) and self.selected_attack_idx < len(active_frames[self.current_frame]):
                        atk = active_frames[self.current_frame][self.selected_attack_idx]
                        for pbtn in self.prop_buttons:
                            if pbtn.get("row_rect") and pbtn["row_rect"].collidepoint(mouse_pos):
                                delta = abs(pbtn["delta"]) * event.y
                                if is_shift and pbtn["key"] in ['spin_speed', 'speed', 'direction']:
                                    delta *= 3
                                self.adjust_property(atk, pbtn["key"], delta, pbtn["min"], pbtn["max"])
                                break
                    # Hovering over timeline
                    elif self.ui_rects["timeline"].collidepoint(mouse_pos):
                        cur_d = self.get_frame_duration(self.current_frame)
                        self.set_frame_duration(self.current_frame, round(cur_d + event.y * 0.5, 1))
                    # Hovering over arena
                    elif self.selected_attack_idx != -1 and self.current_frame < len(active_frames) and self.selected_attack_idx < len(active_frames[self.current_frame]):
                        atk = active_frames[self.current_frame][self.selected_attack_idx]
                        if is_ctrl and 'speed' in atk:
                            # Adjust bone speed with Ctrl+Wheel!
                            self.adjust_property(atk, 'speed', event.y * 25, -1000, 1000)
                        elif is_shift:
                            # Adjust spin speed
                            self.adjust_property(atk, 'spin_speed', event.y * 15, -720, 720)
                        else:
                            # Adjust direction
                            self.adjust_property(atk, 'direction', event.y * 15, 0, 360)'''

if old_event_loop in ed_text:
    ed_text = ed_text.replace(old_event_loop, new_event_loop)
    print("Updated event loop in editor_ui.py")
else:
    print("Warning: old_event_loop not found in editor_ui.py")

with open(editor_ui_path, "w", encoding="utf-8") as f:
    f.write(ed_text)

print("All updates written successfully!")

