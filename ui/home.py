# ---------------------------------------------------------
# home.py — Page d'accueil + Reprendre la lecture
# Version modernisée + Thèmes + Logo dynamique + Scroll infini
# ---------------------------------------------------------

import tkinter as tk
import threading

from core.resume import load_resume_all, delete_resume_entry, clear_all_resume
from core.images import load_image
from core.scraper import search_manga_lazy, get_episodes, is_film
from ui.widgets import ScrollableFrame, HorizontalScrollFrame, HoverFrame, AnimeButton
from ui.theme import get_colors, get_logo_path, apply_theme, THEMES


# ---------------------------------------------------------
# UTILITAIRE : limiter un texte à 1 seule ligne
# ---------------------------------------------------------
def one_line(text: str, max_len=40):
    return text if len(text) <= max_len else text[:max_len - 1] + "…"


class HomeUI(tk.Frame):

    def __init__(self, root, app):
        self.colors = get_colors()

        super().__init__(root, bg=self.colors["bg_dark"])
        self.root = root
        self.app = app

        self.container = tk.Frame(self, bg=self.colors["bg_dark"])
        self.container.pack(fill="both", expand=True)

        self.resume_frame = None
        self.resume_content_frame = None
        self.resume_collapsed = False

        # Lazy loading state
        self._results_iter = None
        self._loading_more = False

        self.build_header()
        self.build_search_bar()

        # Résultats
        self.results = ScrollableFrame(self.container, bg=self.colors["bg_dark"])
        self.results.pack(fill="both", expand=True, padx=10, pady=10)

        # Scroll infini
        if hasattr(self.results, "set_on_reach_bottom"):
            self.results.set_on_reach_bottom(self._load_more_results)

        # Loader
        self.loading_label = None

        # Section Reprendre
        self.build_resume_section()

    # -----------------------------------------------------
    # HEADER + LOGO + BOUTON THÈME
    # -----------------------------------------------------

    def build_header(self):
        header = tk.Frame(self.container, bg=self.colors["bg_dark"])
        header.pack(fill="x", pady=(10, 5))

        # Logo dynamique
        logo_path = get_logo_path()
        logo_img = load_image(logo_path, size=(280, 80), raw_path=True)

        self.logo_label = tk.Label(header, image=logo_img, bg=self.colors["bg_dark"])
        self.logo_label.image = logo_img
        self.logo_label.pack(side="left", padx=10)

        # Bouton Thème
        theme_btn = tk.Button(
            header,
            text="🎨 Thème",
            command=self.open_theme_menu,
            bg=self.colors["bg_card"],
            fg=self.colors["text_primary"],
            activebackground=self.colors["bg_hover"],
            activeforeground=self.colors["text_primary"],
            relief="flat",
            bd=0,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2"
        )
        theme_btn.pack(side="right", padx=10)

    # -----------------------------------------------------
    # BARRE DE RECHERCHE
    # -----------------------------------------------------

    def build_search_bar(self):
        bar = tk.Frame(self.container, bg=self.colors["bg_dark"])
        bar.pack(fill="x", pady=(5, 5))

        self.search_var = tk.StringVar()

        entry = tk.Entry(
            bar,
            textvariable=self.search_var,
            font=("Segoe UI", 12),
            bg=self.colors["bg_card"],
            fg=self.colors["text_primary"],
            insertbackground=self.colors["text_primary"],
            relief="flat",
            width=40
        )
        entry.pack(side="left", padx=10, ipady=6)
        entry.bind("<Return>", lambda e: self.search())

        # FILTRES
        self.filter_film = tk.BooleanVar()
        self.filter_serie = tk.BooleanVar()
        self.filter_vf = tk.BooleanVar()
        self.filter_vostfr = tk.BooleanVar()

        filters = tk.Frame(bar, bg=self.colors["bg_dark"])
        filters.pack(side="left", padx=10)

        tk.Checkbutton(filters, text="Films", variable=self.filter_film,
                       bg=self.colors["bg_dark"], fg=self.colors["text_secondary"],
                       selectcolor=self.colors["bg_card"]).pack(side="left", padx=5)

        tk.Checkbutton(filters, text="Séries", variable=self.filter_serie,
                       bg=self.colors["bg_dark"], fg=self.colors["text_secondary"],
                       selectcolor=self.colors["bg_card"]).pack(side="left", padx=5)

        tk.Checkbutton(filters, text="VF", variable=self.filter_vf,
                       bg=self.colors["bg_dark"], fg=self.colors["text_secondary"],
                       selectcolor=self.colors["bg_card"]).pack(side="left", padx=5)

        tk.Checkbutton(filters, text="VOSTFR", variable=self.filter_vostfr,
                       bg=self.colors["bg_dark"], fg=self.colors["text_secondary"],
                       selectcolor=self.colors["bg_card"]).pack(side="left", padx=5)

        AnimeButton(bar, text="Rechercher", command=self.search).pack(side="left", padx=10)

    # -----------------------------------------------------
    # SECTION REPRENDRE LA LECTURE
    # -----------------------------------------------------

    def build_resume_section(self):
        if self.resume_frame:
            self.resume_frame.destroy()
            self.resume_frame = None
            self.resume_content_frame = None

        data = load_resume_all()
        if not data:
            return

        self.resume_frame = tk.Frame(self.container, bg=self.colors["bg_dark"])
        self.resume_frame.pack(fill="x", padx=10, pady=(10, 0), before=self.results)

        header = tk.Frame(self.resume_frame, bg=self.colors["bg_dark"])
        header.pack(fill="x")

        tk.Label(header, text="Reprendre la lecture",
                 font=("Segoe UI", 16, "bold"),
                 fg=self.colors["text_primary"],
                 bg=self.colors["bg_dark"]).pack(side="left", padx=5)

        AnimeButton(header, text="Tout effacer",
                    command=lambda: (clear_all_resume(), self.build_resume_section()),
                    bg=self.colors["border"]).pack(side="right", padx=10)

        self.toggle_btn = tk.Button(
            header, text="▾", command=self.toggle_resume_section,
            bg=self.colors["bg_dark"], fg=self.colors["text_secondary"],
            bd=0, font=("Segoe UI", 12, "bold")
        )
        self.toggle_btn.pack(side="right", padx=5)

        self.resume_content_frame = tk.Frame(self.resume_frame, bg=self.colors["bg_dark"])
        self.resume_content_frame.pack(fill="x")

        scroll = HorizontalScrollFrame(self.resume_content_frame, height=260, bg=self.colors["bg_dark"])
        scroll.pack(fill="x", padx=20, pady=(0, 20))

        inner = scroll.inner

        for serie_url, info in data.items():
            title_display = one_line(info["title"], 40)
            episode_url = info.get("episode_url") or serie_url

            card = HoverFrame(inner, bg=self.colors["bg_card"], width=180, height=260)
            card.pack_propagate(False)
            card.pack(side="left", padx=8)

            img = load_image(info["title"])
            img_label = tk.Label(card, image=img, bg=self.colors["bg_card"])
            img_label.image = img
            img_label.pack(pady=(8, 4))

            tk.Label(card, text=title_display,
                     font=("Segoe UI", 10, "bold"),
                     fg=self.colors["text_primary"],
                     bg=self.colors["bg_card"],
                     anchor="w", wraplength=160).pack(pady=(0, 4), fill="x")

            AnimeButton(card, text="▶ Continuer",
                        command=lambda ep=episode_url, t=info["title"]:
                        self.app.open_player(ep, None, None, t)).pack(pady=(0, 4))

            delete_btn = tk.Button(
                card, text="✕",
                command=lambda u=serie_url: (delete_resume_entry(u), self.build_resume_section()),
                bg=self.colors["border"], fg="white", bd=0, font=("Segoe UI", 8, "bold")
            )
            delete_btn.place(x=150, y=5)

            # Vérifier si c'est un film
            episodes = get_episodes(serie_url)
            if not is_film(episodes):
                card.bind("<Button-1>",
                          lambda e, u=serie_url, t=info["title"]:
                          self.app.open_episodes({"title": t, "url": u}, t))

        if self.resume_collapsed:
            self.resume_content_frame.forget()
            self.toggle_btn.config(text="▸")

    def toggle_resume_section(self):
        self.resume_collapsed = not self.resume_collapsed
        if self.resume_collapsed:
            self.resume_content_frame.forget()
            self.toggle_btn.config(text="▸")
        else:
            self.resume_content_frame.pack(fill="x")
            self.toggle_btn.config(text="▾")

    # -----------------------------------------------------
    # RECHERCHE (scroll infini)
    # -----------------------------------------------------

    def search(self):
        # Reset UI
        for w in self.results.scrollable_frame.winfo_children():
            w.destroy()

        self._results_iter = None
        self._loading_more = False

        if self.loading_label:
            self.loading_label.destroy()

        self.loading_label = tk.Label(
            self.results.scrollable_frame,
            text="Recherche en cours...",
            font=("Segoe UI", 14, "bold"),
            fg=self.colors["text_secondary"],
            bg=self.colors["bg_dark"]
        )
        self.loading_label.pack(pady=20)

        query = self.search_var.get().strip()
        if not query:
            return

        threading.Thread(target=self._search_thread_lazy, args=(query,), daemon=True).start()

    def _search_thread_lazy(self, query):
        self._results_iter = search_manga_lazy(query, only_vf=self.filter_vf.get())

        first_batch = []
        try:
            for _ in range(20):
                first_batch.append(next(self._results_iter))
        except StopIteration:
            pass

        self.root.after(0, lambda: self._display_results_batch(first_batch, initial=True))

    def _apply_filters(self, items):
        filtered = []
        for item in items:
            title = item["title"].upper()

            if self.filter_film.get() and not item.get("is_film", False):
                continue
            if self.filter_serie.get() and item.get("is_film", False):
                continue
            if self.filter_vf.get() and "(VF)" not in title:
                continue
            if self.filter_vostfr.get() and "(VOSTFR)" not in title:
                continue

            filtered.append(item)
        return filtered

    def _display_results_batch(self, batch, initial=False):
        if self.loading_label:
            self.loading_label.destroy()
            self.loading_label = None

        batch = self._apply_filters(batch)

        if initial and not batch:
            tk.Label(
                self.results.scrollable_frame,
                text="Aucun résultat trouvé.",
                font=("Segoe UI", 14),
                fg=self.colors["text_secondary"],
                bg=self.colors["bg_dark"]
            ).pack(pady=20)
            return

        for item in batch:
            self.add_result_card(item)

        self._loading_more = False

    def _load_more_results(self):
        if self._loading_more or self._results_iter is None:
            return

        self._loading_more = True

        def worker():
            batch = []
            try:
                for _ in range(15):
                    batch.append(next(self._results_iter))
            except StopIteration:
                pass

            self.root.after(0, lambda: self._display_results_batch(batch, initial=False))

        threading.Thread(target=worker, daemon=True).start()

    # -----------------------------------------------------
    # RESULTATS EN LISTE
    # -----------------------------------------------------

    def add_result_card(self, item):
        from ui.widgets import ExpandableSynopsis

        card = HoverFrame(self.results.scrollable_frame, bg=self.colors["bg_card"])
        card.pack(fill="x", expand=True, padx=10, pady=8)

        inner = tk.Frame(card, bg=self.colors["bg_card"])
        inner.pack(fill="both", expand=True)

        # IMAGE
        img = load_image(item["title"])
        img_label = tk.Label(inner, image=img, bg=self.colors["bg_card"])
        img_label.image = img
        img_label.pack(side="left", padx=10, pady=10)

        # CONTENU DROITE
        right = tk.Frame(inner, bg=self.colors["bg_card"])
        right.pack(side="left", fill="both", expand=True, padx=10)

        # TITRE
        title_clean = one_line(
            item["title"].replace("(VF)", "").replace("(VOSTFR)", "").strip(),
            40
        )

        tk.Label(
            right,
            text=title_clean,
            font=("Segoe UI", 14, "bold"),
            fg=self.colors["text_primary"],
            bg=self.colors["bg_card"]
        ).pack(anchor="w")

        # BANDEAUX
        badges = tk.Frame(right, bg=self.colors["bg_card"])
        badges.pack(anchor="w", pady=(2, 4))

        title_upper = item["title"].upper()

        if item.get("is_film", False):
            tk.Label(badges, text="FILM", font=("Segoe UI", 9, "bold"),
                     fg="white", bg="#2e7d32", padx=6, pady=2).pack(side="left", padx=(0, 6))

        if "(VF)" in title_upper:
            tk.Label(badges, text="VF", font=("Segoe UI", 9, "bold"),
                     fg="white", bg=self.colors["accent"], padx=6, pady=2).pack(side="left", padx=(0, 6))

        if "(VOSTFR)" in title_upper:
            tk.Label(badges, text="VOSTFR", font=("Segoe UI", 9, "bold"),
                     fg="white", bg="#0078D4", padx=6, pady=2).pack(side="left", padx=(0, 6))

        # SYNOPSIS
        if item.get("synopsis"):
            ExpandableSynopsis(
                right,
                text=item["synopsis"],
                max_chars=250,
                bg=self.colors["bg_card"]
            ).pack(anchor="w", pady=(2, 4))

        # NOTE
        if item.get("note"):
            tk.Label(
                right,
                text=f"★ {item['note']}",
                font=("Segoe UI", 10, "bold"),
                fg="white",
                bg="#e0a800",
                padx=6,
                pady=2
            ).pack(anchor="w", pady=(0, 4))

        # CLIC
        def open_item(_event=None):
            self.app.open_episodes(item, item["title"])

        card.bind("<Button-1>", open_item)
        img_label.bind("<Button-1>", open_item)
        right.bind("<Button-1>", open_item)

    # -----------------------------------------------------
    # MENU THÈME
    # -----------------------------------------------------

    def open_theme_menu(self):
        win = tk.Toplevel(self)
        win.title("Choisir un thème")
        win.configure(bg=self.colors["bg_dark"])
        win.geometry("300x220")
        win.resizable(False, False)

        tk.Label(
            win,
            text="Sélection du thème",
            font=("Segoe UI", 14, "bold"),
            fg=self.colors["text_primary"],
            bg=self.colors["bg_dark"]
        ).pack(pady=10)

        def choose(theme_key):
            apply_theme(theme_key)
            win.destroy()
            self.reload_ui()

        for key, data in THEMES.items():
            tk.Button(
                win,
                text=data["name"],
                command=lambda k=key: choose(k),
                bg=self.colors["bg_card"],
                fg=self.colors["text_primary"],
                activebackground=self.colors["bg_hover"],
                activeforeground=self.colors["text_primary"],
                relief="flat",
                bd=0,
                padx=10,
                pady=6,
                font=("Segoe UI", 11, "bold"),
                cursor="hand2"
            ).pack(fill="x", padx=20, pady=5)

    # -----------------------------------------------------
    # RELOAD UI
    # -----------------------------------------------------

    def reload_ui(self):
        self.app.apply_theme_to_root()
        self.destroy()
        self.root.after(10, self.app.show_home)


def truncate_text(text, max_chars=28):
    return text if len(text) <= max_chars else text[:max_chars - 1] + "…"
