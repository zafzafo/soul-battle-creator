import pygame
import sys
import json
import os
import math
import copy
from battle.battle_engine import BattleEngine
from assets.graphics import create_bone_surface, build_surface, BLASTER_PIXELS

class Editor:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 24)
        self.small_font = pygame.font.SysFont(None, 18)
        self.title_font = pygame.font.SysFont(None, 28)
        
        self.ui_rects = {
            "toolbox": pygame.Rect(0, 0, 200, 500),
            "properties": pygame.Rect(1080, 0, 200, 500),
            "timeline": pygame.Rect(0, 500, 1280, 220),
            "arena": pygame.Rect(200, 0, 880, 500)
        }
        
        self.save_path = os.path.join("saves", "test_fight.json")
        self.fight_data = {
            "name": "New Fight",
            "frames": [
                [] # Frame 0 attacks
            ],
            "frame_durations": [3.0],
            "frame_box_sizes": [[420, 300]],
            "frame_camera_rotations": [0]
        }
        
        # Load existing save if available
        if os.path.exists(self.save_path):
            self.load_fight(self.save_path)
        else:
            self.ensure_frame_durations()
            
        self.current_frame = 0
        
        # Mode selector: "fight", "hb1", "hb2", "hb3"
        self.edit_mode = "fight"
        self.btn_mode_fight = pygame.Rect(10, 94, 56, 22)
        self.btn_mode_hb1 = pygame.Rect(70, 94, 38, 22)
        self.btn_mode_hb2 = pygame.Rect(112, 94, 38, 22)
        self.btn_mode_hb3 = pygame.Rect(154, 94, 38, 22)

        # Top Tool buttons
        self.btn_test = pygame.Rect(10, 10, 180, 26)
        self.btn_preview = pygame.Rect(10, 38, 154, 26)
        self.btn_preview_settings = pygame.Rect(166, 38, 24, 26)
        self.btn_save = pygame.Rect(10, 66, 88, 26)
        self.btn_load = pygame.Rect(102, 66, 88, 26)
        
        # Preview start frame setting
        self.preview_start_frame = 0
        self.preview_settings_open = False
        self.btn_ps_prev = pygame.Rect(0, 0, 0, 0)
        self.btn_ps_next = pygame.Rect(0, 0, 0, 0)
        self.btn_ps_cur = pygame.Rect(0, 0, 0, 0)
        self.btn_ps_close = pygame.Rect(0, 0, 0, 0)
        
        # Frame Navigation & Length Controls
        self.btn_prev_frame = pygame.Rect(10, 142, 36, 24)
        self.btn_next_frame = pygame.Rect(154, 142, 36, 24)
        
        self.btn_frame_len_down = pygame.Rect(10, 170, 48, 22)
        self.btn_frame_len_up = pygame.Rect(142, 170, 48, 22)
        
        self.btn_add_frame = pygame.Rect(10, 196, 88, 22)
        self.btn_del_frame = pygame.Rect(102, 196, 88, 22)
        
        # Add Attack buttons (in 2 columns)
        self.add_btns = [
            {"label": "+ Bone", "type": "bone", "rect": pygame.Rect(10, 218, 88, 20)},
            {"label": "+ Blue Bone", "type": "blue_bone", "rect": pygame.Rect(102, 218, 88, 20)},
            {"label": "+ Orange Bone", "type": "orange_bone", "rect": pygame.Rect(10, 240, 88, 20)},
            {"label": "+ Blaster", "type": "gaster_blaster", "rect": pygame.Rect(102, 240, 88, 20)},
            {"label": "+ Platform", "type": "platform", "rect": pygame.Rect(10, 262, 88, 20)},
            {"label": "+ Gravity", "type": "gravity", "rect": pygame.Rect(102, 262, 88, 20)},
            {"label": "+ Slam", "type": "slam", "rect": pygame.Rect(10, 284, 88, 20)},
            {"label": "+ No Grav", "type": "remove_gravity", "rect": pygame.Rect(102, 284, 88, 20)},
            {"label": "+ Bone Passage", "type": "bone_passage", "rect": pygame.Rect(10, 306, 180, 20)},
            {"label": "+ Cam Rot", "type": "camera_rotation", "rect": pygame.Rect(10, 328, 180, 20)}
        ]
        
        # Frame Camera Rotation buttons (0°, 90°, 180°, -90°)
        self.cam_buttons = [
            {"angle": 0, "label": "0°", "rect": pygame.Rect(10, 350, 42, 18)},
            {"angle": 90, "label": "90°", "rect": pygame.Rect(56, 350, 42, 18)},
            {"angle": 180, "label": "180°", "rect": pygame.Rect(102, 350, 44, 18)},
            {"angle": -90, "label": "-90°", "rect": pygame.Rect(150, 350, 42, 18)}
        ]
        
        # Battle Box Size adjustment buttons
        self.btn_box_w_down = pygame.Rect(10, 370, 42, 18)
        self.btn_box_w_up = pygame.Rect(56, 370, 42, 18)
        self.btn_box_h_down = pygame.Rect(104, 370, 42, 18)
        self.btn_box_h_up = pygame.Rect(150, 370, 42, 18)
        
        # Battle Box Presets
        self.box_preset_btns = [
            {"w": 420, "h": 300, "label": "Std (420x300)", "rect": pygame.Rect(10, 390, 88, 18)},
            {"w": 600, "h": 180, "label": "Wide (600x180)", "rect": pygame.Rect(102, 390, 88, 18)},
            {"w": 240, "h": 360, "label": "Tall (240x360)", "rect": pygame.Rect(10, 410, 88, 18)},
            {"w": 260, "h": 260, "label": "Square (260)", "rect": pygame.Rect(102, 410, 88, 18)},
            {"w": 180, "h": 180, "label": "Small (180)", "rect": pygame.Rect(10, 430, 88, 18)},
            {"w": 680, "h": 400, "label": "Huge (680x400)", "rect": pygame.Rect(102, 430, 88, 18)}
        ]
        
        # Properties buttons
        self.btn_copy = pygame.Rect(1090, 415, 85, 28)
        self.btn_paste = pygame.Rect(1185, 415, 85, 28)
        self.btn_delete = pygame.Rect(1090, 452, 180, 30)
        
        # Timeline buttons
        self.btn_tl_len_down = pygame.Rect(380, 504, 26, 20)
        self.btn_tl_len_up = pygame.Rect(410, 504, 26, 20)
        
        self.selected_attack_idx = -1
        self.dragging_arena = False
        self.clipboard = None
        self.carving_passage = False # When True, mouse drag carves/erases bone passage
        
        # Timeline drag state
        self.dragging_frame_end = False
        self.dragging_tl_attack = -1
        self.dragging_tl_edge = -1
        self.drag_tl_start_x = 0
        self.orig_tl_val = 0.0
        
        # Interactive Battle Box resize dragging state
        self.dragging_box_handle = None
        self.box_drag_orig_size = (420, 300)
        self.box_drag_start_pos = (0, 0)
        
        self.prop_buttons = []
        self.speed_preset_buttons = []
        self.timeline_attack_rects = []
        self.btn_frame_end_handle = pygame.Rect(0, 0, 0, 0)
        
    def get_default_heal_blockers(self):
        # 3 default heal blocker attacks, each with 3 frames
        hb1 = [
            [
                {"type": "bone", "x": 860, "y": 340, "width": 20, "height": 80, "speed": 220, "direction": 180, "start_time": 0.2, "duration": 2.5, "damage": 6},
                {"type": "bone", "x": 960, "y": 170, "width": 20, "height": 80, "speed": 220, "direction": 180, "start_time": 0.7, "duration": 2.5, "damage": 6},
                {"type": "bone", "x": 1060, "y": 340, "width": 20, "height": 80, "speed": 220, "direction": 180, "start_time": 1.2, "duration": 2.5, "damage": 6},
                {"type": "bone", "x": 1160, "y": 170, "width": 20, "height": 80, "speed": 220, "direction": 180, "start_time": 1.7, "duration": 2.5, "damage": 6},
            ],
            [
                {"type": "blue_bone", "x": 860, "y": 200, "width": 25, "height": 180, "speed": 240, "direction": 180, "start_time": 0.3, "duration": 2.5, "damage": 8},
                {"type": "orange_bone", "x": 980, "y": 200, "width": 25, "height": 180, "speed": 240, "direction": 180, "start_time": 1.1, "duration": 2.5, "damage": 8},
                {"type": "blue_bone", "x": 1100, "y": 200, "width": 25, "height": 180, "speed": 240, "direction": 180, "start_time": 1.9, "duration": 2.5, "damage": 8},
            ],
            [
                {"type": "bone", "x": 420, "y": 120, "width": 22, "height": 70, "speed": 260, "track_player": True, "start_time": 0.2, "duration": 2.5, "damage": 7},
                {"type": "bone", "x": 860, "y": 120, "width": 22, "height": 70, "speed": 260, "track_player": True, "start_time": 0.9, "duration": 2.5, "damage": 7},
                {"type": "bone", "x": 640, "y": 450, "width": 22, "height": 70, "speed": 260, "track_player": True, "start_time": 1.6, "duration": 2.5, "damage": 7},
            ]
        ]
        hb2 = [
            [
                {"type": "gaster_blaster", "x": 520, "y": 100, "head_width": 70, "head_height": 90, "track_player": True, "charge_time": 0.65, "blast_duration": 0.45, "start_time": 0.2, "duration": 1.8, "damage": 10},
                {"type": "gaster_blaster", "x": 760, "y": 100, "head_width": 70, "head_height": 90, "track_player": True, "charge_time": 0.65, "blast_duration": 0.45, "start_time": 0.9, "duration": 1.8, "damage": 10},
            ],
            [
                {"type": "gaster_blaster", "x": 400, "y": 285, "head_width": 80, "head_height": 90, "direction": 0, "charge_time": 0.7, "blast_duration": 0.5, "start_time": 0.2, "duration": 2.0, "damage": 10},
                {"type": "gaster_blaster", "x": 880, "y": 285, "head_width": 80, "head_height": 90, "direction": 180, "charge_time": 0.7, "blast_duration": 0.5, "start_time": 0.8, "duration": 2.0, "damage": 10},
            ],
            [
                {"type": "gaster_blaster", "x": 640, "y": 90, "head_width": 80, "head_height": 100, "track_player": True, "charge_time": 0.6, "blast_duration": 0.5, "start_time": 0.2, "duration": 2.0, "damage": 12},
                {"type": "bone", "x": 860, "y": 350, "width": 20, "height": 70, "speed": 200, "direction": 180, "start_time": 0.5, "duration": 2.2, "damage": 6},
                {"type": "bone", "x": 960, "y": 350, "width": 20, "height": 70, "speed": 200, "direction": 180, "start_time": 1.1, "duration": 2.2, "damage": 6},
            ]
        ]
        hb3 = [
            [
                {"type": "slam", "slam_dir": "DOWN", "speed": 1400, "damage": 1, "start_time": 0.1, "duration": 1.0},
                {"type": "bone", "x": 880, "y": 370, "width": 20, "height": 55, "speed": 220, "direction": 180, "start_time": 0.4, "duration": 2.2, "damage": 8},
                {"type": "bone", "x": 1020, "y": 370, "width": 20, "height": 55, "speed": 220, "direction": 180, "start_time": 1.1, "duration": 2.2, "damage": 8},
            ],
            [
                {"type": "platform", "x": 850, "y": 320, "width": 110, "height": 16, "speed": 160, "direction": 180, "start_time": 0.2, "duration": 3.0},
                {"type": "bone", "x": 860, "y": 180, "width": 20, "height": 90, "speed": 160, "direction": 180, "start_time": 0.4, "duration": 2.6, "damage": 8},
                {"type": "bone", "x": 980, "y": 180, "width": 20, "height": 90, "speed": 160, "direction": 180, "start_time": 1.1, "duration": 2.6, "damage": 8},
            ],
            [
                {"type": "gaster_blaster", "x": 640, "y": 100, "head_width": 75, "head_height": 90, "track_player": True, "charge_time": 0.7, "blast_duration": 0.5, "start_time": 0.2, "duration": 2.0, "damage": 10},
                {"type": "blue_bone", "x": 880, "y": 360, "width": 22, "height": 65, "speed": 200, "direction": 180, "start_time": 0.6, "duration": 2.2, "damage": 8},
            ]
        ]
        return [hb1, hb2, hb3]

    def ensure_frame_durations(self):
        if 'heal_blockers' not in self.fight_data or not isinstance(self.fight_data['heal_blockers'], list) or len(self.fight_data['heal_blockers']) != 3:
            self.fight_data['heal_blockers'] = self.get_default_heal_blockers()
        else:
            # ensure each has 3 frames
            for hbi in range(3):
                while len(self.fight_data['heal_blockers'][hbi]) < 3:
                    self.fight_data['heal_blockers'][hbi].append([])
                while len(self.fight_data['heal_blockers'][hbi]) > 3:
                    self.fight_data['heal_blockers'][hbi].pop()

        if 'frames' not in self.fight_data or not self.fight_data['frames']:
            self.fight_data['frames'] = [[]]
            
        num_frames = len(self.fight_data['frames'])
        
        if 'frame_durations' not in self.fight_data or not isinstance(self.fight_data['frame_durations'], list):
            self.fight_data['frame_durations'] = []
        while len(self.fight_data['frame_durations']) < num_frames:
            idx = len(self.fight_data['frame_durations'])
            atks = self.fight_data['frames'][idx]
            if atks:
                max_end = max((float(atk.get('start_time', 0.0)) + float(atk.get('duration', 3.0)) for atk in atks), default=3.0)
                self.fight_data['frame_durations'].append(round(max(max_end, 3.0), 1))
            else:
                self.fight_data['frame_durations'].append(3.0)
        while len(self.fight_data['frame_durations']) > num_frames:
            self.fight_data['frame_durations'].pop()

        if 'frame_box_sizes' not in self.fight_data or not isinstance(self.fight_data['frame_box_sizes'], list):
            self.fight_data['frame_box_sizes'] = []
        while len(self.fight_data['frame_box_sizes']) < num_frames:
            self.fight_data['frame_box_sizes'].append([420, 300])
        while len(self.fight_data['frame_box_sizes']) > num_frames:
            self.fight_data['frame_box_sizes'].pop()

        if 'frame_camera_rotations' not in self.fight_data or not isinstance(self.fight_data['frame_camera_rotations'], list):
            self.fight_data['frame_camera_rotations'] = []
        while len(self.fight_data['frame_camera_rotations']) < num_frames:
            self.fight_data['frame_camera_rotations'].append(0)
        while len(self.fight_data['frame_camera_rotations']) > num_frames:
            self.fight_data['frame_camera_rotations'].pop()
            
    def get_active_frames(self):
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
                self.fight_data['frame_durations'][frame_idx] = round(max(0.5, float(dur)), 1)

    def get_current_box_size(self):
        self.ensure_frame_durations()
        if self.current_frame < len(self.fight_data['frame_box_sizes']):
            s = self.fight_data['frame_box_sizes'][self.current_frame]
            if isinstance(s, (list, tuple)) and len(s) == 2:
                return int(s[0]), int(s[1])
        return 420, 300

    def set_current_box_size(self, w, h):
        self.ensure_frame_durations()
        w = max(100, min(800, int(w)))
        h = max(80, min(460, int(h)))
        if self.current_frame < len(self.fight_data['frame_box_sizes']):
            self.fight_data['frame_box_sizes'][self.current_frame] = [w, h]

    def get_current_camera_rotation(self):
        self.ensure_frame_durations()
        if self.current_frame < len(self.fight_data['frame_camera_rotations']):
            return int(self.fight_data['frame_camera_rotations'][self.current_frame])
        return 0

    def set_current_camera_rotation(self, ang):
        self.ensure_frame_durations()
        if self.current_frame < len(self.fight_data['frame_camera_rotations']):
            self.fight_data['frame_camera_rotations'][self.current_frame] = int(ang)
            
    def load_fight(self, path):
        try:
            with open(path, 'r') as f:
                self.fight_data = json.load(f)
            self.ensure_frame_durations()
            self.current_frame = 0
            self.selected_attack_idx = -1
        except Exception as e:
            print("Failed to load fight:", e)
            self.ensure_frame_durations()
            
    def save_fight(self, path):
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w') as f:
                json.dump(self.fight_data, f, indent=4)
        except Exception as e:
            print("Failed to save fight:", e)
            
    def add_attack(self, atk_type):
        new_atk = {
            "type": atk_type,
            "start_time": 0.0,
            "duration": 3.0
        }
        if atk_type in ["bone", "blue_bone", "orange_bone"]:
            new_atk.update({
                "x": 640,
                "y": 250,
                "width": 20,
                "height": 100,
                "speed": 150,
                "direction": 180,
                "spin_speed": 0,
                "damage": 5
            })
        elif atk_type == "gaster_blaster":
            new_atk.update({
                "x": 640,
                "y": 120,
                "head_width": 80,
                "head_height": 100,
                "direction": 270,
                "charge_time": 1.0,
                "blast_duration": 0.4,
                "spin_speed": 0,
                "damage": 10
            })
        elif atk_type == "platform":
            new_atk.update({
                "x": 640,
                "y": 320,
                "width": 100,
                "height": 16,
                "speed": 80,
                "direction": 180
            })
        elif atk_type == "gravity":
            new_atk.update({"gravity_dir": "UP"})
        elif atk_type == "slam":
            new_atk.update({
                "slam_dir": "DOWN",
                "speed": 1400,
                "damage": 1,
                "duration": 1.0
            })
        elif atk_type == "camera_rotation":
            new_atk.update({"angle": 90})
        elif atk_type == "bone_passage":
            num_cols = 36
            wall_h = 300
            half_h = wall_h // 2
            gap = 55
            cols = []
            for _ in range(num_cols):
                cols.append({
                    "top_len": max(0, half_h - gap // 2),
                    "bot_len": max(0, half_h - gap // 2)
                })
            new_atk.update({
                "x": 640,
                "y": 285,
                "speed": 160,
                "direction": 180,
                "duration": 4.0,
                "start_time": 0.0,
                "height": wall_h,
                "bone_width": 14,
                "bone_spacing": 16,
                "column_count": num_cols,
                "damage": 5,
                "columns": cols
            })
            
        active_frames = self.get_active_frames()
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
            self.selected_attack_idx = -1

    def get_editable_props(self, atk):
        t = atk.get('type')
        props = []
        if t in ['bone', 'blue_bone', 'orange_bone']:
            props = [
                ('track_player', 'Track Player', atk.get('track_player', False), 0, 0, 0, ''),
                ('speed', 'Speed', atk.get('speed', 150), 25, -1000, 1000, 'px/s'),
                ('direction', 'Direction', atk.get('direction', 180), 15, 0, 360, '°'),
                ('spin_speed', 'Spin Spd', atk.get('spin_speed', 0), 15, -720, 720, '°/s'),
                ('duration', 'Duration', atk.get('duration', 3.0), 0.5, 0.2, 30.0, 's'),
                ('start_time', 'Start Time', atk.get('start_time', 0.0), 0.25, 0.0, 30.0, 's'),
                ('width', 'Width', atk.get('width', 20), 5, 5, 200, 'px'),
                ('height', 'Height', atk.get('height', 100), 10, 10, 450, 'px'),
                ('damage', 'Damage', atk.get('damage', 5), 1, 1, 99, 'hp')
            ]
        elif t == 'platform':
            props = [
                ('speed', 'Speed', atk.get('speed', 80), 20, -1000, 1000, 'px/s'),
                ('direction', 'Direction', atk.get('direction', 180), 15, 0, 360, '°'),
                ('width', 'Width', atk.get('width', 100), 10, 20, 600, 'px'),
                ('height', 'Height', atk.get('height', 16), 2, 6, 60, 'px'),
                ('duration', 'Duration', atk.get('duration', 3.0), 0.5, 0.2, 30.0, 's'),
                ('start_time', 'Start Time', atk.get('start_time', 0.0), 0.25, 0.0, 30.0, 's')
            ]
        elif t == 'gaster_blaster':
            props = [
                ('track_player', 'Track Player', atk.get('track_player', False), 0, 0, 0, ''),
                ('spin_speed', 'Spin Spd', atk.get('spin_speed', 0), 15, -720, 720, '°/s'),
                ('direction', 'Direction', atk.get('direction', 270), 15, 0, 360, '°'),
                ('charge_time', 'Charge', atk.get('charge_time', 1.0), 0.1, 0.1, 10.0, 's'),
                ('blast_duration', 'Blast Time', atk.get('blast_duration', 0.4), 0.1, 0.1, 10.0, 's'),
                ('duration', 'Duration', atk.get('duration', 3.0), 0.5, 0.2, 30.0, 's'),
                ('start_time', 'Start Time', atk.get('start_time', 0.0), 0.25, 0.0, 30.0, 's'),
                ('head_width', 'Head Width', atk.get('head_width', 80), 10, 20, 200, 'px'),
                ('damage', 'Damage', atk.get('damage', 10), 1, 1, 99, 'hp')
            ]
        elif t == 'camera_rotation':
            props = [
                ('angle', 'Angle', atk.get('angle', 90), 90, -360, 360, '°'),
                ('duration', 'Duration', atk.get('duration', 3.0), 0.5, 0.2, 30.0, 's'),
                ('start_time', 'Start Time', atk.get('start_time', 0.0), 0.25, 0.0, 30.0, 's')
            ]
        elif t == 'gravity':
            props = [
                ('gravity_dir', 'Gravity Dir', atk.get('gravity_dir', 'UP'), 0, 0, 0, '')
            ]
        elif t == 'slam':
            props = [
                ('slam_dir', 'Slam Dir', atk.get('slam_dir', 'DOWN'), 0, 0, 0, ''),
                ('speed', 'Speed', atk.get('speed', 1400), 100, 200, 3000, 'px/s'),
                ('damage', 'Damage', atk.get('damage', 1), 1, 1, 99, 'hp'),
                ('duration', 'Duration', atk.get('duration', 1.0), 0.25, 0.2, 10.0, 's'),
                ('start_time', 'Start Time', atk.get('start_time', 0.0), 0.25, 0.0, 30.0, 's')
            ]
        elif t == 'bone_passage':
            props = [
                ('speed', 'Speed', atk.get('speed', 160), 20, -1000, 1000, 'px/s'),
                ('direction', 'Direction', atk.get('direction', 180), 15, 0, 360, '°'),
                ('duration', 'Duration', atk.get('duration', 4.0), 0.5, 0.2, 30.0, 's'),
                ('start_time', 'Start Time', atk.get('start_time', 0.0), 0.25, 0.0, 30.0, 's'),
                ('damage', 'Damage', atk.get('damage', 5), 1, 1, 99, 'hp'),
                ('height', 'Wall Height', atk.get('height', 300), 20, 100, 450, 'px'),
                ('column_count', 'Bones Count', atk.get('column_count', 36), 4, 10, 80, ''),
                ('bone_spacing', 'Bone Spacing', atk.get('bone_spacing', 16), 2, 8, 40, 'px')
            ]
        return props

    def carve_bone_passage(self, atk, mouse_pos):
        """
        Carves/erases safe passage in bone formation at mouse cursor position.
        Partial bone erasing removes safe height around cursor while leaving remaining bones intact.
        Holding Shift restores the bones.
        """
        num_cols = int(atk.get('column_count', 36))
        spacing = int(atk.get('bone_spacing', 16))
        wall_h = int(atk.get('height', 300))
        cx = int(atk.get('x', 640))
        cy = int(atk.get('y', 285))
        
        start_x = cx - (num_cols * spacing) // 2
        top_y = cy - wall_h // 2
        bot_y = cy + wall_h // 2
        
        cols = atk.get('columns', [])
        while len(cols) < num_cols:
            cols.append({"top_len": wall_h // 2 - 25, "bot_len": wall_h // 2 - 25})
            
        mx, my = mouse_pos
        brush_r = 22 # radius of carving brush
        
        mods = pygame.key.get_mods()
        is_restore = bool(mods & pygame.KMOD_SHIFT)
        
        for i in range(num_cols):
            bx = start_x + i * spacing
            dist_x = abs(mx - bx)
            if dist_x <= brush_r:
                # Vertical carve amount based on circular brush shape
                dy_slice = math.sqrt(max(0, brush_r * brush_r - dist_x * dist_x))
                carve_top = my - dy_slice
                carve_bot = my + dy_slice
                
                col = cols[i]
                cur_top = col.get('top_len', 0)
                cur_bot = col.get('bot_len', 0)
                
                if is_restore:
                    # Restore bones toward cursor
                    fill_top = max(0, min(wall_h, int(my - top_y)))
                    fill_bot = max(0, min(wall_h, int(bot_y - my)))
                    col['top_len'] = max(cur_top, fill_top)
                    col['bot_len'] = max(cur_bot, fill_bot)
                else:
                    # Carve out safe opening: shrink top bone if it reaches down into carved area
                    if carve_top <= top_y + cur_top:
                        new_top = max(0, int(carve_top - top_y))
                        col['top_len'] = min(cur_top, new_top)
                        
                    # Shrink bottom bone if it reaches up into carved area
                    if carve_bot >= bot_y - cur_bot:
                        new_bot = max(0, int(bot_y - carve_bot))
                        col['bot_len'] = min(cur_bot, new_bot)
                        
        atk['columns'] = cols

    def adjust_property(self, atk, key, delta, min_v, max_v):
        if key == 'track_player':
            atk['track_player'] = not bool(atk.get('track_player', False))
            return

        if key in ['gravity_dir', 'slam_dir']:
            dirs = ["DOWN", "LEFT", "UP", "RIGHT"]
            cur = atk.get(key, "DOWN")
            idx = dirs.index(cur) if cur in dirs else 0
            atk[key] = dirs[(idx + 1) % len(dirs)]
            return

        if key not in atk:
            atk[key] = 0
            
        cur = atk[key]
        if isinstance(cur, float):
            new_v = round(cur + delta, 2)
            if key == 'direction':
                new_v = new_v % 360
            else:
                new_v = max(min_v, min(max_v, new_v))
            atk[key] = new_v
        elif isinstance(cur, int):
            new_v = int(cur + delta)
            if key == 'direction':
                new_v = new_v % 360
            else:
                new_v = max(int(min_v), min(int(max_v), new_v))
            atk[key] = new_v
            if key == 'column_count' and 'columns' in atk:
                # Resize columns list smoothly
                target_count = atk['column_count']
                cur_cols = atk['columns']
                wall_h = atk.get('height', 300)
                half_h = wall_h // 2
                while len(cur_cols) < target_count:
                    cur_cols.append({"top_len": max(0, half_h - 25), "bot_len": max(0, half_h - 25)})
                while len(cur_cols) > target_count:
                    cur_cols.pop()

    def get_attack_rect(self, atk):
        t = atk.get('type')
        if t in ['bone', 'blue_bone', 'orange_bone']:
            w = int(atk.get('width', 20))
            h = int(atk.get('height', 100))
            cx = int(atk.get('x', 0) + w // 2)
            cy = int(atk.get('y', 0) + h // 2)
            max_dim = max(w, h)
            return pygame.Rect(cx - max_dim // 2, cy - max_dim // 2, max_dim, max_dim)
        elif t == 'platform':
            w = int(atk.get('width', 100))
            h = int(atk.get('height', 16))
            cx = int(atk.get('x', 640))
            cy = int(atk.get('y', 350))
            return pygame.Rect(cx - w // 2, cy - h // 2, w, h)
        elif t == 'gaster_blaster':
            w = int(atk.get('head_width', 80))
            h = int(atk.get('head_height', 100))
            return pygame.Rect(int(atk.get('x', 0)) - w // 2, int(atk.get('y', 0)) - h // 2, w, h)
        elif t in ['gravity', 'remove_gravity', 'slam']:
            return pygame.Rect(570, 155, 140, 60)
        elif t == 'camera_rotation':
            return pygame.Rect(570, 120, 140, 36)
        elif t == 'bone_passage':
            num_cols = int(atk.get('column_count', 36))
            spacing = int(atk.get('bone_spacing', 16))
            wall_w = num_cols * spacing
            wall_h = int(atk.get('height', 300))
            cx = int(atk.get('x', 640))
            cy = int(atk.get('y', 285))
            return pygame.Rect(cx - wall_w // 2, cy - wall_h // 2, wall_w, wall_h)
        return pygame.Rect(0, 0, 0, 0)

    def draw_editor_attack(self, atk, selected):
        t = atk.get('type')
        if t in ['bone', 'blue_bone', 'orange_bone']:
            color = (255, 255, 255)
            if t == 'blue_bone': color = (0, 162, 232)
            elif t == 'orange_bone': color = (255, 127, 39)
            
            w = int(atk.get('width', 20))
            h = int(atk.get('height', 100))
            cx = int(atk.get('x', 0) + w // 2)
            cy = int(atk.get('y', 0) + h // 2)
            
            direction = float(atk.get('direction', 180))
            spin_speed = float(atk.get('spin_speed', 0))
            spd = float(atk.get('speed', 150))
            
            # Draw rotated bone
            bone_surf = create_bone_surface(w, h, color)
            rot_surf = pygame.transform.rotate(bone_surf, direction - 90)
            rot_rect = rot_surf.get_rect(center=(cx, cy))
            self.screen.blit(rot_surf, rot_rect.topleft)
            
            # Draw travel direction indicator line (green) with speed label
            rad = math.radians(direction)
            line_len = min(60, max(25, int(abs(spd) * 0.25)))
            end_x = cx + math.cos(rad) * line_len
            end_y = cy - math.sin(rad) * line_len
            pygame.draw.line(self.screen, (0, 255, 0), (cx, cy), (end_x, end_y), 2)
            pygame.draw.circle(self.screen, (0, 255, 0), (int(end_x), int(end_y)), 3)
            
            spd_lbl = self.small_font.render(f"{spd:.0f}px/s", True, (0, 255, 120))
            self.screen.blit(spd_lbl, (cx - spd_lbl.get_width() // 2, cy + h // 2 + 3))
            
            # Spin speed indicator
            if spin_speed != 0:
                arc_r = max(w, h) // 2 + 10
                arc_box = pygame.Rect(cx - arc_r, cy - arc_r, arc_r * 2, arc_r * 2)
                pygame.draw.arc(self.screen, (255, 215, 0), arc_box, 0.2, math.pi * 1.5, 2)
                spin_lbl = self.small_font.render(f"⟳ {spin_speed:+}°/s", True, (255, 215, 0))
                self.screen.blit(spin_lbl, (cx - spin_lbl.get_width() // 2, cy - arc_r - 15))
                
            if selected:
                pygame.draw.rect(self.screen, (255, 50, 50), rot_rect.inflate(8, 8), 2)
                pygame.draw.circle(self.screen, (255, 255, 0), (cx, cy), 3)

            if atk.get('track_player', False):
                t_lbl = self.small_font.render("[AIM]", True, (255, 70, 70))
                self.screen.blit(t_lbl, (cx - t_lbl.get_width() // 2, cy - max(w, h) // 2 - 14))

        elif t == 'platform':
            w = int(atk.get('width', 100))
            h = int(atk.get('height', 16))
            cx = int(atk.get('x', 640))
            cy = int(atk.get('y', 350))
            rect = pygame.Rect(cx - w // 2, cy - h // 2, w, h)
            
            # Base Undertale green platform body
            pygame.draw.rect(self.screen, (0, 180, 40), rect, border_radius=3)
            pygame.draw.line(self.screen, (100, 255, 120), (rect.left + 2, rect.top + 2), (rect.right - 2, rect.top + 2), 2)
            pygame.draw.rect(self.screen, (0, 230, 60), rect, width=2, border_radius=3)
            if w >= 20:
                for nx in range(rect.left + 15, rect.right - 10, 20):
                    pygame.draw.line(self.screen, (0, 120, 20), (nx, rect.top + 4), (nx, rect.bottom - 4), 2)
                    
            # Speed / Direction indicator
            spd = float(atk.get('speed', 80))
            if spd != 0:
                dir_deg = float(atk.get('direction', 180))
                rad = math.radians(dir_deg)
                end_x = cx + math.cos(rad) * 35
                end_y = cy - math.sin(rad) * 35
                pygame.draw.line(self.screen, (0, 255, 100), (cx, cy), (end_x, end_y), 2)
                pygame.draw.circle(self.screen, (0, 255, 100), (int(end_x), int(end_y)), 3)
                lbl = self.small_font.render(f"{spd:.0f}px/s", True, (0, 255, 100))
                self.screen.blit(lbl, (cx - lbl.get_width() // 2, cy + h // 2 + 3))
                
            if selected:
                pygame.draw.rect(self.screen, (255, 230, 0), rect.inflate(6, 6), 2, border_radius=4)

        elif t == 'gaster_blaster':
            w = int(atk.get('head_width', 80))
            h = int(atk.get('head_height', 100))
            x = int(atk.get('x', 0))
            y = int(atk.get('y', 0))
            direction = float(atk.get('direction', 270))
            spin_speed = float(atk.get('spin_speed', 0))
            
            custom_surf = None
            try:
                from assets.sprite_manager import SpriteManager
                mgr = SpriteManager.get_instance()
                custom_surf = mgr.get_sprite("gaster_blaster_charge")
                if custom_surf is None:
                    custom_surf = mgr.get_sprite("gaster_blaster_attack")
            except Exception:
                pass

            if custom_surf is not None:
                head_surf = pygame.transform.scale(custom_surf, (w, h))
            else:
                raw_surf = build_surface(BLASTER_PIXELS, 1, color1=(0,0,0), color2=(255,255,255))
                head_surf = pygame.transform.scale(raw_surf, (w, h))
                
            # Beam preview drawn under the head sprite
            rad = math.radians(direction)
            end_x = x + math.cos(rad) * 600
            end_y = y - math.sin(rad) * 600
            pygame.draw.line(self.screen, (255, 80, 80), (x, y), (end_x, end_y), 2)

            rot_head = pygame.transform.rotate(head_surf, direction - 270)
            head_rect = rot_head.get_rect(center=(x, y))
            self.screen.blit(rot_head, head_rect.topleft)
            
            if spin_speed != 0:
                arc_box = pygame.Rect(x - 45, y - 45, 90, 90)
                pygame.draw.arc(self.screen, (255, 215, 0), arc_box, 0.2, math.pi * 1.5, 2)
                spin_lbl = self.small_font.render(f"⟳ {spin_speed:+}°/s", True, (255, 215, 0))
                self.screen.blit(spin_lbl, (x - spin_lbl.get_width() // 2, y - 58))
                
            if selected:
                pygame.draw.rect(self.screen, (255, 50, 50), head_rect.inflate(8, 8), 2)

            if atk.get('track_player', False):
                t_lbl = self.small_font.render("[AIM]", True, (255, 70, 70))
                self.screen.blit(t_lbl, (x - t_lbl.get_width() // 2, y - h // 2 - 16))

        elif t == 'camera_rotation':
            ang = atk.get('angle', 90)
            cx, cy = 640, 138
            lbl = self.font.render(f"CAMERA ROTATION: {ang}°", True, (255, 210, 50))
            box = pygame.Rect(cx - lbl.get_width()//2 - 12, cy - 14, lbl.get_width() + 24, 28)
            pygame.draw.rect(self.screen, (50, 40, 20), box, border_radius=4)
            pygame.draw.rect(self.screen, (255, 210, 50), box, width=2, border_radius=4)
            self.screen.blit(lbl, (cx - lbl.get_width() // 2, cy - lbl.get_height() // 2))
            if selected:
                pygame.draw.rect(self.screen, (255, 255, 255), box.inflate(6, 6), 2, border_radius=6)

        elif t == 'gravity':
            gdir = atk.get('gravity_dir', 'UP')
            box = pygame.Rect(590, 160, 100, 50)
            if selected:
                pygame.draw.rect(self.screen, (0, 162, 232), box, 2)
            lbl = self.font.render(f"GRAV: {gdir}", True, (0, 162, 232))
            self.screen.blit(lbl, (640 - lbl.get_width() // 2, 175))
            
        elif t == 'remove_gravity':
            lbl = self.font.render("RED SOUL (NORMAL)", True, (255, 80, 80))
            self.screen.blit(lbl, (640 - lbl.get_width() // 2, 175))

        elif t == 'slam':
            sdir = atk.get('slam_dir', 'DOWN')
            spd = float(atk.get('speed', 1400))
            arrows = {"DOWN": "⬇", "UP": "⬆", "LEFT": "⬅", "RIGHT": "➡"}
            arrow = arrows.get(sdir, "⬇")
            box = pygame.Rect(565, 150, 150, 56)
            pygame.draw.rect(self.screen, (10, 30, 60), box, border_radius=6)
            border_col = (0, 220, 255) if selected else (0, 140, 210)
            pygame.draw.rect(self.screen, border_col, box, width=2, border_radius=6)
            lbl = self.font.render(f"SLAM {arrow} {sdir}", True, (0, 220, 255))
            self.screen.blit(lbl, (640 - lbl.get_width() // 2, 158))
            sub = self.small_font.render(f"{spd:.0f}px/s | dmg: {atk.get('damage', 1)}", True, (160, 215, 255))
            self.screen.blit(sub, (640 - sub.get_width() // 2, 183))
            if selected:
                pygame.draw.rect(self.screen, (255, 255, 255), box.inflate(6, 6), 1, border_radius=8)

        elif t == 'bone_passage':
            num_cols = int(atk.get('column_count', 36))
            spacing = int(atk.get('bone_spacing', 16))
            bw = int(atk.get('bone_width', 14))
            wall_h = int(atk.get('height', 300))
            cx = int(atk.get('x', 640))
            cy = int(atk.get('y', 285))
            spd = float(atk.get('speed', 160))
            direction = float(atk.get('direction', 180))
            
            start_x = cx - (num_cols * spacing) // 2
            top_y = cy - wall_h // 2
            bot_y = cy + wall_h // 2
            
            cols = atk.get('columns', [])
            # Draw individual top and bottom bones
            for i in range(num_cols):
                bx = start_x + i * spacing
                col = cols[i] if i < len(cols) else {"top_len": wall_h // 2 - 25, "bot_len": wall_h // 2 - 25}
                top_len = int(col.get('top_len', 0))
                bot_len = int(col.get('bot_len', 0))
                
                if top_len > 4:
                    t_surf = create_bone_surface(bw, top_len, (255, 255, 255))
                    self.screen.blit(t_surf, (bx - bw // 2, top_y))
                if bot_len > 4:
                    b_surf = create_bone_surface(bw, bot_len, (255, 255, 255))
                    self.screen.blit(b_surf, (bx - bw // 2, bot_y - bot_len))
                    
            # Direction & Speed vector line
            rad = math.radians(direction)
            line_len = min(70, max(30, int(abs(spd) * 0.3)))
            end_x = cx + math.cos(rad) * line_len
            end_y = cy - math.sin(rad) * line_len
            pygame.draw.line(self.screen, (0, 255, 120), (cx, cy), (end_x, end_y), 3)
            pygame.draw.circle(self.screen, (0, 255, 120), (int(end_x), int(end_y)), 4)
            
            # Selection outline & Carve hint
            wall_w = num_cols * spacing
            wall_rect = pygame.Rect(cx - wall_w // 2, top_y, wall_w, wall_h)
            if selected:
                pygame.draw.rect(self.screen, (255, 220, 50), wall_rect.inflate(10, 10), 2, border_radius=4)
                hint = self.small_font.render("[Hold Left-Click & Drag to CARVE Safe Passage | Shift+Drag to Restore]", True, (255, 240, 100))
                self.screen.blit(hint, (cx - hint.get_width() // 2, top_y - 20))
                
                # Show carve brush circle under mouse cursor if hovering over arena
                m_pos = pygame.mouse.get_pos()
                if wall_rect.inflate(20, 20).collidepoint(m_pos):
                    pygame.draw.circle(self.screen, (0, 255, 255), m_pos, 22, 1)

    def draw_ui(self):
        self.screen.fill((25, 25, 30))
        
        # Panels background
        pygame.draw.rect(self.screen, (35, 35, 42), self.ui_rects["toolbox"])
        pygame.draw.rect(self.screen, (35, 35, 42), self.ui_rects["properties"])
        pygame.draw.rect(self.screen, (28, 28, 34), self.ui_rects["timeline"])
        pygame.draw.rect(self.screen, (0, 0, 0), self.ui_rects["arena"])
        
        # Current Frame Battle Box in arena - centered at (640, 285) to EXACTLY match the Battle Engine!
        box_w, box_h = self.get_current_box_size()
        battle_box = pygame.Rect(0, 0, box_w, box_h)
        battle_box.center = (self.ui_rects["arena"].centerx, 285)
        pygame.draw.rect(self.screen, (255, 255, 255), battle_box, 2)
        
        # Interactive Resize Handles on Box
        handle_col = (120, 200, 255)
        # Right Handle
        self.handle_right = pygame.Rect(battle_box.right - 5, battle_box.centery - 15, 10, 30)
        # Bottom Handle
        self.handle_bottom = pygame.Rect(battle_box.centerx - 15, battle_box.bottom - 5, 30, 10)
        # Corner BR Handle
        self.handle_br = pygame.Rect(battle_box.right - 6, battle_box.bottom - 6, 12, 12)
        
        pygame.draw.rect(self.screen, handle_col, self.handle_right, border_radius=2)
        pygame.draw.rect(self.screen, handle_col, self.handle_bottom, border_radius=2)
        pygame.draw.rect(self.screen, (255, 255, 100), self.handle_br, border_radius=2)

        # Camera Rotation badge in arena
        cur_cam_rot = self.get_current_camera_rotation()
        if cur_cam_rot != 0:
            cam_badge = self.small_font.render(f"🎥 CAMERA ROTATION: {cur_cam_rot}°", True, (255, 220, 50))
            self.screen.blit(cam_badge, (self.ui_rects["arena"].left + 15, 12))
            
        # Draw current frame attacks in arena
        active_frames = self.get_active_frames()
        current_attacks = active_frames[self.current_frame] if self.current_frame < len(active_frames) else []
        for i, atk in enumerate(current_attacks):
            self.draw_editor_attack(atk, i == self.selected_attack_idx)
            
        # Top Tool Buttons
        pygame.draw.rect(self.screen, (160, 40, 40), self.btn_test, border_radius=4)
        t_lbl = self.font.render("TEST BATTLE", True, (255, 255, 255))
        self.screen.blit(t_lbl, (self.btn_test.centerx - t_lbl.get_width()//2, self.btn_test.centery - t_lbl.get_height()//2))
        
        # Preview Button
        pygame.draw.rect(self.screen, (150, 110, 30), self.btn_preview, border_radius=4)
        total_f = len(active_frames)
        start_f_idx = min(self.preview_start_frame, max(0, total_f - 1))
        p_text = f"PREVIEW (F{start_f_idx + 1})" if start_f_idx > 0 else "PREVIEW (NO DMG)"
        p_lbl = self.small_font.render(p_text, True, (255, 255, 255))
        self.screen.blit(p_lbl, (self.btn_preview.centerx - p_lbl.get_width()//2, self.btn_preview.centery - p_lbl.get_height()//2))
        
        # Settings Gear Button on top-right corner of Preview
        gear_bg = (180, 135, 40) if self.preview_settings_open else (120, 90, 25)
        pygame.draw.rect(self.screen, gear_bg, self.btn_preview_settings, border_radius=4)
        pygame.draw.rect(self.screen, (255, 220, 100) if self.preview_settings_open else (170, 140, 50), self.btn_preview_settings, width=1, border_radius=4)
        gear_lbl = self.font.render("⚙", True, (255, 255, 255))
        self.screen.blit(gear_lbl, (self.btn_preview_settings.centerx - gear_lbl.get_width()//2, self.btn_preview_settings.centery - gear_lbl.get_height()//2))
        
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
            self.screen.blit(hb_label, (self.ui_rects["toolbox"].centerx - hb_label.get_width()//2, 180))
        
        # Add Attack buttons
        for btn in self.add_btns:
            pygame.draw.rect(self.screen, (55, 55, 75), btn["rect"], border_radius=3)
            b_txt = self.small_font.render(btn["label"], True, (235, 235, 250))
            self.screen.blit(b_txt, (btn["rect"].centerx - b_txt.get_width()//2, btn["rect"].centery - b_txt.get_height()//2))

        # Camera Rotation Controls in Toolbox
        cam_lbl = self.small_font.render("FRAME CAM ROTATION:", True, (200, 200, 220))
        self.screen.blit(cam_lbl, (10, 292))
        for cbtn in self.cam_buttons:
            is_active = (cur_cam_rot == cbtn["angle"])
            bg = (0, 150, 180) if is_active else (50, 50, 65)
            pygame.draw.rect(self.screen, bg, cbtn["rect"], border_radius=3)
            if is_active:
                pygame.draw.rect(self.screen, (255, 255, 255), cbtn["rect"], width=1, border_radius=3)
            clbl = self.small_font.render(cbtn["label"], True, (255, 255, 255))
            self.screen.blit(clbl, (cbtn["rect"].centerx - clbl.get_width()//2, cbtn["rect"].centery - clbl.get_height()//2))

        # Battle Box Size Controls in Toolbox
        box_hdr = self.small_font.render(f"BOX SIZE: {box_w}x{box_h}px", True, (220, 220, 140))
        self.screen.blit(box_hdr, (10, 338))
        
        pygame.draw.rect(self.screen, (60, 60, 75), self.btn_box_w_down, border_radius=3)
        self.screen.blit(self.small_font.render("W-", True, (255, 255, 255)), (self.btn_box_w_down.x + 12, self.btn_box_w_down.y + 3))
        pygame.draw.rect(self.screen, (60, 60, 75), self.btn_box_w_up, border_radius=3)
        self.screen.blit(self.small_font.render("W+", True, (255, 255, 255)), (self.btn_box_w_up.x + 11, self.btn_box_w_up.y + 3))
        
        pygame.draw.rect(self.screen, (60, 60, 75), self.btn_box_h_down, border_radius=3)
        self.screen.blit(self.small_font.render("H-", True, (255, 255, 255)), (self.btn_box_h_down.x + 12, self.btn_box_h_down.y + 3))
        pygame.draw.rect(self.screen, (60, 60, 75), self.btn_box_h_up, border_radius=3)
        self.screen.blit(self.small_font.render("H+", True, (255, 255, 255)), (self.btn_box_h_up.x + 11, self.btn_box_h_up.y + 3))
        
        for pbtn in self.box_preset_btns:
            is_cur = (box_w == pbtn["w"] and box_h == pbtn["h"])
            p_bg = (80, 110, 60) if is_cur else (45, 50, 60)
            pygame.draw.rect(self.screen, p_bg, pbtn["rect"], border_radius=3)
            ptxt = self.small_font.render(pbtn["label"], True, (255, 255, 255))
            self.screen.blit(ptxt, (pbtn["rect"].centerx - ptxt.get_width()//2, pbtn["rect"].centery - ptxt.get_height()//2))

        # ================= TIMELINE =================
        pygame.draw.rect(self.screen, (30, 30, 38), self.ui_rects["timeline"])
        pygame.draw.line(self.screen, (65, 65, 80), (0, 500), (1280, 500), 2)
        
        tl_title = self.font.render(f"TIMELINE — Frame {self.current_frame + 1}  [Length: {cur_frame_dur:.1f}s]", True, (255, 255, 255))
        self.screen.blit(tl_title, (15, 506))
        
        pygame.draw.rect(self.screen, (65, 50, 80), self.btn_tl_len_down, border_radius=3)
        self.screen.blit(self.font.render("-", True, (255, 255, 255)), (self.btn_tl_len_down.x + 9, self.btn_tl_len_down.y + 1))
        pygame.draw.rect(self.screen, (65, 50, 80), self.btn_tl_len_up, border_radius=3)
        self.screen.blit(self.font.render("+", True, (255, 255, 255)), (self.btn_tl_len_up.x + 8, self.btn_tl_len_up.y + 1))
        
        tl_hint = self.small_font.render("Drag red END marker to resize frame | Drag blocks in timeline to move/resize attacks", True, (160, 160, 175))
        self.screen.blit(tl_hint, (455, 508))
        
        # Time ruler
        ruler_y = 530
        pygame.draw.line(self.screen, (60, 60, 75), (0, ruler_y + 15), (1280, ruler_y + 15), 1)
        for sec in range(0, 26):
            tx = int(sec * 50)
            if tx > 1280: break
            pygame.draw.line(self.screen, (85, 85, 105), (tx, ruler_y + 7), (tx, ruler_y + 15), 1)
            pygame.draw.line(self.screen, (38, 38, 48), (tx, ruler_y + 16), (tx, 718), 1)
            self.screen.blit(self.small_font.render(f"{sec}s", True, (130, 130, 145)), (tx + 3, ruler_y - 2))
            htx = tx + 25
            if htx <= 1280:
                pygame.draw.line(self.screen, (55, 55, 70), (htx, ruler_y + 10), (htx, ruler_y + 15), 1)
                
        # Timeline attack tracks
        self.timeline_attack_rects = []
        track_y = 552
        for i, atk in enumerate(current_attacks):
            start_x = int(float(atk.get('start_time', 0.0)) * 50)
            dur_w = max(24, int(float(atk.get('duration', 3.0)) * 50))
            blk_y = track_y + i * 26
            if blk_y > 690: break
            
            blk_rect = pygame.Rect(start_x, blk_y, dur_w, 22)
            self.timeline_attack_rects.append((blk_rect, i))
            
            bcolor = (220, 220, 220)
            if atk['type'] == 'blue_bone': bcolor = (0, 162, 232)
            elif atk['type'] == 'orange_bone': bcolor = (255, 127, 39)
            elif atk['type'] == 'platform': bcolor = (0, 200, 60)
            elif atk['type'] == 'camera_rotation': bcolor = (255, 210, 50)
            elif atk['type'] == 'gaster_blaster': bcolor = (175, 175, 220)
            elif atk['type'] in ['gravity', 'remove_gravity']: bcolor = (140, 110, 190)
            elif atk['type'] == 'slam': bcolor = (0, 180, 240)
            elif atk['type'] == 'bone_passage': bcolor = (240, 200, 90)
            
            pygame.draw.rect(self.screen, bcolor, blk_rect, border_radius=3)
            if i == self.selected_attack_idx:
                pygame.draw.rect(self.screen, (255, 230, 0), blk_rect, 2, border_radius=3)
                pygame.draw.rect(self.screen, (255, 255, 255), (blk_rect.right - 5, blk_rect.y, 5, blk_rect.height), border_radius=2)
            else:
                pygame.draw.rect(self.screen, (30, 30, 40), blk_rect, 1, border_radius=3)
                
            spin_info = f" ⟳{atk['spin_speed']}°/s" if atk.get('spin_speed', 0) != 0 else ""
            spd_info = f" {atk['speed']}px/s" if 'speed' in atk else ""
            txt_surf = self.small_font.render(f"{atk['type']} ({float(atk.get('duration', 3.0)):.1f}s){spd_info}{spin_info}", True, (15, 15, 15))
            self.screen.blit(txt_surf, (blk_rect.x + 5, blk_rect.y + 3))
            
        # Draw Frame End Marker
        end_x = int(cur_frame_dur * 50)
        end_color = (255, 60, 60)
        pygame.draw.line(self.screen, end_color, (end_x, ruler_y), (end_x, 718), 3)
        
        self.btn_frame_end_handle = pygame.Rect(end_x - 38, ruler_y - 2, 76, 18)
        pygame.draw.rect(self.screen, end_color, self.btn_frame_end_handle, border_radius=4)
        end_tag = self.small_font.render(f"END: {cur_frame_dur:.1f}s", True, (255, 255, 255))
        self.screen.blit(end_tag, (self.btn_frame_end_handle.centerx - end_tag.get_width()//2, self.btn_frame_end_handle.centery - end_tag.get_height()//2))

        # ================= PROPERTIES PANEL =================
        self.prop_buttons = []
        self.speed_preset_buttons = []
        px = self.ui_rects["properties"].x
        if self.selected_attack_idx != -1 and self.selected_attack_idx < len(current_attacks):
            atk = current_attacks[self.selected_attack_idx]
            y = 10
            self.screen.blit(self.font.render("ATTACK PROPERTIES", True, (255, 255, 255)), (px + 10, y))
            y += 22
            self.screen.blit(self.small_font.render(f"Type: {atk['type']}", True, (200, 225, 255)), (px + 10, y))
            y += 16
            self.screen.blit(self.small_font.render("Wheel: Dir | Ctrl+Wheel: Speed", True, (160, 160, 175)), (px + 10, y))
            y += 20
            
            props = self.get_editable_props(atk)
            mouse_pos = pygame.mouse.get_pos()
            
            for key, label, val, step, min_v, max_v, unit in props:
                row_rect = pygame.Rect(px + 6, y - 2, 188, 22)
                if row_rect.collidepoint(mouse_pos):
                    pygame.draw.rect(self.screen, (50, 50, 62), row_rect, border_radius=3)
                    
                val_txt = f"{val:.1f}{unit}" if isinstance(val, float) else f"{val}{unit}"
                lbl = self.small_font.render(f"{label}: {val_txt}", True, (230, 230, 240))
                self.screen.blit(lbl, (px + 10, y + 2))
                
                if key in ['gravity_dir', 'slam_dir', 'track_player']:
                    btn_t = pygame.Rect(px + 124, y, 66, 18)
                    t_color = (40, 140, 80) if (key == 'track_player' and val) else (70, 70, 95)
                    pygame.draw.rect(self.screen, t_color, btn_t, border_radius=3)
                    t_text = "ON" if (key == 'track_player' and val) else ("OFF" if key == 'track_player' else "TOGGLE")
                    t_surf = self.small_font.render(t_text, True, (255, 255, 255))
                    self.screen.blit(t_surf, (btn_t.centerx - t_surf.get_width()//2, btn_t.y + 2))
                    self.prop_buttons.append({"rect": btn_t, "key": key, "delta": 1, "min": 0, "max": 0, "row_rect": row_rect})
                elif key == 'speed':
                    # Speed buttons: -50, -10, +10, +50
                    btn_m50 = pygame.Rect(px + 98, y, 22, 18)
                    btn_m10 = pygame.Rect(px + 122, y, 22, 18)
                    btn_p10 = pygame.Rect(px + 146, y, 22, 18)
                    btn_p50 = pygame.Rect(px + 170, y, 22, 18)
                    
                    pygame.draw.rect(self.screen, (60, 60, 80), btn_m50, border_radius=2)
                    pygame.draw.rect(self.screen, (65, 65, 80), btn_m10, border_radius=2)
                    pygame.draw.rect(self.screen, (65, 65, 80), btn_p10, border_radius=2)
                    pygame.draw.rect(self.screen, (60, 60, 80), btn_p50, border_radius=2)
                    
                    self.screen.blit(self.small_font.render("-50", True, (255, 255, 255)), (btn_m50.x + 1, btn_m50.y + 2))
                    self.screen.blit(self.small_font.render("-10", True, (255, 255, 255)), (btn_m10.x + 1, btn_m10.y + 2))
                    self.screen.blit(self.small_font.render("+10", True, (255, 255, 255)), (btn_p10.x + 1, btn_p10.y + 2))
                    self.screen.blit(self.small_font.render("+50", True, (255, 255, 255)), (btn_p50.x + 1, btn_p50.y + 2))
                    
                    self.prop_buttons.append({"rect": btn_m50, "key": key, "delta": -50, "min": min_v, "max": max_v, "row_rect": row_rect})
                    self.prop_buttons.append({"rect": btn_m10, "key": key, "delta": -10, "min": min_v, "max": max_v, "row_rect": row_rect})
                    self.prop_buttons.append({"rect": btn_p10, "key": key, "delta": 10, "min": min_v, "max": max_v, "row_rect": row_rect})
                    self.prop_buttons.append({"rect": btn_p50, "key": key, "delta": 50, "min": min_v, "max": max_v, "row_rect": row_rect})
                    
                    # Quick Speed presets underneath speed row
                    y += 22
                    presets = [0, 75, 150, 250, 400]
                    labels = ["0", "75", "150", "250", "400"]
                    for pi, (pval, plbl) in enumerate(zip(presets, labels)):
                        p_rect = pygame.Rect(px + 10 + pi * 36, y, 32, 18)
                        is_active = (abs(val - pval) < 1)
                        p_col = (0, 160, 100) if is_active else (45, 50, 60)
                        pygame.draw.rect(self.screen, p_col, p_rect, border_radius=2)
                        p_txt = self.small_font.render(plbl, True, (255, 255, 255))
                        self.screen.blit(p_txt, (p_rect.centerx - p_txt.get_width()//2, p_rect.centery - p_txt.get_height()//2))
                        self.speed_preset_buttons.append({"rect": p_rect, "val": pval})
                else:
                    btn_m = pygame.Rect(px + 144, y, 22, 18)
                    btn_p = pygame.Rect(px + 170, y, 18, 18)
                    pygame.draw.rect(self.screen, (65, 65, 80), btn_m, border_radius=2)
                    pygame.draw.rect(self.screen, (65, 65, 80), btn_p, border_radius=2)
                    self.screen.blit(self.font.render("-", True, (255, 255, 255)), (btn_m.x + 7, btn_m.y - 2))
                    self.screen.blit(self.font.render("+", True, (255, 255, 255)), (btn_p.x + 5, btn_p.y - 2))
                    
                    self.prop_buttons.append({"rect": btn_m, "key": key, "delta": -step, "min": min_v, "max": max_v, "row_rect": row_rect})
                    self.prop_buttons.append({"rect": btn_p, "key": key, "delta": step, "min": min_v, "max": max_v, "row_rect": row_rect})
                    
                y += 24
                
            # Copy, Paste, Delete
            pygame.draw.rect(self.screen, (60, 90, 150), self.btn_copy, border_radius=4)
            c_txt = self.font.render("COPY", True, (255, 255, 255))
            self.screen.blit(c_txt, (self.btn_copy.centerx - c_txt.get_width()//2, self.btn_copy.centery - c_txt.get_height()//2))
            
            pygame.draw.rect(self.screen, (50, 140, 90), self.btn_paste, border_radius=4)
            p_txt = self.font.render("PASTE", True, (255, 255, 255))
            self.screen.blit(p_txt, (self.btn_paste.centerx - p_txt.get_width()//2, self.btn_paste.centery - p_txt.get_height()//2))
            
            pygame.draw.rect(self.screen, (180, 45, 45), self.btn_delete, border_radius=4)
            del_txt = self.font.render("DELETE ATTACK", True, (255, 255, 255))
            self.screen.blit(del_txt, (self.btn_delete.centerx - del_txt.get_width()//2, self.btn_delete.centery - del_txt.get_height()//2))
            
        else:
            y = 15
            self.screen.blit(self.font.render("FRAME SETTINGS", True, (255, 255, 255)), (px + 10, y))
            y += 26
            self.screen.blit(self.small_font.render(f"Frame {self.current_frame + 1} Properties", True, (200, 220, 255)), (px + 10, y))
            y += 24
            
            # Box Size summary
            self.screen.blit(self.small_font.render("• Battle Box Size (This Frame):", True, (255, 240, 150)), (px + 10, y))
            y += 18
            self.screen.blit(self.font.render(f"{box_w} x {box_h} px", True, (255, 255, 255)), (px + 20, y))
            y += 28
            self.screen.blit(self.small_font.render("Drag handles on box border", True, (160, 200, 255)), (px + 20, y))
            y += 16
            self.screen.blit(self.small_font.render("or use Toolbox buttons to resize!", True, (160, 200, 255)), (px + 20, y))
            y += 26
            
            # Camera Rotation summary
            self.screen.blit(self.small_font.render(f"• Camera Rotation: {cur_cam_rot}°", True, (255, 210, 50)), (px + 10, y))
            y += 30
            self.screen.blit(self.small_font.render("SHORTCUTS:", True, (255, 255, 255)), (px + 10, y))
            y += 18
            self.screen.blit(self.small_font.render("• Click & Drag attack to move", True, (180, 180, 190)), (px + 10, y))
            y += 18
            self.screen.blit(self.small_font.render("• Scroll Wheel: Direction", True, (180, 180, 190)), (px + 10, y))
            y += 18
            self.screen.blit(self.small_font.render("• Ctrl + Wheel: Bone Speed", True, (100, 255, 150)), (px + 10, y))
            y += 18
            self.screen.blit(self.small_font.render("• Shift + Wheel: Spin Speed", True, (255, 215, 0)), (px + 10, y))
            y += 18
            self.screen.blit(self.small_font.render("• [ / ] keys: Speed down/up", True, (100, 255, 150)), (px + 10, y))

    async def run(self):
        import asyncio
        running = True
        while running:
            dt = self.clock.tick(60) / 1000.0
            await asyncio.sleep(0)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                    
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "menu"
                    if event.key == pygame.K_DELETE or event.key == pygame.K_BACKSPACE:
                        self.delete_selected()
                        
                    if self.selected_attack_idx != -1:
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
                        # Preview Settings popup interaction
                        if self.preview_settings_open:
                            active_frames = self.get_active_frames()
                            total_f = max(1, len(active_frames))
                            if self.btn_ps_close.collidepoint(event.pos):
                                self.preview_settings_open = False
                                continue
                            elif self.btn_ps_prev.collidepoint(event.pos):
                                self.preview_start_frame = (self.preview_start_frame - 1) % total_f
                                continue
                            elif self.btn_ps_next.collidepoint(event.pos):
                                self.preview_start_frame = (self.preview_start_frame + 1) % total_f
                                continue
                            elif self.btn_ps_cur.collidepoint(event.pos):
                                self.preview_start_frame = min(self.current_frame, total_f - 1)
                                continue
                            elif self.btn_preview_settings.collidepoint(event.pos):
                                self.preview_settings_open = False
                                continue

                        # Top tool buttons
                        if self.btn_preview_settings.collidepoint(event.pos):
                            self.preview_settings_open = not self.preview_settings_open
                        elif self.btn_test.collidepoint(event.pos):
                            self.preview_settings_open = False
                            self.save_fight(self.save_path)
                            battle = BattleEngine(self.screen, self.fight_data, preview_mode=False)
                            await battle.run()
                        elif self.btn_preview.collidepoint(event.pos):
                            self.preview_settings_open = False
                            active_frames = self.get_active_frames()
                            start_f = min(self.preview_start_frame, max(0, len(active_frames) - 1))
                            battle = BattleEngine(self.screen, self.fight_data, preview_mode=True, start_frame=start_f)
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
                                            # Arena attack selection & drag or bone passage carving
                                            active_frames = self.get_active_frames()
                                            
                                            # First check if clicking inside the currently selected bone_passage to CARVE
                                            clicked_passage_carve = False
                                            if self.selected_attack_idx != -1 and self.current_frame < len(active_frames) and self.selected_attack_idx < len(active_frames[self.current_frame]):
                                                sel_atk = active_frames[self.current_frame][self.selected_attack_idx]
                                                if sel_atk.get('type') == 'bone_passage':
                                                    p_rect = self.get_attack_rect(sel_atk)
                                                    if p_rect.collidepoint(event.pos):
                                                        self.carving_passage = True
                                                        self.carve_bone_passage(sel_atk, event.pos)
                                                        clicked_passage_carve = True
                                                        
                                            if not clicked_passage_carve:
                                                self.selected_attack_idx = -1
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
                        self.carving_passage = False
                        self.dragging_frame_end = False
                        self.dragging_tl_attack = -1
                        self.dragging_tl_edge = -1
                        self.dragging_box_handle = None
                        
                if event.type == pygame.MOUSEMOTION:
                    # Carving safe passage in bone passage formation
                    if self.carving_passage and self.selected_attack_idx != -1:
                        active_frames = self.get_active_frames()
                        if self.current_frame < len(active_frames) and self.selected_attack_idx < len(active_frames[self.current_frame]):
                            atk = active_frames[self.current_frame][self.selected_attack_idx]
                            if atk.get('type') == 'bone_passage':
                                self.carve_bone_passage(atk, event.pos)
                                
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
                            self.adjust_property(atk, 'direction', event.y * 15, 0, 360)
                            
            self.draw_ui()
            
            # Draw Preview Settings Popup if open
            if self.preview_settings_open:
                active_frames = self.get_active_frames()
                total_f = max(1, len(active_frames))
                self.preview_start_frame = max(0, min(self.preview_start_frame, total_f - 1))
                
                # Popup box positioned right next to preview buttons
                pop_w, pop_h = 240, 115
                pop_x = self.btn_preview_settings.right + 8
                pop_y = self.btn_preview.y - 4
                pop_rect = pygame.Rect(pop_x, pop_y, pop_w, pop_h)
                
                pygame.draw.rect(self.screen, (28, 28, 36), pop_rect, border_radius=6)
                pygame.draw.rect(self.screen, (255, 215, 80), pop_rect, width=2, border_radius=6)
                
                # Title
                hdr = self.small_font.render("⚙ PREVIEW SETTINGS", True, (255, 220, 100))
                self.screen.blit(hdr, (pop_x + 10, pop_y + 8))
                
                # Close button [X]
                self.btn_ps_close = pygame.Rect(pop_x + pop_w - 24, pop_y + 6, 18, 18)
                pygame.draw.rect(self.screen, (70, 40, 40), self.btn_ps_close, border_radius=3)
                x_lbl = self.small_font.render("×", True, (255, 200, 200))
                self.screen.blit(x_lbl, (self.btn_ps_close.centerx - x_lbl.get_width()//2, self.btn_ps_close.centery - x_lbl.get_height()//2 - 1))
                
                # Info label
                sub = self.small_font.render("Start Preview on Frame:", True, (210, 210, 220))
                self.screen.blit(sub, (pop_x + 10, pop_y + 30))
                
                # Frame navigation buttons: [<] [Frame X / Y] [>]
                btn_y = pop_y + 50
                self.btn_ps_prev = pygame.Rect(pop_x + 10, btn_y, 32, 24)
                self.btn_ps_next = pygame.Rect(pop_x + pop_w - 42, btn_y, 32, 24)
                
                pygame.draw.rect(self.screen, (55, 55, 75), self.btn_ps_prev, border_radius=3)
                pygame.draw.rect(self.screen, (55, 55, 75), self.btn_ps_next, border_radius=3)
                self.screen.blit(self.font.render("<", True, (255, 255, 255)), (self.btn_ps_prev.centerx - 4, self.btn_ps_prev.centery - 8))
                self.screen.blit(self.font.render(">", True, (255, 255, 255)), (self.btn_ps_next.centerx - 4, self.btn_ps_next.centery - 8))
                
                # Center frame display
                f_txt = f"Frame {self.preview_start_frame + 1} / {total_f}"
                f_surf = self.font.render(f_txt, True, (255, 240, 140))
                self.screen.blit(f_surf, (pop_x + pop_w//2 - f_surf.get_width()//2, btn_y + 4))
                
                # Quick button: [Set to Current Editor Frame]
                self.btn_ps_cur = pygame.Rect(pop_x + 10, pop_y + 82, pop_w - 20, 22)
                pygame.draw.rect(self.screen, (45, 65, 85), self.btn_ps_cur, border_radius=3)
                cur_lbl = self.small_font.render(f"Use Current Frame (Frame {self.current_frame + 1})", True, (200, 230, 255))
                self.screen.blit(cur_lbl, (self.btn_ps_cur.centerx - cur_lbl.get_width()//2, self.btn_ps_cur.centery - cur_lbl.get_height()//2))
            else:
                self.btn_ps_close = pygame.Rect(0, 0, 0, 0)
                self.btn_ps_prev = pygame.Rect(0, 0, 0, 0)
                self.btn_ps_next = pygame.Rect(0, 0, 0, 0)
                self.btn_ps_cur = pygame.Rect(0, 0, 0, 0)

            pygame.display.flip()
