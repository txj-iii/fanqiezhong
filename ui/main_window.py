import subprocess
import tkinter as tk
from tkinter import ttk

from ..core.timer import PomodoroTimer, Stage
from ..core.config import load_daily_count, save_daily_count
from .timer_display import TimerDisplay, COLOR_BG
from .settings_dialog import SettingsDialog

FONT_BTN = ("Helvetica", 10)
FONT_STAT = ("Helvetica", 9)
COLOR_BTN_FOCUS = "#e88383"
COLOR_BTN_BREAK = "#7bc49a"


class MainWindow(tk.Tk):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.timer = PomodoroTimer(config)
        self._pomodoro_count = load_daily_count()
        self._after_id = None

        self.title("番茄钟")
        self.geometry("350x420")
        self.resizable(False, False)
        self.configure(bg=COLOR_BG)

        self._build_ui()
        self._bind_callbacks()
        self.timer.pomodoro_count = self._pomodoro_count
        self.timer.on_stage_change(self.timer.stage)
        self._update_ui()

        # Minimize to dock on close instead of quitting
        self.protocol("WM_DELETE_WINDOW", self._minimize)

    def _build_ui(self):
        # Timer display
        self.display = TimerDisplay(self)
        self.display.pack(fill=tk.BOTH, expand=True)

        # Control buttons
        btn_frame = tk.Frame(self, bg=COLOR_BG)
        btn_frame.pack(pady=(0, 8))

        self._start_btn = tk.Button(
            btn_frame, text="开始", font=FONT_BTN,
            command=self._toggle_start,
            width=8, relief=tk.FLAT,
            bg=COLOR_BTN_FOCUS, fg="white",
            activebackground="#c97070", activeforeground="white",
            cursor="hand2"
        )
        self._start_btn.pack(side=tk.LEFT, padx=3)

        self._reset_btn = tk.Button(
            btn_frame, text="重置", font=FONT_BTN,
            command=self._reset,
            width=6, relief=tk.FLAT,
            bg="#cccccc", fg="#333333",
            activebackground="#bbbbbb", activeforeground="#333333",
            cursor="hand2"
        )
        self._reset_btn.pack(side=tk.LEFT, padx=3)

        self._skip_btn = tk.Button(
            btn_frame, text="跳过", font=FONT_BTN,
            command=self._skip,
            width=6, relief=tk.FLAT,
            bg="#cccccc", fg="#333333",
            activebackground="#bbbbbb", activeforeground="#333333",
            cursor="hand2"
        )
        self._skip_btn.pack(side=tk.LEFT, padx=3)

        # Bottom bar: settings + stats
        bottom = tk.Frame(self, bg=COLOR_BG)
        bottom.pack(fill=tk.X, padx=12, pady=(0, 10))

        self._stat_label = tk.Label(
            bottom, text="今日完成: 0", font=FONT_STAT,
            fg="#888888", bg=COLOR_BG
        )
        self._stat_label.pack(side=tk.LEFT)

        settings_btn = tk.Button(
            bottom, text="设置", font=FONT_STAT,
            command=self._open_settings,
            relief=tk.FLAT, bg=COLOR_BG, fg="#888888",
            activebackground="#eeeeee",
            cursor="hand2"
        )
        settings_btn.pack(side=tk.RIGHT)

    def _bind_callbacks(self):
        def on_tick(remaining):
            self._update_ui()

        def on_finish(stage):
            self._pomodoro_count += 1
            save_daily_count(self._pomodoro_count)
            self._notify(stage)
            self._update_ui()

        def on_stage_change(stage):
            self._update_button_style()
            self._update_ui()

        self.timer.on_tick = on_tick
        self.timer.on_finish = on_finish
        self.timer.on_stage_change = on_stage_change

    def _update_ui(self):
        rem = self.timer.remaining
        total = self.timer._duration()
        self.display.update_time(rem, total)
        self.display.update_stage(self.timer.stage)
        self.display.update_dots(self.timer.pomodoro_count)
        self._stat_label.config(text=f"今日完成: {self._pomodoro_count}")

        # Update start button text
        if self.timer.state == "running":
            self._start_btn.config(text="暂停")
        elif self.timer.state == "paused":
            self._start_btn.config(text="继续")
        else:
            self._start_btn.config(text="开始")

    def _update_button_style(self):
        is_focus = self.timer.stage == Stage.FOCUS
        color = COLOR_BTN_FOCUS if is_focus else COLOR_BTN_BREAK
        active = "#c97070" if is_focus else "#6baa80"
        self._start_btn.config(bg=color, activebackground=active)

    def _toggle_start(self):
        if self.timer.state == "running":
            self.timer.pause()
            if self._after_id:
                self.after_cancel(self._after_id)
                self._after_id = None
        else:
            self.timer.start()
            self._poll()
        self._update_ui()

    def _reset(self):
        if self._after_id:
            self.after_cancel(self._after_id)
            self._after_id = None
        self.timer.reset()
        self._update_ui()

    def _skip(self):
        self.timer.skip()

    def _poll(self):
        if self.timer.state != "running":
            return
        self.timer.tick()
        self._after_id = self.after(200, self._poll)

    def _open_settings(self):
        SettingsDialog(self, self.config)
        self.display.config_updated()

    def _notify(self, stage):
        title = "番茄钟"
        if stage == Stage.FOCUS:
            message = "专注时间结束！该休息一下了 🌿"
        else:
            message = "休息结束！开始新的专注 💪"
        try:
            subprocess.run([
                "osascript", "-e",
                f'display notification "{message}" with title "{title}" sound name "default"'
            ], capture_output=True)
        except OSError:
            pass

    def _minimize(self):
        self.iconify()

    def on_close(self):
        """Called from app.py when user quits from dock context menu."""
        if self._after_id:
            self.after_cancel(self._after_id)
        self.destroy()
