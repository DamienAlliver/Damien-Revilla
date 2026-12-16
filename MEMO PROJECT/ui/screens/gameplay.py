import customtkinter as ctk
import time
from game_logic.game_session import GameSession
from ui.components.card_widget import CardWidget

class Gameplay(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        self.session = None
        self.card_widgets = []
        
        self.start_time = 0
        self.elapsed_time = 0
        self.timer_running = False
        self.is_paused = False
        self.reverting_cards = []
        
        self._setup_ui()

    def _setup_ui(self):
        # Top Bar
        self.top_bar = ctk.CTkFrame(self, height=60)
        self.top_bar.pack(fill="x", padx=10, pady=10)
        
        self.level_label = ctk.CTkLabel(self.top_bar, text="Level 1", font=ctk.CTkFont(size=24, weight="bold"))
        self.level_label.pack(side="left", padx=20)
        
        self.clicks_label = ctk.CTkLabel(self.top_bar, text="Clicks: 0", font=ctk.CTkFont(size=24, weight="bold"))
        self.clicks_label.pack(side="left", padx=20)
        
        self.timer_label = ctk.CTkLabel(self.top_bar, text="Time: 0.0s", font=ctk.CTkFont(size=24, weight="bold"))
        self.timer_label.pack(side="left", expand=True)
        
        self.pause_btn = ctk.CTkButton(self.top_bar, text="Pause", width=100, command=self.toggle_pause)
        self.pause_btn.pack(side="right", padx=20)
        
        # Grid Container
        self.grid_container = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Pause Overlay
        self.pause_overlay = ctk.CTkFrame(self, corner_radius=20)
        
        self.pause_label = ctk.CTkLabel(self.pause_overlay, text="PAUSED", font=ctk.CTkFont(size=36, weight="bold"))
        self.pause_label.pack(pady=(30, 20))
        
        self.resume_btn = ctk.CTkButton(self.pause_overlay, text="Resume", font=ctk.CTkFont(size=20), height=50, command=self.toggle_pause)
        self.resume_btn.pack(pady=10, padx=50, fill="x")
        
        self.restart_btn = ctk.CTkButton(self.pause_overlay, text="Restart Game", font=ctk.CTkFont(size=20), height=50, command=self.restart_game)
        self.restart_btn.pack(pady=10, padx=50, fill="x")
        
        self.settings_btn = ctk.CTkButton(self.pause_overlay, text="Settings", font=ctk.CTkFont(size=20), height=50, command=lambda: self.controller.show_screen("SettingsMenu"))
        self.settings_btn.pack(pady=10, padx=50, fill="x")
        
        self.quit_btn = ctk.CTkButton(self.pause_overlay, text="Exit to Menu", font=ctk.CTkFont(size=20), height=50, fg_color="#C25A5A", hover_color="#A54040", command=self.exit_to_menu)
        self.quit_btn.pack(pady=10, padx=50, fill="x")

        # Game Over Overlay
        self.gameover_overlay = ctk.CTkFrame(self, corner_radius=20)
        self.got_label = ctk.CTkLabel(self.gameover_overlay, text="Level Complete!", font=ctk.CTkFont(size=36, weight="bold"))
        self.got_label.pack(pady=(30, 10))
        self.stars_label = ctk.CTkLabel(self.gameover_overlay, text="⭐⭐⭐", font=ctk.CTkFont(size=48))
        self.stars_label.pack(pady=10)
        self.time_val_label = ctk.CTkLabel(self.gameover_overlay, text="Time: ", font=ctk.CTkFont(size=24))
        self.time_val_label.pack(pady=10)
        self.next_btn = ctk.CTkButton(self.gameover_overlay, text="Continue", font=ctk.CTkFont(size=20), height=50, command=self.exit_to_menu)
        self.next_btn.pack(pady=20, padx=50, fill="x")

    def toggle_pause(self):
        if not self.session or self.session.state == "over": return
        
        self.is_paused = not self.is_paused
        
        if self.is_paused:
            self.timer_running = False
            self.pause_overlay.place(relx=0.5, rely=0.5, anchor="center")
            self.grid_container.pack_forget() # Hide cards
        else:
            self.pause_overlay.place_forget()
            self.grid_container.pack(fill="both", expand=True, padx=20, pady=20)
            self.start_timer() # Resume

    def exit_to_menu(self):
        self.timer_running = False
        self.pause_overlay.place_forget()
        self.gameover_overlay.place_forget()
        self.controller.show_screen("PlayMenu")

    def restart_game(self):
        if self.session:
            self.setup_game(self.session.level, self.session.num_cards, self.mode)

    def setup_game(self, level, num_cards, mode="Classic"):
        self.session = GameSession(level, num_cards, mode)
        self.mode = mode
        self.time_limit = None
        self.max_moves = None
        
        self.level_label.configure(text=f"Level {level}")
        self.clicks_label.configure(text="Clicks: 0")
        self.elapsed_time = 0
        self.timer_label.configure(text="Time: 0.0s")
        self.is_paused = False
        self.reverting_cards = []
        self.pause_overlay.place_forget()
        self.gameover_overlay.place_forget()
        self.grid_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Clear old widgets
        for w in self.grid_container.winfo_children():
            w.destroy()
        self.card_widgets.clear()
        
        # Calculate grid metrics (best fit)
        # 12 -> 4x3, 16 -> 4x4, 20 -> 5x4, 24 -> 6x4, 28 -> 7x4, 30 -> 6x5, 36 -> 6x6, 42 -> 7x6
        cols = 4
        if num_cards >= 20: cols = 5
        if num_cards >= 24: cols = 6
        if num_cards >= 28: cols = 7
        rows = num_cards // cols
        if cols * rows < num_cards: rows += 1
        
        # Configure columns and rows to expand uniformly
        for i in range(cols):
            self.grid_container.columnconfigure(i, weight=1)
        for i in range(rows):
            self.grid_container.rowconfigure(i, weight=1)
            
        # Create card widgets
        for i in range(num_cards):
            r = i // cols
            c = i % cols
            card_type = self.session.board[i]
            cw = CardWidget(self.grid_container, i, card_type, self.on_card_click)
            if hasattr(self, "current_theme"):
                cw.set_theme(self.current_theme)
            cw.grid(row=r, column=c, padx=5, pady=5, sticky="nsew")
            self.card_widgets.append(cw)
            
        self.session.state = "playing"
        self.controller.audio.play_bgm()
        self.start_time = time.time()
        self.start_timer()

    def start_timer(self):
        self.timer_running = True
        self.update_timer()

    def update_timer(self):
        if self.timer_running and self.session and self.session.state == "playing":
            current_time = time.time()
            self.elapsed_time += (current_time - self.start_time)
            self.start_time = current_time
            
            timer_txt = f"Time: {self.elapsed_time:.1f}s"
            self.timer_label.configure(text=timer_txt)
                
            self.after(100, self.update_timer)

    def on_card_click(self, index):
        if self.is_paused or not self.session: return
        
        if len(self.reverting_cards) == 2:
            idx1, idx2 = self.reverting_cards
            self.card_widgets[idx1].cancel_animation()
            self.card_widgets[idx2].cancel_animation()
            self.session.flipped[idx1] = False
            self.session.flipped[idx2] = False
            self.reverting_cards = []
        
        if self.session.flip_card(index):
            self.controller.audio.play_sfx("flip")
            self.clicks_label.configure(text=f"Clicks: {self.session.clicks}")
            
            card = self.card_widgets[index]
            card.do_flip_animation(True, lambda: self._after_flip(index))
            
    def _after_flip(self, index):
        selected_indices = list(self.session.selected)
        match_result = self.session.check_match()
        
        if match_result is not None:
            if match_result is True:
                self.controller.audio.play_sfx("match")
                for idx in selected_indices:
                    self.card_widgets[idx].do_match_bounce()
                
                if self.session.is_game_over():
                    self.on_game_over(win=True)
            else:
                self.controller.audio.play_sfx("error")
                if len(selected_indices) == 2:
                    idx1 = selected_indices[0]
                    idx2 = selected_indices[1]
                    self._revert_cards(idx1, idx2)

    def _revert_cards(self, idx1, idx2):
        self.reverting_cards = [idx1, idx2]
        self.card_widgets[idx1].do_flip_animation(False, hold_ms=600)
        self.card_widgets[idx2].do_flip_animation(False, self._clear_reverting, hold_ms=600)

    def _show_floating_text(self, text, color):
        lbl = ctk.CTkLabel(self.grid_container, text=text, text_color=color, font=ctk.CTkFont(size=48, weight="bold"))
        lbl.place(relx=0.5, rely=0.5, anchor="center")
        
        steps = 15
        delay = 30
        def float_up(step):
            if step <= steps:
                lbl.place_configure(rely=0.5 - (step * 0.015))
                self.after(delay, lambda: float_up(step + 1))
            else:
                lbl.destroy()
                
        float_up(1)

    def _clear_reverting(self):
        if self.reverting_cards:
            idx1, idx2 = self.reverting_cards
            self.session.flipped[idx1] = False
            self.session.flipped[idx2] = False
            self.reverting_cards = []

    def on_game_over(self, win=True):
        self.timer_running = False
        self.session.state = "over"
        self.controller.audio.stop_bgm()
        
        score = 0
        if win:
            self.controller.audio.play_sfx("match") # winning sound
            self.got_label.configure(text="Level Complete!", text_color="#3cb371")
            score = max(10, int(2000 - (self.elapsed_time * 20) - (self.session.clicks * 15)))
            
            # Star calculation
            stars = "⭐"
            expected_clicks = self.session.total_pairs * 2
            if self.session.clicks <= expected_clicks + 2:
                stars = "⭐⭐⭐"
            elif self.session.clicks <= expected_clicks + 6:
                stars = "⭐⭐"
            self.stars_label.configure(text=stars)
        else:
            self.controller.audio.play_sfx("error")
            self.got_label.configure(text="Game Over!", text_color="#c25a5a")
            self.stars_label.configure(text="❌")
            
        # Save progress
        if self.controller.current_user and win:
            user_id = self.controller.current_user[0]
            self.controller.db.update_progress(user_id, self.mode, self.session.level, self.elapsed_time, self.session.clicks, score)
            
        # Show Game Over Overlay
        self.time_val_label.configure(text=f"Time: {self.elapsed_time:.1f}s | Score: {score}")
        self.gameover_overlay.place(relx=0.5, rely=0.5, anchor="center")

    def update_theme(self, theme):
        self.current_theme = theme
        self.level_label.configure(text_color=theme["text"])
        self.timer_label.configure(text_color=theme["text"])
        self.pause_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        
        self.pause_overlay.configure(fg_color=theme["fg"])
        self.pause_label.configure(text_color=theme["text"])
        self.resume_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        self.restart_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        self.settings_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        
        self.gameover_overlay.configure(fg_color=theme["fg"])
        self.got_label.configure(text_color=theme["text"])
        self.time_val_label.configure(text_color=theme["text"])
        self.next_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        
        for cw in self.card_widgets:
            if hasattr(cw, "set_theme"):
                cw.set_theme(theme)
