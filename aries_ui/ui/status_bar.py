from datetime import datetime

from config.settings import FG, DIM, FONT

#psutil reads CPU and battery. If it isn't installed, those just show "–".
try:
    import psutil
except ImportError:
    psutil = None


class StatusBar:
    """Time, CPU and battery in the top-right corner of every screen.
    Drawn without a screen tag, so no screen ever erases it."""

    REFRESH_SEC = 1.0 #How often the numbers change (not 30x a second: saves battery)

    def __init__(self, canvas, width):
        self.canvas = canvas
        #Time on the far right in bright text, CPU/battery just left of it in dim text
        self.time_id = canvas.create_text(width - 16, 16, anchor="ne", text="",
                                          fill=FG, font=(FONT, 12, "bold"))
        self.stats_id = canvas.create_text(width - 110, 16, anchor="ne", text="",
                                           fill=DIM, font=(FONT, 12))
        self.since_refresh = self.REFRESH_SEC #So the first update() fills it in right away

    def update(self, dt):
        """Called every heartbeat from main.py. Only does work once a second."""
        self.since_refresh += dt
        if self.since_refresh < self.REFRESH_SEC:
            return
        self.since_refresh = 0.0

        self.canvas.itemconfigure(self.time_id, text=self._time())
        self.canvas.itemconfigure(self.stats_id,
                                  text=f"CPU {self._cpu()}   BAT {self._battery()}")
        #Screens draw after the bar was created, so lift it back on top
        self.canvas.tag_raise(self.time_id)
        self.canvas.tag_raise(self.stats_id)

    def _time(self):
        return datetime.now().strftime("%I:%M %p").lstrip("0")

    def _cpu(self):
        if psutil is None:
            return "–"
        #interval=None = don't wait, compare with the last call
        return f"{psutil.cpu_percent(interval=None):.0f}%"

    def _battery(self):
        if psutil is None:
            return "–"
        battery = psutil.sensors_battery()
        if battery is None: #No battery sensor (likely on the Pi for now)
            return "–"
        return f"{battery.percent:.0f}%"
