# ---------------------------------------------------------
# SETTINGS — Constantes globales du projet
# Style : Dark Anime (C3)
# ---------------------------------------------------------

from pathlib import Path

# Base
BASE_URL = "https://v6.voiranime.com"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = PROJECT_ROOT / "assets"
DEFAULT_POSTER = ASSETS_DIR / "default_poster.png"

# Headers pour scraping
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "fr-FR,fr;q=0.9"
}

# Fichier de reprise
RESUME_FILE = PROJECT_ROOT / "resume.json"

# Réseau
REQUEST_TIMEOUT = 6

# Couleurs UI (Dark Anime)
COLORS = {
    "bg_dark": "#0d0d0f",
    "bg_card": "#16161a",
    "bg_hover": "#1f1f25",
    "accent": "#ff3d5e",
    "accent_hover": "#ff5f7a",
    "text_primary": "#ffffff",
    "text_secondary": "#c7c7d1",
    "border": "#2a2a32",
    "bg_input": "#1a1a20",
    "shadow": "#000000",
    "success": "#3ddc84",
    "warning": "#ffb347",
    "error": "#ff4b5c",
}
