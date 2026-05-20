# ---------------------------------------------------------
# player.py — Version stable (lecteur intégré VLC)
# ---------------------------------------------------------

import tkinter as tk
import vlc
import threading
import time
import platform

from core.resume import save_resume_entry, get_resume
from core.extractor import download_m3u8
from core.scraper import get_episodes
from core.watched import mark_episode_watched

from ui.theme import get_colors
from ui.widgets import AnimeButton
from tkinter import ttk


APP_TITLE = "VoirAnime"


def extract_serie_url(ep_url: str) -> str:
    parts = ep_url.rstrip("/").split("/")
    if len(parts) <= 3:
        return ep_url
    return "/".join(parts[:-1])


def parse_episode_title(raw_title: str):
    title = raw_title.strip()
    suffix = ""

    up = title.upper()
    if "(VF)" in up:
        suffix = "VF"
    elif "(VOSTFR)" in up:
        suffix = "VOSTFR"

    clean = title.replace("(VF)", "").replace("(VOSTFR)", "").strip()
    return clean, suffix


class PlayerUI(tk.Frame):

    def __init__(self, root, app, url, episodes, index, title_clean):
        self.colors = get_colors()

        super().__init__(root, bg=self.colors["bg_dark"])

        # -----------------------------------------------------
        # INITIALISATION
        # -----------------------------------------------------
        self.root = root
        self.app = app
        self.url = url
        self.serie_url = extract_serie_url(url)
        self.episodes = episodes or []
        self.index = index
        self.title_clean = title_clean
        self.manga = {"title": title_clean, "url": self.serie_url}

        # -----------------------------------------------------
        # REPRISE
        # -----------------------------------------------------
        resume = get_resume(self.serie_url)
        self.resume_m3u8 = resume["m3u8"] if resume else None
        self.resume_time = resume["time"] if resume else 0

        # -----------------------------------------------------
        # VLC INSTANCE
        # -----------------------------------------------------
        if platform.system() == "Linux":
            self.instance = vlc.Instance("--no-video-title-show", "--avcodec-hw=none")
        else:
            self.instance = vlc.Instance("--no-video-title-show")

        self.player = self.instance.media_player_new()

        self.fullscreen = False
        self.hide_controls_after = None

        # -----------------------------------------------------
        # HEADER
        # -----------------------------------------------------
        self.header = tk.Frame(self, bg=self.colors["bg_dark"])
        self.header.pack(fill="x")

        AnimeButton(self.header, text="← Retour", command=self.go_back).pack(side="left", padx=10, pady=5)

        # -----------------------------------------------------
        # ZONE VIDÉO
        # -----------------------------------------------------
        self.video_frame = tk.Frame(self, bg="black")
        self.video_frame.pack(fill="both", expand=True)

        # -----------------------------------------------------
        # CONTROLS
        # -----------------------------------------------------
        self.controls_frame = tk.Frame(self, bg=self.colors["bg_card"])
        self.controls_frame.pack(fill="x")

        left = tk.Frame(self.controls_frame, bg=self.colors["bg_card"])
        left.pack(side="left")

        right = tk.Frame(self.controls_frame, bg=self.colors["bg_card"])
        right.pack(side="right")

        # Boutons navigation
        self.prev_btn = AnimeButton(left, "⏮ Précédent", self.prev_episode)
        self.prev_btn.pack(side="left", padx=5, pady=5)

        self.play_btn = AnimeButton(left, "▶️ Play", self.toggle_play)
        self.play_btn.pack(side="left", padx=5, pady=5)

        self.next_btn = AnimeButton(left, "⏭ Suivant", self.next_episode)
        self.next_btn.pack(side="left", padx=5, pady=5)

        AnimeButton(right, "⛶ Plein écran", self.toggle_fullscreen).pack(side="right", padx=5, pady=5)

        # Barre de progression
        self.position_var = tk.DoubleVar()
        self.position_slider = ttk.Scale(
            self.controls_frame,
            from_=0,
            to=1000,
            orient="horizontal",
            variable=self.position_var,
            command=self.on_seek
        )
        self.position_slider.pack(side="left", fill="x", expand=True, padx=10)

        self.time_label = tk.Label(
            self.controls_frame,
            text="00:00 / 00:00",
            fg=self.colors["text_primary"],
            bg=self.colors["bg_card"],
            font=("Segoe UI", 10)
        )
        self.time_label.pack(side="right", padx=10)

        self.root.bind("<Motion>", self._on_mouse_move)

        # -----------------------------------------------------
        # LANCEMENT VIDÉO
        # -----------------------------------------------------
        threading.Thread(target=self.start_video, daemon=True).start()
        self._start_update_thread()

    # -----------------------------------------------------
    # TITRE FENÊTRE
    # -----------------------------------------------------

    def _update_window_title(self):
        if self.episodes and self.index is not None and 0 <= self.index < len(self.episodes):
            raw = self.episodes[self.index]["title"]
            clean, suffix = parse_episode_title(raw)
            if suffix:
                self.root.title(f"{self.title_clean} — {clean} ({suffix})")
            else:
                self.root.title(f"{self.title_clean} — {clean}")
        else:
            self.root.title(f"{self.title_clean} — Lecture")

    # -----------------------------------------------------
    # RETOUR
    # -----------------------------------------------------

    def go_back(self):
        try:
            save_resume_entry(
                self.serie_url,
                self.url,
                self.title_clean,
                getattr(self, "current_m3u8", ""),
                self.player.get_time(),
                self.index
            )
            self.player.stop()
        except:
            pass

        self.root.title(APP_TITLE)
        self.app.go_back()

    # -----------------------------------------------------
    # LECTURE VIDÉO
    # -----------------------------------------------------

    def start_video(self):
        # M3U8 existant ?
        if self.resume_m3u8 and self.url == (get_resume(self.serie_url) or {}).get("episode_url", self.url):
            self.current_m3u8 = self.resume_m3u8
        else:
            self.current_m3u8 = download_m3u8(self.url)

        if not self.current_m3u8:
            self._show_error("Impossible de récupérer le flux vidéo.")
            return

        # Charger la liste des épisodes si nécessaire
        if not self.episodes:
            eps = get_episodes(self.serie_url)
            self.episodes = eps or []
            self.index = None
            for i, ep in enumerate(self.episodes):
                if ep["url"].rstrip("/") == self.url.rstrip("/"):
                    self.index = i
                    break

        media = self.instance.media_new(self.current_m3u8)
        self.player.set_media(media)

        self.after(300, self._embed_player)
        self.player.play()
        self.play_btn.config(text="⏸ Pause")

        self._update_window_title()
        self._update_nav_buttons_state()

        # Marquer comme vu
        if self.index is not None:
            mark_episode_watched(self.serie_url, self.index)

        # Reprise du temps
        if self.resume_time > 0:
            def resume():
                time.sleep(1.2)
                self.player.set_time(self.resume_time)
            threading.Thread(target=resume, daemon=True).start()

    def _embed_player(self):
        wid = self.video_frame.winfo_id()
        if platform.system() == "Linux":
            self.player.set_xwindow(wid)
        else:
            self.player.set_hwnd(wid)

    # -----------------------------------------------------
    # CONTROLS
    # -----------------------------------------------------

    def toggle_play(self):
        if self.player.is_playing():
            self.player.pause()
            self.play_btn.config(text="▶️ Play")
        else:
            self.player.play()
            self.play_btn.config(text="⏸ Pause")

    def on_seek(self, value):
        length = self.player.get_length()
        if length > 0:
            self.player.set_time(int((float(value) / 1000.0) * length))

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)

        if self.fullscreen:
            self.header.pack_forget()
            self.controls_frame.pack_forget()
        else:
            self.header.pack_forget()
            self.video_frame.pack_forget()
            self.controls_frame.pack_forget()

            self.header.pack(fill="x", side="top")
            self.video_frame.pack(fill="both", expand=True)
            self.controls_frame.pack(fill="x", side="bottom")

            self._update_nav_buttons_state()

    # -----------------------------------------------------
    # NAVIGATION ÉPISODES
    # -----------------------------------------------------

    def _update_nav_buttons_state(self):
        if not self.episodes or self.index is None:
            self.prev_btn.pack_forget()
            self.next_btn.pack_forget()
            return

        if self.index > 0:
            self.prev_btn.pack(side="left", padx=5, pady=5)
        else:
            self.prev_btn.pack_forget()

        if self.index + 1 < len(self.episodes):
            self.next_btn.pack(side="left", padx=5, pady=5)
        else:
            self.next_btn.pack_forget()

    def next_episode(self):
        if not self.episodes or self.index is None:
            return
        if self.index + 1 >= len(self.episodes):
            return

        ep = self.episodes[self.index + 1]
        self.player.stop()
        self.app.open_player(ep["url"], self.episodes, self.index + 1, self.title_clean)

    def prev_episode(self):
        if not self.episodes or self.index is None:
            return
        if self.index - 1 < 0:
            return

        ep = self.episodes[self.index - 1]
        self.player.stop()
        self.app.open_player(ep["url"], self.episodes, self.index - 1, self.title_clean)

    # -----------------------------------------------------
    # THREAD DE MISE À JOUR
    # -----------------------------------------------------

    def _start_update_thread(self):
        def run():
            last_save = 0
            while True:
                time.sleep(0.2)
                try:
                    length = self.player.get_length()
                    if length > 0:
                        pos = self.player.get_position()
                        self.position_var.set(pos * 1000)

                        current = int(length * pos)

                        def fmt(ms):
                            s = ms // 1000
                            m = s // 60
                            s = s % 60
                            return f"{m:02d}:{s:02d}"

                        self.time_label.config(text=f"{fmt(current)} / {fmt(length)}")

                        now = time.time()
                        if now - last_save >= 5:
                            save_resume_entry(
                                self.serie_url,
                                self.url,
                                self.title_clean,
                                getattr(self, "current_m3u8", ""),
                                current,
                                self.index
                            )
                            last_save = now

                except:
                    pass

        threading.Thread(target=run, daemon=True).start()

    # -----------------------------------------------------
    # GESTION AFFICHAGE CONTROLS EN PLEIN ÉCRAN
    # -----------------------------------------------------

    def _on_mouse_move(self, event):
        if not self.fullscreen:
            return

        if not self.controls_frame.winfo_ismapped():
            self.controls_frame.pack(fill="x", side="bottom")

        if self.hide_controls_after is not None:
            self.after_cancel(self.hide_controls_after)

        self.hide_controls_after = self.after(2000, self._hide_controls_fullscreen)

    def _hide_controls_fullscreen(self):
        if self.fullscreen and self.controls_frame.winfo_ismapped():
            self.controls_frame.pack_forget()

    # -----------------------------------------------------
    # ERREURS
    # -----------------------------------------------------

    def _show_error(self, msg):
        err = tk.Label(
            self,
            text=msg,
            fg=self.colors["error"],
            bg=self.colors["bg_dark"],
            font=("Segoe UI", 12, "bold")
        )
        err.pack(pady=20)
        self.root.title("Erreur de lecture")
