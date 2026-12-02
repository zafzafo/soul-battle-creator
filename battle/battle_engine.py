import pygame
import sys
import copy
import math
from battle.soul import Soul
from attacks.attack import create_attack
from assets.graphics import BOSS_PIXELS, build_surface, HEART_PIXELS

class BattleEngine:
    def __init__(self, screen, fight_data=None, preview_mode=False, start_frame=0):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 32)
        self.small_font = pygame.font.SysFont(None, 20)
        self.big_font = pygame.font.SysFont(None, 64)
        
        # Undertale typography with system fallbacks
        self.menu_font = pygame.font.SysFont("Lucida Console", 26, bold=True)
        if not self.menu_font:
            self.menu_font = pygame.font.SysFont(None, 28, bold=True)
            
        self.speech_font = pygame.font.SysFont("Comic Sans MS", 20, bold=True)
        if not self.speech_font:
            self.speech_font = pygame.font.SysFont(None, 22, bold=True)
            
        self.miss_font = pygame.font.SysFont("Impact", 42, bold=True)
        if not self.miss_font:
            self.miss_font = pygame.font.SysFont(None, 46, bold=True)
            
        self.box_font = pygame.font.SysFont("Lucida Console", 22)
        if not self.box_font:
            self.box_font = pygame.font.SysFont(None, 24)

        self.fight_data = fight_data
        self.frames = fight_data.get('frames', [[]]) if fight_data else [[]]
        self.frame_durations = fight_data.get('frame_durations', []) if fight_data else []
        self.current_frame_idx = max(0, int(start_frame))

        # Arena battle boxes - centered at (640, 285) to EXACTLY match the Editor arena!
        init_w, init_h = self.get_frame_box_size(self.current_frame_idx)
        self.default_box = pygame.Rect(0, 0, init_w, init_h)
        self.default_box.center = (screen.get_width() // 2, 285)
        
        self.menu_box = pygame.Rect(0, 0, 720, 240)
        self.menu_box.center = (screen.get_width() // 2, 285)
        
        self.battle_box = self.default_box.copy()
        self.target_box = self.default_box.copy()
        
        # Camera rotation (0°, 90°, 180°, -90° / 270°)
        self.camera_angle = 0.0
        self.target_camera_angle = self.get_frame_camera_rotation(self.current_frame_idx)
        
        self.soul = Soul(self.battle_box.centerx, self.battle_box.centery)
        
        # Gravity slam pose for Sans: only active in the frame the gravity is triggered/changed
        self.active_gravity_pose = None
        self.gravity_pose_frame = -1
        self.last_gravity_dir = None
        
        self.active_attacks = []
        self.current_time = 0.0
        self.preview_mode = preview_mode
        self.heal_blocker_active = False
        self.heal_blocker_frames = []
        self.heal_blocker_frame_idx = 0
        self.init_heal_blockers()
        self.load_frame(self.current_frame_idx)
        
        self.boss_surf = build_surface(BOSS_PIXELS, 6, color1=(0,0,0), color2=(255,255,255), color3=(0,100,255), color4=(50,50,50))
        self.state = "playing" # playing, battle_menu, player_dead, boss_dead
        self.death_timer = 0.0
        self.phase = 1

        # Screen Shake
        self.screen_shake = 0.0
        self.screen_shake_mag = 0.0
        self.render_surf = pygame.Surface((self.screen.get_width(), self.screen.get_height()))

        # Dramatic Last Hit / Boss Dead state
        self.last_hit_slash_played = False
        self.slash_particles = []

        # Menu System variables
        self.menu_substate = "main" # main, fight_target, fight_dodge, act, item, mercy, dialogue
        self.selected_button = 0 # 0: FIGHT, 1: ACT, 2: ITEM, 3: MERCY
        self.menu_ever_opened = False
        
        btn_w = 185
        btn_h = 52
        btn_y = 545
        self.menu_buttons = [
            pygame.Rect(210, btn_y, btn_w, btn_h), # 0: FIGHT
            pygame.Rect(435, btn_y, btn_w, btn_h), # 1: ACT
            pygame.Rect(660, btn_y, btn_w, btn_h), # 2: ITEM
            pygame.Rect(885, btn_y, btn_w, btn_h), # 3: MERCY
        ]
        
        # Submenu options state
        self.current_sub_items = []
        self.sub_item_rects = []
        self.sub_selected = 0

        # Inventory management (restores upon death or battle reset)
        self.default_items = [
            {"name": "Butterscotch Pie", "desc": "* Butterscotch Pie (Max HP)", "amount": 92},
            {"name": "Face Steak", "desc": "* Face Steak (+60 HP)", "amount": 60},
            {"name": "Snowman Piece", "desc": "* Snowman Piece (+45 HP)", "amount": 45},
            {"name": "Legendary Hero", "desc": "* Legendary Hero (+40 HP)", "amount": 40},
            {"name": "Glamburger", "desc": "* Glamburger (+27 HP)", "amount": 27},
            {"name": "Cinna Bunny", "desc": "* Cinna Bunny (+22 HP)", "amount": 22},
            {"name": "Astronaut Food", "desc": "* Astronaut Food (+21 HP)", "amount": 21},
            {"name": "Sea Tea", "desc": "* Sea Tea (+20 HP)", "amount": 20}
        ]
        self.inventory = copy.deepcopy(self.default_items)
        
        # Target meter for FIGHT option
        self.target_rect = pygame.Rect(0, 0, 560, 130)
        self.target_rect.center = self.menu_box.center
        self.target_bar_x = float(self.target_rect.left + 10)
        
        # Dodge & Attack animations
        self.boss_dodge_offset = 0.0
        self.boss_target_offset = 0.0
        self.dodge_count = 0
        
        self.slash_active = False
        self.slash_timer = 0.0
        
        self.miss_active = False
        self.miss_timer = 0.0
        self.miss_y_offset = 0.0
        
        # Dialogue & Speech bubble state
        self.speech_bubble_active = False
        self.dialogue_active = False
        self.current_dialogue_text = ""
        self.dialogue_revealed = 0
        self.dialogue_char_timer = 0.0
        self.dialogue_speaker = "sans" # "sans" or "box"
        self.pending_sans_reply = None
        self.cursor_timer = 0.0

    def init_heal_blockers(self):
        # 3 distinct Heal Blocker attacks, each consisting of 3 distinct frames
        # Use fight_data custom heal blocker presets if defined, otherwise defaults
        if self.fight_data and 'heal_blockers' in self.fight_data and isinstance(self.fight_data['heal_blockers'], list) and len(self.fight_data['heal_blockers']) == 3:
            self.heal_blocker_presets = self.fight_data['heal_blockers']
            return

        # Heal Blocker 1: "Bone Waves"
        hb1 = [
            # Frame 1: Low & high alternating bone wave
            [
                {"type": "bone", "x": 860, "y": 340, "width": 20, "height": 80, "speed": 220, "direction": 180, "start_time": 0.2, "duration": 2.5, "damage": 6},
                {"type": "bone", "x": 960, "y": 170, "width": 20, "height": 80, "speed": 220, "direction": 180, "start_time": 0.7, "duration": 2.5, "damage": 6},
                {"type": "bone", "x": 1060, "y": 340, "width": 20, "height": 80, "speed": 220, "direction": 180, "start_time": 1.2, "duration": 2.5, "damage": 6},
                {"type": "bone", "x": 1160, "y": 170, "width": 20, "height": 80, "speed": 220, "direction": 180, "start_time": 1.7, "duration": 2.5, "damage": 6},
            ],
            # Frame 2: Blue & Orange bone sandwich
            [
                {"type": "blue_bone", "x": 860, "y": 200, "width": 25, "height": 180, "speed": 240, "direction": 180, "start_time": 0.3, "duration": 2.5, "damage": 8},
                {"type": "orange_bone", "x": 980, "y": 200, "width": 25, "height": 180, "speed": 240, "direction": 180, "start_time": 1.1, "duration": 2.5, "damage": 8},
                {"type": "blue_bone", "x": 1100, "y": 200, "width": 25, "height": 180, "speed": 240, "direction": 180, "start_time": 1.9, "duration": 2.5, "damage": 8},
            ],
            # Frame 3: Aimed tracking bone barrage
            [
                {"type": "bone", "x": 420, "y": 120, "width": 22, "height": 70, "speed": 260, "track_player": True, "start_time": 0.2, "duration": 2.5, "damage": 7},
                {"type": "bone", "x": 860, "y": 120, "width": 22, "height": 70, "speed": 260, "track_player": True, "start_time": 0.9, "duration": 2.5, "damage": 7},
                {"type": "bone", "x": 640, "y": 450, "width": 22, "height": 70, "speed": 260, "track_player": True, "start_time": 1.6, "duration": 2.5, "damage": 7},
            ]
        ]
        # Heal Blocker 2: "Blaster Ambush"
        hb2 = [
            # Frame 1: Top & bottom aimed blasters
            [
                {"type": "gaster_blaster", "x": 520, "y": 100, "head_width": 70, "head_height": 90, "track_player": True, "charge_time": 0.65, "blast_duration": 0.45, "start_time": 0.2, "duration": 1.8, "damage": 10},
                {"type": "gaster_blaster", "x": 760, "y": 100, "head_width": 70, "head_height": 90, "track_player": True, "charge_time": 0.65, "blast_duration": 0.45, "start_time": 0.9, "duration": 1.8, "damage": 10},
            ],
            # Frame 2: Crossfire lasers
            [
                {"type": "gaster_blaster", "x": 400, "y": 285, "head_width": 80, "head_height": 90, "direction": 0, "charge_time": 0.7, "blast_duration": 0.5, "start_time": 0.2, "duration": 2.0, "damage": 10},
                {"type": "gaster_blaster", "x": 880, "y": 285, "head_width": 80, "head_height": 90, "direction": 180, "charge_time": 0.7, "blast_duration": 0.5, "start_time": 0.8, "duration": 2.0, "damage": 10},
            ],
            # Frame 3: Center aimed blaster + bottom bones
            [
                {"type": "gaster_blaster", "x": 640, "y": 90, "head_width": 80, "head_height": 100, "track_player": True, "charge_time": 0.6, "blast_duration": 0.5, "start_time": 0.2, "duration": 2.0, "damage": 12},
                {"type": "bone", "x": 860, "y": 350, "width": 20, "height": 70, "speed": 200, "direction": 180, "start_time": 0.5, "duration": 2.2, "damage": 6},
                {"type": "bone", "x": 960, "y": 350, "width": 20, "height": 70, "speed": 200, "direction": 180, "start_time": 1.1, "duration": 2.2, "damage": 6},
            ]
        ]
        # Heal Blocker 3: "Gravity Slam & Bone Jump"
        hb3 = [
            # Frame 1: Gravity slam DOWN + floor bones
            [
                {"type": "slam", "slam_dir": "DOWN", "speed": 1400, "damage": 1, "start_time": 0.1, "duration": 1.0},
                {"type": "bone", "x": 880, "y": 370, "width": 20, "height": 55, "speed": 220, "direction": 180, "start_time": 0.4, "duration": 2.2, "damage": 8},
                {"type": "bone", "x": 1020, "y": 370, "width": 20, "height": 55, "speed": 220, "direction": 180, "start_time": 1.1, "duration": 2.2, "damage": 8},
            ],
            # Frame 2: Platform ride with overhead bones
            [
                {"type": "platform", "x": 850, "y": 320, "width": 110, "height": 16, "speed": 160, "direction": 180, "start_time": 0.2, "duration": 3.0},
                {"type": "bone", "x": 860, "y": 180, "width": 20, "height": 90, "speed": 160, "direction": 180, "start_time": 0.4, "duration": 2.6, "damage": 8},
                {"type": "bone", "x": 980, "y": 180, "width": 20, "height": 90, "speed": 160, "direction": 180, "start_time": 1.1, "duration": 2.6, "damage": 8},
            ],
            # Frame 3: Aimed blaster + jump test
            [
                {"type": "gaster_blaster", "x": 640, "y": 100, "head_width": 75, "head_height": 90, "track_player": True, "charge_time": 0.7, "blast_duration": 0.5, "start_time": 0.2, "duration": 2.0, "damage": 10},
                {"type": "blue_bone", "x": 880, "y": 360, "width": 22, "height": 65, "speed": 200, "direction": 180, "start_time": 0.6, "duration": 2.2, "damage": 8},
            ]
        ]
        self.heal_blocker_presets = [hb1, hb2, hb3]

    def trigger_heal_blocker(self):
        import random
        chosen = random.choice(self.heal_blocker_presets)
        self.heal_blocker_frames = chosen
        self.heal_blocker_frame_idx = 0
        self.heal_blocker_active = True
        self.close_menu_and_resume()

    def get_frame_duration(self, idx):
        if idx < len(self.frame_durations) and self.frame_durations[idx] is not None:
            return float(self.frame_durations[idx])
        if self.frames:
            wrap_idx = idx % len(self.frames)
            if self.frames[wrap_idx]:
                return max((float(atk.get('start_time', 0.0)) + float(atk.get('duration', 3.0)) for atk in self.frames[wrap_idx]), default=3.0)
        return 3.0

    def get_frame_box_size(self, idx):
        if self.fight_data and 'frame_box_sizes' in self.fight_data:
            sizes = self.fight_data['frame_box_sizes']
            if sizes:
                wrap_idx = idx % len(sizes)
                if sizes[wrap_idx] and len(sizes[wrap_idx]) == 2:
                    return int(sizes[wrap_idx][0]), int(sizes[wrap_idx][1])
        if self.fight_data:
            w = int(self.fight_data.get('box_width', 420))
            h = int(self.fight_data.get('box_height', 300))
            return w, h
        return 420, 300

    def get_frame_camera_rotation(self, idx):
        if self.fight_data and 'frame_camera_rotations' in self.fight_data:
            rots = self.fight_data['frame_camera_rotations']
            if rots:
                wrap_idx = idx % len(rots)
                if rots[wrap_idx] is not None:
                    return float(rots[wrap_idx])
        return 0.0

    def load_frame(self, idx):
        self.active_attacks = []
        self.current_time = 0.0
        if self.heal_blocker_active:
            # Load current heal blocker frame
            bw, bh = 420, 300
            self.default_box.width = bw
            self.default_box.height = bh
            self.default_box.center = (self.screen.get_width() // 2, 285)
            self.target_box = self.default_box.copy()
            self.target_camera_angle = 0.0
            
            if self.heal_blocker_frame_idx < len(self.heal_blocker_frames):
                for atk_data in self.heal_blocker_frames[self.heal_blocker_frame_idx]:
                    self.active_attacks.append(create_attack(atk_data))
            return

        if idx >= 20: self.phase = 2
        if idx >= 50:
            self.trigger_dramatic_last_hit()
            return
            
        bw, bh = self.get_frame_box_size(idx)
        self.default_box.width = bw
        self.default_box.height = bh
        self.default_box.center = (self.screen.get_width() // 2, 285)
        self.target_box = self.default_box.copy()
        
        self.target_camera_angle = self.get_frame_camera_rotation(idx)
        
        if self.frames:
            wrap_idx = idx if idx < len(self.frames) else (idx % len(self.frames))
            for atk_data in self.frames[wrap_idx]:
                self.active_attacks.append(create_attack(atk_data))

    def check_frame_complete(self):
        if self.heal_blocker_active:
            if self.heal_blocker_frame_idx < len(self.heal_blocker_frames):
                cur_hb = self.heal_blocker_frames[self.heal_blocker_frame_idx]
                max_d = max((float(atk.get('start_time', 0.0)) + float(atk.get('duration', 3.0)) for atk in cur_hb), default=3.0)
                return self.current_time >= max_d
            return True
        frame_dur = self.get_frame_duration(self.current_frame_idx)
        return self.current_time >= frame_dur

    def open_battle_menu(self):
        try:
            from assets.audio_manager import AudioManager
            AudioManager.get_instance().stop_all_sfx()
        except Exception:
            pass
            
        self.state = "battle_menu"
        self.menu_substate = "main"
        self.selected_button = 0
        self.menu_ever_opened = True
        self.target_box = self.menu_box.copy()
        self.target_camera_angle = 0.0 # Camera returns to 0° during menu
        
        # Reset red soul for menu
        self.soul.color = "red"
        self.soul.velocity_x = 0
        self.soul.velocity_y = 0
        
        # Reset dodge & animation parameters
        self.boss_target_offset = 0.0
        self.miss_active = False
        self.slash_active = False
        self.speech_bubble_active = False
        self.dialogue_active = False
        self.pending_sans_reply = None

    def close_menu_and_resume(self):
        self.boss_target_offset = 0.0
        self.miss_active = False
        self.slash_active = False
        self.speech_bubble_active = False
        self.dialogue_active = False
        self.pending_sans_reply = None
        
        self.target_box = self.default_box.copy()
        self.state = "playing"
        self.soul.rect.center = self.default_box.center
        self.soul.velocity_x = 0
        self.soul.velocity_y = 0
        self.soul.color = "red"
        
        if self.current_frame_idx < len(self.frames):
            self.load_frame(self.current_frame_idx)
        else:
            self.trigger_dramatic_last_hit()

    def activate_main_button(self, idx):
        try:
            from assets.audio_manager import AudioManager
            AudioManager.get_instance().play_sfx("menu_select")
        except Exception:
            pass

        if idx == 0:
            # FIGHT: Trigger attack target meter inside the battle box
            self.menu_substate = "fight_target"
            self.target_rect.center = self.menu_box.center
            self.target_bar_x = float(self.target_rect.left + 10)
        elif idx == 1:
            # ACT
            self.menu_substate = "act"
            self.current_sub_items = ["* Check", "* Taunt", "* Joke"]
            self.sub_item_rects = [
                pygame.Rect(self.battle_box.left + 30, self.battle_box.top + 35 + i * 42, 400, 36)
                for i in range(len(self.current_sub_items))
            ]
            self.sub_selected = 0
        elif idx == 2:
            # ITEM
            self.menu_substate = "item"
            if self.inventory:
                self.current_sub_items = [it["desc"] for it in self.inventory]
            else:
                self.current_sub_items = ["* (No items left)"]
            self.sub_item_rects = [
                pygame.Rect(self.battle_box.left + 30 + (i // 4) * 310, self.battle_box.top + 28 + (i % 4) * 40, 300, 34)
                for i in range(len(self.current_sub_items))
            ]
            self.sub_selected = 0
        elif idx == 3:
            # MERCY
            self.menu_substate = "mercy"
            self.current_sub_items = ["* Spare"]
            self.sub_item_rects = [
                pygame.Rect(self.battle_box.left + 30, self.battle_box.top + 40, 300, 36)
            ]
            self.sub_selected = 0

    def trigger_dramatic_last_hit(self):
        try:
            from assets.audio_manager import AudioManager
            AudioManager.get_instance().stop_song()
            AudioManager.get_instance().play_sfx("slash", 1.0)
            AudioManager.get_instance().play_sfx("slam", 1.0)
        except Exception:
            pass
        self.state = "boss_dead"
        self.death_timer = 0.0
        self.screen_shake = 0.85
        self.screen_shake_mag = 26.0
        self.last_hit_slash_played = True
        self.slash_particles = []

        import random
        boss_cx = self.screen.get_width() // 2
        boss_cy = 135
        for _ in range(60):
            t = random.uniform(-1.0, 1.0)
            sx = boss_cx + t * 160
            sy = boss_cy + t * 90
            speed = random.uniform(140, 650)
            ang = random.uniform(0, math.pi * 2)
            vx = math.cos(ang) * speed
            vy = math.sin(ang) * speed
            color = random.choice([
                (255, 255, 255),
                (255, 235, 90),
                (255, 120, 40),
                (255, 30, 30)
            ])
            life = random.uniform(0.5, 1.4)
            size = random.uniform(2, 6)
            self.slash_particles.append({
                "x": sx, "y": sy, "vx": vx, "vy": vy,
                "color": color, "life": life, "max_life": life, "size": size
            })

    def strike_fight_dodge(self):
        # Only trigger dramatic last hit when battle reaches frame 50 (0-indexed 49)
        if self.current_frame_idx >= 49:
            self.trigger_dramatic_last_hit()
            return

        try:
            from assets.audio_manager import AudioManager
            AudioManager.get_instance().play_sfx("slash")
            AudioManager.get_instance().play_sfx("dodge")
        except Exception:
            pass
            
        self.slash_active = True
        self.slash_timer = 0.0
        
        # Sans dodges to the side!
        self.boss_target_offset = 140.0
        
        self.miss_active = True
        self.miss_timer = 0.0
        self.miss_y_offset = 0.0
        
        sans_quotes = [
            "* what, you think i'm just\n  gonna stand there and take it?",
            "* did you really think you\n  could hit me?",
            "* you really like swinging that\n  thing, huh?",
            "* woah, almost got me there.\n  ...not.",
            "* you'll have to be faster than\n  that, kid.",
            "* can't touch this."
        ]
        quote = sans_quotes[self.dodge_count % len(sans_quotes)]
        self.dodge_count += 1
        
        self.show_speech_bubble(quote)
        self.menu_substate = "fight_dodge"

    def activate_sub_item(self, idx):
        try:
            from assets.audio_manager import AudioManager
            AudioManager.get_instance().play_sfx("menu_select")
        except Exception:
            pass
            
        if self.menu_substate in ("act", "item", "mercy"):
            self.pending_heal_blocker_trigger = True

        if self.menu_substate == "act":
            if idx == 0:
                self.show_box_dialogue(
                    "* SANS - 1 ATK 1 DEF\n* The easiest enemy. Can only deal 1 damage.\n* Can't keep dodging forever.",
                    sans_reply="* what? you checking me out?"
                )
            elif idx == 1:
                self.show_box_dialogue(
                    "* You tell Sans his puns are terrible.",
                    sans_reply="* hey, that's un-sans-sational."
                )
            elif idx == 2:
                self.show_box_dialogue(
                    "* You told a joke about a skeleton.",
                    sans_reply="* heh, that really tickled my\n  funny bone."
                )
        elif self.menu_substate == "item":
            if not self.inventory:
                self.show_box_dialogue("* You don't have any items left.")
                return
            if idx >= len(self.inventory):
                idx = 0
            used_item = self.inventory.pop(idx)
            amt = used_item["amount"]
            name = used_item["name"]
            self.soul.hp = min(self.soul.max_hp, self.soul.hp + amt)
            try:
                from assets.audio_manager import AudioManager
                AudioManager.get_instance().play_sfx("heal")
            except Exception:
                pass
            self.show_box_dialogue(
                f"* You ate the {name}.\n* Your HP was restored! ({self.soul.hp}/{self.soul.max_hp})",
                sans_reply="* save some for me, will ya?"
            )
        elif self.menu_substate == "mercy":
            self.show_box_dialogue(
                "* You spared Sans.",
                sans_reply="* sparing me? finally.\n* ...just kidding. you're gonna\n  have a bad time."
            )

    def show_speech_bubble(self, text):
        self.speech_bubble_active = True
        self.current_dialogue_text = text
        self.dialogue_revealed = 0
        self.dialogue_char_timer = 0.0
        self.dialogue_speaker = "sans"
        self.dialogue_active = True

    def show_box_dialogue(self, text, sans_reply=None):
        self.menu_substate = "dialogue"
        self.current_dialogue_text = text
        self.dialogue_revealed = 0
        self.dialogue_char_timer = 0.0
        self.dialogue_speaker = "box"
        self.dialogue_active = True
        self.pending_sans_reply = sans_reply

    def advance_dialogue(self):
        # If still typing: instantly display full dialogue line
        if self.dialogue_revealed < len(self.current_dialogue_text):
            self.dialogue_revealed = len(self.current_dialogue_text)
            return
            
        # If box dialogue has a pending reply from Sans, show Sans's speech bubble!
        if self.pending_sans_reply:
            reply = self.pending_sans_reply
            self.pending_sans_reply = None
            self.show_speech_bubble(reply)
            return
            
        # Finished all dialogue lines: if triggered by ACT/ITEM/MERCY, initiate Heal Blocker!
        if getattr(self, 'pending_heal_blocker_trigger', False):
            self.pending_heal_blocker_trigger = False
            self.trigger_heal_blocker()
            return

        self.close_menu_and_resume()

    def handle_menu_key(self, key):
        if self.menu_substate == "main":
            if key in (pygame.K_LEFT, pygame.K_a):
                self.selected_button = (self.selected_button - 1) % 4
                try:
                    from assets.audio_manager import AudioManager
                    AudioManager.get_instance().play_sfx("menu_move")
                except Exception:
                    pass
            elif key in (pygame.K_RIGHT, pygame.K_d):
                self.selected_button = (self.selected_button + 1) % 4
                try:
                    from assets.audio_manager import AudioManager
                    AudioManager.get_instance().play_sfx("menu_move")
                except Exception:
                    pass
            elif key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):
                self.activate_main_button(self.selected_button)
                
        elif self.menu_substate in ("act", "item", "mercy"):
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

            if key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):
                self.activate_sub_item(self.sub_selected)
            elif key in (pygame.K_x, pygame.K_BACKSPACE, pygame.K_ESCAPE):
                self.menu_substate = "main"
                try:
                    from assets.audio_manager import AudioManager
                    AudioManager.get_instance().play_sfx("menu_move")
                except Exception:
                    pass
                    
        elif self.menu_substate == "fight_target":
            if key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):
                self.strike_fight_dodge()
                
        elif self.menu_substate in ("fight_dodge", "dialogue"):
            if key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):
                self.advance_dialogue()

    def handle_menu_click(self, pos):
        if self.menu_substate == "main":
            for i, btn in enumerate(self.menu_buttons):
                if btn.collidepoint(pos):
                    self.selected_button = i
                    self.activate_main_button(i)
                    return
        elif self.menu_substate in ("act", "item", "mercy"):
            for i, rect in enumerate(self.sub_item_rects):
                if rect.collidepoint(pos):
                    self.sub_selected = i
                    self.activate_sub_item(i)
                    return
        elif self.menu_substate == "fight_target":
            self.strike_fight_dodge()
        elif self.menu_substate in ("fight_dodge", "dialogue"):
            self.advance_dialogue()

    def handle_menu_mouse_motion(self, pos):
        if self.menu_substate == "main":
            for i, btn in enumerate(self.menu_buttons):
                if btn.collidepoint(pos):
                    if self.selected_button != i:
                        self.selected_button = i
                        try:
                            from assets.audio_manager import AudioManager
                            AudioManager.get_instance().play_sfx("menu_move")
                        except Exception:
                            pass
                    break
        elif self.menu_substate in ("act", "item", "mercy"):
            for i, rect in enumerate(self.sub_item_rects):
                if rect.collidepoint(pos):
                    if self.sub_selected != i:
                        self.sub_selected = i
                        try:
                            from assets.audio_manager import AudioManager
                            AudioManager.get_instance().play_sfx("menu_move")
                        except Exception:
                            pass
                    break

    def update_battle_menu(self, dt):
        # Smoothly resize and morph battle box towards target_box
        self.battle_box.width += (self.target_box.width - self.battle_box.width) * min(1.0, dt * 14)
        self.battle_box.height += (self.target_box.height - self.battle_box.height) * min(1.0, dt * 14)
        self.battle_box.centerx += (self.target_box.centerx - self.battle_box.centerx) * min(1.0, dt * 14)
        self.battle_box.centery += (self.target_box.centery - self.battle_box.centery) * min(1.0, dt * 14)
        
        # Smoothly slide Sans during dodge
        self.boss_dodge_offset += (self.boss_target_offset - self.boss_dodge_offset) * min(1.0, dt * 26)
        
        # Camera angle smoothly returns to 0 during menu
        self.camera_angle += (0.0 - self.camera_angle) * min(1.0, dt * 10)
        
        # Update MISS float animation
        if self.miss_active:
            self.miss_timer += dt
            self.miss_y_offset = min(32.0, self.miss_timer * 65.0)
            
        # Update knife slash timer
        if self.slash_active:
            self.slash_timer += dt
            if self.slash_timer > 0.45:
                self.slash_active = False
                
        # Move FIGHT target bar
        if self.menu_substate == "fight_target":
            self.target_bar_x += 620.0 * dt
            if self.target_bar_x >= self.target_rect.right - 10:
                self.strike_fight_dodge()
                
        # Dialogue typewriter
        if self.dialogue_active:
            self.dialogue_char_timer += dt
            if self.dialogue_char_timer >= 0.035 and self.dialogue_revealed < len(self.current_dialogue_text):
                self.dialogue_char_timer = 0.0
                char = self.current_dialogue_text[self.dialogue_revealed]
                self.dialogue_revealed += 1
                if char.isalnum() and self.dialogue_speaker == "sans":
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().play_sfx("sans_talk", 0.35)
                    except Exception:
                        pass
                        
        self.cursor_timer = (self.cursor_timer + dt) % 1.0

    async def run(self):
        # Start Battle Theme Song
        try:
            from assets.audio_manager import AudioManager
            AudioManager.get_instance().play_song(loop=True)
        except Exception:
            pass

        running = True
        death_sfx_played = False
        while running:
            dt = self.clock.tick(60) / 1000.0
            import asyncio
            await asyncio.sleep(0)
            
            if self.screen_shake > 0:
                self.screen_shake = max(0.0, self.screen_shake - dt)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().stop_song()
                        AudioManager.get_instance().stop_all_sfx()
                    except Exception:
                        pass
                    pygame.quit()
                    sys.exit()
                    
                if event.type == pygame.KEYDOWN:
                    # Instant Dramatic Last Hit Debug/Test key 'K'
                    if event.key == pygame.K_k:
                        self.trigger_dramatic_last_hit()
                        continue

                    if self.state == "boss_dead" and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE, pygame.K_z) and self.death_timer > 2.5:
                        try:
                            from assets.audio_manager import AudioManager
                            AudioManager.get_instance().stop_song()
                            AudioManager.get_instance().stop_all_sfx()
                        except Exception:
                            pass
                        return "menu"

                    if event.key == pygame.K_ESCAPE:
                        if self.state == "battle_menu" and self.menu_substate in ("act", "item", "mercy"):
                            self.menu_substate = "main"
                            try:
                                from assets.audio_manager import AudioManager
                                AudioManager.get_instance().play_sfx("menu_move")
                            except Exception:
                                pass
                            continue
                        else:
                            try:
                                from assets.audio_manager import AudioManager
                                AudioManager.get_instance().stop_song()
                                AudioManager.get_instance().stop_all_sfx()
                            except Exception:
                                pass
                            return "menu"
                            
                    # Instant Menu Debug/Test key 'M'
                    if event.key == pygame.K_m and self.state == "playing":
                        self.open_battle_menu()
                        continue
                        
                    if self.state == "battle_menu":
                        self.handle_menu_key(event.key)
                        continue
                        
                if event.type == pygame.MOUSEBUTTONDOWN and self.state == "battle_menu":
                    if event.button == 1:
                        self.handle_menu_click(event.pos)
                    elif event.button == 3: # Right click cancels submenu
                        if self.menu_substate in ("act", "item", "mercy"):
                            self.menu_substate = "main"
                            try:
                                from assets.audio_manager import AudioManager
                                AudioManager.get_instance().play_sfx("menu_move")
                            except Exception:
                                pass
                                
                if event.type == pygame.MOUSEMOTION and self.state == "battle_menu":
                    self.handle_menu_mouse_motion(event.pos)

            if self.state == "playing":
                self.current_time += dt
                keys = pygame.key.get_pressed()
                
                # Active platforms passed to soul for landing, riding, and jumping!
                active_platforms = [atk for atk in self.active_attacks if atk.active and atk.type == 'platform']
                self.soul.update(dt, keys, self.battle_box, platforms=active_platforms)
                
                # Check wall slam collision
                if self.soul.just_slammed_wall:
                    self.soul.just_slammed_wall = False
                    self.screen_shake = 0.35
                    self.screen_shake_mag = 14.0
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().play_sfx("slam")
                    except Exception:
                        pass

                # Smoothly adjust battle box towards current frame's default size
                self.battle_box.width += (self.default_box.width - self.battle_box.width) * min(1.0, dt * 14)
                self.battle_box.height += (self.default_box.height - self.battle_box.height) * min(1.0, dt * 14)
                self.battle_box.centerx += (self.default_box.centerx - self.battle_box.centerx) * min(1.0, dt * 14)
                self.battle_box.centery += (self.default_box.centery - self.battle_box.centery) * min(1.0, dt * 14)
                
                # Smooth camera rotation
                self.camera_angle += (self.target_camera_angle - self.camera_angle) * min(1.0, dt * 10)
                
                # Return boss to center
                self.boss_dodge_offset += (0.0 - self.boss_dodge_offset) * min(1.0, dt * 16)
                
                for attack in self.active_attacks:
                    attack.update(dt, self.current_time, soul=self.soul)
                    if attack.active:
                        if attack.type == 'gravity':
                            gdir = attack.data.get('gravity_dir', 'DOWN')
                            if not getattr(attack, 'applied', False):
                                if self.last_gravity_dir != gdir or self.soul.color != "blue":
                                    self.active_gravity_pose = f"sans_gravity_{gdir.lower()}"
                                    self.gravity_pose_frame = self.current_frame_idx
                                    self.last_gravity_dir = gdir
                                    try:
                                        from assets.audio_manager import AudioManager
                                        AudioManager.get_instance().play_sfx("slam")
                                    except Exception:
                                        pass
                        elif attack.type == 'slam':
                            sdir = getattr(attack, 'slam_dir', 'DOWN')
                            if not getattr(attack, 'applied', False):
                                self.active_gravity_pose = f"sans_gravity_{sdir.lower()}"
                                self.gravity_pose_frame = self.current_frame_idx
                                self.last_gravity_dir = sdir
                                try:
                                    from assets.audio_manager import AudioManager
                                    AudioManager.get_instance().play_sfx("slam")
                                except Exception:
                                    pass
                        elif attack.type == 'remove_gravity':
                            if not getattr(attack, 'applied', False):
                                self.last_gravity_dir = None
                                self.active_gravity_pose = None
                        elif attack.type == 'camera_rotation':
                            self.target_camera_angle = float(attack.angle)
                                
                        attack.check_collision(self.soul)
                        
                if self.check_frame_complete():
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().stop_all_sfx()
                    except Exception:
                        pass
                        
                    if self.heal_blocker_active:
                        self.heal_blocker_frame_idx += 1
                        if self.heal_blocker_frame_idx < len(self.heal_blocker_frames):
                            self.load_frame(self.current_frame_idx)
                        else:
                            # Finished all 3 heal blocker frames! Return to battle menu without advancing fight frames
                            self.heal_blocker_active = False
                            self.heal_blocker_frame_idx = 0
                            self.open_battle_menu()
                    else:
                        self.current_frame_idx += 1
                        
                        # The fight ends after completing 50 frames (idx 50)
                        if self.current_frame_idx >= 50:
                            self.trigger_dramatic_last_hit()
                        elif self.current_frame_idx % 5 == 0 and self.current_frame_idx > 0:
                            # Every 5 frames: Open Undertale Battle Menu!
                            self.open_battle_menu()
                        else:
                            self.load_frame(self.current_frame_idx)
                            
                if self.preview_mode:
                    self.soul.hp = self.soul.max_hp
                    
                if self.soul.hp <= 0:
                    self.state = "player_dead"
                    self.death_timer = 0.0
                    self.inventory = copy.deepcopy(self.default_items)
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().stop_song()
                        if not death_sfx_played:
                            death_sfx_played = True
                            AudioManager.get_instance().play_sfx("player_dead")
                    except Exception:
                        pass
                        
            elif self.state == "battle_menu":
                self.update_battle_menu(dt)
            elif self.state == "boss_dead":
                self.death_timer += dt
                for p in self.slash_particles:
                    p["x"] += p["vx"] * dt
                    p["y"] += p["vy"] * dt
                    p["vy"] += 240 * dt
                    p["life"] -= dt
                self.slash_particles = [p for p in self.slash_particles if p["life"] > 0]
                if self.death_timer > 8.0:
                    try:
                        from assets.audio_manager import AudioManager
                        AudioManager.get_instance().stop_song()
                        AudioManager.get_instance().stop_all_sfx()
                    except Exception:
                        pass
                    return "menu"
            elif self.state == "player_dead":
                self.death_timer += dt
                if self.death_timer > 4.0:
                    return "menu"
                
            self.draw()
            pygame.display.flip()

    def draw_soul_at(self, x, y):
        try:
            from assets.sprite_manager import SpriteManager
            mgr = SpriteManager.get_instance()
            custom_surf = mgr.get_sprite("soul_red")
            if custom_surf is None:
                custom_surf = mgr.get_sprite("soul")
            if custom_surf:
                surf = pygame.transform.scale(custom_surf, (20, 20))
                self.render_surf.blit(surf, (x - 10, y - 10))
                return
        except Exception:
            pass
            
        surf = build_surface(HEART_PIXELS, 2, color1=(255, 0, 0), color2=(255, 0, 0))
        self.render_surf.blit(surf, (x - surf.get_width() // 2, y - surf.get_height() // 2))

    def draw(self):
        self.render_surf.fill((0, 0, 0))
        
        if self.state in ("playing", "battle_menu"):
            # Determine if camera rotation applies
            is_rotated = abs(self.camera_angle) > 0.05
            if is_rotated:
                arena_surf = pygame.Surface((self.screen.get_width(), self.screen.get_height()), pygame.SRCALPHA)
                draw_target = arena_surf
            else:
                draw_target = self.render_surf

            # Battle Arena Box
            pygame.draw.rect(draw_target, (255, 255, 255), self.battle_box, 4)
            
            # Heal Blocker Banner indicator when active
            if self.heal_blocker_active and self.state == "playing":
                hb_title = self.small_font.render(f"⚠ HEAL BLOCKER (FRAME {self.heal_blocker_frame_idx + 1}/3)", True, (255, 80, 80))
                self.render_surf.blit(hb_title, (self.battle_box.centerx - hb_title.get_width() // 2, self.battle_box.top - 24))

            # Draw soul & attacks
            if self.state == "playing":
                self.soul.draw(draw_target)
                for attack in self.active_attacks:
                    if attack.active:
                        attack.draw(draw_target)
            elif self.state == "battle_menu":
                # Draw Battle Menu Content inside battle_box
                if self.menu_substate == "main":
                    f_num = self.current_frame_idx
                    if f_num <= 5:
                        f_text = "* Sans is staring right through you."
                    elif f_num <= 10:
                        f_text = "* The air feels like pins and needles."
                    elif f_num <= 15:
                        f_text = "* You feel your sins crawling on your back."
                    else:
                        f_text = "* Sans looks like he's going to have a bad time."
                        
                    t_surf = self.box_font.render(f_text, True, (255, 255, 255))
                    draw_target.blit(t_surf, (self.battle_box.left + 35, self.battle_box.top + 35))
                    
                    hint = self.small_font.render("[ARROWS / MOUSE] SELECT   [Z / ENTER / CLICK] CONFIRM", True, (140, 140, 140))
                    draw_target.blit(hint, (self.battle_box.centerx - hint.get_width() // 2, self.battle_box.bottom - 28))
                    
                elif self.menu_substate in ("act", "item", "mercy"):
                    for i, (item_label, rect) in enumerate(zip(self.current_sub_items, self.sub_item_rects)):
                        is_sub_sel = (self.sub_selected == i)
                        col = (255, 255, 0) if is_sub_sel else (255, 255, 255)
                        
                        if is_sub_sel:
                            self.draw_soul_at(rect.left + 12, rect.centery)
                            
                        txt = self.box_font.render(item_label, True, col)
                        draw_target.blit(txt, (rect.left + 38, rect.centery - txt.get_height() // 2))
                        
                    back_hint = self.small_font.render("[X / ESC / RIGHT-CLICK] BACK", True, (140, 140, 140))
                    draw_target.blit(back_hint, (self.battle_box.right - back_hint.get_width() - 25, self.battle_box.bottom - 28))
                    
                elif self.menu_substate == "dialogue":
                    shown_text = self.current_dialogue_text[:self.dialogue_revealed]
                    lines = shown_text.split('\n')
                    line_y = self.battle_box.top + 35
                    for line in lines:
                        l_surf = self.box_font.render(line, True, (255, 255, 255))
                        draw_target.blit(l_surf, (self.battle_box.left + 35, line_y))
                        line_y += 32
                        
                    if self.dialogue_revealed >= len(self.current_dialogue_text) and self.cursor_timer < 0.5:
                        cont_hint = self.small_font.render("[Z / ENTER / CLICK] CONTINUE ▶", True, (255, 255, 0))
                        draw_target.blit(cont_hint, (self.battle_box.right - cont_hint.get_width() - 25, self.battle_box.bottom - 28))
                        
                elif self.menu_substate == "fight_target":
                    t_rect = self.target_rect
                    pygame.draw.rect(draw_target, (10, 10, 20), t_rect, border_radius=12)
                    pygame.draw.rect(draw_target, (120, 120, 140), t_rect, width=3, border_radius=12)
                    
                    for inf_x, inf_y, col in [(-60, -20, (50, 50, 70)), (-180, -45, (75, 75, 105)), (-300, -65, (100, 100, 140))]:
                        pygame.draw.ellipse(draw_target, col, t_rect.inflate(inf_x, inf_y), 2)
                        
                    pygame.draw.line(draw_target, (0, 220, 255), (t_rect.centerx, t_rect.top + 6), (t_rect.centerx, t_rect.bottom - 6), 4)
                    pygame.draw.line(draw_target, (255, 255, 255), (t_rect.centerx, t_rect.top + 10), (t_rect.centerx, t_rect.bottom - 10), 2)
                    
                    bar_x = int(self.target_bar_x)
                    bar_rect = pygame.Rect(bar_x - 7, t_rect.top + 6, 14, t_rect.height - 12)
                    pygame.draw.rect(draw_target, (255, 255, 255), bar_rect, border_radius=4)
                    pygame.draw.rect(draw_target, (0, 200, 255), bar_rect, width=2, border_radius=4)
                    
                    prompt = self.font.render("[Z / ENTER / CLICK] STRIKE!", True, (255, 255, 100))
                    draw_target.blit(prompt, (self.battle_box.centerx - prompt.get_width() // 2, self.battle_box.bottom - 32))

            # Blit rotated arena surface if active
            if is_rotated:
                rot_surf = pygame.transform.rotate(arena_surf, self.camera_angle)
                rot_rect = rot_surf.get_rect(center=self.battle_box.center)
                self.render_surf.blit(rot_surf, rot_rect.topleft)

            # Sans / Boss sprite positioned directly above the box at y=75
            cur_boss_surf = self.boss_surf
            try:
                from assets.sprite_manager import SpriteManager
                mgr = SpriteManager.get_instance()
                target_key = "sans_normal"
                
                if self.active_gravity_pose and self.gravity_pose_frame == self.current_frame_idx and self.state == "playing":
                    if mgr.has_sprite(self.active_gravity_pose):
                        target_key = self.active_gravity_pose
                
                custom_boss = mgr.get_sprite(target_key)
                if custom_boss is None and target_key != "sans_normal":
                    custom_boss = mgr.get_sprite("sans_normal")
                    
                if custom_boss is not None:
                    orig_w, orig_h = custom_boss.get_width(), custom_boss.get_height()
                    scale_h = 105
                    scale_w = int(orig_w * (scale_h / max(1, orig_h)))
                    cur_boss_surf = pygame.transform.scale(custom_boss, (scale_w, scale_h))
            except Exception:
                pass

            boss_cx = self.render_surf.get_width() // 2 + int(self.boss_dodge_offset)
            boss_cy = 75
            
            # Speed/dodge ghost trail if Sans is dodging rapidly
            if abs(self.boss_dodge_offset) > 18:
                for factor, alpha in [(0.35, 70), (0.70, 140)]:
                    ghost_cx = self.render_surf.get_width() // 2 + int(self.boss_dodge_offset * factor)
                    ghost_rect = cur_boss_surf.get_rect(center=(ghost_cx, boss_cy))
                    ghost_surf = cur_boss_surf.copy()
                    ghost_surf.set_alpha(alpha)
                    self.render_surf.blit(ghost_surf, ghost_rect.topleft)

            boss_rect = cur_boss_surf.get_rect(center=(boss_cx, boss_cy))
            self.render_surf.blit(cur_boss_surf, boss_rect.topleft)

            # Knife Slash animation
            if self.slash_active:
                t = self.slash_timer / 0.45
                c_slash_x = self.render_surf.get_width() // 2
                c_slash_y = boss_cy
                p1 = (c_slash_x - 75 + int(t * 30), c_slash_y - 65 + int(t * 20))
                p2 = (c_slash_x + 75 - int(t * 30), c_slash_y + 65 - int(t * 20))
                pygame.draw.line(self.render_surf, (255, 60, 60), p1, p2, 10)
                pygame.draw.line(self.render_surf, (255, 255, 255), p1, p2, 5)

            # Floating MISS text
            if self.miss_active:
                miss_cx = self.render_surf.get_width() // 2
                miss_cy = boss_cy - int(self.miss_y_offset)
                miss_txt = self.miss_font.render("MISS", True, (190, 190, 190))
                miss_shadow = self.miss_font.render("MISS", True, (30, 30, 30))
                m_rect = miss_txt.get_rect(center=(miss_cx, miss_cy))
                self.render_surf.blit(miss_shadow, (m_rect.x + 3, m_rect.y + 3))
                self.render_surf.blit(miss_txt, m_rect.topleft)

            # Speech Bubble
            if self.speech_bubble_active:
                bubble_x = boss_cx + cur_boss_surf.get_width() // 2 + 15
                bubble_y = boss_cy - 40
                bubble_w = 320
                bubble_h = 95
                
                if bubble_x + bubble_w > self.render_surf.get_width() - 20:
                    bubble_x = boss_cx - cur_boss_surf.get_width() // 2 - bubble_w - 15
                    pointer_from = (bubble_x + bubble_w, bubble_y + 45)
                    pointer_to = (boss_cx - 20, boss_cy)
                else:
                    pointer_from = (bubble_x, bubble_y + 45)
                    pointer_to = (boss_cx + 20, boss_cy)
                    
                bubble_rect = pygame.Rect(bubble_x, bubble_y, bubble_w, bubble_h)
                pygame.draw.rect(self.render_surf, (255, 255, 255), bubble_rect, border_radius=10)
                pygame.draw.rect(self.render_surf, (0, 0, 0), bubble_rect, width=3, border_radius=10)
                
                poly = [pointer_from, (pointer_from[0], pointer_from[1] - 12), pointer_to]
                pygame.draw.polygon(self.render_surf, (255, 255, 255), poly)
                pygame.draw.line(self.render_surf, (0, 0, 0), pointer_from, pointer_to, 3)
                pygame.draw.line(self.render_surf, (0, 0, 0), (pointer_from[0], pointer_from[1] - 12), pointer_to, 3)
                
                shown_text = self.current_dialogue_text[:self.dialogue_revealed]
                lines = shown_text.split('\n')
                line_y = bubble_y + 12
                for line in lines:
                    t_surf = self.speech_font.render(line, True, (0, 0, 0))
                    self.render_surf.blit(t_surf, (bubble_x + 16, line_y))
                    line_y += 28
                    
                if self.dialogue_revealed >= len(self.current_dialogue_text) and self.cursor_timer < 0.5:
                    p_surf = self.speech_font.render("▼", True, (0, 0, 0))
                    self.render_surf.blit(p_surf, (bubble_x + bubble_w - 24, bubble_y + bubble_h - 26))

            if self.phase == 2:
                p2_txt = self.font.render("PHASE 2", True, (255, 0, 0))
                self.render_surf.blit(p2_txt, (self.render_surf.get_width()//2 - 50, 15))

            # Draw HP bar and status text
            hp_label = self.font.render(f"HP {self.soul.hp}/{self.soul.max_hp} {'[PREVIEW MODE]' if self.preview_mode else ''}", True, (255, 255, 255))
            self.render_surf.blit(hp_label, (self.battle_box.left, self.battle_box.bottom + 14))
            
            # Health bar (Yellow on Red)
            bar_w = 140
            bar_h = 18
            bar_x = self.battle_box.left + hp_label.get_width() + 16
            bar_y = self.battle_box.bottom + 16
            ratio = max(0.0, min(1.0, self.soul.hp / max(1, self.soul.max_hp)))
            pygame.draw.rect(self.render_surf, (180, 0, 0), (bar_x, bar_y, bar_w, bar_h))
            pygame.draw.rect(self.render_surf, (255, 255, 0), (bar_x, bar_y, int(bar_w * ratio), bar_h))
            
            # Frame counter info
            cur_dur = self.get_frame_duration(self.current_frame_idx)
            rot_str = f"  [ROT: {int(self.camera_angle)}°]" if abs(self.camera_angle) > 1 else ""
            frame_text = self.font.render(f"FRAME {self.current_frame_idx + 1}/{len(self.frames)}{rot_str}  [{self.current_time:.1f}s / {cur_dur:.1f}s]", True, (180, 180, 180))
            self.render_surf.blit(frame_text, (self.battle_box.right - frame_text.get_width(), self.battle_box.bottom + 14))
            
            # 4 Undertale Battle Menu Buttons: INVISIBLE WHILE BEING ATTACKED!
            # Only drawn when battle_menu is active!
            if self.state == "battle_menu":
                btn_labels = ["FIGHT", "ACT", "ITEM", "MERCY"]
                btn_icons = ["⚔", "💬", "🎒", "❤"]
                
                for i, btn in enumerate(self.menu_buttons):
                    is_sel = (self.menu_substate == "main" and self.selected_button == i)
                    border_col = (255, 230, 0) if is_sel else (255, 140, 0)
                    text_col = (255, 230, 0) if is_sel else (255, 140, 0)
                    border_w = 4 if is_sel else 3
                    
                    pygame.draw.rect(self.render_surf, (0, 0, 0), btn, border_radius=6)
                    pygame.draw.rect(self.render_surf, border_col, btn, width=border_w, border_radius=6)
                    
                    if is_sel:
                        self.draw_soul_at(btn.left + 26, btn.centery)
                        lbl = self.menu_font.render(f"{btn_labels[i]}", True, text_col)
                        self.render_surf.blit(lbl, (btn.left + 54, btn.centery - lbl.get_height() // 2))
                    else:
                        lbl = self.menu_font.render(f"{btn_icons[i]} {btn_labels[i]}", True, text_col)
                        self.render_surf.blit(lbl, (btn.centerx - lbl.get_width() // 2, btn.centery - lbl.get_height() // 2))

        elif self.state == "player_dead":
            if self.death_timer < 1.0:
                self.soul.draw(self.render_surf)
            elif self.death_timer < 2.0:
                pygame.draw.circle(self.render_surf, (255, 0, 0), self.soul.rect.center, int((self.death_timer - 1.0) * 50), 2)
            else:
                txt = self.big_font.render("GAME OVER", True, (255, 255, 255))
                self.render_surf.blit(txt, (self.render_surf.get_width()//2 - 150, self.render_surf.get_height()//2 - 50))
                
        elif self.state == "boss_dead":
            boss_cx = self.render_surf.get_width() // 2
            boss_cy = 135
            
            # 1. Sans staggered / wounded sprite
            cur_boss_surf = self.boss_surf
            try:
                from assets.sprite_manager import SpriteManager
                mgr = SpriteManager.get_instance()
                custom_boss = mgr.get_sprite("sans_normal")
                if custom_boss is not None:
                    orig_w, orig_h = custom_boss.get_width(), custom_boss.get_height()
                    scale_h = 130
                    scale_w = int(orig_w * (scale_h / max(1, orig_h)))
                    cur_boss_surf = pygame.transform.scale(custom_boss, (scale_w, scale_h))
            except Exception:
                pass
                
            # Stagger recoil
            stagger_x = 0
            if self.death_timer < 1.5:
                stagger_x = int(math.sin(self.death_timer * 40) * max(0.0, 14.0 - self.death_timer * 9.0))
                
            # Sans dust/fade alpha
            boss_alpha = 255
            if self.death_timer > 4.5:
                boss_alpha = max(0, min(255, int(255 - (self.death_timer - 4.5) * 110)))
                
            if boss_alpha > 0:
                boss_draw_surf = cur_boss_surf.copy()
                boss_draw_surf.set_alpha(boss_alpha)
                boss_rect = boss_draw_surf.get_rect(center=(boss_cx + stagger_x, boss_cy))
                self.render_surf.blit(boss_draw_surf, boss_rect.topleft)
                
                # 2. Bleeding Slash Cut across Sans' chest and jacket
                if self.death_timer > 0.08:
                    cut_start = (boss_cx - 45 + stagger_x, boss_cy - 12)
                    cut_end = (boss_cx + 45 + stagger_x, boss_cy + 16)
                    # Outer dark red
                    pygame.draw.line(self.render_surf, (140, 0, 0), cut_start, cut_end, 7)
                    # Inner bright blood red
                    pygame.draw.line(self.render_surf, (230, 20, 20), cut_start, cut_end, 4)
                    
                    # Dripping blood droplets
                    drip_prog = min(32.0, (self.death_timer - 0.08) * 28.0)
                    pygame.draw.circle(self.render_surf, (220, 20, 20), (boss_cx - 15 + stagger_x, int(boss_cy + 2 + drip_prog)), 3)
                    pygame.draw.circle(self.render_surf, (200, 10, 10), (boss_cx + 10 + stagger_x, int(boss_cy + 7 + drip_prog * 0.8)), 3)
                    pygame.draw.circle(self.render_surf, (180, 0, 0), (boss_cx + stagger_x, int(boss_cy + 12 + drip_prog * 1.1)), 2)

            # 3. Dramatic Multi-Layered Slash Arc cutting through Sans
            if self.death_timer < 1.2:
                s_start = (boss_cx + 260, boss_cy - 160)
                s_end = (boss_cx - 260, boss_cy + 170)
                
                prog = min(1.0, self.death_timer / 0.12)
                cur_end_x = int(s_start[0] + (s_end[0] - s_start[0]) * prog)
                cur_end_y = int(s_start[1] + (s_end[1] - s_start[1]) * prog)
                
                fade = max(0.0, 1.0 - (self.death_timer - 0.15) / 0.95) if self.death_timer > 0.15 else 1.0
                
                if fade > 0:
                    c_glow = (int(255 * fade), int(20 * fade), int(20 * fade))
                    c_mid = (int(255 * fade), int(160 * fade), int(30 * fade))
                    c_core = (int(255 * fade), int(255 * fade), int(255 * fade))
                    
                    # Layer 1: Massive Outer Crimson Energy Trail
                    pygame.draw.line(self.render_surf, c_glow, s_start, (cur_end_x, cur_end_y), 28)
                    # Layer 2: Blazing Fire-Orange Plasma
                    pygame.draw.line(self.render_surf, c_mid, s_start, (cur_end_x, cur_end_y), 14)
                    # Layer 3: Blinding White Razor Blade Core
                    pygame.draw.line(self.render_surf, c_core, s_start, (cur_end_x, cur_end_y), 5)
                    
                    # Dramatic crescent slash flares flanking the blade
                    mid_x = (s_start[0] + cur_end_x) // 2
                    mid_y = (s_start[1] + cur_end_y) // 2
                    pygame.draw.circle(self.render_surf, c_core, (mid_x, mid_y), int(12 * fade))
                    pygame.draw.circle(self.render_surf, c_mid, (mid_x, mid_y), int(24 * fade), 3)

            # 4. Burst Particles / Sparks
            for p in self.slash_particles:
                p_alpha = max(0.0, p["life"] / p["max_life"])
                p_col = (int(p["color"][0] * p_alpha), int(p["color"][1] * p_alpha), int(p["color"][2] * p_alpha))
                sz = max(1, int(p["size"] * p_alpha))
                pygame.draw.circle(self.render_surf, p_col, (int(p["x"]), int(p["y"])), sz)

            # 5. Full Screen Blinding White Impact Flash
            if self.death_timer < 0.18:
                flash_surf = pygame.Surface((self.render_surf.get_width(), self.render_surf.get_height()))
                flash_surf.fill((255, 255, 255))
                flash_surf.set_alpha(int(255 * (1.0 - self.death_timer / 0.18)))
                self.render_surf.blit(flash_surf, (0, 0))

            # 6. Iconic Red 9999999 Damage Numbers
            if self.death_timer > 0.35:
                dmg_elapsed = self.death_timer - 0.35
                bounce = max(0.0, math.sin(min(math.pi, dmg_elapsed * 5.0)) * 45.0)
                dmg_y = boss_cy - 90 - int(bounce)
                
                dmg_str = "9999999"
                txt_shadow = self.miss_font.render(dmg_str, True, (40, 0, 0))
                txt_dmg = self.miss_font.render(dmg_str, True, (255, 25, 25))
                d_rect = txt_dmg.get_rect(center=(boss_cx, dmg_y))
                self.render_surf.blit(txt_shadow, (d_rect.x + 4, d_rect.y + 4))
                self.render_surf.blit(txt_dmg, d_rect.topleft)

            # 7. Sans Final Dialogue Speech Bubble
            if self.death_timer > 1.6 and boss_alpha > 30:
                lines = [
                    "* ...",
                    "* so... i guess that's it, huh?",
                    "* ...just don't say i didn't warn you."
                ]
                typing_prog = self.death_timer - 1.6
                num_lines_shown = min(3, int(typing_prog / 0.9) + 1)
                
                bw, bh = 340, 95
                bx = boss_cx + 70
                by = boss_cy - 45
                b_rect = pygame.Rect(bx, by, bw, bh)
                
                pygame.draw.rect(self.render_surf, (255, 255, 255), b_rect, border_radius=10)
                pygame.draw.rect(self.render_surf, (0, 0, 0), b_rect, width=3, border_radius=10)
                poly = [(bx, by + 35), (bx, by + 47), (boss_cx + 40, boss_cy)]
                pygame.draw.polygon(self.render_surf, (255, 255, 255), poly)
                pygame.draw.line(self.render_surf, (0, 0, 0), (bx, by + 35), (boss_cx + 40, boss_cy), 3)
                pygame.draw.line(self.render_surf, (0, 0, 0), (bx, by + 47), (boss_cx + 40, boss_cy), 3)
                
                ly = by + 12
                for i in range(num_lines_shown):
                    ts = self.speech_font.render(lines[i], True, (0, 0, 0))
                    self.render_surf.blit(ts, (bx + 16, ly))
                    ly += 25

            # 8. Victory Announcement Banner
            if self.death_timer > 4.2:
                v_surf = self.big_font.render("YOU WON!", True, (255, 215, 0))
                v_rect = v_surf.get_rect(center=(self.render_surf.get_width() // 2, 540))
                self.render_surf.blit(v_surf, v_rect.topleft)
                
                prompt_surf = self.small_font.render("[PRESS ENTER, ESC, OR SPACE TO RETURN TO MENU]", True, (180, 180, 180))
                p_rect = prompt_surf.get_rect(center=(self.render_surf.get_width() // 2, 590))
                self.render_surf.blit(prompt_surf, p_rect.topleft)

        # Apply Screen Shake and Blit to Actual Screen
        shake_x, shake_y = 0, 0
        if self.screen_shake > 0:
            import random
            cur_mag = self.screen_shake_mag * min(1.0, self.screen_shake * 3.5)
            shake_x = int(random.uniform(-cur_mag, cur_mag))
            shake_y = int(random.uniform(-cur_mag, cur_mag))
            
        self.screen.fill((0, 0, 0))
        self.screen.blit(self.render_surf, (shake_x, shake_y))
