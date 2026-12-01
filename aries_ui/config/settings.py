#All the app's settings in one place. Any file can import from here.

DEV_WIDTH, DEV_HEIGHT = 640, 400 #Glasses' screen size
FPS = 30 #Heartbeat speed

#Colors
BG = "#000000" #Black = see-through on the glasses
FG = "#FFFFFF" #Main text
DIM = "#8E8E93" #Secondary text
ACCENT = "#0A84FF" #Highlight color (blue)
PANEL = "#1C1C1E" #Dark gray fill behind the selected item

FONT = "DejaVu Sans"

#Home carousel
ICON_SIZE = 110 #Diameter of the center app circle, in pixels
CAROUSEL_SPACING = 140 #Distance between neighboring apps
SLIDE_SPEED = 12.0 #Higher = snappier slide

#ANO rotary knob on the glasses (Step 5)
KNOB_I2C_ADDR = 0x49 #Check with: i2cdetect -y 1 (the old launcher also tried 0x36)
KNOB_PINS = { #Seesaw pin number for each button on the ANO knob
    "select": 1, #Center button
    "up": 2,
    "left": 3,
    "down": 4,
    "right": 5,
}
KNOB_REVERSE = False #Set True if turning clockwise moves the carousel the wrong way
LONG_PRESS_SEC = 0.6 #Hold the center button this long = BACK