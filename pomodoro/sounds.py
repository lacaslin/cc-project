import threading


def _beep(freq, duration_ms):
    try:
        import winsound
        winsound.Beep(freq, duration_ms)
    except ImportError:
        pass


def play_work_done():
    threading.Thread(target=_play_work_done, daemon=True).start()


def _play_work_done():
    _beep(880, 150)
    _beep(1100, 150)
    _beep(1320, 300)


def play_break_done():
    threading.Thread(target=_play_break_done, daemon=True).start()


def _play_break_done():
    _beep(1320, 150)
    _beep(1100, 150)
    _beep(880, 300)


def play_tick():
    threading.Thread(target=lambda: _beep(600, 50), daemon=True).start()


WHITE_NOISE_PRESETS = {
    "none": "无",
    "rain": "雨声",
    "cafe": "咖啡馆",
    "forest": "森林",
    "waves": "海浪",
}


class WhiteNoisePlayer:
    """Placeholder for white noise - plays periodic subtle ticks."""

    def __init__(self):
        self._running = False
        self._thread = None
        self._preset = "none"

    @property
    def preset(self):
        return self._preset

    @preset.setter
    def preset(self, value):
        self._preset = value

    def start(self):
        if self._preset == "none":
            return
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _loop(self):
        import time
        while self._running:
            _beep(200, 30)
            time.sleep(3)
