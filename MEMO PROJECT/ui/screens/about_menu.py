import customtkinter as ctk

class AboutMenu(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        self.title_label = ctk.CTkLabel(
            self, 
            text="About MEMO", 
            font=ctk.CTkFont(size=48, weight="bold")
        )
        self.title_label.pack(pady=(50, 30))
        
        self.content_frame = ctk.CTkFrame(self)
        self.content_frame.pack(pady=20, padx=50, fill="both", expand=True)
        
        desc_text = (
            "MEMO is a classic memory-matching card game designed to challenge "
            "and improve your short-term memory.\n\nThe game features 8 progressively "
            "difficult levels, an account system for tracking progress, "
            "and a modern, responsive UI built in Python."
        )
        
        self.desc_label = ctk.CTkLabel(
            self.content_frame, 
            text=desc_text,
            font=ctk.CTkFont(size=16),
            justify="left",
            wraplength=600
        )
        self.desc_label.pack(pady=30, padx=30)
        
        self.dev_label = ctk.CTkLabel(
            self.content_frame, 
            text="Developers:",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.dev_label.pack(pady=(10, 5))
        
        self.names_label = ctk.CTkLabel(
            self.content_frame, 
            text="Kenjiro A. Castillo\nDamien Revilla",
            font=ctk.CTkFont(size=18)
        )
        self.names_label.pack()
        
        self.back_btn = ctk.CTkButton(
            self, 
            text="Back to Main Menu", 
            command=lambda: self.controller.show_screen("MainMenu"),
            font=ctk.CTkFont(size=20),
            height=50
        )
        self.back_btn.pack(side="bottom", pady=40)

    def update_theme(self, theme):
        self.content_frame.configure(fg_color=theme["fg"])
        self.title_label.configure(text_color=theme["text"])
        self.desc_label.configure(text_color=theme["text"])
        self.dev_label.configure(text_color=theme["text"])
        self.names_label.configure(text_color=theme["text"])
        
        self.back_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
