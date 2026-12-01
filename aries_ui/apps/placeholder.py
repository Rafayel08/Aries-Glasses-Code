#Placeholder Apps. Mainly for testing.

from config.settings import FG, DIM, FONT
from ui.screen import Screen


class PlaceholderScreen(Screen):
    """Stand-in for apps that aren't built yet."""

    def __init__(self, app, title):
        super().__init__(app) #Run Screen's setup first
        self.title = title

    def draw(self):
        w, h = self.app.width, self.app.height
        self.canvas.create_text(w // 2, h // 2 - 20, text=self.title,
                                fill=FG, font=(FONT, 28, "bold"), tags=self.tag)
        self.canvas.create_text(w // 2, h // 2 + 20,
                                text="Coming soon. Press Esc to go back.",
                                fill=DIM, font=(FONT, 13), tags=self.tag)

    #No handle_event here, so it uses Screen's version, which returns False
    #for everything. That means BACK falls through to the manager and goes back.