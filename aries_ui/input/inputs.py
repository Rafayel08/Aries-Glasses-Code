#Events

#Using keyboard inputs now but can easily be interchanged for glasses components inputs

from enum import Enum, auto

#These two libraries are purely to understand the code better and the KeyboardInput class. Can be removed in future.
import tkinter as tk
import queue


#Every possible input in the whole app. Screens only ever deal with these,
#never with raw keys or knob pins.
class Event(Enum):
    NEXT = auto() #Wheel turned clockwise
    PREV = auto() #Wheel turned counter-clockwise
    SELECT = auto() #Center press
    BACK = auto() #Long center press
    UP = auto() #The 4 direction buttons on the knob
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()
    VOICE = auto() #Start voice input


#Laptop keyboard -> Event. Keys are lowercase so Caps Lock doesn't matter.
KEY_MAP = {
    "right":  Event.NEXT,
    "left":   Event.PREV,
    "return": Event.SELECT,
    "escape": Event.BACK,
    "w":      Event.UP,
    "s":      Event.DOWN,
    "a":      Event.LEFT,
    "d":      Event.RIGHT,
    "v":      Event.VOICE,
}


class KeyboardInput:
    """Turns key presses into Events and puts them in the queue."""

    def __init__(self, root: tk.Tk, event_queue: queue.Queue):
        self.queue = event_queue
        root.bind("<KeyPress>", self._on_key) #One binding catches every key

    def _on_key(self, e):
        event = KEY_MAP.get(e.keysym.lower()) #None if the key isn't in the map
        if event is not None:
            self.queue.put(event) #Queue has function put because object passed into it is of queue.Queue()

            #Read more about queue.Queue() here: https://docs.python.org/3/library/queue.html
            #Very elegant queue system and instead of having to write my own version of this python already has it built in.
            #How I did not know about this is beyond me