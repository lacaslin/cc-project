import time
from enum import Enum


class State(Enum):
    IDLE = "idle"
    WORKING = "working"
    SHORT_BREAK = "short_break"
    LONG_BREAK = "long_break"
    PAUSED = "paused"


class TimerEngine:
    def __init__(self, config):
        self.config = config
        self.state = State.IDLE
        self._remaining = 0
        self._total = 0
        self._round = 0
        self._pomodoro_count = 0
        self._last_tick = 0
        self._on_tick = None
        self._on_finish = None

    @property
    def remaining(self):
        return self._remaining

    @property
    def total(self):
        return self._total

    @property
    def pomodoro_count(self):
        return self._pomodoro_count

    @property
    def round(self):
        return self._round

    def on_tick(self, callback):
        self._on_tick = callback

    def on_finish(self, callback):
        self._on_finish = callback

    def _time_str(self, seconds):
        m, s = divmod(int(seconds), 60)
        return f"{m:02d} : {s:02d}"

    def display_time(self):
        return self._time_str(self._remaining)

    def status_text(self):
        if self.state == State.IDLE:
            return "准备开始"
        elif self.state == State.WORKING:
            return f"工作中... (第 {self._round} 轮)"
        elif self.state == State.SHORT_BREAK:
            return "短休息中..."
        elif self.state == State.LONG_BREAK:
            return "长休息中..."
        elif self.state == State.PAUSED:
            return "已暂停"
        return ""

    def start_work(self):
        self.state = State.WORKING
        self._total = self.config["work_minutes"] * 60
        self._remaining = self._total
        self._round += 1
        self._last_tick = time.time()

    def start_break(self, is_long=False):
        if is_long:
            self.state = State.LONG_BREAK
            self._total = self.config["long_break"] * 60
        else:
            self.state = State.SHORT_BREAK
            self._total = self.config["short_break"] * 60
        self._remaining = self._total
        self._last_tick = time.time()

    def pause(self):
        if self.state in (State.WORKING, State.SHORT_BREAK, State.LONG_BREAK):
            self._paused_state = self.state
            self.state = State.PAUSED

    def resume(self):
        if self.state == State.PAUSED:
            self.state = self._paused_state
            self._last_tick = time.time()

    def reset(self):
        self.state = State.IDLE
        self._remaining = 0
        self._total = 0
        self._round = 0

    def tick(self):
        if self.state not in (State.WORKING, State.SHORT_BREAK, State.LONG_BREAK):
            return

        now = time.time()
        elapsed = now - self._last_tick
        self._last_tick = now
        self._remaining = max(0, self._remaining - elapsed)

        if self._on_tick:
            self._on_tick(self.display_time(), self._remaining, self._total)

        if self._remaining <= 0:
            self._finish_round()

    def _finish_round(self):
        finished_state = self.state
        if finished_state == State.WORKING:
            self._pomodoro_count += 1
            is_long = (self._round % self.config["rounds_before_long"]) == 0
            if self._on_finish:
                self._on_finish("work_done", self._pomodoro_count)
            self.start_break(is_long=is_long)
        else:
            if self._on_finish:
                self._on_finish("break_done", self._pomodoro_count)
            self.state = State.IDLE
