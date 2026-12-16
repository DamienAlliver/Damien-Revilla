import pygame
import os

class AudioManager:
    def __init__(self):
        pygame.mixer.init()
        self.sounds = {}
        self.bgm_path = None
        self.bgm_muted = False
        self.sfx_muted = False
        self.volume = 1.0
        
        # We will load placeholder sounds or fail gracefully if they don't exist
        self._load_sounds()

    def _load_sounds(self):
        # Maps event name to filename
        sound_files = {
            "flip": "assets/sounds/flip.wav",
            "match": "assets/sounds/match.wav",
            "error": "assets/sounds/error.wav"
        }
        for name, path in sound_files.items():
            if os.path.exists(path):
                self.sounds[name] = pygame.mixer.Sound(path)
            else:
                self.sounds[name] = None
                
        bgm_path_wav = "assets/sounds/bgm.wav"
        bgm_path_mp3 = "assets/sounds/bgm.mp3"
        if os.path.exists(bgm_path_wav):
            self.bgm_path = bgm_path_wav
        elif os.path.exists(bgm_path_mp3):
            self.bgm_path = bgm_path_mp3

    def play_sfx(self, name):
        if self.sfx_muted:
            return
        sound = self.sounds.get(name)
        if sound:
            sound.set_volume(self.volume)
            sound.play()

    def play_bgm(self):
        if self.bgm_muted or not self.bgm_path:
            return
        try:
            pygame.mixer.music.load(self.bgm_path)
            pygame.mixer.music.set_volume(self.volume * 0.5) # BGM a bit quieter
            pygame.mixer.music.play(-1) # Loop indefinitely
        except Exception as e:
            print(f"Error playing BGM: {e}")

    def stop_bgm(self):
        pygame.mixer.music.stop()

    def apply_settings(self, bgm_muted, sfx_muted, volume):
        self.bgm_muted = bgm_muted
        self.sfx_muted = sfx_muted
        self.volume = volume
        
        if self.bgm_muted:
            self.stop_bgm()
        else:
            if not pygame.mixer.music.get_busy():
                self.play_bgm()
            else:
                pygame.mixer.music.set_volume(self.volume * 0.5)
