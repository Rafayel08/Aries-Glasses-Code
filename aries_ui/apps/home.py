import math

from config.settings import FG, FONT, ICON_SIZE, CAROUSEL_SPACING, SLIDE_SPEED
from input.inputs import Event
from ui.screen import Screen
from apps.placeholder import PlaceholderScreen
from apps.chrome import ChromeScreen

#(name, circle color, screen to open). None = "coming soon" placeholder.
#Real icons come in Step 4b.
APPS = [
    ("Camera",    "#FF9F0A", None),
    ("Photos",    "#FF375F", None),
    ("Assistant", "#0A84FF", None),
    ("Chrome",    "#4285F4", ChromeScreen),
    ("Translate", "#30D158", None),
    ("Settings",  "#8E8E93", None),
    ("Power",     "#FF453A", None),
]


def fade(color, amount):
    """Darken a hex color toward black. amount 1.0 = unchanged, 0.0 = black.
    On the glasses, darker = more see-through, so this is how far-away
    apps 'fade out'."""
    r = int(int(color[1:3], 16) * amount)
    g = int(int(color[3:5], 16) * amount)
    b = int(int(color[5:7], 16) * amount)
    return f"#{r:02x}{g:02x}{b:02x}"






#Claude wrote this. It is the carousel. Adding apps it pretty easy though.
class HomeScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.selected = 0 #Where we're GOING (whole number, can be any integer)
        self.scroll = 0.0 #Where we ARE right now (slides toward selected)

    def update(self, dt):
        """Every heartbeat: slide scroll a bit closer to selected."""
        if self.scroll == self.selected:
            return #Not moving: do nothing at all
        gap = self.selected - self.scroll
        if abs(gap) < 0.01:
            self.scroll = float(self.selected) #Close enough: snap exactly
        else:
            self.scroll += gap * (1 - math.exp(-SLIDE_SPEED * dt))
        self.redraw()

    def draw(self):
        w, h = self.app.width, self.app.height
        cx, cy = w // 2, h // 2 - 10 #Center of the carousel

        #The 8 slots around the current scroll position.
        #Sort farthest-first so the center app is drawn last (on top).
        first = math.floor(self.scroll) - 3
        slots = sorted(range(first, first + 8),
                       key=lambda k: abs(k - self.scroll), reverse=True)

        for k in slots:
            offset = k - self.scroll #How far from center (can be 1.37 etc.)
            dist = abs(offset)
            if dist > 3:
                continue #Too far away to show
            name, color, _ = APPS[k % len(APPS)] #% makes the list repeat forever

            size = ICON_SIZE * (1 - 0.2 * min(dist, 2)) #Smaller further out
            bright = max(0.0, 1 - 0.35 * dist) #Darker further out
            x = cx + offset * CAROUSEL_SPACING
            r = size / 2

            self.canvas.create_oval(x - r, cy - r, x + r, cy + r,
                                    fill=fade(color, bright), outline="",
                                    tags=self.tag)
            self.canvas.create_text(x, cy, text=name[0],
                                    fill=fade(FG, bright),
                                    font=(FONT, int(size * 0.4), "bold"),
                                    tags=self.tag)

        #Name of the selected app under the carousel
        name, _, _ = APPS[self.selected % len(APPS)]
        self.canvas.create_text(cx, cy + ICON_SIZE // 2 + 40, text=name,
                                fill=FG, font=(FONT, 20, "bold"), tags=self.tag)

    def handle_event(self, event):
        #Only change the target. update() does the sliding.
        if event == Event.NEXT:
            self.selected += 1
            return True
        if event == Event.PREV:
            self.selected -= 1
            return True
        if event == Event.SELECT:
            name, _, screen_class = APPS[self.selected % len(APPS)]
            if screen_class is None:
                screen = PlaceholderScreen(self.app, name)
            else:
                screen = screen_class(self.app) #The screen gets made here
            self.app.screens.push(screen)
            return True
        return False