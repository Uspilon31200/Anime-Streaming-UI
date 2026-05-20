# ---------------------------------------------------------
# images.py — Récupération des miniatures Anime (Modern UI)
# Compatible thèmes + logos + posters locaux
# ---------------------------------------------------------

import io
import re
import os
import unicodedata
import requests
from PIL import Image, ImageTk

from .settings import HEADERS, DEFAULT_POSTER, REQUEST_TIMEOUT
from ui.theme import get_colors, get_logo_path


# ---------------------------------------------------------
# Cache interne
# ---------------------------------------------------------

_CACHE = {}


# ---------------------------------------------------------
# Normalisation du titre
# ---------------------------------------------------------

def _normalize(text: str) -> str:
    """Supprime les accents et normalise le texte."""
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()


def _clean_title(title: str) -> str:
    t = title
    t = re.sub(r"\(VF\)|\(VOSTFR\)", "", t, flags=re.IGNORECASE)
    t = re.sub(r"épisode\s*\d+.*", "", t, flags=re.IGNORECASE)
    t = re.sub(r"saison\s*\d+.*", "", t, flags=re.IGNORECASE)
    t = t.strip()
    return _normalize(t)


# ---------------------------------------------------------
# API externes (Jikan / Kitsu / Anilist)
# ---------------------------------------------------------

def get_image_jikan(title: str) -> str | None:
    try:
        url = f"https://api.jikan.moe/v4/anime?q={title}&limit=1"
        r = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        data = r.json()

        if data.get("data"):
            return data["data"][0]["images"]["jpg"]["large_image_url"]

    except Exception:
        return None


def get_image_kitsu(title: str) -> str | None:
    try:
        url = f"https://kitsu.io/api/edge/anime?filter[text]={title}"
        r = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        data = r.json()

        if data.get("data"):
            attrs = data["data"][0].get("attributes", {})
            poster = attrs.get("posterImage") or {}
            return poster.get("original")

    except Exception:
        return None


def get_image_anilist(title: str) -> str | None:
    try:
        query = """
        query ($search: String) {
          Media(search: $search, type: ANIME) {
            coverImage {
              extraLarge
              large
            }
          }
        }
        """

        variables = {"search": title}

        r = requests.post(
            "https://graphql.anilist.co",
            json={"query": query, "variables": variables},
            timeout=REQUEST_TIMEOUT
        )
        response = r.json()

        media = response.get("data", {}).get("Media")

        if media:
            return media["coverImage"].get("extraLarge") or media["coverImage"].get("large")

    except Exception:
        return None


# ---------------------------------------------------------
# Sélection de la meilleure image
# ---------------------------------------------------------

def get_best_image_url(title: str) -> str:
    clean = _clean_title(title)
    return (
        get_image_jikan(clean)
        or get_image_kitsu(clean)
        or get_image_anilist(clean)
        or DEFAULT_POSTER
    )


# ---------------------------------------------------------
# Chargement intelligent d'une image
# ---------------------------------------------------------

def load_image(name_or_path: str, size=(140, 190), raw_path=False) -> ImageTk.PhotoImage:
    """
    Charge une image :
    - raw_path=True → charge directement un fichier (logos)
    - sinon → télécharge via API ou charge DEFAULT_POSTER
    - redimensionne proprement
    - utilise un cache interne
    """

    key = (name_or_path, size, raw_path)
    if key in _CACHE:
        return _CACHE[key]

    # -----------------------------------------------------
    # 1) Chargement direct (logos, fichiers locaux)
    # -----------------------------------------------------
    if raw_path:
        if os.path.exists(name_or_path):
            try:
                img = Image.open(name_or_path).convert("RGBA")
                img = img.resize(size, Image.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                _CACHE[key] = photo
                return photo
            except:
                pass

        # fallback → placeholder
        photo = _placeholder(size)
        _CACHE[key] = photo
        return photo

    # -----------------------------------------------------
    # 2) Chargement via API (posters anime)
    # -----------------------------------------------------
    url = get_best_image_url(name_or_path)

    try:
        if isinstance(url, str) and url.startswith("http"):
            r = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            img = Image.open(io.BytesIO(r.content))
        else:
            img = Image.open(url)

        img = img.resize(size, Image.LANCZOS)
        photo = ImageTk.PhotoImage(img)
        _CACHE[key] = photo
        return photo

    except Exception:
        # fallback → DEFAULT_POSTER
        try:
            img = Image.open(DEFAULT_POSTER).resize(size, Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            _CACHE[key] = photo
            return photo
        except:
            # fallback ultime → placeholder
            photo = _placeholder(size)
            _CACHE[key] = photo
            return photo


# ---------------------------------------------------------
# Placeholder moderne (couleur du thème)
# ---------------------------------------------------------

def _placeholder(size):
    """
    Génère une image vide avec la couleur du thème.
    """
    img = Image.new("RGBA", size, get_colors()["bg_card"])
    return ImageTk.PhotoImage(img)
