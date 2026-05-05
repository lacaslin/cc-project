import json
import os
from datetime import datetime, timedelta
from collections import defaultdict

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


class StatsManager:
    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self._path = os.path.join(DATA_DIR, "history.json")
        self.records = []
        self.load()

    def load(self):
        if os.path.exists(self._path):
            try:
                with open(self._path, "r", encoding="utf-8") as f:
                    self.records = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.records = []

    def save(self):
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(self.records, f, ensure_ascii=False, indent=2)

    def record_pomodoro(self):
        entry = {
            "time": datetime.now().isoformat(),
            "date": datetime.now().strftime("%Y-%m-%d"),
        }
        self.records.append(entry)
        self.save()

    def today_count(self):
        today = datetime.now().strftime("%Y-%m-%d")
        return sum(1 for r in self.records if r["date"] == today)

    def week_data(self):
        today = datetime.now().date()
        start = today - timedelta(days=6)
        counts = defaultdict(int)
        for r in self.records:
            try:
                d = datetime.fromisoformat(r["time"]).date()
                if start <= d <= today:
                    counts[d.strftime("%m-%d")] += 1
            except (ValueError, KeyError):
                pass

        result = []
        for i in range(7):
            day = start + timedelta(days=i)
            label = day.strftime("%m-%d")
            result.append((label, counts.get(label, 0)))
        return result

    def total_count(self):
        return len(self.records)

    def draw_chart(self, canvas, theme_colors):
        canvas.delete("all")
        w = int(canvas["width"])
        h = int(canvas["height"])
        data = self.week_data()
        if not data:
            return

        max_val = max(v for _, v in data) or 1
        bar_count = len(data)
        bar_w = max(20, (w - 40) // bar_count - 10)
        gap = (w - 40 - bar_w * bar_count) // (bar_count + 1)
        chart_bottom = h - 30
        chart_top = 10
        chart_h = chart_bottom - chart_top

        for i, (label, val) in enumerate(data):
            x = 20 + gap + i * (bar_w + gap)
            bar_h = int((val / max_val) * chart_h) if max_val > 0 else 0
            y0 = chart_bottom - bar_h
            y1 = chart_bottom

            color = theme_colors.get("accent", "#e74c3c")
            canvas.create_rectangle(x, y0, x + bar_w, y1, fill=color, outline="")
            canvas.create_text(
                x + bar_w // 2, chart_bottom + 12,
                text=label, font=("微软雅黑", 8),
                fill=theme_colors.get("fg", "#333")
            )
            if val > 0:
                canvas.create_text(
                    x + bar_w // 2, y0 - 8,
                    text=str(val), font=("微软雅黑", 8, "bold"),
                    fill=theme_colors.get("fg", "#333")
                )
