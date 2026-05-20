# ---------------------------------------------------------
# widgets.py — Composants UI réutilisables (Modern UI)
# Compatible avec les thèmes : Netflix / Manga / Dark Anime
# ---------------------------------------------------------

import tkinter as tk
from tkinter import ttk
from ui.theme import get_colors


# ---------------------------------------------------------
# RoundedFrame — cadre arrondi moderne
# ---------------------------------------------------------

class RoundedFrame(tk.Canvas):
    """
    Frame arrondie moderne.
    Utilisée pour les cards, sections, header, etc.
    """

    def __init__(self, parent, radius=12, padding=10, bg=None, **kwargs):
        self.colors = get_colors()

        self.radius = radius
        self.padding = padding
        self.bg_color = bg or self.colors["bg_card"]

        super().__init__(
            parent,
            bg=self.bg_color,
            highlightthickness=0,
            bd=0,
            **kwargs
        )

        self.inner = tk.Frame(self, bg=self.bg_color)
        self.create_window(
            (self.padding, self.padding),
            window=self.inner,
            anchor="nw"
        )

        self.bind("<Configure>", self._draw_rounded)

    def _draw_rounded(self, event=None):
        self.delete("rounded")
        w = self.winfo_width()
        h = self.winfo_height()
        r = self.radius

        self.create_round_rect(0, 0, w, h, r, fill=self.bg_color, outline="", tags="rounded")

    def create_round_rect(self, x1, y1, x2, y2, r, **kwargs):
        points = [
            x1+r, y1,
            x2-r, y1,
            x2, y1,
            x2, y1+r,
            x2, y2-r,
            x2, y2,
            x2-r, y2,
            x1+r, y2,
            x1, y2,
            x1, y2-r,
            x1, y1+r,
            x1, y1
        ]
        return self.create_polygon(points, smooth=True, **kwargs)


# ---------------------------------------------------------
# ShadowFrame — cadre avec ombre portée
# ---------------------------------------------------------

class ShadowFrame(tk.Frame):
    """
    Cadre avec ombre portée moderne.
    """

    def __init__(self, parent, shadow=8, bg=None, **kwargs):
        self.colors = get_colors()

        super().__init__(parent, bg=bg or self.colors["bg_dark"], **kwargs)

        self.shadow = tk.Frame(
            self,
            bg=self.colors["shadow"],
            width=shadow,
            height=shadow
        )
        self.shadow.place(relx=0, rely=0, x=4, y=4)

        self.inner = tk.Frame(self, bg=bg or self.colors["bg_card"])
        self.inner.place(relx=0, rely=0)


# Faire CTRL+Z pour revenir à une version plus simple 
# ---------------------------------------------------------
# Scroll vertical (résultats, épisodes…)
# ---------------------------------------------------------

class ScrollableFrame(tk.Frame):
    """
    Frame scrollable verticalement.
    Utilisée pour les résultats de recherche, les épisodes, etc.
    """
    def __init__(self, parent, bg=None):
        self.colors = get_colors()

        super().__init__(parent, bg=bg or self.colors["bg_dark"])

        self.canvas = tk.Canvas(
            self,
            bg=bg or self.colors["bg_dark"],
            highlightthickness=0
        )

        self.scrollable_frame = tk.Frame(
            self.canvas,
            bg=bg or self.colors["bg_dark"]
        )

        self.window = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw"
        )

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.window, width=e.width)
        )

        self.canvas.pack(side="left", fill="both", expand=True)

        self._bind_mousewheel(self.canvas)

        # 🔥 callback optionnel appelé quand on arrive en bas
        self.on_reach_bottom = None

    def set_on_reach_bottom(self, callback):
        """Permet à l’UI de définir une fonction appelée en bas du scroll."""
        self.on_reach_bottom = callback

    def _check_bottom(self):
        if not self.on_reach_bottom:
            return
        first, last = self.canvas.yview()
        if last >= 0.98:  # proche du bas
            self.on_reach_bottom()

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        self._check_bottom()

    def _on_mousewheel_linux(self, event):
        self.canvas.yview_scroll(-1, "units")
        self._check_bottom()

    def _on_mousewheel_linux_down(self, event):
        self.canvas.yview_scroll(1, "units")
        self._check_bottom()

    def _bind_mousewheel(self, widget):
        widget.bind_all("<MouseWheel>", self._on_mousewheel)
        widget.bind_all("<Button-4>", self._on_mousewheel_linux)
        widget.bind_all("<Button-5>", self._on_mousewheel_linux_down)



# ---------------------------------------------------------
# Scroll horizontal Netflix‑like (Reprendre la lecture)
# ---------------------------------------------------------

