# ---------------------------------------------------------
# episodes.py — Version stable + scroll infini épisodes
# ---------------------------------------------------------

import tkinter as tk
from tkinter import messagebox
import threading

from core.scraper import get_episodes, is_film
from core.images import load_image
from core.resume import get_resume
from core.watched import is_episode_watched

from ui.widgets import ScrollableFrame, HoverFrame, AnimeButton
from ui.theme import get_colors


def one_line(text: str, max_len=50):
    return text if len(text) <= max_len else text[:max_len - 1] + "…"


class EpisodesUI(tk.Frame):

    def __init__(self, root, app, manga_dict, title_clean, from_player=False):
        self.colors = get_colors()

        super().__init__(root, bg=self.colors["bg_dark"])

        self.root = root
        self.app = app
        self.manga = manga_dict
        self.title_clean = title_clean
        self.from_player = from_player

        # Liste complète des épisodes
        self.episodes = []
        # Index du prochain épisode à afficher
        self._next_ep_index = 0
        self._loading_more = False
        self.scroll = None

        # -----------------------------------------------------
        # HEADER
        # -----------------------------------------------------
        header = tk.Frame(self, bg=self.colors["bg_dark"])
        header.pack(fill="x", pady=5)

        AnimeButton(header, text="← Retour", command=self.app.go_back).pack(side="left", padx=10, pady=5)

        tk.Label(
            header,
            text=title_clean,
            font=("Segoe UI", 16, "bold"),
            fg=self.colors["text_primary"],
            bg=self.colors["bg_dark"]
        ).pack(side="left", padx=10)

        # -----------------------------------------------------
        # POSTER
        # -----------------------------------------------------
        self.poster_container = tk.Frame(self, bg=self.colors["bg_dark"])
        self.poster_container.pack(pady=5)

        img = load_image(title_clean, size=(180, 240))
        self.poster_label = tk.Label(self.poster_container, image=img, bg=self.colors["bg_dark"])
        self.poster_label.pack()
        self.img_ref = img

        # Label VF
        if "(VF)" in self.title_clean.upper():
            tk.Label(
                self.poster_container,
                text="VF",
                font=("Segoe UI", 10, "bold"),
                fg="white",
                bg=self.colors["accent"],
                padx=8,
                pady=2
            ).pack(pady=(4, 0))

        # -----------------------------------------------------
        # REPRISE
        # -----------------------------------------------------
        self.resume_frame = None
        self._build_resume_section()

        # -----------------------------------------------------
        # LOADING
        # -----------------------------------------------------
        self.loading_label = tk.Label(
            self,
            text="Chargement des épisodes...",
            font=("Segoe UI", 12),
            fg=self.colors["text_secondary"],
            bg=self.colors["bg_dark"]
        )
        self.loading_label.pack(pady=10)

        threading.Thread(target=self._load_episodes_thread, daemon=True).start()

    # ---------------------------------------------------------
    # SECTION REPRISE
    # ---------------------------------------------------------

    def _build_resume_section(self):
        if self.resume_frame:
            self.resume_frame.destroy()

        resume = get_resume(self.manga["url"])
        if not resume:
            self.resume_frame = None
            self.resume_data = None
            return

        self.resume_frame = tk.Frame(self, bg=self.colors["bg_dark"])
        self.resume_frame.pack(fill="x", pady=10)
        resume_index = resume.get("index", 0)
        episode_url = get_episodes(self.manga["url"])[resume_index]["url"]

        # Sécurisation
        if not episode_url or "voiranime" not in episode_url:
            episodes = get_episodes(self.manga["url"])
            if episodes and 0 <= resume_index < len(episodes):
                episode_url = episodes[resume_index]["url"]
            else:
                episode_url = self.manga["url"]

        AnimeButton(
            self.resume_frame,
            text="▶️ Continuer la lecture",
            command=lambda: self.app.open_player(
                episode_url,
                None,
                resume_index,
                self.title_clean
            )
        ).pack(side="left", padx=10)

        self.resume_data = resume

    # ---------------------------------------------------------
    # CHARGEMENT ÉPISODES
    # ---------------------------------------------------------

    def _load_episodes_thread(self):
        episodes = get_episodes(self.manga["url"])
        self.root.after(0, lambda: self._display_episodes(episodes))

    def _display_episodes(self, episodes):
        self.loading_label.destroy()

        if not episodes:
            tk.Label(
                self,
                text="Aucun épisode trouvé.",
                font=("Segoe UI", 12),
                fg=self.colors["text_secondary"],
                bg=self.colors["bg_dark"]
            ).pack(pady=20)
            return

        self.episodes = episodes

        # Film → ouvrir direct
        if is_film(episodes) and not self.from_player:
            self.app.open_player(
                episodes[0]["url"],
                episodes,
                0,
                self.title_clean
            )
            return

        # Scroll infini sur les épisodes
        self.scroll = ScrollableFrame(self, bg=self.colors["bg_dark"])
        self.scroll.pack(fill="both", expand=True, padx=10, pady=10)
        self.scroll.canvas.yview_moveto(0)

        # callback quand on arrive en bas
        if hasattr(self.scroll, "set_on_reach_bottom"):
            self.scroll.set_on_reach_bottom(self._load_more_episodes)

        # premier batch
        self._load_more_episodes(initial=True)

    def _load_more_episodes(self, initial=False):
        if self._loading_more:
            return
        if not self.episodes:
            return

        self._loading_more = True

        BATCH_SIZE = 40
        start = self._next_ep_index
        end = min(start + BATCH_SIZE, len(self.episodes))

        for index in range(start, end):
            ep = self.episodes[index]
            self._add_episode_card(self.scroll.scrollable_frame, ep, index)

        self._next_ep_index = end
        self._loading_more = False

    # ---------------------------------------------------------
    # CARTE ÉPISODE
    # ---------------------------------------------------------

    def _add_episode_card(self, parent, ep, index):
        card = HoverFrame(parent, bg=self.colors["bg_card"])
        card.pack(fill="x", pady=6)

        def open_ep(_event=None):
            # Pas de reprise → ouvrir direct
            if not hasattr(self, "resume_data") or self.resume_data is None:
                return self._open_episode_direct(ep, index)

            resume_index = self.resume_data.get("index", 0)

            # Même épisode → ouvrir direct
            if resume_index == index:
                return self._open_episode_direct(ep, index)

            # Pop‑up
            answer = messagebox.askyesno(
                "Continuer la lecture ?",
                f"Tu as déjà commencé l'épisode {resume_index + 1}.\n"
                f"Veux‑tu continuer cet épisode ?\n\n"
                f"Oui = Continuer\nNon = Recommencer celui que tu viens de cliquer"
            )

            if answer:
                safe_url = self.episodes[resume_index]["url"]
                self.app.open_player(
                    safe_url,
                    self.episodes,
                    resume_index,
                    self.title_clean
                )
            else:
                self._open_episode_direct(ep, index)

        card.bind("<Button-1>", open_ep)

        # Titre + statut "vu"
        title_frame = tk.Frame(card, bg=self.colors["bg_card"])
        title_frame.pack(side="left", padx=10, pady=10)

        if is_episode_watched(self.manga["url"], index):
            tk.Label(
                title_frame,
                text="✔ Vu",
                font=("Segoe UI", 9, "bold"),
                fg="white",
                bg="#2e7d32",
                padx=6,
                pady=2
            ).pack(anchor="w")

        tk.Label(
            title_frame,
            text=one_line(ep["title"], 50),
            font=("Segoe UI", 12, "bold"),
            fg=self.colors["text_primary"],
            bg=self.colors["bg_card"],
            anchor="w"
        ).pack(anchor="w")

    # ---------------------------------------------------------
    # OUVERTURE DIRECTE
    # ---------------------------------------------------------

    def _open_episode_direct(self, ep, index):
        self.app.open_player(
            ep["url"],
            self.episodes,
            index,
            self.title_clean
        )
