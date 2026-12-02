import os

def create_file(path, content):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

# File contents
MAIN_PY = """
import pygame
import sys
from editor.editor_ui import Editor
from battle.battle_engine import BattleEngine

pygame.init()

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Soul Battle Creator")
clock = pygame.time.Clock()

def main_menu():
    font = pygame.font.SysFont(None, 64)
    small_font = pygame.font.SysFont(None, 32)
    
    while True:
        screen.fill((20, 20, 20))
        
        title = font.render("SOUL BATTLE CREATOR", True, (255, 255, 255))
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 100))
        
        btn_create = pygame.Rect(SCREEN_WIDTH//2 - 150, 250, 300, 60)
        btn_play = pygame.Rect(SCREEN_WIDTH//2 - 150, 350, 300, 60)
        btn_quit = pygame.Rect(SCREEN_WIDTH//2 - 150, 450, 300, 60)
        
        pygame.draw.rect(screen, (50, 50, 50), btn_create)
        pygame.draw.rect(screen, (50, 50, 50), btn_play)
        pygame.draw.rect(screen, (50, 50, 50), btn_quit)
        
        lbl_create = small_font.render("CREATE FIGHT", True, (255, 255, 255))
        lbl_play = small_font.render("PLAY FIGHT", True, (255, 255, 255))
        lbl_quit = small_font.render("EXIT", True, (255, 255, 255))
        
        screen.blit(lbl_create, (btn_create.centerx - lbl_create.get_width()//2, btn_create.centery - lbl_create.get_height()//2))
        screen.blit(lbl_play, (btn_play.centerx - lbl_play.get_width()//2, btn_play.centery - lbl_play.get_height()//2))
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
                    elif btn_quit.collidepoint(pos):
                        pygame.quit()
                        sys.exit()
                        
        pygame.display.flip()
        clock.tick(60)

def run():
    current_state = "menu"
    editor = Editor(screen)
    battle = BattleEngine(screen)
    
    while True:
        if current_state == "menu":
            current_state = main_menu()
        elif current_state == "editor":
            current_state = editor.run()
        elif current_state == "play":
            # For now, load a test battle or just run battle engine directly
            current_state = battle.run()
            
if __name__ == "__main__":
    run()
"""

EDITOR_UI_PY = """
import pygame
import sys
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
        
        self.attacks = []
        self.selected_attack = None
        
        self.btn_test = pygame.Rect(10, 10, 180, 40)
        
    def draw_ui(self):
        self.screen.fill((30, 30, 30))
        
        # Draw panels
        pygame.draw.rect(self.screen, (40, 40, 40), self.ui_rects["toolbox"])
        pygame.draw.rect(self.screen, (40, 40, 40), self.ui_rects["properties"])
        pygame.draw.rect(self.screen, (50, 50, 50), self.ui_rects["timeline"])
        
        # Draw arena background
        pygame.draw.rect(self.screen, (0, 0, 0), self.ui_rects["arena"])
        # Draw battle box outline
        battle_box = pygame.Rect(0, 0, 500, 400)
        battle_box.center = self.ui_rects["arena"].center
        pygame.draw.rect(self.screen, (255, 255, 255), battle_box, 2)
        
        # Draw Test button
        pygame.draw.rect(self.screen, (100, 50, 50), self.btn_test)
        lbl = self.font.render("TEST BATTLE", True, (255, 255, 255))
        self.screen.blit(lbl, (self.btn_test.x + 10, self.btn_test.y + 10))
        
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
                            battle = BattleEngine(self.screen)
                            battle.run()
                            
            self.draw_ui()
            pygame.display.flip()
"""

BATTLE_ENGINE_PY = """
import pygame
import sys
from battle.soul import Soul

class BattleEngine:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 32)
        
        self.battle_box = pygame.Rect(0, 0, 500, 400)
        self.battle_box.center = (screen.get_width()//2, screen.get_height()//2)
        
        self.soul = Soul(self.battle_box.centerx, self.battle_box.centery)
        self.attacks = []
        self.current_time = 0.0
        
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
        
        # Draw battle box
        pygame.draw.rect(self.screen, (255, 255, 255), self.battle_box, 4)
        
        # Draw soul
        self.soul.draw(self.screen)
        
        # Draw attacks
        for attack in self.attacks:
            if attack.active:
                attack.draw(self.screen)
                
        # Draw UI
        hp_text = self.font.render(f"HP {self.soul.hp}/{self.soul.max_hp}", True, (255, 255, 255))
        self.screen.blit(hp_text, (self.battle_box.left, self.battle_box.bottom + 20))
"""

SOUL_PY = """
import pygame

class Soul:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 16, 16)
        self.color = "red"
        self.speed = 200
        self.hp = 92
        self.max_hp = 92
        
        self.velocity_y = 0
        self.gravity = 900
        self.jump_strength = -400
        self.gravity_dir = "DOWN"
        
    def update(self, dt, keys, battle_box):
        dx, dy = 0, 0
        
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
                if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                    dx -= self.speed * dt
                if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                    dx += self.speed * dt
                
                self.velocity_y += self.gravity * dt
                dy = self.velocity_y * dt
                
                if (keys[pygame.K_UP] or keys[pygame.K_w]) and self.rect.bottom >= battle_box.bottom - 4:
                    self.velocity_y = self.jump_strength
                    
        self.rect.x += dx
        self.rect.y += dy
        
        # Clamp to battle box
        if self.rect.left < battle_box.left + 4:
            self.rect.left = battle_box.left + 4
        if self.rect.right > battle_box.right - 4:
            self.rect.right = battle_box.right - 4
        if self.rect.top < battle_box.top + 4:
            self.rect.top = battle_box.top + 4
        if self.rect.bottom > battle_box.bottom - 4:
            self.rect.bottom = battle_box.bottom - 4
            if self.color == "blue" and self.gravity_dir == "DOWN":
                self.velocity_y = 0
                
    def draw(self, screen):
        color = (255, 0, 0) if self.color == "red" else (0, 0, 255)
        pygame.draw.rect(screen, color, self.rect)
"""

ATTACKS_PY = """
import pygame
import math

class Attack:
    def __init__(self, data):
        self.data = data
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

class Bone(Attack):
    def __init__(self, data):
        super().__init__(data)
        self.x = data.get('x', 200)
        self.y = data.get('y', 200)
        self.width = data.get('width', 20)
        self.height = data.get('height', 100)
        self.speed = data.get('speed', 150)
        self.direction = data.get('direction', 180) # degrees, 0 is right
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
            soul.hp -= 5
"""

files = {
    "main.py": MAIN_PY,
    "editor/editor_ui.py": EDITOR_UI_PY,
    "battle/battle_engine.py": BATTLE_ENGINE_PY,
    "battle/soul.py": SOUL_PY,
    "attacks/attack.py": ATTACKS_PY,
}

for path, content in files.items():
    create_file(path, content.strip())
print("Files generated successfully.")
