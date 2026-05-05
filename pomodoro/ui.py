import tkinter as tk
from tkinter import ttk, messagebox
from timer import TimerEngine, State
from task_manager import TaskManager
from stats import StatsManager
from sounds import play_work_done, play_break_done, WhiteNoisePlayer, WHITE_NOISE_PRESETS
from tray import TrayIcon
from config import Config

THEMES = {
    "light": {
        "bg": "#f5f5f5",
        "fg": "#333333",
        "card_bg": "#ffffff",
        "accent": "#e74c3c",
        "accent_hover": "#c0392b",
        "green": "#27ae60",
        "blue": "#3498db",
        "timer_bg": "#ffffff",
        "timer_fg": "#e74c3c",
        "status_fg": "#666666",
        "btn_fg": "#ffffff",
        "border": "#e0e0e0",
        "done_fg": "#999999",
        "chart_bg": "#ffffff",
    },
    "dark": {
        "bg": "#1a1a2e",
        "fg": "#e0e0e0",
        "card_bg": "#16213e",
        "accent": "#e74c3c",
        "accent_hover": "#ff6b6b",
        "green": "#2ecc71",
        "blue": "#3498db",
        "timer_bg": "#16213e",
        "timer_fg": "#e74c3c",
        "status_fg": "#aaaaaa",
        "btn_fg": "#ffffff",
        "border": "#2a2a4a",
        "done_fg": "#666666",
        "chart_bg": "#16213e",
    },
}


