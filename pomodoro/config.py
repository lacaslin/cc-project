import json
import os

DEFAULT_CONFIG = {
    "work_minutes": 25,
    "short_break": 5,
    "long_break": 15,
    "rounds_before_long": 4,
    "theme": "light",
    "white_noise": "none",
    "auto_start_break": False,
    "auto_start_work": False,
    "sound_enabled": True,
}

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


class Config:
    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self._path = os.path.join(DATA_DIR, "config.json")
        self._data = dict(DEFAULT_CONFIG)
        self.load()

    def load(self):
        if os.path.exists(self._path):
            try:
                with open(self._path, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                self._data.update(saved)
            except (json.JSONDecodeError, IOError):
                pass

    def save(self):
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value):
        self._data[key] = value
        self.save()

    def __getitem__(self, key):
        return self._data[key]

    def __setitem__(self, key, value):
        self._data[key] = value
        self.save()
