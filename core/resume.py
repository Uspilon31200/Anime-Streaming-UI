# ---------------------------------------------------------
# resume.py — Système de reprise basé sur M3U8 (A1)
# Version corrigée : sécurité URL + reprise fiable
# ---------------------------------------------------------

import json
import os
from .settings import RESUME_FILE


# ---------------------------------------------------------
# NORMALISATION URL SÉRIE
# ---------------------------------------------------------

def _normalize_serie_url(url: str) -> str:
    """
    Normalise une URL pour identifier la série.
    - Si l'URL pointe vers un épisode (segment final qui commence par 'episode'),
      on enlève ce segment pour remonter à la série.
    - Sinon, on garde l'URL telle quelle.
    """
    u = url.rstrip("/")
    parts = u.split("/")

    if not parts:
        return u

    last = parts[-1].lower()
    if last.startswith("episode"):
        return "/".join(parts[:-1])

    return u


# ---------------------------------------------------------
# NETTOYAGE URL ÉPISODE (IMPORTANT)
# ---------------------------------------------------------

def _clean_episode_url(url: str) -> str:
    """
    Sécurise l'URL de l'épisode :
    - On accepte uniquement les URL VoirAnime
    - On enlève les paramètres inutiles
    - On refuse les URL .mp4 / .m3u8 / locales
    """
    if not isinstance(url, str):
        return ""

    url = url.strip()

    # On ne garde que les URL VoirAnime
    if "voiranime" not in url:
        return ""

    # On enlève les paramètres
    if "?" in url:
        url = url.split("?")[0]

    # On refuse les URL directes de flux
    if url.endswith(".mp4") or url.endswith(".m3u8"):
        return ""

    return url


# ---------------------------------------------------------
# CHARGEMENT COMPLET
# ---------------------------------------------------------

def load_resume_all() -> dict:
    if not os.path.exists(RESUME_FILE):
        return {}
    try:
        with open(RESUME_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, dict):
                return {}

            normalized = {}
            for key, info in data.items():
                nk = _normalize_serie_url(key)
                if not isinstance(info, dict):
                    continue

                # On garde la reprise la plus avancée si doublon
                if nk not in normalized or info.get("time", 0) > normalized[nk].get("time", 0):
                    normalized[nk] = info

            return normalized
    except:
        return {}


# ---------------------------------------------------------
# RÉCUPÉRATION D’UNE REPRISE
# ---------------------------------------------------------

def get_resume(serie_url: str) -> dict | None:
    data = load_resume_all()
    key = _normalize_serie_url(serie_url)
    return data.get(key)


# ---------------------------------------------------------
# SAUVEGARDE D’UNE REPRISE
# ---------------------------------------------------------

def save_resume_entry(serie_url: str, episode_url: str, title: str, m3u8: str, time_ms: int, index: int | None = None):
    if time_ms < 0:
        time_ms = 0

    key = _normalize_serie_url(serie_url)
    data = load_resume_all()

    # Nettoyage de l'URL épisode
    cleaned_episode_url = _clean_episode_url(episode_url)

    data[key] = {
        "title": title,
        "serie_url": key,                   # URL normalisée de la série
        "episode_url": cleaned_episode_url, # URL VoirAnime sécurisée
        "m3u8": m3u8,                       # flux interne (jamais utilisé pour ouvrir)
        "time": int(time_ms),
        "index": index,
    }

    with open(RESUME_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


# ---------------------------------------------------------
# SUPPRESSION D’UNE REPRISE
# ---------------------------------------------------------

def delete_resume_entry(serie_url: str):
    key = _normalize_serie_url(serie_url)
    data = load_resume_all()
    if key in data:
        del data[key]
        with open(RESUME_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)


# ---------------------------------------------------------
# SUPPRESSION TOTALE
# ---------------------------------------------------------

def clear_all_resume():
    if os.path.exists(RESUME_FILE):
        os.remove(RESUME_FILE)
