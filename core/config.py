import json
import os

CONFIG_PATH = os.path.expanduser("~/.pomodoro_config.json")
DAILY_LOG_PATH = os.path.expanduser("~/.pomodoro_daily.json")

DEFAULT_CONFIG = {
    "focus_duration": 25 * 60,
    "short_break": 5 * 60,
    "long_break": 15 * 60,
    "long_break_interval": 4,
}


class Config:
    def __init__(self):
        self.data = dict(DEFAULT_CONFIG)
        self.load()

    def load(self):
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH) as f:
                    self.data.update(json.load(f))
            except (json.JSONDecodeError, OSError):
                pass

    def save(self):
        with open(CONFIG_PATH, "w") as f:
            json.dump(self.data, f, indent=2)

    def get(self, key):
        return self.data.get(key, DEFAULT_CONFIG[key])

    def set(self, key, value):
        self.data[key] = value


def load_daily_count():
    """Load today's completed pomodoro count."""
    today = __import__("datetime").datetime.now().strftime("%Y-%m-%d")
    try:
        with open(DAILY_LOG_PATH) as f:
            log = json.load(f)
            return log.get(today, 0)
    except (FileNotFoundError, json.JSONDecodeError):
        return 0


def save_daily_count(count):
    today = __import__("datetime").datetime.now().strftime("%Y-%m-%d")
    try:
        with open(DAILY_LOG_PATH) as f:
            log = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        log = {}
    log[today] = count
    with open(DAILY_LOG_PATH, "w") as f:
        json.dump(log, f, indent=2)
