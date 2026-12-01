from input.inputs import Event


class ScreenManager:
    """Keeps a stack of open screens. Only the top one is visible."""

    def __init__(self):
        self.stack = [] #Bottom = Home, top = what you're looking at

    @property
    def current(self):
        """The screen on top, or None if nothing is open."""
        if self.stack:
            return self.stack[-1]
        return None

    def push(self, screen):
        """Open a new screen on top."""
        if self.current is not None:
            self.current.hide()
        self.stack.append(screen)
        screen.show()

    def pop(self):
        """Close the top screen and go back to the one under it."""
        if len(self.stack) <= 1:
            return #Never close Home
        old = self.stack.pop()
        old.hide()
        old.close() #Let it clean up (browser, camera...)
        self.current.show()

    def handle_event(self, event):
        """Give the event to the top screen. Unused BACK = go back."""
        screen = self.current
        if screen is None:
            return
        handled = screen.handle_event(event)
        if not handled and event == Event.BACK:
            self.pop()

    def update(self, dt):
        """Pass the heartbeat on to the visible screen only."""
        if self.current is not None:
            self.current.update(dt)

    def close_all(self):
        """Close every open screen. Used when the whole app quits."""
        while self.stack:
            screen = self.stack.pop()
            screen.close()