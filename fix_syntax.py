import os

script_dir = os.path.dirname(os.path.abspath(__file__))
be_path = os.path.join(script_dir, "battle", "battle_engine.py")

with open(be_path, "r", encoding="utf-8") as f:
    text = f.read()

target_block = '''        elif self.menu_substate in ("act", "item", "mercy"):
            num_items = len(self.current_sub_items)
            if self.menu_substate == "item" and num_items > 4:
                # 2-column grid navigation (4 rows x 2 cols)
                if key in (pygame.K_UP, pygame.K_w):
                    self.sub_selected = (self.sub_selected - 1) if (self.sub_selected % 4 != 0) else min(num_items - 1, self.sub_selected + 3)
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().play_sfx("menu_move")
                    except Exception: pass
                elif key in (pygame.K_DOWN, pygame.K_s):
                    self.sub_selected = (self.sub_selected + 1) if (self.sub_selected % 4 != 3 and self.sub_selected + 1 < num_items) else (self.sub_selected - (self.sub_selected % 4))
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().play_sfx("menu_move")
                    except Exception: pass
                elif key in (pygame.K_LEFT, pygame.K_a):
                    if self.sub_selected >= 4:
                        self.sub_selected -= 4
                        try:
                            from assets.audio_manager import AudioManager
                            AudioManager.get_instance().play_sfx("menu_move")
                        except Exception: pass
                elif key in (pygame.K_RIGHT, pygame.K_d):
                    if self.sub_selected + 4 < num_items:
                        self.sub_selected += 4
                        try:
                            from assets.audio_manager import AudioManager
                            AudioManager.get_instance().play_sfx("menu_move")
                        except Exception: pass
            else:
                if key in (pygame.K_UP, pygame.K_w):
                    self.sub_selected = (self.sub_selected - 1) % num_items
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().play_sfx("menu_move")
                    except Exception:
                        pass
                elif key in (pygame.K_DOWN, pygame.K_s):
                    self.sub_selected = (self.sub_selected + 1) % num_items
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().play_sfx("menu_move")
                    except Exception:
                        pass
            elif key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):'''

replacement_block = '''        elif self.menu_substate in ("act", "item", "mercy"):
            num_items = len(self.current_sub_items)
            if self.menu_substate == "item" and num_items > 4:
                # 2-column grid navigation (4 rows x 2 cols)
                if key in (pygame.K_UP, pygame.K_w):
                    self.sub_selected = (self.sub_selected - 1) if (self.sub_selected % 4 != 0) else min(num_items - 1, self.sub_selected + 3)
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().play_sfx("menu_move")
                    except Exception: pass
                elif key in (pygame.K_DOWN, pygame.K_s):
                    self.sub_selected = (self.sub_selected + 1) if (self.sub_selected % 4 != 3 and self.sub_selected + 1 < num_items) else (self.sub_selected - (self.sub_selected % 4))
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().play_sfx("menu_move")
                    except Exception: pass
                elif key in (pygame.K_LEFT, pygame.K_a):
                    if self.sub_selected >= 4:
                        self.sub_selected -= 4
                        try:
                            from assets.audio_manager import AudioManager
                            AudioManager.get_instance().play_sfx("menu_move")
                        except Exception: pass
                elif key in (pygame.K_RIGHT, pygame.K_d):
                    if self.sub_selected + 4 < num_items:
                        self.sub_selected += 4
                        try:
                            from assets.audio_manager import AudioManager
                            AudioManager.get_instance().play_sfx("menu_move")
                        except Exception: pass
            else:
                if key in (pygame.K_UP, pygame.K_w):
                    self.sub_selected = (self.sub_selected - 1) % num_items
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().play_sfx("menu_move")
                    except Exception:
                        pass
                elif key in (pygame.K_DOWN, pygame.K_s):
                    self.sub_selected = (self.sub_selected + 1) % num_items
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().play_sfx("menu_move")
                    except Exception:
                        pass

            if key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):'''

assert target_block in text, "target_block not found in file"
text = text.replace(target_block, replacement_block)

with open(be_path, "w", encoding="utf-8") as f:
    f.write(text)

print("Syntax fix applied!")

