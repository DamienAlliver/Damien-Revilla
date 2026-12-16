import customtkinter as ctk
import math

class CardWidget(ctk.CTkFrame):
    def __init__(self, parent, card_id, card_type, click_callback, *args, **kwargs):
        if "fg_color" not in kwargs:
            kwargs["fg_color"] = "transparent"
            
        super().__init__(parent, *args, **kwargs)
        self.card_id = card_id
        self.card_type = card_type
        self.click_callback = click_callback
        
        self.is_face_up = False
        self.is_matched = False
        self._anim_after_id = None
        
        # Default colors
        self.back_color = "#3a7ebf"
        self.hover_color = "#2c6396"
        self.front_color = ["gray90", "gray10"]
        self.matched_color = "#3cb371"
        self.card_border = "#fbc2eb"
        
        self.button = ctk.CTkButton(
            self, 
            text="?", 
            font=ctk.CTkFont(size=32, weight="bold"),
            fg_color=self.back_color,
            hover_color=self.hover_color,
            corner_radius=10,
            command=self._on_click
        )
        self.button.place(relx=0.5, rely=0.5, relwidth=1.0, relheight=1.0, anchor="center")

    def _on_click(self):
        if self.is_matched or self.is_face_up or self._anim_after_id:
            return
        self.click_callback(self.card_id)

    def cancel_animation(self):
        if self._anim_after_id:
            self.after_cancel(self._anim_after_id)
            self._anim_after_id = None
        self._update_face()
        self.button.place_configure(relwidth=1.0)

    def do_flip_animation(self, face_up, after_callback=None, hold_ms=0):
        self.is_face_up = face_up
        if self._anim_after_id:
            self.after_cancel(self._anim_after_id)
        
        steps = 8
        delay = 15 # ms per step
        
        def shrink(step):
            if step <= steps:
                t = step / steps
                rw = max(0.01, math.cos(t * math.pi / 2))
                self.button.place_configure(relwidth=rw)
                self._anim_after_id = self.after(delay, lambda: shrink(step + 1))
            else:
                self._update_face()
                grow(1)
                
        def grow(step):
            if step <= steps:
                t = step / steps
                rw = max(0.01, math.sin(t * math.pi / 2))
                self.button.place_configure(relwidth=rw)
                self._anim_after_id = self.after(delay, lambda: grow(step + 1))
            else:
                self.button.place_configure(relwidth=1.0)
                self._anim_after_id = None
                if after_callback:
                    after_callback()
                    
        def hold():
            if hold_ms > 0:
                self._anim_after_id = self.after(hold_ms, lambda: shrink(0))
            else:
                shrink(0)
                    
        hold()

    def set_theme(self, theme):
        self.back_color = theme["card_back"]
        self.hover_color = theme["btn_hover"]
        self.front_color = theme["card_front"]
        self.matched_color = theme["matched"]
        self.card_border = theme["card_border"]
        self._update_face()

    def _update_face(self):
        if self.is_face_up:
            color = self.matched_color if self.is_matched else self.front_color
            border = 2 if not self.is_matched else 0
            self.button.configure(
                text=str(self.card_type), 
                fg_color=color,
                border_width=border,
                border_color=self.card_border,
                text_color=["black", "white"] if not self.is_matched else "white",
                hover_color=color
            )
        else:
            self.button.configure(
                text="?",
                fg_color=self.back_color,
                border_width=0,
                text_color="white",
                hover_color=self.hover_color
            )

    def set_matched(self):
        self.is_matched = True
        self._update_face()

    def do_match_bounce(self):
        self.set_matched()
        steps = 6
        delay = 20
        def bounce_up(step):
            if step <= steps:
                t = step / steps
                val = 0.5 - (0.1 * math.sin(t * math.pi / 2))
                self.button.place_configure(rely=val)
                self.after(delay, lambda: bounce_up(step + 1))
            else:
                bounce_down(1)
                
        def bounce_down(step):
            if step <= steps:
                t = step / steps
                val = 0.4 + (0.1 * math.sin(t * math.pi / 2))
                self.button.place_configure(rely=val)
                self.after(delay, lambda: bounce_down(step + 1))
            else:
                self.button.place_configure(rely=0.5)
                
        bounce_up(1)