class HorizontalScrollFrame(tk.Frame):
    """
    Frame scrollable horizontalement.
    """

    def __init__(self, parent, height=260, bg=None):
        self.colors = get_colors()

        super().__init__(parent, bg=bg or self.colors["bg_dark"])

        self.bg = bg or self.colors["bg_dark"]
        self.height = height

        self.canvas = tk.Canvas(
            self,
            bg=self.bg,
            highlightthickness=0
        )
        self.canvas.config(height=self.height)
        self.canvas.pack(fill="x", expand=True)
        self.canvas.pack_propagate(False)

        self.inner = tk.Frame(self.canvas, bg=self.bg)
        self.window = self.canvas.create_window(
            (0, 0),
            window=self.inner,
            anchor="nw"
        )

        self.inner.bind("<Configure>", self._update_scrollregion)
        self.canvas.bind("<Configure>", self._resize_inner)
        self._bind_mousewheel(self.canvas)

    def _update_scrollregion(self, event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _resize_inner(self, event=None):
        canvas_width = self.canvas.winfo_width()
        inner_width = self.inner.winfo_reqwidth()
        self.canvas.itemconfig(self.window, width=max(canvas_width, inner_width))

    def _on_mousewheel(self, event):
        direction = -1 if event.delta > 0 else 1
        self.canvas.xview_scroll(direction, "units")

    def _on_mousewheel_linux(self, event):
        self.canvas.xview_scroll(-1, "units")

    def _on_mousewheel_linux_down(self, event):
        self.canvas.xview_scroll(1, "units")

    def _bind_mousewheel(self, widget):
        widget.bind_all("<Shift-MouseWheel>", self._on_mousewheel)
        widget.bind_all("<Shift-Button-4>", self._on_mousewheel_linux)
        widget.bind_all("<Shift-Button-5>", self._on_mousewheel_linux_down)


# ---------------------------------------------------------
# HoverFrame — effet survol modernisé
# ---------------------------------------------------------

class HoverFrame(tk.Frame):
    """
    Frame avec effet hover moderne.
    Glow léger selon le thème.
    """

    def __init__(self, parent, **kwargs):
        self.colors = get_colors()

        super().__init__(parent, **kwargs)

        self.default_bg = kwargs.get("bg", self.colors["bg_card"])
        self.hover_bg = self.colors["bg_hover"]

        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

        self._bind_children(self)

    def _bind_children(self, widget):
        for child in widget.winfo_children():
            child.bind("<Enter>", self.on_enter)
            child.bind("<Leave>", self.on_leave)
            if isinstance(child, tk.Frame):
                self._bind_children(child)

    def on_enter(self, event=None):
        self.configure(bg=self.hover_bg)
        for child in self.winfo_children():
            child.configure(bg=self.hover_bg)

    def on_leave(self, event=None):
        self.configure(bg=self.default_bg)
        for child in self.winfo_children():
            child.configure(bg=self.default_bg)


# ---------------------------------------------------------
# RoundedButton — bouton moderne arrondi
# ---------------------------------------------------------

class RoundedButton(tk.Canvas):
    """
    Bouton arrondi moderne avec hover smooth.
    """

    def __init__(self, parent, text, command, radius=12, **kwargs):
        self.colors = get_colors()

        super().__init__(parent, highlightthickness=0, bd=0, bg=parent["bg"])

        self.command = command
        self.text = text
        self.radius = radius

        self.bg_color = kwargs.get("bg", self.colors["accent"])
        self.fg_color = kwargs.get("fg", self.colors["text_primary"])
        self.hover_color = kwargs.get("hover", self.colors["accent_hover"])

        self.text_id = None
        self.rect_id = None

        self.bind("<Button-1>", lambda e: self.command())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

        self._draw()

    def _draw(self):
        self.delete("all")
        w = 120
        h = 36
        r = self.radius

        self.rect_id = self.create_round_rect(
            0, 0, w, h, r,
            fill=self.bg_color,
            outline=""
        )

        self.text_id = self.create_text(
            w // 2,
            h // 2,
            text=self.text,
            fill=self.fg_color,
            font=("Segoe UI", 10, "bold")
        )

        self.config(width=w, height=h)

    def create_round_rect(self, x1, y1, x2, y2, r, **kwargs):
        points = [
            x1+r, y1,
            x2-r, y1,
            x2, y1,
            x2, y1+r,
            x2, y2-r,
            x2, y2,
            x2-r, y2,
            x1+r, y2,
            x1, y2,
            x1, y2-r,
            x1, y1+r,
            x1, y1
        ]
        return self.create_polygon(points, smooth=True, **kwargs)

    def _on_enter(self, event=None):
        self.itemconfig(self.rect_id, fill=self.hover_color)

    def _on_leave(self, event=None):
        self.itemconfig(self.rect_id, fill=self.bg_color)


# ---------------------------------------------------------
# AnimeButton — version modernisée
# ---------------------------------------------------------

class AnimeButton(tk.Button):
    """
    Bouton stylé Dark Anime modernisé.
    """

    def __init__(self, parent, text, command, **kwargs):
        self.colors = get_colors()

        kwargs.setdefault("bg", self.colors["accent"])
        kwargs.setdefault("fg", self.colors["text_primary"])
        kwargs.setdefault("activebackground", self.colors["accent_hover"])
        kwargs.setdefault("activeforeground", self.colors["text_primary"])
        kwargs.setdefault("relief", "flat")
        kwargs.setdefault("bd", 0)
        kwargs.setdefault("padx", 12)
        kwargs.setdefault("pady", 6)
        kwargs.setdefault("font", ("Segoe UI", 10, "bold"))
        kwargs.setdefault("cursor", "hand2")

        super().__init__(
            parent,
            text=text,
            command=command,
            **kwargs
        )

class ExpandableLabel(tk.Frame):
    def __init__(self, parent, text, max_lines=2, bg="#222"):
        super().__init__(parent, bg=bg)

        self.full_text = text
        self.max_lines = max_lines
        self.bg = bg
        self.expanded = False

        # Label texte
        self.label = tk.Label(
            self,
            text=self._truncate(text),
            justify="left",
            anchor="w",
            wraplength=500,
            bg=bg,
            fg="white",
            font=("Segoe UI", 10)
        )
        self.label.pack(anchor="w")

        # Bouton Lire plus / Lire moins
        self.toggle_btn = tk.Button(
            self,
            text="Lire plus",
            command=self.toggle,
            bg=bg,
            fg="#4da3ff",
            bd=0,
            activebackground=bg,
            activeforeground="#4da3ff",
            cursor="hand2",
            font=("Segoe UI", 9, "bold")
        )
        self.toggle_btn.pack(anchor="w", pady=(2, 0))

    def _truncate(self, text):
        lines = text.split("\n")
        if len(lines) <= self.max_lines:
            return text
        return "\n".join(lines[:self.max_lines]) + "…"

    def toggle(self):
        self.expanded = not self.expanded

        if self.expanded:
            self.label.config(text=self.full_text)
            self.toggle_btn.config(text="Lire moins")
        else:
            self.label.config(text=self._truncate(self.full_text))
            self.toggle_btn.config(text="Lire plus")

        # Force recalcul de la hauteur de la carte
        self.master.update_idletasks()
        
class ExpandableCard(tk.Frame):
    def __init__(self, parent, max_height=180, bg="#222"):
        super().__init__(parent, bg=bg)

        self.bg = bg
        self.max_height = max_height
        self.expanded = False

        # Hauteur fixe au départ
        self.configure(height=max_height)
        self.pack_propagate(False)

        # Contenu interne
        self.inner = tk.Frame(self, bg=bg)
        self.inner.pack(fill="both", expand=True)

    def expand(self):
        if self.expanded:
            return
        self.expanded = True

        # Laisser Tkinter recalculer la hauteur
        self.pack_propagate(True)
        self.update_idletasks()

    def collapse(self):
        if not self.expanded:
            return
        self.expanded = False

        # Revenir à la hauteur fixe
        self.pack_propagate(False)
        self.configure(height=self.max_height)
        self.update_idletasks()
        
class ExpandableSynopsis(tk.Frame):
    def __init__(self, parent, text, max_chars=250, bg="#222"):
        super().__init__(parent, bg=bg)

        self.full_text = text
        self.max_chars = max_chars
        self.bg = bg
        self.expanded = False

        # Texte tronqué
        if len(text) > max_chars:
            self.truncated_text = text[:max_chars].rstrip() + "…"
        else:
            self.truncated_text = text

        # Label
        self.label = tk.Label(
            self,
            text=self.truncated_text,
            justify="left",
            anchor="w",
            wraplength=500,
            bg=bg,
            fg="white",
            font=("Segoe UI", 10)
        )
        self.label.pack(anchor="w")

        # Bouton Lire plus seulement si nécessaire
        if len(text) > max_chars:
            self.toggle_btn = tk.Button(
                self,
                text="Lire plus",
                command=self.toggle,
                bg=bg,
                fg="#4da3ff",
                bd=0,
                activebackground=bg,
                activeforeground="#4da3ff",
                cursor="hand2",
                font=("Segoe UI", 9, "bold")
            )
            self.toggle_btn.pack(anchor="w", pady=(2, 0))

    def toggle(self):
        self.expanded = not self.expanded

        if self.expanded:
            self.label.config(text=self.full_text)
            self.toggle_btn.config(text="Lire moins")
        else:
            self.label.config(text=self.truncated_text)
            self.toggle_btn.config(text="Lire plus")

        self.master.update_idletasks()