class PomodoroApp:
    def __init__(self):
        self.config = Config()
        self.timer = TimerEngine(self.config)
        self.task_mgr = TaskManager()
        self.stats_mgr = StatsManager()
        self.noise_player = WhiteNoisePlayer()
        self.tray = TrayIcon()
        self.selected_task_id = None

        self.root = tk.Tk()
        self.root.title("番茄钟")
        self.root.geometry("420x680")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self.theme = THEMES.get(self.config["theme"], THEMES["light"])
        self.root.configure(bg=self.theme["bg"])

        self._build_ui()
        self._apply_theme()
        self._bind_shortcuts()

        self.timer.on_tick(self._on_tick)
        self.timer.on_finish(self._on_finish)

        if self.tray.available:
            self.tray.on_show(self._restore_from_tray)
            self.tray.on_quit(self._quit)
            self.tray.start()

        self._tick_loop()

    def _build_ui(self):
        self.main_frame = tk.Frame(self.root, bg=self.theme["bg"])
        self.main_frame.pack(fill="both", expand=True, padx=16, pady=10)

        self._build_header()
        self._build_timer_section()
        self._build_controls()
        self._build_pomodoro_counter()
        self._build_task_section()
        self._build_stats_section()
        self._build_noise_section()
        self._build_theme_toggle()

    def _build_header(self):
        f = tk.Frame(self.main_frame, bg=self.theme["bg"])
        f.pack(fill="x", pady=(0, 8))
        tk.Label(
            f, text="🍅 番茄钟", font=("微软雅黑", 18, "bold"),
            bg=self.theme["bg"], fg=self.theme["accent"]
        ).pack(side="left")

    def _build_timer_section(self):
        self.timer_frame = tk.Frame(
            self.main_frame, bg=self.theme["timer_bg"],
            highlightbackground=self.theme["border"], highlightthickness=1
        )
        self.timer_frame.pack(fill="x", pady=8, ipady=20)

        self.time_label = tk.Label(
            self.timer_frame, text="25 : 00",
            font=("Consolas", 52, "bold"),
            bg=self.theme["timer_bg"], fg=self.theme["timer_fg"]
        )
        self.time_label.pack()

        self.status_label = tk.Label(
            self.timer_frame, text="准备开始",
            font=("微软雅黑", 12),
            bg=self.theme["timer_bg"], fg=self.theme["status_fg"]
        )
        self.status_label.pack()

        self.progress_var = tk.DoubleVar(value=0)
        style = ttk.Style()
        style.theme_use("default")
        self.progress_bar = ttk.Progressbar(
            self.timer_frame, variable=self.progress_var,
            maximum=100, length=300, mode="determinate"
        )
        self.progress_bar.pack(pady=(10, 0))

    def _build_controls(self):
        f = tk.Frame(self.main_frame, bg=self.theme["bg"])
        f.pack(fill="x", pady=8)

        btn_style = {"font": ("微软雅黑", 11), "relief": "flat", "cursor": "hand2", "padx": 16, "pady": 6}

        self.start_btn = tk.Button(
            f, text="▶ 开始", bg=self.theme["green"], fg=self.theme["btn_fg"],
            command=self._on_start, **btn_style
        )
        self.start_btn.pack(side="left", expand=True, padx=4)

        self.pause_btn = tk.Button(
            f, text="⏸ 暂停", bg=self.theme["blue"], fg=self.theme["btn_fg"],
            command=self._on_pause, state="disabled", **btn_style
        )
        self.pause_btn.pack(side="left", expand=True, padx=4)

        self.reset_btn = tk.Button(
            f, text="↺ 重置", bg=self.theme["accent"], fg=self.theme["btn_fg"],
            command=self._on_reset, **btn_style
        )
        self.reset_btn.pack(side="left", expand=True, padx=4)

    def _build_pomodoro_counter(self):
        self.counter_frame = tk.Frame(self.main_frame, bg=self.theme["bg"])
        self.counter_frame.pack(fill="x", pady=4)
        self.counter_label = tk.Label(
            self.counter_frame, text="已完成: 0 个番茄",
            font=("微软雅黑", 11), bg=self.theme["bg"], fg=self.theme["fg"]
        )
        self.counter_label.pack()

    def _build_task_section(self):
        card = tk.Frame(
            self.main_frame, bg=self.theme["card_bg"],
            highlightbackground=self.theme["border"], highlightthickness=1
        )
        card.pack(fill="x", pady=8)

        tk.Label(
            card, text="📋 任务列表", font=("微软雅黑", 12, "bold"),
            bg=self.theme["card_bg"], fg=self.theme["fg"]
        ).pack(anchor="w", padx=12, pady=(8, 4))

        input_f = tk.Frame(card, bg=self.theme["card_bg"])
        input_f.pack(fill="x", padx=12, pady=4)

        self.task_entry = tk.Entry(
            input_f, font=("微软雅黑", 10),
            bg=self.theme["bg"], fg=self.theme["fg"], relief="flat"
        )
        self.task_entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.task_entry.bind("<Return>", lambda e: self._add_task())

        tk.Button(
            input_f, text="添加", font=("微软雅黑", 9),
            bg=self.theme["green"], fg=self.theme["btn_fg"],
            relief="flat", command=self._add_task, cursor="hand2"
        ).pack(side="right", padx=(8, 0))

        self.task_list_frame = tk.Frame(card, bg=self.theme["card_bg"])
        self.task_list_frame.pack(fill="x", padx=12, pady=(0, 8))

        self._refresh_tasks()

    def _build_stats_section(self):
        card = tk.Frame(
            self.main_frame, bg=self.theme["card_bg"],
            highlightbackground=self.theme["border"], highlightthickness=1
        )
        card.pack(fill="x", pady=8)

        tk.Label(
            card, text="📊 统计", font=("微软雅黑", 12, "bold"),
            bg=self.theme["card_bg"], fg=self.theme["fg"]
        ).pack(anchor="w", padx=12, pady=(8, 4))

        self.chart_canvas = tk.Canvas(
            card, width=370, height=120,
            bg=self.theme["chart_bg"], highlightthickness=0
        )
        self.chart_canvas.pack(padx=12, pady=4)

        self.stats_summary = tk.Label(
            card, text="", font=("微软雅黑", 10),
            bg=self.theme["card_bg"], fg=self.theme["status_fg"]
        )
        self.stats_summary.pack(anchor="w", padx=12, pady=(0, 8))

        self._refresh_stats()

    def _build_noise_section(self):
        f = tk.Frame(self.main_frame, bg=self.theme["bg"])
        f.pack(fill="x", pady=4)

        tk.Label(
            f, text="🎵 白噪音:", font=("微软雅黑", 10),
            bg=self.theme["bg"], fg=self.theme["fg"]
        ).pack(side="left")

        self.noise_var = tk.StringVar(value=self.config["white_noise"])
        for key, label in WHITE_NOISE_PRESETS.items():
            tk.Radiobutton(
                f, text=label, variable=self.noise_var, value=key,
                font=("微软雅黑", 9), bg=self.theme["bg"], fg=self.theme["fg"],
                selectcolor=self.theme["card_bg"],
                activebackground=self.theme["bg"],
                command=self._on_noise_change
            ).pack(side="left", padx=4)

    def _build_theme_toggle(self):
        f = tk.Frame(self.main_frame, bg=self.theme["bg"])
        f.pack(fill="x", pady=4)

        tk.Label(
            f, text="🎨 主题:", font=("微软雅黑", 10),
            bg=self.theme["bg"], fg=self.theme["fg"]
        ).pack(side="left")

        self.theme_var = tk.StringVar(value=self.config["theme"])
        for key, label in [("light", "亮色"), ("dark", "暗色")]:
            tk.Radiobutton(
                f, text=label, variable=self.theme_var, value=key,
                font=("微软雅黑", 9), bg=self.theme["bg"], fg=self.theme["fg"],
                selectcolor=self.theme["card_bg"],
                activebackground=self.theme["bg"],
                command=self._on_theme_change
            ).pack(side="left", padx=4)

    def _bind_shortcuts(self):
        self.root.bind("<space>", lambda e: self._toggle_start_pause())
        self.root.bind("r", lambda e: self._on_reset())
        self.root.bind("R", lambda e: self._on_reset())
        self.root.bind("<Control-q>", lambda e: self._quit())

    def _apply_theme(self):
        t = self.theme
        self.root.configure(bg=t["bg"])
        self.main_frame.configure(bg=t["bg"])
        self.timer_frame.configure(bg=t["timer_bg"], highlightbackground=t["border"])
        self.time_label.configure(bg=t["timer_bg"], fg=t["timer_fg"])
        self.status_label.configure(bg=t["timer_bg"], fg=t["status_fg"])
        self.counter_frame.configure(bg=t["bg"])
        self.counter_label.configure(bg=t["bg"], fg=t["fg"])
        self.chart_canvas.configure(bg=t["chart_bg"])

    # ---- Timer callbacks ----

    def _on_tick(self, time_str, remaining, total):
        self.root.after(0, self._update_display, time_str, remaining, total)

    def _update_display(self, time_str, remaining, total):
        self.time_label.config(text=time_str)
        self.status_label.config(text=self.timer.status_text())
        if total > 0:
            self.progress_var.set((1 - remaining / total) * 100)
        if self.tray.available:
            self.tray.update_tooltip(f"{time_str} - {self.timer.status_text()}")

    def _on_finish(self, event, count):
        self.root.after(0, self._handle_finish, event, count)

    def _handle_finish(self, event, count):
        if event == "work_done":
            self.stats_mgr.record_pomodoro()
            self._refresh_stats()
            self._refresh_counter()
            play_work_done()
            if self.selected_task_id:
                self.task_mgr.increment_pomodoro(self.selected_task_id)
                self._refresh_tasks()
            messagebox.showinfo("番茄完成", f"已完成第 {count} 个番茄！休息一下吧。")
        else:
            play_break_done()
            messagebox.showinfo("休息结束", "休息结束，准备开始下一个番茄！")
            if self.config.get("auto_start_work", False):
                self._on_start()

    # ---- Button handlers ----

    def _on_start(self):
        if self.timer.state == State.IDLE:
            self.timer.start_work()
        elif self.timer.state == State.PAUSED:
            self.timer.resume()
        self.start_btn.config(state="disabled")
        self.pause_btn.config(state="normal")
        self.noise_player.start()

    def _on_pause(self):
        self.timer.pause()
        self.start_btn.config(state="normal", text="▶ 继续")
        self.pause_btn.config(state="disabled")
        self.noise_player.stop()

    def _on_reset(self):
        self.timer.reset()
        self.start_btn.config(state="normal", text="▶ 开始")
        self.pause_btn.config(state="disabled")
        self.progress_var.set(0)
        self.time_label.config(text="25 : 00")
        self.status_label.config(text="准备开始")
        self.noise_player.stop()

    def _toggle_start_pause(self):
        if self.timer.state in (State.WORKING, State.SHORT_BREAK, State.LONG_BREAK):
            self._on_pause()
        elif self.timer.state in (State.IDLE, State.PAUSED):
            self._on_start()

    # ---- Task management ----

    def _add_task(self):
        text = self.task_entry.get().strip()
        if text:
            self.task_mgr.add(text)
            self.task_entry.delete(0, "end")
            self._refresh_tasks()

    def _refresh_tasks(self):
        for w in self.task_list_frame.winfo_children():
            w.destroy()

        for task in self.task_mgr.tasks:
            f = tk.Frame(self.task_list_frame, bg=self.theme["card_bg"])
            f.pack(fill="x", pady=1)

            var = tk.BooleanVar(value=task["done"])
            cb = tk.Checkbutton(
                f, variable=var,
                bg=self.theme["card_bg"], fg=self.theme["fg"],
                selectcolor=self.theme["card_bg"],
                activebackground=self.theme["card_bg"],
                command=lambda tid=task["id"]: self._toggle_task(tid)
            )
            cb.pack(side="left")

            text = task["text"]
            if task.get("pomodoros", 0) > 0:
                text += f"  🍅×{task['pomodoros']}"

            fg = self.theme["done_fg"] if task["done"] else self.theme["fg"]
            tk.Label(
                f, text=text, font=("微软雅黑", 10),
                bg=self.theme["card_bg"], fg=fg
            ).pack(side="left", padx=4)

            select_btn = tk.Button(
                f, text="选中", font=("微软雅黑", 8),
                bg=self.theme["blue"], fg=self.theme["btn_fg"],
                relief="flat", cursor="hand2",
                command=lambda tid=task["id"]: self._select_task(tid)
            )
            select_btn.pack(side="right", padx=2)

            del_btn = tk.Button(
                f, text="✕", font=("微软雅黑", 8),
                bg=self.theme["accent"], fg=self.theme["btn_fg"],
                relief="flat", cursor="hand2",
                command=lambda tid=task["id"]: self._delete_task(tid)
            )
            del_btn.pack(side="right", padx=2)

    def _toggle_task(self, task_id):
        self.task_mgr.toggle(task_id)
        self._refresh_tasks()

    def _delete_task(self, task_id):
        self.task_mgr.delete(task_id)
        if self.selected_task_id == task_id:
            self.selected_task_id = None
        self._refresh_tasks()

    def _select_task(self, task_id):
        self.selected_task_id = task_id
        for task in self.task_mgr.tasks:
            if task["id"] == task_id:
                self.status_label.config(text=f"当前任务: {task['text']}")
                break

    # ---- Stats ----

    def _refresh_stats(self):
        self.stats_mgr.draw_chart(self.chart_canvas, self.theme)
        today = self.stats_mgr.today_count()
        total = self.stats_mgr.total_count()
        self.stats_summary.config(text=f"今日: {today} 个番茄  |  总计: {total} 个番茄")

    def _refresh_counter(self):
        count = self.timer.pomodoro_count
        tomatoes = "🍅" * min(count, 10)
        if count > 10:
            tomatoes += f"+{count - 10}"
        self.counter_label.config(text=f"已完成: {tomatoes} ({count})")

    # ---- Noise ----

    def _on_noise_change(self):
        preset = self.noise_var.get()
        self.noise_player.preset = preset
        self.config["white_noise"] = preset

    # ---- Theme ----

    def _on_theme_change(self):
        theme_key = self.theme_var.get()
        self.config["theme"] = theme_key
        self.theme = THEMES.get(theme_key, THEMES["light"])
        self._apply_theme()
        self._refresh_tasks()
        self._refresh_stats()

    # ---- Window management ----

    def _on_close(self):
        if self.tray.available:
            self.root.withdraw()
        else:
            self._quit()

    def _restore_from_tray(self):
        self.root.after(0, self.root.deiconify)

    def _quit(self):
        self.noise_player.stop()
        self.tray.stop()
        self.root.after(0, self.root.destroy)

    def _tick_loop(self):
        self.timer.tick()
        self.root.after(200, self._tick_loop)

    def run(self):
        self.root.mainloop()
