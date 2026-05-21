import tkinter as tk
from ..core.timer import Stage

FONT_TIME = ("Helvetica", 44, "bold")
FONT_LABEL = ("Helvetica", 14)
FONT_COUNT = ("Helvetica", 10)

COLOR_BG = "#faf7f2"
COLOR_RING_TRACK = "#ece6dd"
COLOR_FOCUS = "#e88383"
COLOR_BREAK = "#7bc49a"
COLOR_TEXT = "#3d3d3d"
COLOR_STAGE_FOCUS = "#d47c7c"
COLOR_STAGE_BREAK = "#6bbf8a"
COLOR_DOT_ACTIVE = "#e88383"
COLOR_DOT_INACTIVE = "#ddd8d0"

RING_SIZE = 188
RING_WIDTH = 10


class TimerDisplay(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, bg=COLOR_BG, **kwargs)

        self._stage_label = tk.Label(
            self, text="专注中", font=FONT_LABEL,
            fg=COLOR_STAGE_FOCUS, bg=COLOR_BG
        )
        self._stage_label.pack(pady=(35, 6))

        canvas_size = RING_SIZE + RING_WIDTH * 2
        self._canvas = tk.Canvas(
            self, width=canvas_size, height=canvas_size,
            bg=COLOR_BG, highlightthickness=0
        )
        self._canvas.pack()

        p = RING_WIDTH
        self._ring_bg = self._canvas.create_arc(
            p, p, canvas_size - p, canvas_size - p,
            start=90, extent=360,
            style="arc", width=RING_WIDTH,
            outline=COLOR_RING_TRACK,
        )

        self._ring_fg = self._canvas.create_arc(
            p, p, canvas_size - p, canvas_size - p,
            start=90, extent=360,
            style="arc", width=RING_WIDTH,
            outline=COLOR_FOCUS,
        )

        self._time_text = self._canvas.create_text(
            canvas_size // 2, canvas_size // 2,
            text="25:00", font=FONT_TIME,
            fill=COLOR_TEXT,
        )

        # Progress dots
        self._dots_frame = tk.Frame(self, bg=COLOR_BG)
        self._dots_frame.pack(pady=(8, 0))
        self._dot_labels = []

        self.config_updated()

    def config_updated(self):
        self._dots_frame.pack_forget()
        for w in self._dots_frame.winfo_children():
            w.destroy()
        self._dot_labels = []
        interval = 4
        for i in range(interval):
            dot = tk.Label(
                self._dots_frame, text="●", font=FONT_COUNT,
                fg=COLOR_DOT_INACTIVE, bg=COLOR_BG,
            )
            dot.pack(side=tk.LEFT, padx=3)
            self._dot_labels.append(dot)
        self._dots_frame.pack(pady=(8, 0))

    def update_time(self, remaining, total):
        m, s = divmod(remaining, 60)
        self._canvas.itemconfig(self._time_text, text=f"{m:02d}:{s:02d}")

        # Update circular progress ring
        fraction = remaining / total if total > 0 else 0
        extent = 360 * fraction
        self._canvas.itemconfig(self._ring_fg, extent=extent)

    def update_stage(self, stage):
        if stage == Stage.FOCUS:
            color = COLOR_STAGE_FOCUS
            color_ring = COLOR_FOCUS
            text = "专注中"
        elif stage == Stage.LONG_BREAK:
            color = COLOR_STAGE_BREAK
            color_ring = COLOR_BREAK
            text = "长休息"
        else:
            color = COLOR_STAGE_BREAK
            color_ring = COLOR_BREAK
            text = "短休息"

        self._stage_label.config(text=text, fg=color)
        self._canvas.itemconfig(self._ring_fg, outline=color_ring)

    def update_dots(self, count):
        for i, dot in enumerate(self._dot_labels):
            if i < count % len(self._dot_labels):
                dot.config(fg=COLOR_DOT_ACTIVE)
            else:
                dot.config(fg=COLOR_DOT_INACTIVE)
