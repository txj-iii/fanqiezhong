"""Pomodoro Timer - Desktop Application.

Usage:
    python -m pomodoro
    # or
    python pomodoro/app.py
"""

from pomodoro.core.config import Config
from pomodoro.ui.main_window import MainWindow


def main():
    config = Config()
    app = MainWindow(config)
    try:
        app.mainloop()
    except KeyboardInterrupt:
        app.on_close()


if __name__ == "__main__":
    main()
