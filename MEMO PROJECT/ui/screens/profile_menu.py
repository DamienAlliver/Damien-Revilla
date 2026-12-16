import customtkinter as ctk
import hashlib
import json
import os

class ProfileMenu(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        self.title_label = ctk.CTkLabel(
            self, 
            text="Profile", 
            font=ctk.CTkFont(size=48, weight="bold")
        )
        self.title_label.pack(pady=(50, 30))
        
        # Two modes: Logged in OR Not logged in
        self.content_frame = ctk.CTkFrame(self)
        self.content_frame.pack(pady=20, padx=50, fill="both", expand=True)
        
        self.not_logged_in_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.logged_in_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        
        self._setup_not_logged_in()
        self._setup_logged_in()

        self.back_btn = ctk.CTkButton(
            self, 
            text="Back to Main Menu", 
            command=lambda: self.controller.show_screen("MainMenu"),
            font=ctk.CTkFont(size=20),
            height=50
        )
        self.back_btn.pack(side="bottom", pady=40)

    def _setup_not_logged_in(self):
        # Login
        self.login_label = ctk.CTkLabel(self.not_logged_in_frame, text="Login or Create Account", font=ctk.CTkFont(size=24))
        self.login_label.pack(pady=10)
        
        self.username_entry = ctk.CTkEntry(self.not_logged_in_frame, placeholder_text="Username", width=300)
        self.username_entry.pack(pady=10)
        
        self.pass_frame = ctk.CTkFrame(self.not_logged_in_frame, fg_color="transparent")
        self.pass_frame.pack(pady=10)
        self.pass_entry = ctk.CTkEntry(self.pass_frame, placeholder_text="Password", show="*", width=260)
        self.pass_entry.pack(side="left", padx=(0, 5))
        self.pass_toggle_btn = ctk.CTkButton(self.pass_frame, text="👁", width=35, command=self.toggle_pass_vis)
        self.pass_toggle_btn.pack(side="right")
        
        self.error_label = ctk.CTkLabel(self.not_logged_in_frame, text="", text_color="#e83f6f")
        self.error_label.pack(pady=5)
        
        self.login_btn = ctk.CTkButton(self.not_logged_in_frame, text="Login", command=self.do_login, width=300)
        self.login_btn.pack(pady=5)
        
        self.register_btn = ctk.CTkButton(self.not_logged_in_frame, text="Create Account", command=self.do_register, width=300, fg_color="#2B7B3B", hover_color="#1F5A2A")
        self.register_btn.pack(pady=5)
        
        # Guest
        self.guest_label = ctk.CTkLabel(self.not_logged_in_frame, text="Or continue as guest", font=ctk.CTkFont(size=20))
        self.guest_label.pack(pady=(30, 10))
        
        self.guest_entry = ctk.CTkEntry(self.not_logged_in_frame, placeholder_text="Nickname", width=300)
        self.guest_entry.pack(pady=10)
        
        self.guest_btn = ctk.CTkButton(self.not_logged_in_frame, text="Create New Guest", command=self.do_guest, width=300, fg_color="#A36B2B", hover_color="#825523")
        self.guest_btn.pack(pady=5)
        
        self.login_guest_btn = ctk.CTkButton(self.not_logged_in_frame, text="Login as Guest", command=self.do_login_guest, width=300, fg_color="#A36B2B", hover_color="#825523")
        self.login_guest_btn.pack(pady=5)

    def _setup_logged_in(self):
        self.welcome_label = ctk.CTkLabel(self.logged_in_frame, text="Welcome, User!", font=ctk.CTkFont(size=32))
        self.welcome_label.pack(pady=(30, 10))
        
        self.status_label = ctk.CTkLabel(self.logged_in_frame, text="Account Type: Full", font=ctk.CTkFont(size=20))
        self.status_label.pack(pady=10)
        
        self.logout_btn = ctk.CTkButton(self.logged_in_frame, text="Logout / Switch Account", command=self.do_logout, width=300, fg_color="#A33B3B", hover_color="#822F2F")
        self.logout_btn.pack(pady=20)
        
        # Convert guest to full account
        self.convert_frame = ctk.CTkFrame(self.logged_in_frame, fg_color="transparent")
        
        self.conv_label = ctk.CTkLabel(self.convert_frame, text="Convert Guest to Full Account", font=ctk.CTkFont(size=20))
        self.conv_label.pack(pady=10)
        self.conv_user = ctk.CTkEntry(self.convert_frame, placeholder_text="New Username", width=300)
        self.conv_user.pack(pady=5)
        self.conv_pass_frame = ctk.CTkFrame(self.convert_frame, fg_color="transparent")
        self.conv_pass_frame.pack(pady=5)
        self.conv_pass = ctk.CTkEntry(self.conv_pass_frame, placeholder_text="New Password", show="*", width=260)
        self.conv_pass.pack(side="left", padx=(0, 5))
        self.conv_pass_toggle_btn = ctk.CTkButton(self.conv_pass_frame, text="👁", width=35, command=self.toggle_conv_pass_vis)
        self.conv_pass_toggle_btn.pack(side="right")
        
        self.conv_error_label = ctk.CTkLabel(self.convert_frame, text="", text_color="#e83f6f")
        self.conv_error_label.pack(pady=5)
        
        self.convert_btn = ctk.CTkButton(self.convert_frame, text="Convert", command=self.do_convert, width=300)
        self.convert_btn.pack(pady=10)

    def on_show(self):
        self.not_logged_in_frame.pack_forget()
        self.logged_in_frame.pack_forget()
        self.convert_frame.pack_forget()
        
        if self.controller.current_user:
            user = self.controller.current_user
            self.welcome_label.configure(text=f"Welcome, {user[1]}!")
            is_guest = user[3]
            if is_guest:
                self.status_label.configure(text="Account Type: Guest")
                self.convert_frame.pack(pady=20)
            else:
                self.status_label.configure(text="Account Type: Full Account")
            
            self.logged_in_frame.pack(fill="both", expand=True)
        else:
            self.not_logged_in_frame.pack(fill="both", expand=True)

    def toggle_pass_vis(self):
        self.pass_visible = getattr(self, "pass_visible", False)
        self.pass_visible = not self.pass_visible
        self.pass_entry.configure(show="" if self.pass_visible else "*")
        
    def toggle_conv_pass_vis(self):
        self.conv_pass_visible = getattr(self, "conv_pass_visible", False)
        self.conv_pass_visible = not self.conv_pass_visible
        self.conv_pass.configure(show="" if self.conv_pass_visible else "*")

    def _save_session(self, user_id):
        with open("session.json", "w") as f:
            json.dump({"user_id": user_id}, f)

    def do_login(self):
        username = self.username_entry.get().strip()
        password = self.pass_entry.get().strip()
        
        if not username or not password:
            self.error_label.configure(text="Please fill in all fields.", text_color="#e83f6f")
            return
            
        hashed_pw = hashlib.sha256(password.encode()).hexdigest()
        user = self.controller.db.get_user_by_username(username)
        
        if user and (user[2] == hashed_pw or user[2] == password):
            self.controller.set_current_user(user)
            self._save_session(user[0])
            self.error_label.configure(text="")
            self.on_show()
        else:
            self.error_label.configure(text="Invalid username or password.", text_color="#e83f6f")

    def do_register(self):
        username = self.username_entry.get().strip()
        password = self.pass_entry.get().strip()
        
        if not username or not password:
            self.error_label.configure(text="Please fill in all fields.", text_color="#e83f6f")
            return
            
        if " " in username or len(username) < 3:
            self.error_label.configure(text="Username >= 3 chars without spaces.", text_color="#e83f6f")
            return
            
        if len(password) < 4:
            self.error_label.configure(text="Password must be at least 4 chars.", text_color="#e83f6f")
            return
            
        user_id = self.controller.db.create_user(username, password)
        if user_id:
            user = self.controller.db.get_user_by_username(username)
            self.controller.set_current_user(user)
            self._save_session(user[0])
            self.error_label.configure(text="")
            self.on_show()
        else:
            self.error_label.configure(text="Username already exists.", text_color="#e83f6f")

    def do_guest(self):
        nickname = self.guest_entry.get().strip()
        if not nickname:
            self.error_label.configure(text="Please enter a nickname.", text_color="#e83f6f")
            return
            
        if len(nickname) < 3 or " " in nickname:
            self.error_label.configure(text="Nickname >= 3 chars without spaces.", text_color="#e83f6f")
            return

        try:
            user_id = self.controller.db.create_guest(nickname)
            if user_id:
                user = self.controller.db.get_user_by_username(nickname)
                self.controller.set_current_user(user)
                self._save_session(user[0])
                self.error_label.configure(text="")
                self.on_show()
        except Exception:
            self.error_label.configure(text="Nickname might be taken. Try another.", text_color="#e83f6f")

    def do_login_guest(self):
        nickname = self.guest_entry.get().strip()
        if not nickname:
            self.error_label.configure(text="Please enter a nickname.", text_color="#e83f6f")
            return
            
        user = self.controller.db.get_user_by_username(nickname)
        if user and user[3]: 
            self.controller.set_current_user(user)
            self._save_session(user[0])
            self.error_label.configure(text="")
            self.on_show()
        else:
            self.error_label.configure(text="Guest nickname not found.", text_color="#e83f6f")

    def do_logout(self):
        self.controller.save_settings()
        self.controller.set_current_user(None)
        
        if os.path.exists("session.json"):
            os.remove("session.json")
            
        self.username_entry.delete(0, 'end')
        self.pass_entry.delete(0, 'end')
        self.guest_entry.delete(0, 'end')
        self.conv_user.delete(0, 'end')
        if hasattr(self, 'conv_pass'): 
            self.conv_pass.delete(0, 'end')
            
        self.error_label.configure(text="")
        if hasattr(self, 'conv_error_label'): 
            self.conv_error_label.configure(text="")
            
        self.on_show()

    def do_convert(self):
        new_user = self.conv_user.get().strip()
        new_pass = self.conv_pass.get().strip()
        
        if not new_user or not new_pass:
            self.conv_error_label.configure(text="Please fill in both fields.", text_color="#e83f6f")
            return
            
        if " " in new_user or len(new_user) < 3:
            self.conv_error_label.configure(text="Username >= 3 chars without spaces.", text_color="#e83f6f")
            return
            
        if len(new_pass) < 4:
            self.conv_error_label.configure(text="Password must be at least 4 chars.", text_color="#e83f6f")
            return
            
        success = self.controller.db.convert_guest_to_user(
            self.controller.current_user[0], new_user, new_pass
        )
        if success:
            user = self.controller.db.get_user_by_username(new_user)
            self.controller.set_current_user(user)
            self._save_session(user[0])
            self.conv_error_label.configure(text="")
            self.on_show()
        else:
            self.conv_error_label.configure(text="Username taken or conversion failed.", text_color="#e83f6f")

    def update_theme(self, theme):
        self.title_label.configure(text_color=theme["text"])
        self.login_label.configure(text_color=theme["text"])
        self.guest_label.configure(text_color=theme["text"])
        self.welcome_label.configure(text_color=theme["text"])
        self.status_label.configure(text_color=theme["text"])
        self.conv_label.configure(text_color=theme["text"])
        
        self.login_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        self.register_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        self.guest_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        if hasattr(self, "login_guest_btn"):
            self.login_guest_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        self.update_btn_if_exists("pass_toggle_btn", theme)
        self.update_btn_if_exists("conv_pass_toggle_btn", theme)
        
        self.convert_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        self.back_btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
        
        self.content_frame.configure(fg_color=theme["fg"])

    def update_btn_if_exists(self, attr_name, theme):
        if hasattr(self, attr_name):
            btn = getattr(self, attr_name)
            btn.configure(fg_color=theme["btn"], hover_color=theme["btn_hover"], text_color="#ffffff")
