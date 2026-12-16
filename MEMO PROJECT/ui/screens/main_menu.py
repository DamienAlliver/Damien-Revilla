import customtkinter as ctk
import os
from PIL import Image

def load_png_as_ctkimage(path, size):
    try:
        img = Image.open(path)
        return ctk.CTkImage(light_image=img, dark_image=img, size=size)
    except Exception as e:
        print(f"Failed to load PNG {path}: {e}")
        return None

class MainMenu(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        # Top-right Profile logic
        self.top_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.top_frame.pack(fill="x", padx=20, pady=20)
        
        self.profile_btn = ctk.CTkButton(
            self.top_frame, 
            text="Profile / Login",
            command=self.on_profile_click,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.profile_btn.pack(side="right")
        
        # Main content
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(expand=True)
        
        # Title/Logo
        self.logos = {}
        assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets", "images")
        self.logos["Gradient Modern"] = load_png_as_ctkimage(os.path.join(assets_dir, "logo_modern.png"), size=(400, 200))
        self.logos["Neon"] = load_png_as_ctkimage(os.path.join(assets_dir, "logo_neon.png"), size=(400, 200))
        self.logos["Futuristic"] = load_png_as_ctkimage(os.path.join(assets_dir, "logo_futuristic.png"), size=(400, 200))

        if any(self.logos.values()):
            self.title_label = ctk.CTkLabel(self.content_frame, text="", image=self.logos.get("Gradient Modern"))
        else:
            self.title_label = ctk.CTkLabel(
                self.content_frame, 
                text="MEMO", 
                font=ctk.CTkFont(size=64, weight="bold"),
                text_color="#1f538d"
            )
        self.title_label.pack(pady=(0, 20))
        
        # Buttons
        button_font = ctk.CTkFont(size=20)
        
        self.play_btn = ctk.CTkButton(self.content_frame, text="Play", font=button_font, width=200, height=50, command=self.on_play)
        self.play_btn.pack(pady=10)
        
        self.settings_btn = ctk.CTkButton(self.content_frame, text="Settings", font=button_font, width=200, height=50, command=self.on_settings)
        self.settings_btn.pack(pady=10)
        
        self.about_btn = ctk.CTkButton(self.content_frame, text="About", font=button_font, width=200, height=50, command=self.on_about)
        self.about_btn.pack(pady=10)
        
        self.exit_btn = ctk.CTkButton(self.content_frame, text="Exit", font=button_font, width=200, height=50, fg_color="#C25A5A", hover_color="#A54040", command=self.controller.on_closing)
        self.exit_btn.pack(pady=10)

    def on_show(self):
        if self.controller.current_user:
            self.profile_btn.configure(text=f"User: {self.controller.current_user[1]}")
        else:
            self.profile_btn.configure(text="Profile / Login")

    def on_profile_click(self):
        self.controller.show_screen("ProfileMenu")

    def on_play(self):
        if not self.controller.current_user:
            from tkinter import messagebox
            ans = messagebox.askyesno(
                "Save Progress Warning",
                "You are not logged in. Your progress will NOT be saved.\n\n"
                "To save progress, you must log in or create an account (including guest login).\n\n"
                "Do you still want to continue and play without saving?"
            )
            if not ans:
                return
                
        self.controller.show_screen("PlayMenu")

    def on_settings(self):
        self.controller.show_screen("SettingsMenu")

    def on_about(self):
        self.controller.show_screen("AboutMenu")

    def update_theme(self, theme):
        if hasattr(self, 'title_label') and hasattr(self, 'logos'):
            theme_name = self.controller.settings.get("theme", "Gradient Modern")
            if theme_name in self.logos and self.logos[theme_name]:
                self.title_label.configure(image=self.logos[theme_name], text="")
            else:
                self.title_label.configure(text_color=theme["text"], image="")
        elif hasattr(self, 'title_label'):
            self.title_label.configure(text_color=theme["text"])
            
        self.profile_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        self.play_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        self.settings_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        self.about_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
