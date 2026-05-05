import json
import os
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


class TaskManager:
    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self._path = os.path.join(DATA_DIR, "tasks.json")
        self.tasks = []
        self.load()

    def load(self):
        if os.path.exists(self._path):
            try:
                with open(self._path, "r", encoding="utf-8") as f:
                    self.tasks = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.tasks = []

    def save(self):
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=2)

    def add(self, text):
        task = {
            "id": len(self.tasks) + 1,
            "text": text,
            "done": False,
            "created": datetime.now().isoformat(),
            "pomodoros": 0,
        }
        # reuse id from deleted slots
        existing_ids = {t["id"] for t in self.tasks}
        tid = 1
        while tid in existing_ids:
            tid += 1
        task["id"] = tid
        self.tasks.append(task)
        self.save()
        return task

    def toggle(self, task_id):
        for t in self.tasks:
            if t["id"] == task_id:
                t["done"] = not t["done"]
                self.save()
                return t
        return None

    def delete(self, task_id):
        self.tasks = [t for t in self.tasks if t["id"] != task_id]
        self.save()

    def increment_pomodoro(self, task_id):
        for t in self.tasks:
            if t["id"] == task_id:
                t["pomodoros"] = t.get("pomodoros", 0) + 1
                self.save()
                return t
        return None

    def get_active(self):
        return [t for t in self.tasks if not t["done"]]

    def get_done(self):
        return [t for t in self.tasks if t["done"]]
