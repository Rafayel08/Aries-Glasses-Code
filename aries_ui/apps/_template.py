"""
TEMPLATE FOR A NEW APP

How to use:
  1. Copy this file and rename it, e.g. apps/weather.py
  2. Rename the class, e.g. WeatherScreen
  3. Fill in the parts marked TODO
  4. Add it to the home carousel in apps/home.py:
       from apps.weather import WeatherScreen
       ("Weather", "#64D2FF", WeatherScreen),      <- new line in APPS

Inputs you can react to in handle_event (laptop key in brackets):
  Event.NEXT    wheel turned clockwise          (Right arrow)
  Event.PREV    wheel turned counter-clockwise  (Left arrow)
  Event.SELECT  center press                    (Enter)
  Event.BACK    long center press               (Esc)
  Event.UP      up button                       (W)
  Event.DOWN    down button                     (S)
  Event.LEFT    left button                     (A)
  Event.RIGHT   right button                    (D)
  Event.VOICE   voice button                    (V)

Rules:
  - Put tags=self.tag on everything you draw, or it won't be erased.
  - Return True from handle_event when you used the event.
    Return False for BACK (unless you need it), so the user can go back.
  - Never use time.sleep() or long loops. Use update(dt) for anything over time.
"""

from config.settings import FG, DIM, ACCENT, PANEL, FONT
from input.inputs import Event
from ui.screen import Screen


class TemplateScreen(Screen):

    def __init__(self, app):
        super().__init__(app) #Always keep this as the first line
        #TODO: this app's variables (what it needs to remember)
        self.selected = 0

    def draw(self):
        """Draw the whole screen. Called when it opens and on every redraw()."""
        w, h = self.app.width, self.app.height
        self.canvas.create_text(w // 2, 50, text="Template", fill=FG,
                                font=(FONT, 22, "bold"), tags=self.tag)
        #TODO: draw the rest of the screen

    def update(self, dt):
        """Runs about 30 times a second. dt = seconds since last time.
        Delete this method if nothing on the screen changes by itself."""
        pass

    def handle_event(self, event):
        """React to input. Return True if you used the event."""
        if event == Event.SELECT:
            #TODO: what the center press does
            self.redraw()
            return True
        return False

    def close(self):
        """Called once when the app is closed for good.
        Release anything it opened: camera, mic, browser, files.
        Delete this method if it opens nothing."""
        pass
