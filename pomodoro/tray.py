import threading


class TrayIcon:
    """System tray icon using pystray if available, otherwise no-op."""

    def __init__(self, app_name="番茄钟"):
        self.app_name = app_name
        self._icon = None
        self._on_show = None
        self._on_quit = None
        self._available = False
        try:
            import pystray
            from PIL import Image, ImageDraw
            self._pystray = pystray
            self._Image = Image
            self._ImageDraw = ImageDraw
            self._available = True
        except ImportError:
            self._pystray = None

    @property
    def available(self):
        return self._available

    def on_show(self, callback):
        self._on_show = callback

    def on_quit(self, callback):
        self._on_quit = callback

    def _create_image(self):
        img = self._Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw = self._ImageDraw.Draw(img)
        draw.ellipse([4, 4, 60, 60], fill="#e74c3c")
        draw.ellipse([24, 2, 30, 14], fill="#27ae60")
        return img

    def start(self):
        if not self._available:
            return
        menu = self._pystray.Menu(
            self._pystray.MenuItem("显示窗口", self._handle_show, default=True),
            self._pystray.MenuItem("退出", self._handle_quit),
        )
        self._icon = self._pystray.Icon(
            self.app_name, self._create_image(), self.app_name, menu
        )
        threading.Thread(target=self._icon.run, daemon=True).start()

    def stop(self):
        if self._icon:
            self._icon.stop()

    def update_tooltip(self, text):
        if self._icon:
            try:
                self._icon.title = text
            except Exception:
                pass

    def _handle_show(self, icon=None, item=None):
        if self._on_show:
            self._on_show()

    def _handle_quit(self, icon=None, item=None):
        if self._on_quit:
            self._on_quit()
