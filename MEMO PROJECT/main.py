import customtkinter as ctk
from ui.app_window import AppWindow

def main():
    # Set the general CustomTkinter appearance
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    
    app = AppWindow()
    app.mainloop()

if __name__ == "__main__":
    main()
