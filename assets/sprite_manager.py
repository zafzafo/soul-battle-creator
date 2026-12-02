import os
import shutil
import pygame

# Allowed custom sprite keys and user-friendly labels
SPRITE_KEYS = [
    ("gaster_blaster_charge", "Gaster Blaster Charge"),
    ("gaster_blaster_attack", "Gaster Blaster Head"),
    ("gaster_blaster_blast", "Gaster Blaster Beam (Blast)"),
    ("sans_normal", "Sans Normal"),
    ("sans_gravity_up", "Sans Gravity Up"),
    ("sans_gravity_left", "Sans Gravity Left"),
    ("sans_gravity_right", "Sans Gravity Right"),
    ("sans_gravity_down", "Sans Gravity Down"),
    ("bone", "Bone (White)"),
    ("bone_blue", "Bone Blue"),
    ("bone_orange", "Bone Orange"),
    ("soul_red", "Red Soul (Normal Heart)"),
    ("soul_blue", "Blue Soul (Gravity Heart)")
]


CUSTOM_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "custom")

class SpriteManager:
    _instance = None

    def __init__(self):
        self.custom_dir = CUSTOM_DIR
        if not os.path.exists(self.custom_dir):
            os.makedirs(self.custom_dir, exist_ok=True)
        self.cache = {}
        self.reload_sprites()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = SpriteManager()
        return cls._instance

    def reload_sprites(self):
        self.cache.clear()
        if not os.path.exists(self.custom_dir):
            return
            
        extensions = [".png", ".jpg", ".jpeg", ".bmp", ".gif"]
        for key, _ in SPRITE_KEYS:
            self.cache[key] = None
            for ext in extensions:
                path = os.path.join(self.custom_dir, f"{key}{ext}")
                if os.path.exists(path):
                    try:
                        surf = pygame.image.load(path).convert_alpha()
                        self.cache[key] = surf
                        break
                    except Exception as e:
                        print(f"Error loading custom sprite {path}: {e}")

    def get_sprite(self, key):
        return self.cache.get(key, None)

    def has_sprite(self, key):
        return self.cache.get(key) is not None

    def save_custom_image(self, key, src_file_path):
        if not os.path.exists(src_file_path):
            return False, "File does not exist."
            
        try:
            # Validate that pygame can load the image
            test_surf = pygame.image.load(src_file_path)
            ext = os.path.splitext(src_file_path)[1].lower()
            if not ext:
                ext = ".png"
                
            # Remove any old file for this key
            for old_ext in [".png", ".jpg", ".jpeg", ".bmp", ".gif"]:
                old_p = os.path.join(self.custom_dir, f"{key}{old_ext}")
                if os.path.exists(old_p):
                    try:
                        os.remove(old_p)
                    except Exception:
                        pass
                        
            dest_path = os.path.join(self.custom_dir, f"{key}{ext}")
            shutil.copy2(src_file_path, dest_path)
            self.reload_sprites()
            return True, f"Successfully saved {key}{ext}"
        except Exception as e:
            return False, str(e)

    def reset_sprite(self, key):
        for ext in [".png", ".jpg", ".jpeg", ".bmp", ".gif"]:
            p = os.path.join(self.custom_dir, f"{key}{ext}")
            if os.path.exists(p):
                try:
                    os.remove(p)
                except Exception:
                    pass
        self.reload_sprites()
