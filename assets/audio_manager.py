import os
import shutil
import pygame

# Available Sound Effect (SFX) keys, labels, and description
SFX_KEYS = [
    ("gaster_blaster_charge", "Blaster Charge SFX", "Plays when a Gaster Blaster charges"),
    ("gaster_blaster_blast", "Blaster Blast SFX", "Plays when a Gaster Blaster fires beam"),
    ("slam", "Gravity Slam SFX", "Plays when gravity slams the soul"),
    ("player_hurt", "Player Hurt SFX", "Plays when the soul takes damage"),
    ("player_dead", "Player Death SFX", "Plays when HP reaches 0 (soul break)"),
    ("jump", "Blue Soul Jump SFX", "Plays when jumping in gravity mode"),
    ("menu_move", "Menu Move SFX", "Plays when navigating battle menu"),
    ("menu_select", "Menu Select SFX", "Plays when selecting a menu option"),
    ("slash", "Attack Slash SFX", "Plays when swinging knife at Sans"),
    ("dodge", "Sans Dodge SFX", "Plays when Sans dodges the attack"),
    ("sans_talk", "Sans Voice Blip SFX", "Plays during Sans dialogue"),
    ("heal", "Item Heal SFX", "Plays when using a healing item")
]

# Background Music / Song keys
SONG_KEYS = [
    ("battle_song", "Battle Song (BGM)", "Plays on loop during the fight (Megalovania / Fight Theme)")
]

AUDIO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio")

class AudioManager:
    _instance = None

    def __init__(self):
        self.audio_dir = AUDIO_DIR
        if not os.path.exists(self.audio_dir):
            os.makedirs(self.audio_dir, exist_ok=True)
            
        self.sfx_cache = {}
        self.current_song_path = None
        self.init_mixer()
        self.reload_audio()

    def init_mixer(self):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        except Exception as e:
            print("Failed to initialize pygame.mixer:", e)

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = AudioManager()
        return cls._instance

    def reload_audio(self):
        self.sfx_cache.clear()
        self.init_mixer()
        
        # Supported audio formats
        exts = [".mp3", ".wav", ".ogg"]
        
        # Load SFX
        for key, _, _ in SFX_KEYS:
            self.sfx_cache[key] = None
            for ext in exts:
                path = os.path.join(self.audio_dir, f"{key}{ext}")
                if os.path.exists(path):
                    try:
                        self.sfx_cache[key] = pygame.mixer.Sound(path)
                        break
                    except Exception as e:
                        print(f"Error loading SFX {path}: {e}")

        # Check battle song
        self.current_song_path = None
        for ext in exts:
            p = os.path.join(self.audio_dir, f"battle_song{ext}")
            if os.path.exists(p):
                self.current_song_path = p
                break

    def play_sfx(self, key, volume=1.0):
        try:
            snd = self.sfx_cache.get(key)
            if snd:
                snd.set_volume(volume)
                return snd.play()
        except Exception as e:
            print(f"Error playing SFX {key}: {e}")
        return None

    def stop_sfx(self, key):
        try:
            snd = self.sfx_cache.get(key)
            if snd:
                snd.stop()
        except Exception as e:
            print(f"Error stopping SFX {key}: {e}")


    def stop_all_sfx(self):
        try:
            # Stop all active sound effects across all channels (leaves pygame.mixer.music playing)
            pygame.mixer.stop()
        except Exception as e:
            print(f"Error stopping SFX: {e}")


    def play_song(self, loop=True, volume=0.7):
        try:
            if not self.current_song_path:
                # Refresh check
                for ext in [".mp3", ".wav", ".ogg"]:
                    p = os.path.join(self.audio_dir, f"battle_song{ext}")
                    if os.path.exists(p):
                        self.current_song_path = p
                        break
                        
            if self.current_song_path and os.path.exists(self.current_song_path):
                pygame.mixer.music.load(self.current_song_path)
                pygame.mixer.music.set_volume(volume)
                pygame.mixer.music.play(-1 if loop else 0)
        except Exception as e:
            print(f"Error playing music: {e}")

    def stop_song(self):
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass

    def pause_song(self):
        try:
            pygame.mixer.music.pause()
        except Exception:
            pass

    def unpause_song(self):
        try:
            pygame.mixer.music.unpause()
        except Exception:
            pass

    def has_sfx(self, key):
        return self.sfx_cache.get(key) is not None

    def has_song(self):
        return self.current_song_path is not None and os.path.exists(self.current_song_path)

    def save_custom_audio(self, key, src_file_path):
        if not os.path.exists(src_file_path):
            return False, "File does not exist."
            
        ext = os.path.splitext(src_file_path)[1].lower()
        if ext not in [".mp3", ".wav", ".ogg"]:
            return False, "Unsupported file format. Please choose an MP3, WAV, or OGG file."

        try:
            if key == "battle_song":
                self.stop_song()
                try:
                    pygame.mixer.music.unload()
                except Exception:
                    pass

            # Clean up old variations for this key
            for old_ext in [".mp3", ".wav", ".ogg"]:
                old_p = os.path.join(self.audio_dir, f"{key}{old_ext}")
                if os.path.exists(old_p):
                    try:
                        os.remove(old_p)
                    except Exception:
                        pass

            dest_path = os.path.join(self.audio_dir, f"{key}{ext}")
            shutil.copy2(src_file_path, dest_path)
            self.reload_audio()
            return True, f"Successfully saved {key}{ext}"
        except Exception as e:
            return False, str(e)

    def reset_audio(self, key):
        if key == "battle_song":
            self.stop_song()
            try:
                pygame.mixer.music.unload()
            except Exception:
                pass

        for ext in [".mp3", ".wav", ".ogg"]:
            p = os.path.join(self.audio_dir, f"{key}{ext}")
            if os.path.exists(p):
                try:
                    os.remove(p)
                except Exception:
                    pass
        self.reload_audio()
