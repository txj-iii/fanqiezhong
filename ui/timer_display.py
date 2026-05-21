import tkinter as tk
from ..core.timer import Stage

FONT_TIME = ("Helvetica", 56, "bold")
FONT_LABEL = ("Helvetica", 14)
FONT_COUNT = ("Helvetica", 10)

COLOR_FOCUS = "#e34f4f"
COLOR_BREAK = "#4a9e6b"
COLOR_BG = "#ffffff"
COLOR_TEXT = "#333333"
COLOR_DOT_ACTIVE = "#e34f4f"
COLOR_DOT_INACTIVE = "#dddddd"


class TimerDisplay(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, bg=COLOR_BG, **kwargs)

        self._stage_label = tk.Label(
            self, text="专注中", font=FONT_LABEL,
            fg=COLOR_FOCUS, bg=COLOR_BG
        )
        self._stage_label.pack(pady=(20, 0))

        self._time_label = tk.Label(
            self, text="25:00", font=FONT_TIME,
            fg=COLOR_TEXT, bg=COLOR_BG
        )
        self._time_label.pack()

        self._dots_frame = tk.Frame(self, bg=COLOR_BG)
        self._dots_frame.pack(pady=(8, 0))
        self._dot_labels = []

        self.config_updated()

    def config_updated(self):
        self._dots_frame.pack_forget()
        for w in self._dots_frame.winfo_children():
            w.destroy()
        self._dot_labels = []
        interval = 4  # long break interval
        for i in range(interval):
            dot = tk.Label(
                self._dots_frame, text="●", font=FONT_COUNT,
                fg=COLOR_DOT_INACTIVE, bg=COLOR_BG
            )
            dot.pack(side=tk.LEFT, padx=3)
            self._dot_labels.append(dot)
        self._dots_frame.pack(pady=(8, 0))

    def update_time(self, seconds):
        m, s = divmod(seconds, 60)
        self._time_label.config(text=f"{m:02d}:{s:02d}")

    def update_stage(self, stage):
        if stage == Stage.FOCUS:
            color = COLOR_FOCUS
            text = "专注中"
            self._stage_label.config(fg=color)
        elif stage == Stage.LONG_BREAK:
            color = COLOR_BREAK
            text = "长休息"
            self._stage_label.config(fg=color)
        else:
            color = COLOR_BREAK
            text = "短休息"
            self._stage_label.config(fg=color)
        self._stage_label.config(text=text)
        self._time_label.config(fg=color)

    def update_dots(self, count):
        for i, dot in enumerate(self._dot_labels):
            if i < count % len(self._dot_labels):
                dot.config(fg=COLOR_DOT_ACTIVE)
            else:
                dot.config(fg=COLOR_DOT_INACTIVE)
