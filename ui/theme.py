# ---------------------------------------------------------
# theme.py — Système de thèmes + logos
# ---------------------------------------------------------

import json
import os

LOGO_DIR = "assets/logos"
THEME_FILE = "theme.json"

# ---------------------------------------------------------
# Définition des 3 thèmes
# ---------------------------------------------------------

THEMES = {
    "dark_anime": {
        "name": "Dark Anime",
        "colors": {
            "bg_dark": "#0A0A12",
            "bg_card": "#151520",
            "bg_hover": "#1E1E2A",
            "text_primary": "#FFFFFF",
            "text_secondary": "#A0A0B8",
            "accent": "#7C4DFF",
            "accent_hover": "#9F6BFF",
            "border": "#2A2A3A",
            "error": "#FF4D4D",
            "shadow": "#00000040"
        },
        "logo": "logo_dark_anime.png"
    },

    "netflix": {
        "name": "Netflix",
        "colors": {
            "bg_dark": "#000000",
            "bg_card": "#111111",
            "bg_hover": "#1A1A1A",
            "text_primary": "#FFFFFF",
            "text_secondary": "#CCCCCC",
            "accent": "#E50914",
            "accent_hover": "#F6121D",
            "border": "#333333",
            "error": "#FF4D4D",
            "shadow": "#00000060"
        },
        "logo": "logo_netflix.png"
    },

        "manga": {
            "name": "Manga Brush",
            "colors": {
                "bg_dark": "#0D0D0D",
                "bg_card": "#1A1A1A",
                "bg_hover": "#262626",
                "text_primary": "#FFFFFF",
                "text_secondary": "#CCCCCC",
                "accent": "#D32F2F",
                "accent_hover": "#F44336",
                "border": "#444444",
                "error": "#FF4D4D",
                "shadow": "#00000050"
            },
            "logo": "logo_manga.png"
        }

}

# ---------------------------------------------------------
# Chargement du thème actuel
# ---------------------------------------------------------

def load_theme():
    if not os.path.exists(THEME_FILE):
        return "dark_anime"

    try:
        with open(THEME_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if data.get("theme") in THEMES:
                return data["theme"]
    except:
        pass

    return "dark_anime"


CURRENT_THEME = load_theme()

# ---------------------------------------------------------
# Sauvegarde du thème choisi
# ---------------------------------------------------------

def save_theme(theme_key: str):
    with open(THEME_FILE, "w", encoding="utf-8") as f:
        json.dump({"theme": theme_key}, f, indent=4)

# ---------------------------------------------------------
# Fonctions utilitaires
# ---------------------------------------------------------

def get_colors():
    """Retourne les couleurs du thème actif."""
    return THEMES[CURRENT_THEME]["colors"]

def get_theme():
    """Retourne le thème complet (nom, couleurs, logo)."""
    return THEMES[CURRENT_THEME]

def get_logo_path():
    """Retourne le chemin du logo du thème actif."""
    return os.path.join(LOGO_DIR, THEMES[CURRENT_THEME]["logo"])

# ---------------------------------------------------------
# Application du thème
# ---------------------------------------------------------

def apply_theme(theme_key: str):
    """
    Change le thème global et sauvegarde.
    """
    global CURRENT_THEME

    if theme_key not in THEMES:
        return

    CURRENT_THEME = theme_key
    save_theme(theme_key)
