import pygame
import sys
import asyncio
from editor.editor_ui import Editor
from battle.battle_engine import BattleEngine

pygame.init()

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Soul Battle Creator")
clock = pygame.time.Clock()

from editor.sprite_upload_menu import SpriteUploadMenu
from editor.audio_upload_menu import AudioUploadMenu

async def main_menu():
    font = pygame.font.SysFont(None, 64)
    small_font = pygame.font.SysFont(None, 32)
    
    while True:
        await asyncio.sleep(0)
        screen.fill((20, 20, 20))
        
        title = font.render("SOUL BATTLE CREATOR", True, (255, 255, 255))
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 60))
        
        btn_create = pygame.Rect(SCREEN_WIDTH//2 - 170, 165, 340, 52)
        btn_play = pygame.Rect(SCREEN_WIDTH//2 - 170, 235, 340, 52)
        btn_sprites = pygame.Rect(SCREEN_WIDTH//2 - 170, 305, 340, 52)
        btn_audio = pygame.Rect(SCREEN_WIDTH//2 - 170, 375, 340, 52)
        btn_quit = pygame.Rect(SCREEN_WIDTH//2 - 170, 445, 340, 52)
        
        pygame.draw.rect(screen, (50, 50, 65), btn_create, border_radius=6)
        pygame.draw.rect(screen, (50, 50, 65), btn_play, border_radius=6)
        pygame.draw.rect(screen, (45, 75, 110), btn_sprites, border_radius=6)
        pygame.draw.rect(screen, (90, 50, 110), btn_audio, border_radius=6)
        pygame.draw.rect(screen, (65, 45, 45), btn_quit, border_radius=6)
        
        lbl_create = small_font.render("CREATE FIGHT", True, (255, 255, 255))
        lbl_play = small_font.render("PLAY FIGHT", True, (255, 255, 255))
        lbl_sprites = small_font.render("CUSTOM SPRITES", True, (255, 255, 255))
        lbl_audio = small_font.render("CUSTOM SONG & SFX (MP3)", True, (255, 255, 255))
        lbl_quit = small_font.render("EXIT", True, (255, 255, 255))
        
        screen.blit(lbl_create, (btn_create.centerx - lbl_create.get_width()//2, btn_create.centery - lbl_create.get_height()//2))
        screen.blit(lbl_play, (btn_play.centerx - lbl_play.get_width()//2, btn_play.centery - lbl_play.get_height()//2))
        screen.blit(lbl_sprites, (btn_sprites.centerx - lbl_sprites.get_width()//2, btn_sprites.centery - lbl_sprites.get_height()//2))
        screen.blit(lbl_audio, (btn_audio.centerx - lbl_audio.get_width()//2, btn_audio.centery - lbl_audio.get_height()//2))
        screen.blit(lbl_quit, (btn_quit.centerx - lbl_quit.get_width()//2, btn_quit.centery - lbl_quit.get_height()//2))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    pos = pygame.mouse.get_pos()
                    if btn_create.collidepoint(pos):
                        return "editor"
                    elif btn_play.collidepoint(pos):
                        return "play"
                    elif btn_sprites.collidepoint(pos):
                        return "sprites"
                    elif btn_audio.collidepoint(pos):
                        return "audio"
                    elif btn_quit.collidepoint(pos):
                        pygame.quit()
                        sys.exit()
                        
        pygame.display.flip()
        clock.tick(60)

async def main():
    current_state = "menu"
    editor = Editor(screen)
    battle = BattleEngine(screen)
    sprite_menu = SpriteUploadMenu(screen)
    audio_menu = AudioUploadMenu(screen)
    
    while True:
        await asyncio.sleep(0)
        if current_state == "menu":
            current_state = await main_menu()
        elif current_state == "editor":
            current_state = await editor.run()
        elif current_state == "sprites":
            current_state = await sprite_menu.run()
        elif current_state == "audio":
            current_state = await audio_menu.run()
        elif current_state == "play":
            import os, json
            f_data = None
            save_path = os.path.join("saves", "test_fight.json")
            if os.path.exists(save_path):
                try:
                    with open(save_path, 'r') as f:
                        f_data = json.load(f)
                except Exception as e:
                    print("Error loading save:", e)
            if not f_data:
                f_data = editor.fight_data
            battle = BattleEngine(screen, f_data, preview_mode=False)
            current_state = await battle.run()

def run():
    asyncio.run(main())

if __name__ == "__main__":    asyncio.run(main())
