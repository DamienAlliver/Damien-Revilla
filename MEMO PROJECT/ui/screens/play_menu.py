import customtkinter as ctk

class PlayMenu(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        # Level configurations: (lvl_num, num_cards)
        self.levels = [
            (1, 12), (2, 16), (3, 20), (4, 24),
            (5, 28), (6, 30), (7, 36), (8, 42)
        ]
        
        self.title_label = ctk.CTkLabel(
            self, 
            text="Select Level", 
            font=ctk.CTkFont(size=48, weight="bold")
        )
        self.title_label.pack(pady=(50, 10))
        
        self.mode_var = ctk.StringVar(value="Classic")
        
        self.grid_frame = ctk.CTkFrame(self)
        self.grid_frame.pack(pady=20, padx=50, expand=True)
        
        self.level_buttons = []
        
        # Create 2x4 Grid of Level Buttons
        for i, (lvl, cards) in enumerate(self.levels):
            row = i // 4
            col = i % 4
            
            btn_frame = ctk.CTkFrame(self.grid_frame, fg_color="transparent")
            btn_frame.grid(row=row, column=col, padx=20, pady=20)
            
            btn = ctk.CTkButton(
                btn_frame,
                text=f"Level {lvl}\n({cards} Cards)",
                width=150,
                height=150,
                font=ctk.CTkFont(size=20, weight="bold"),
                command=lambda l=lvl, c=cards: self.start_level(l, c)
            )
            btn.pack()
            
            # Label to show status underneath (completed / best time)
            status_label = ctk.CTkLabel(btn_frame, text="Locked", text_color="gray")
            status_label.pack(pady=(5, 0))
            
            self.level_buttons.append((btn, status_label))
            
        self.back_btn = ctk.CTkButton(
            self, 
            text="Back to Main Menu", 
            command=lambda: self.controller.show_screen("MainMenu"),
            font=ctk.CTkFont(size=20),
            height=50
        )
        self.back_btn.pack(side="bottom", pady=40)

    def on_mode_change(self, value):
        self.on_show()

    def on_show(self):
        # Refresh unlock status from database when showing screen
        if not self.controller.current_user:
            # If not logged in, only first level is unlocked
            progress_dict = {}
        else:
            user_id = self.controller.current_user[0]
            progress = self.controller.db.get_progress(user_id, self.mode_var.get())
            # progress is list of (level, completed, best_time, best_clicks, score)
            progress_dict = {p[0]: {"completed": p[1], "best_time": p[2], "best_clicks": p[3]} for p in progress}
            
        highest_unlocked = 1
        for p_lvl, p_data in progress_dict.items():
            if p_data["completed"] and p_lvl + 1 > highest_unlocked:
                highest_unlocked = p_lvl + 1
                
        # Update buttons
        for i, (lvl, cards) in enumerate(self.levels):
            btn, label = self.level_buttons[i]
            
            if lvl <= highest_unlocked:
                theme_btn = getattr(self, "current_theme", None)
                if theme_btn:
                    btn.configure(state="normal", fg_color=theme_btn["btn"], hover_color=theme_btn["btn_hover"])
                else:
                    btn.configure(state="normal", fg_color=["#3a7ebf", "#1f538d"])
                
                # Check if this level is completed to show checkmark and stats
                if lvl in progress_dict and progress_dict[lvl]["completed"]:
                    b_time = progress_dict[lvl].get("best_time")
                    b_clicks = progress_dict[lvl].get("best_clicks", 0)
                    
                    if b_time and b_clicks > 0:
                        label.configure(text=f"✅ {b_time:.1f}s | {b_clicks} Clicks", text_color="green")
                    elif b_time:
                        label.configure(text=f"✅ {b_time:.1f}s", text_color="green")
                    else:
                        label.configure(text="✅ Completed", text_color="green")
                else:
                    label.configure(text="Ready to Play", text_color=["gray10", "gray90"])
            else:
                btn.configure(state="disabled", fg_color="gray")
                label.configure(text="Locked", text_color="gray")

    def start_level(self, level, cards):
        # Notify controller to show Gameplay screen with these parameters
        if hasattr(self.controller, "start_game"):
            self.controller.start_game(level, cards, self.mode_var.get())

    def update_theme(self, theme):
        self.current_theme = theme
        self.title_label.configure(text_color=theme["text"])
        self.back_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        if self.winfo_ismapped():
            self.on_show()
