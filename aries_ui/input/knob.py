import logging
import threading
import time

from config.settings import KNOB_I2C_ADDR, KNOB_PINS, KNOB_REVERSE, LONG_PRESS_SEC
from input.inputs import Event

#These libraries only exist on the Pi (pip install adafruit-blinka adafruit-circuitpython-seesaw).
#On the laptop they're missing, so the knob just turns itself off and the keyboard still works.
try:
    import board
    from adafruit_seesaw.seesaw import Seesaw
except Exception:
    board = None
    Seesaw = None

log = logging.getLogger("Knob")

#The 4 direction buttons and the Event each one sends
BUTTON_EVENTS = {
    "up": Event.UP,
    "down": Event.DOWN,
    "left": Event.LEFT,
    "right": Event.RIGHT,
}


class Knob:
    """Reads the ANO rotary knob over I2C and puts Events in the queue,
    exactly like KeyboardInput does. Runs in its own background thread.

    Turn clockwise      -> NEXT
    Turn the other way  -> PREV
    Tap center          -> SELECT
    Hold center         -> BACK (sent as soon as the hold time is reached)
    Direction buttons   -> UP / DOWN / LEFT / RIGHT
    """

    POLL_SEC = 0.02 #Check the knob 50 times a second

    def __init__(self, event_queue):
        self.queue = event_queue
        self.seesaw = None #The knob's chip, once connected
        self.thread = None
        self.stop_event = threading.Event() #Set this to tell the thread to stop

        self.last_position = 0 #Wheel position at the last check
        self.pressed = {name: False for name in KNOB_PINS} #Which buttons were down last check
        self.select_down_at = 0.0 #When the center button was pressed
        self.long_press_sent = False #Already sent BACK for this hold?

        #One number with a 1 in each button's pin position, so all 5 buttons
        #can be read with a single I2C message
        self.mask = 0
        for pin in KNOB_PINS.values():
            self.mask |= 1 << pin

    @property
    def available(self):
        """True when the knob is connected and being read."""
        return self.seesaw is not None

    def start(self):
        if Seesaw is None:
            log.info("Knob libraries not installed: keyboard only")
            return
        try:
            self.seesaw = Seesaw(board.I2C(), addr=KNOB_I2C_ADDR)
            self.seesaw.pin_mode_bulk(self.mask, self.seesaw.INPUT_PULLUP)
            self.last_position = self.read_position()
        except Exception as error:
            log.warning("Knob not found at %s: %s", hex(KNOB_I2C_ADDR), error)
            self.seesaw = None
            return
        self.thread = threading.Thread(target=self._run, name="Knob", daemon=True)
        self.thread.start()
        log.info("Knob connected at %s", hex(KNOB_I2C_ADDR))

    def stop(self):
        self.stop_event.set()
        if self.thread is not None:
            self.thread.join(timeout=1)

    def _run(self):
        """The background thread. Sleeping is fine here: this isn't the UI thread."""
        while not self.stop_event.is_set():
            try:
                self.poll(time.perf_counter())
            except Exception:
                log.exception("Knob stopped working")
                self.seesaw = None
                return
            time.sleep(self.POLL_SEC)

    def poll(self, now):
        """One check of the wheel and all buttons."""
        #Wheel: how many clicks since last time, and which way
        position = self.read_position()
        steps = position - self.last_position
        self.last_position = position
        for _ in range(abs(steps)):
            self.queue.put(Event.NEXT if steps > 0 else Event.PREV)

        #Buttons: read all 5 at once
        bits = self.seesaw.digital_read_bulk(self.mask)
        for name, pin in KNOB_PINS.items():
            is_down = not (bits & (1 << pin)) #Pull-up wiring: pressed reads as 0
            was_down = self.pressed[name]
            self.pressed[name] = is_down

            if name == "select":
                self.handle_select(is_down, was_down, now)
            elif is_down and not was_down: #Just pressed
                self.queue.put(BUTTON_EVENTS[name])

    def handle_select(self, is_down, was_down, now):
        """Center button: a tap is SELECT, a hold is BACK."""
        if is_down and not was_down:
            #Just pressed: start timing
            self.select_down_at = now
            self.long_press_sent = False
        elif is_down and not self.long_press_sent and now - self.select_down_at >= LONG_PRESS_SEC:
            #Still held and long enough: BACK right away, don't wait for release
            self.queue.put(Event.BACK)
            self.long_press_sent = True
        elif not is_down and was_down and not self.long_press_sent:
            #Released quickly: it was a tap
            self.queue.put(Event.SELECT)

    def read_position(self):
        position = self.seesaw.encoder_position()
        return -position if KNOB_REVERSE else position
