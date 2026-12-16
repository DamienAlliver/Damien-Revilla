import customtkinter as ctk

class SettingsMenu(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        self.title_label = ctk.CTkLabel(
            self, 
            text="Settings", 
            font=ctk.CTkFont(size=48, weight="bold")
        )
        self.title_label.pack(pady=(50, 30))
        
        self.content_frame = ctk.CTkFrame(self)
        self.content_frame.pack(pady=20, padx=50, fill="both", expand=True)
        
        # Theme Setting
        self.theme_label = ctk.CTkLabel(self.content_frame, text="Theme:", font=ctk.CTkFont(size=20))
        self.theme_label.pack(pady=(30, 10))
        
        self.theme_menu = ctk.CTkOptionMenu(
            self.content_frame, 
            values=["Gradient Modern", "Neon", "Futuristic"],
            command=self.change_theme
        )
        self.theme_menu.pack(pady=10)
        
        # Audio Settings
        self.audio_label = ctk.CTkLabel(self.content_frame, text="Audio", font=ctk.CTkFont(size=24, weight="bold"))
        self.audio_label.pack(pady=(30, 20))
        
        self.bgm_switch = ctk.CTkSwitch(
            self.content_frame, 
            text="Mute Background Music (BGM)",
            command=self.toggle_audio
        )
        self.bgm_switch.pack(pady=5)
        
        self.sfx_switch = ctk.CTkSwitch(
            self.content_frame, 
            text="Mute Interface & FX",
            command=self.toggle_audio
        )
        self.sfx_switch.pack(pady=5)
        
        self.volume_label = ctk.CTkLabel(self.content_frame, text="Volume:")
        self.volume_label.pack(pady=(20, 0))
        
        self.volume_slider = ctk.CTkSlider(
            self.content_frame, 
            from_=0, to=1, 
            command=self.change_volume
        )
        self.volume_slider.pack(pady=10)
        
        self.back_btn = ctk.CTkButton(
            self, 
            text="Back", 
            command=self.go_back,
            font=ctk.CTkFont(size=20),
            height=50
        )
        self.back_btn.pack(side="bottom", pady=40)

    def go_back(self):
        target = self.controller.previous_screen_name if hasattr(self.controller, 'previous_screen_name') else "MainMenu"
        self.controller.show_screen(target)

    def on_show(self):
        s = self.controller.settings
        self.theme_menu.set(s["theme"])
        if s.get("bgm_muted", False):
            self.bgm_switch.select()
        else:
            self.bgm_switch.deselect()
            
        if s.get("sfx_muted", False):
            self.sfx_switch.select()
        else:
            self.sfx_switch.deselect()
            
        self.volume_slider.set(s["volume"])

    def change_theme(self, choice):
        self.controller.settings["theme"] = choice
        self.controller.apply_theme(choice)
        self.controller.save_settings()

    def update_theme(self, theme):
        self.content_frame.configure(fg_color=theme["fg"])
        self.title_label.configure(text_color=theme["text"])
        self.theme_label.configure(text_color=theme["text"])
        self.audio_label.configure(text_color=theme["text"])
        self.volume_label.configure(text_color=theme["text"])
        
        self.back_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        self.theme_menu.configure(fg_color=theme["btn"], button_color=theme["btn"], button_hover_color=theme["btn_hover"])

    def toggle_audio(self):
        bgm_m = self.bgm_switch.get() == 1
        sfx_m = self.sfx_switch.get() == 1
        self.controller.settings["bgm_muted"] = bgm_m
        self.controller.settings["sfx_muted"] = sfx_m
        
        self.controller.audio.apply_settings(
            bgm_m, 
            sfx_m,
            self.controller.settings["volume"]
        )
        self.controller.save_settings()

    def change_volume(self, value):
        self.controller.settings["volume"] = float(value)
        self.controller.audio.apply_settings(
            self.controller.settings["bgm_muted"],
            self.controller.settings["sfx_muted"],
            self.controller.settings["volume"]
        )
        # Will save settings on screen exit or game exit to avoid spamming DB
