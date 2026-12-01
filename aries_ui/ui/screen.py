#Core Screen

class Screen:
    """The base every screen (Home, Camera, Settings...) is built on. 
    Each screen draws on the app's one shared canvas. 
    Everything it draws gets labeled with its own tag, 
    so hiding the screen = deleting that tag.
    """

    def __init__(self, app):
        self.app = app #Access to the whole app (size, screens, etc.)
        self.canvas = app.canvas #Shortcut, used constantly
        self.tag = f"screen-{id(self)}" #A label unique to this screen

    def show(self):
        """Called when this screen comes to the front."""
        self.draw()

    def hide(self):
        """Called when this screen leaves the front. Erases its drawings."""
        self.canvas.delete(self.tag)

    def redraw(self):
        """Erase and draw again, after something on the screen changed."""
        self.hide()
        self.draw()

    def draw(self):
        """Each screen replaces this with its own drawing code."""
        pass

    def update(self, dt):
        """Called every heartbeat. dt = seconds since the last one.
        Screens that animate replace this. Most screens don't need it."""
        pass

    def handle_event(self, event):
        """Each screen replaces this. Return True if the event was used."""
        return False

    def close(self):
        """Called once when this screen is closed for good (BACK or quitting).
        Screens that open things (browser, camera, mic) release them here."""
        pass