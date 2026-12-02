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
from assets.sprite_manager import SpriteManager, SPRITE_KEYS

class SpriteUploadMenu:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.title_font = pygame.font.SysFont(None, 44)
        self.font = pygame.font.SysFont(None, 24)
        self.small_font = pygame.font.SysFont(None, 18)
        self.btn_font = pygame.font.SysFont(None, 20)
        self.status_font = pygame.font.SysFont(None, 22)
        
        self.sprite_mgr = SpriteManager.get_instance()
        self.status_msg = "Select a sprite slot to upload a custom image (PNG/JPG/BMP)."
        self.status_color = (180, 180, 200)
        
        self.scroll_y = 0
        self.btn_back = pygame.Rect(40, 25, 120, 38)
        self.btn_open_folder = pygame.Rect(180, 25, 170, 38)

    def prompt_file(self):
        if not HAS_TKINTER:
            self.status_msg = "File upload is not supported in browser mode."
            self.status_color = (255, 120, 120)
            return None
        try:
            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            file_path = filedialog.askopenfilename(
                title="Select Sprite Image",
                filetypes=[
                    ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif"),
                    ("PNG files", "*.png"),
                    ("All files", "*.*")
                ]
            )
            root.destroy()
            return file_path
        except Exception as e:
            print("Error prompting file dialog:", e)
            return None

    async def run(self):
        import asyncio
        running = True
        while running:
            dt = self.clock.tick(60) / 1000.0
            await asyncio.sleep(0)
            mouse_pos = pygame.mouse.get_pos()
            
            # Layout items: list all allowed keys
            item_h = 44
            start_y = 100 + self.scroll_y
            item_rects = []
            
            for i, (key, label) in enumerate(SPRITE_KEYS):
                iy = start_y + i * item_h
                row_rect = pygame.Rect(40, iy, 1200, 38)
                upload_btn = pygame.Rect(950, iy + 4, 110, 30)
                reset_btn = pygame.Rect(1075, iy + 4, 90, 30)
                item_rects.append((key, label, row_rect, upload_btn, reset_btn))

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    import sys
                    sys.exit()
                    
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "menu"
                        
                if event.type == pygame.MOUSEWHEEL:
                    self.scroll_y += event.y * 30
                    max_scroll = 0
                    min_scroll = -max(0, len(SPRITE_KEYS) * 44 - 550)
                    self.scroll_y = max(min_scroll, min(max_scroll, self.scroll_y))
                    
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        if self.btn_back.collidepoint(event.pos):
                            return "menu"
                            
                        if self.btn_open_folder.collidepoint(event.pos):
                            try:
                                os.startfile(self.sprite_mgr.custom_dir)
                                self.status_msg = f"Opened custom sprites folder: {self.sprite_mgr.custom_dir}"
                                self.status_color = (120, 230, 140)
                            except Exception as e:
                                self.status_msg = f"Failed to open folder: {e}"
                                self.status_color = (255, 100, 100)
                                
                        for key, label, row_rect, up_btn, res_btn in item_rects:
                            if up_btn.collidepoint(event.pos):
                                chosen_file = self.prompt_file()
                                if chosen_file:
                                    success, msg = self.sprite_mgr.save_custom_image(key, chosen_file)
                                    if success:
                                        self.status_msg = f"Uploaded sprite for [{key}]: {os.path.basename(chosen_file)}"
                                        self.status_color = (100, 255, 120)
                                    else:
                                        self.status_msg = f"Failed to load image: {msg}"
                                        self.status_color = (255, 100, 100)
                                break
                            elif res_btn.collidepoint(event.pos):
                                self.sprite_mgr.reset_sprite(key)
                                self.status_msg = f"Reset [{key}] to default built-in graphic."
                                self.status_color = (255, 200, 100)
                                break

            # Render
            self.screen.fill((18, 18, 24))
            
            # Header
            title = self.title_font.render("SPRITE UPLOAD & CUSTOMIZATION", True, (255, 255, 255))
            self.screen.blit(title, (380, 25))
            
            # Top buttons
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
            note_txt = self.small_font.render("Allowed Sprites: gaster_blaster_charge, gaster_blaster_attack, gaster_blaster_blast, sans_*, bone_*, soul_red, soul_blue", True, (150, 150, 170))
            self.screen.blit(note_txt, (380, 74))


            # Clip region for items list
            list_rect = pygame.Rect(40, 98, 1200, 580)
            pygame.draw.rect(self.screen, (26, 26, 34), list_rect, border_radius=6)
            pygame.draw.rect(self.screen, (55, 55, 75), list_rect, 1, border_radius=6)
            
            prev_clip = self.screen.get_clip()
            self.screen.set_clip(list_rect)

            for key, label, row_rect, up_btn, res_btn in item_rects:
                if row_rect.bottom < list_rect.top or row_rect.top > list_rect.bottom:
                    continue
                    
                has_custom = self.sprite_mgr.has_sprite(key)
                
                # Row background
                bg_color = (35, 35, 46) if not has_custom else (32, 45, 40)
                pygame.draw.rect(self.screen, bg_color, row_rect, border_radius=4)
                pygame.draw.rect(self.screen, (60, 60, 80), row_rect, 1, border_radius=4)
                
                # Preview thumbnail box (32x32)
                thumb_rect = pygame.Rect(row_rect.x + 8, row_rect.y + 3, 32, 32)
                pygame.draw.rect(self.screen, (10, 10, 15), thumb_rect, border_radius=3)
                pygame.draw.rect(self.screen, (70, 70, 90), thumb_rect, 1, border_radius=3)
                
                sprite_surf = self.sprite_mgr.get_sprite(key)
                if sprite_surf:
                    sw, sh = sprite_surf.get_width(), sprite_surf.get_height()
                    scale = min(30.0 / max(1, sw), 30.0 / max(1, sh))
                    tw, th = max(1, int(sw * scale)), max(1, int(sh * scale))
                    thumb = pygame.transform.scale(sprite_surf, (tw, th))
                    self.screen.blit(thumb, (thumb_rect.centerx - tw//2, thumb_rect.centery - th//2))
                else:
                    d_txt = self.small_font.render("DEF", True, (110, 110, 130))
                    self.screen.blit(d_txt, (thumb_rect.centerx - d_txt.get_width()//2, thumb_rect.centery - d_txt.get_height()//2))

                # Sprite Name and Key
                name_lbl = self.font.render(label, True, (255, 255, 255))
                key_lbl = self.small_font.render(f"Key: {key}", True, (140, 150, 175))
                self.screen.blit(name_lbl, (row_rect.x + 50, row_rect.y + 4))
                self.screen.blit(key_lbl, (row_rect.x + 50, row_rect.y + 22))

                # Status tag
                if has_custom:
                    tag_surf = self.small_font.render("CUSTOM ACTIVE", True, (80, 255, 120))
                    self.screen.blit(tag_surf, (row_rect.x + 480, row_rect.y + 12))
                else:
                    tag_surf = self.small_font.render("DEFAULT SPRITE", True, (130, 130, 140))
                    self.screen.blit(tag_surf, (row_rect.x + 480, row_rect.y + 12))

                # Upload Button
                u_hov = up_btn.collidepoint(mouse_pos)
                pygame.draw.rect(self.screen, (50, 120, 200) if u_hov else (35, 90, 160), up_btn, border_radius=4)
                u_lbl = self.btn_font.render("UPLOAD IMAGE", True, (255, 255, 255))
                self.screen.blit(u_lbl, (up_btn.centerx - u_lbl.get_width()//2, up_btn.centery - u_lbl.get_height()//2))

                # Reset Button
                r_hov = res_btn.collidepoint(mouse_pos)
                pygame.draw.rect(self.screen, (160, 60, 60) if r_hov else (110, 45, 45), res_btn, border_radius=4)
                r_lbl = self.btn_font.render("RESET", True, (255, 255, 255))
                self.screen.blit(r_lbl, (res_btn.centerx - r_lbl.get_width()//2, res_btn.centery - r_lbl.get_height()//2))

            self.screen.set_clip(prev_clip)
            
            # Bottom tip
            tip = self.small_font.render("Scroll with mouse wheel if needed. Custom sprites immediately apply across Editor and Battle modes.", True, (120, 120, 140))
            self.screen.blit(tip, (40, 690))
            
            pygame.display.flip()

        return "menu"
