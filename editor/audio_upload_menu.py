import os
import pygame
try:
    import tkinter as tk
    from tkinter import filedialog
    HAS_TKINTER = True
except ImportError:
    tk = None
    filedialog = None
    HAS_TKINTER = False
from assets.audio_manager import AudioManager, SFX_KEYS, SONG_KEYS

class AudioUploadMenu:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.title_font = pygame.font.SysFont(None, 42)
        self.font = pygame.font.SysFont(None, 24)
        self.small_font = pygame.font.SysFont(None, 18)
        self.btn_font = pygame.font.SysFont(None, 20)
        self.status_font = pygame.font.SysFont(None, 22)
        
        self.audio_mgr = AudioManager.get_instance()
        self.status_msg = "Select a song or SFX slot to upload custom audio (MP3 / WAV / OGG)."
        self.status_color = (180, 180, 200)
        
        self.scroll_y = 0
        self.btn_back = pygame.Rect(40, 25, 120, 38)
        self.btn_open_folder = pygame.Rect(180, 25, 170, 38)

    def prompt_audio_file(self):
        if not HAS_TKINTER:
            self.status_msg = "Audio upload is not supported in browser mode."
            self.status_color = (255, 120, 120)
            return None
        try:
            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            file_path = filedialog.askopenfilename(
                title="Select Audio File (MP3 / WAV / OGG)",
                filetypes=[
                    ("Audio files", "*.mp3 *.wav *.ogg"),
                    ("MP3 files", "*.mp3"),
                    ("WAV files", "*.wav"),
                    ("OGG files", "*.ogg"),
                    ("All files", "*.*")
                ]
            )
            root.destroy()
            return file_path
        except Exception as e:
            print("Error prompting audio dialog:", e)
            return None

    async def run(self):
        import asyncio
        running = True
        while running:
            dt = self.clock.tick(60) / 1000.0
            await asyncio.sleep(0)
            mouse_pos = pygame.mouse.get_pos()
            
            # Combine items: Song first, then SFX items
            all_items = []
            for key, label, desc in SONG_KEYS:
                all_items.append((key, label, desc, "song"))
            for key, label, desc in SFX_KEYS:
                all_items.append((key, label, desc, "sfx"))
                
            item_h = 58
            start_y = 100 + self.scroll_y
            item_rects = []
            
            for i, (key, label, desc, kind) in enumerate(all_items):
                iy = start_y + i * item_h
                row_rect = pygame.Rect(40, iy, 1200, 50)
                test_btn = pygame.Rect(840, iy + 10, 80, 30)
                upload_btn = pygame.Rect(930, iy + 10, 140, 30)
                reset_btn = pygame.Rect(1080, iy + 10, 85, 30)
                item_rects.append((key, label, desc, kind, row_rect, test_btn, upload_btn, reset_btn))

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.audio_mgr.stop_song()
                    pygame.quit()
                    import sys
                    sys.exit()
                    
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.audio_mgr.stop_song()
                        return "menu"
                        
                if event.type == pygame.MOUSEWHEEL:
                    self.scroll_y += event.y * 30
                    max_scroll = 0
                    min_scroll = -max(0, len(all_items) * 58 - 550)
                    self.scroll_y = max(min_scroll, min(max_scroll, self.scroll_y))
                    
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        if self.btn_back.collidepoint(event.pos):
                            self.audio_mgr.stop_song()
                            return "menu"
                            
                        if self.btn_open_folder.collidepoint(event.pos):
                            try:
                                os.startfile(self.audio_mgr.audio_dir)
                                self.status_msg = f"Opened audio folder: {self.audio_mgr.audio_dir}"
                                self.status_color = (120, 230, 140)
                            except Exception as e:
                                self.status_msg = f"Failed to open folder: {e}"
                                self.status_color = (255, 100, 100)
                                
                        for key, label, desc, kind, row_rect, t_btn, up_btn, res_btn in item_rects:
                            # Test Audio Button
                            if t_btn.collidepoint(event.pos):
                                if kind == "song":
                                    if pygame.mixer.music.get_busy():
                                        self.audio_mgr.stop_song()
                                        self.status_msg = "Stopped background music preview."
                                        self.status_color = (200, 200, 220)
                                    else:
                                        self.audio_mgr.play_song(loop=True)
                                        self.status_msg = "Playing background music preview (Click STOP to pause)."
                                        self.status_color = (100, 255, 180)
                                else:
                                    self.audio_mgr.play_sfx(key)
                                    self.status_msg = f"Played preview for [{key}]."
                                    self.status_color = (100, 255, 180)
                                break
                                
                            # Upload Audio Button
                            elif up_btn.collidepoint(event.pos):
                                chosen_file = self.prompt_audio_file()
                                if chosen_file:
                                    success, msg = self.audio_mgr.save_custom_audio(key, chosen_file)
                                    if success:
                                        self.status_msg = f"Uploaded audio for [{key}]: {os.path.basename(chosen_file)}"
                                        self.status_color = (100, 255, 120)
                                    else:
                                        self.status_msg = f"Failed to load audio: {msg}"
                                        self.status_color = (255, 100, 100)
                                break
                                
                            # Reset Button
                            elif res_btn.collidepoint(event.pos):
                                if kind == "song":
                                    self.audio_mgr.stop_song()
                                self.audio_mgr.reset_audio(key)
                                self.status_msg = f"Reset [{key}] (silenced / cleared custom file)."
                                self.status_color = (255, 200, 100)
                                break

            # Render
            self.screen.fill((16, 16, 22))
            
            # Header
            title = self.title_font.render("AUDIO & MUSIC CUSTOMIZATION", True, (255, 255, 255))
            self.screen.blit(title, (380, 25))
            
            # Back button
            b_hover = self.btn_back.collidepoint(mouse_pos)
            pygame.draw.rect(self.screen, (70, 70, 90) if b_hover else (50, 50, 65), self.btn_back, border_radius=5)
            pygame.draw.rect(self.screen, (120, 120, 150), self.btn_back, 1, border_radius=5)
            bk_txt = self.font.render("< BACK", True, (255, 255, 255))
            self.screen.blit(bk_txt, (self.btn_back.centerx - bk_txt.get_width()//2, self.btn_back.centery - bk_txt.get_height()//2))
            
            # Open Folder button
            f_hover = self.btn_open_folder.collidepoint(mouse_pos)
            pygame.draw.rect(self.screen, (60, 90, 70) if f_hover else (40, 70, 50), self.btn_open_folder, border_radius=5)
            pygame.draw.rect(self.screen, (100, 160, 120), self.btn_open_folder, 1, border_radius=5)
            f_txt = self.font.render("OPEN FOLDER", True, (255, 255, 255))
            self.screen.blit(f_txt, (self.btn_open_folder.centerx - f_txt.get_width()//2, self.btn_open_folder.centery - f_txt.get_height()//2))

            # Status bar
            status_surf = self.status_font.render(self.status_msg, True, self.status_color)
            self.screen.blit(status_surf, (40, 72))

            # Sub-header info
            note_txt = self.small_font.render("Supported: MP3, WAV, OGG. Upload your favorite Undertale song / Megalovania & custom SFX!", True, (150, 150, 175))
            self.screen.blit(note_txt, (420, 74))

            # Clip region for items list
            list_rect = pygame.Rect(40, 98, 1200, 580)
            pygame.draw.rect(self.screen, (24, 24, 32), list_rect, border_radius=6)
            pygame.draw.rect(self.screen, (50, 50, 70), list_rect, 1, border_radius=6)
            
            prev_clip = self.screen.get_clip()
            self.screen.set_clip(list_rect)

            for key, label, desc, kind, row_rect, t_btn, up_btn, res_btn in item_rects:
                if row_rect.bottom < list_rect.top or row_rect.top > list_rect.bottom:
                    continue
                    
                has_custom = self.audio_mgr.has_song() if kind == "song" else self.audio_mgr.has_sfx(key)
                
                # Row background
                bg_color = (36, 42, 54) if kind == "song" else ((34, 34, 44) if not has_custom else (30, 44, 38))
                pygame.draw.rect(self.screen, bg_color, row_rect, border_radius=5)
                pygame.draw.rect(self.screen, (60, 60, 80), row_rect, 1, border_radius=5)

                # Icon indicator
                kind_badge = pygame.Rect(row_rect.x + 8, row_rect.y + 10, 50, 30)
                badge_bg = (120, 60, 160) if kind == "song" else (50, 80, 120)
                pygame.draw.rect(self.screen, badge_bg, kind_badge, border_radius=4)
                k_txt = self.small_font.render("SONG" if kind == "song" else "SFX", True, (255, 255, 255))
                self.screen.blit(k_txt, (kind_badge.centerx - k_txt.get_width()//2, kind_badge.centery - k_txt.get_height()//2))

                # Name and Key
                name_lbl = self.font.render(label, True, (255, 255, 255))
                desc_lbl = self.small_font.render(f"{desc} (Key: {key})", True, (150, 160, 185))
                self.screen.blit(name_lbl, (row_rect.x + 68, row_rect.y + 6))
                self.screen.blit(desc_lbl, (row_rect.x + 68, row_rect.y + 28))

                # Status tag
                if has_custom:
                    tag_surf = self.small_font.render("ACTIVE", True, (80, 255, 120))
                else:
                    tag_surf = self.small_font.render("NO FILE", True, (130, 130, 140))
                self.screen.blit(tag_surf, (row_rect.x + 750, row_rect.y + 18))

                # Test / Play Button
                t_hov = t_btn.collidepoint(mouse_pos)
                pygame.draw.rect(self.screen, (50, 140, 80) if t_hov else (35, 100, 60), t_btn, border_radius=4)
                is_song_playing = (kind == "song" and pygame.mixer.music.get_busy())
                t_lbl = self.btn_font.render("STOP" if is_song_playing else "PLAY", True, (255, 255, 255))
                self.screen.blit(t_lbl, (t_btn.centerx - t_lbl.get_width()//2, t_btn.centery - t_lbl.get_height()//2))

                # Upload Button
                u_hov = up_btn.collidepoint(mouse_pos)
                pygame.draw.rect(self.screen, (50, 120, 200) if u_hov else (35, 90, 160), up_btn, border_radius=4)
                u_lbl = self.btn_font.render("UPLOAD MP3/WAV", True, (255, 255, 255))
                self.screen.blit(u_lbl, (up_btn.centerx - u_lbl.get_width()//2, up_btn.centery - u_lbl.get_height()//2))

                # Reset Button
                r_hov = res_btn.collidepoint(mouse_pos)
                pygame.draw.rect(self.screen, (160, 60, 60) if r_hov else (110, 45, 45), res_btn, border_radius=4)
                r_lbl = self.btn_font.render("RESET", True, (255, 255, 255))
                self.screen.blit(r_lbl, (res_btn.centerx - r_lbl.get_width()//2, res_btn.centery - r_lbl.get_height()//2))

            self.screen.set_clip(prev_clip)
            
            tip = self.small_font.render("Upload any MP3 or WAV for background music and sounds. They will play in battle mode automatically.", True, (130, 130, 150))
            self.screen.blit(tip, (40, 690))
            
            pygame.display.flip()

        return "menu"
