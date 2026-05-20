# ---------------------------------------------------------
# watched.py — Gestion des épisodes vus
# Stocké dans watched.json à la racine du projet
# ---------------------------------------------------------

import json
import os

FILE_PATH = "watched.json"


# ---------------------------------------------------------
# Chargement du fichier
# ---------------------------------------------------------
def load_watched():
    if not os.path.exists(FILE_PATH):
        return {}

    try:
        with open(FILE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


# ---------------------------------------------------------
# Sauvegarde du fichier
# ---------------------------------------------------------
def save_watched(data):
    try:
        with open(FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except:
        pass


# ---------------------------------------------------------
# Marquer un épisode comme vu
# ---------------------------------------------------------
def mark_episode_watched(serie_url: str, index: int):
    if index is None:
        return

    data = load_watched()

    if serie_url not in data:
        data[serie_url] = {}

    data[serie_url][str(index)] = True

    save_watched(data)


# ---------------------------------------------------------
# Vérifier si un épisode est vu
# ---------------------------------------------------------
def is_episode_watched(serie_url: str, index: int) -> bool:
    if index is None:
        return False

    data = load_watched()

    return data.get(serie_url, {}).get(str(index), False)
