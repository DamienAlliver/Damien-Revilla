import customtkinter as ctk
from database.db_manager import DBManager
from game_logic.audio_manager import AudioManager

class AppWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("MEMO")
        self.geometry("1024x768")
        self.minsize(800, 600)
        
        # Services
        self.db = DBManager()
        self.audio = AudioManager()
        
        # State
        self.current_user = None # Dict or tuple of user info
        self.settings = {"theme": "Gradient Modern", "bgm_muted": False, "sfx_muted": False, "volume": 1.0}
        self.current_screen_name = None
        self.previous_screen_name = "MainMenu"
        
        # Screen container
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)
        
        self.screens = {}
        
        self._init_screens()
        
        # Handle close
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def _init_screens(self):
        # We will import screens here to avoid circular imports
        from ui.screens.main_menu import MainMenu
        from ui.screens.profile_menu import ProfileMenu
        from ui.screens.settings_menu import SettingsMenu
        from ui.screens.about_menu import AboutMenu
        from ui.screens.play_menu import PlayMenu
        from ui.screens.gameplay import Gameplay
        
        # Add screens to dictionary
        self.screens["MainMenu"] = MainMenu(self.container, self)
        self.screens["ProfileMenu"] = ProfileMenu(self.container, self)
        self.screens["SettingsMenu"] = SettingsMenu(self.container, self)
        self.screens["AboutMenu"] = AboutMenu(self.container, self)
        self.screens["PlayMenu"] = PlayMenu(self.container, self)
        self.screens["Gameplay"] = Gameplay(self.container, self)
        
        # Check auto-login session
        import json, os
        auto_logged_in = False
        if os.path.exists("session.json"):
            try:
                with open("session.json", "r") as f:
                    data = json.load(f)
                uid = data.get("user_id")
                if uid:
                    user = self.db.get_user_by_id(uid)
                    if user:
                        self.set_current_user(user)
                        auto_logged_in = True
            except Exception:
                pass

        if not auto_logged_in:
            self.apply_theme(self.settings["theme"])
            
        # Start at MainMenu
        self.show_screen("MainMenu")
        
    def apply_theme(self, theme_name):
        from ui.theme_manager import ThemeManager
        theme = ThemeManager.get_theme(theme_name)
        
        import customtkinter as ctk
        ctk.set_appearance_mode(theme["mode"])
        self.configure(fg_color=theme["bg"])
        
        for name, screen in self.screens.items():
            if hasattr(screen, "update_theme"):
                screen.update_theme(theme)
        
    def show_screen(self, screen_name):
        if screen_name != self.current_screen_name and self.current_screen_name is not None:
            self.previous_screen_name = self.current_screen_name
        self.current_screen_name = screen_name

        # Hide all screens
        for screen in self.screens.values():
            screen.pack_forget()
            
        # Show requested screen
        if screen_name in self.screens:
            self.screens[screen_name].pack(fill="both", expand=True)
            if hasattr(self.screens[screen_name], "on_show"):
                self.screens[screen_name].on_show()
                
    def start_game(self, level, num_cards, mode="Classic"):
        self.show_screen("Gameplay")
        self.screens["Gameplay"].setup_game(level, num_cards, mode)
                
    def set_current_user(self, user_info):
        self.current_user = user_info
        if self.current_user:
            # Load user settings
            user_id = self.current_user[0]
            db_settings = self.db.get_settings(user_id)
            self.settings = {
                "theme": db_settings["theme"],
                "bgm_muted": db_settings["bgm_muted"],
                "sfx_muted": db_settings["sfx_muted"],
                "volume": db_settings["volume"]
            }
            if self.settings["theme"] in ["Light", "Dark", "System"]:
                self.settings["theme"] = "Gradient Modern" if self.settings["theme"] == "Light" else "Neon"
                
            self.apply_theme(self.settings["theme"])
            self.audio.apply_settings(
                self.settings["bgm_muted"], 
                self.settings["sfx_muted"],
                self.settings["volume"]
            )
            print(f"Logged in as {self.current_user[1]}")
            
    def save_settings(self):
        if self.current_user:
            self.db.update_settings(
                self.current_user[0],
                self.settings["theme"],
                self.settings["bgm_muted"],
                self.settings["sfx_muted"],
                self.settings["volume"]
            )
            
    def on_closing(self):
        self.save_settings()
        self.quit()
