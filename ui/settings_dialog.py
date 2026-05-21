import tkinter as tk
from tkinter import ttk

FONT = ("Helvetica", 11)


class SettingsDialog(tk.Toplevel):
    def __init__(self, parent, config):
        super().__init__(parent)
        self.config = config
        self.result = None
        self.title("设置")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self._build()

    def _build(self):
        frame = ttk.Frame(self, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        fields = [
            ("专注时长 (分钟)", "focus_duration"),
            ("短休息 (分钟)", "short_break"),
            ("长休息 (分钟)", "long_break"),
        ]
        self._entries = {}
        for i, (label, key) in enumerate(fields):
            ttk.Label(frame, text=label, font=FONT).grid(
                row=i, column=0, sticky=tk.W, pady=4, padx=(0, 8)
            )
            var = tk.StringVar(value=str(self.config.get(key) // 60))
            entry = ttk.Entry(frame, textvariable=var, width=6, font=FONT)
            entry.grid(row=i, column=1, sticky=tk.W, pady=4)
            self._entries[key] = var

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=(12, 0))
        ttk.Button(btn_frame, text="确定", command=self._ok).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(btn_frame, text="取消", command=self.destroy).pack(
            side=tk.LEFT, padx=4
        )

        self.bind("<Return>", lambda e: self._ok())
        self.bind("<Escape>", lambda e: self.destroy())

    def _ok(self):
        try:
            for key, var in self._entries.items():
                val = int(var.get())
                if val < 1:
                    raise ValueError
                self.config.set(key, val * 60)
            self.config.save()
            self.result = True
            self.destroy()
        except ValueError:
            pass
