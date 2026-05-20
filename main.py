# ---------------------------------------------------------
# main.py — Gestionnaire de pages VoirAnime (Modern UI)
# ---------------------------------------------------------

import tkinter as tk

from ui.home import HomeUI
from ui.episodes import EpisodesUI
from ui.player import PlayerUI
from ui.theme import get_colors, get_theme


class MangaApp:
    """
    Gestionnaire de pages :
    - Home
    - Episodes
    - Player
    Tout s'affiche dans la même fenêtre.
    """

    def __init__(self):
        self.root = tk.Tk()

        # Titre dynamique selon le thème
        theme = get_theme()
        self.root.title(f"VoirAnime — {theme['name']}")

        # Taille + centrage
        self._center_window(1000, 700)

        # Couleur de fond dynamique
        self.root.configure(bg=get_colors()["bg_dark"])

        # Page courante
        self.current_page = None

        # Historique des pages
        self.history = []

        # Page d'accueil
        self.show_home()

    # -----------------------------------------------------
    # Centrage de la fenêtre
    # -----------------------------------------------------

    def _center_window(self, width, height):
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()

        x = (screen_w // 2) - (width // 2)
        y = (screen_h // 2) - (height // 2)

        self.root.geometry(f"{width}x{height}+{x}+{y}")

    # -----------------------------------------------------
    # Gestion du changement de page
    # -----------------------------------------------------

    def _switch_page(self, new_page):
        if self.current_page:
            self.history.append(self.current_page.__class__.__name__)
            self.current_page.destroy()

        self.current_page = new_page
        self.current_page.pack(fill="both", expand=True)

    # -----------------------------------------------------
    # Fonction RETOUR
    # -----------------------------------------------------

    def go_back(self):
        if not self.history:
            return self.show_home()

        last = self.history.pop()

        if last == "HomeUI":
            self.show_home()

        elif last == "EpisodesUI":
            page = self.current_page
            self.open_episodes(
                {"title": page.title_clean, "url": page.manga["url"]},
                page.title_clean
            )

        elif last == "PlayerUI":
            self.show_home()

        else:
            self.show_home()

    # -----------------------------------------------------
    # Pages
    # -----------------------------------------------------

    def show_home(self):
        self._switch_page(HomeUI(self.root, self))

    def open_episodes(self, manga_dict, title_clean):
        self._switch_page(EpisodesUI(self.root, self, manga_dict, title_clean))

    def open_player(self, url, episodes, index, title_clean):

        # 1. Si l’URL n’est pas VoirAnime → on recharge depuis la liste
        if "voiranime" not in url:
            if episodes and 0 <= index < len(episodes):
                url = episodes[index]["url"]

        # 2. On enlève les paramètres
        if "?" in url:
            url = url.split("?")[0]

        # 3. On ouvre le player interne
        self._switch_page(PlayerUI(self.root, self, url, episodes, index, title_clean))


    # -----------------------------------------------------
    # Lancement
    # -----------------------------------------------------

    def run(self):
        self.root.mainloop()

    # -----------------------------------------------------
    # Application du thème
    # -----------------------------------------------------

    def apply_theme_to_root(self):
        theme = get_theme()
        self.root.configure(bg=get_colors()["bg_dark"])
        self.root.title(f"VoirAnime — {theme['name']}")


if __name__ == "__main__":
    app = MangaApp()
    app.run()
