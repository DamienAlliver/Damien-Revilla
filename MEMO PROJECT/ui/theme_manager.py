class ThemeManager:
    THEMES = {
        "Gradient Modern": {
            "mode": "Light",
            "bg": "#f4f7f6", 
            "fg": "#ffffff", 
            "btn": "#8cc3a3", 
            "btn_hover": "#6fb08a",
            "accent": "#ffcaaf", 
            "card_back": "#a3b1c6", 
            "card_border": "#d1d9e6",
            "card_front": "#fdfdfd",
            "matched": "#b2e2b2", 
            "text": "#4a4a4a"
        },
        "Neon": {
            "mode": "Dark",
            "bg": "#0c0a20", 
            "fg": "#1a1638",
            "btn": "#e83f6f", 
            "btn_hover": "#ff4d6d",
            "accent": "#00f5d4", 
            "card_back": "#3a0ca3", 
            "card_border": "#00f5d4",
            "card_front": "#151030",
            "matched": "#fbb02d",
            "text": "#e0e0e0"
        },
        "Futuristic": {
            "mode": "Dark",
            "bg": "#1e2124", 
            "fg": "#282b30",
            "btn": "#42b883", 
            "btn_hover": "#36996b",
            "accent": "#f39c12", 
            "card_back": "#36393e",
            "card_border": "#424549",
            "card_front": "#2c2f33",
            "matched": "#f2a900",
            "text": "#b9bbbe"
        }
    }

    @staticmethod
    def get_theme(name):
        return ThemeManager.THEMES.get(name, ThemeManager.THEMES["Gradient Modern"])
