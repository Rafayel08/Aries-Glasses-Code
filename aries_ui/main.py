import argparse
import logging
import queue
import time
import tkinter as tk

from config.settings import DEV_WIDTH, DEV_HEIGHT, FPS, BG, DIM, FONT #NEW
from input.inputs import KeyboardInput
from input.knob import Knob
from ui.screen_manager import ScreenManager #NEW
from ui.status_bar import StatusBar
from apps.home import HomeScreen #NEW


class AriesApp:
    def __init__(self, fullscreen):
        self.root = tk.Tk()
        self.root.title("Aries")
        self.root.configure(bg=BG)

        if fullscreen:
            self.width = self.root.winfo_screenwidth()
            self.height = self.root.winfo_screenheight()
            self.root.attributes("-fullscreen", True)
            try:
                self.root.configure(cursor="none")
            except tk.TclError:
                pass
        else:
            self.width, self.height = DEV_WIDTH, DEV_HEIGHT
            self.root.geometry(f"{self.width}x{self.height}")
            self.root.resizable(False, False)

        self.canvas = tk.Canvas(self.root, width=self.width, height=self.height,
                                bg=BG, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)




        #Things drawn here have no screen tag, so they stay on every screen
        self.status_bar = StatusBar(self.canvas, self.width) #Time, CPU, battery
        self.canvas.create_text(
            self.width // 2, self.height - 16,
            text="Left/Right move   Enter open   Esc back   Ctrl+Q quit", #NEW
            fill=DIM, font=(FONT, 10))




        

        self.events = queue.Queue()
        self.keyboard = KeyboardInput(self.root, self.events)
        self.knob = Knob(self.events) #The real knob (does nothing on the laptop)
        self.knob.start()

        #---- Screens ----                                               #NEW
        self.screens = ScreenManager()
        self.screens.push(HomeScreen(self)) #Home is the first screen

        self.root.bind("<Control-q>", lambda e: self.shutdown())
        self.root.protocol("WM_DELETE_WINDOW", self.shutdown)



        self._last_time = time.perf_counter() #NEW: when the last tick happened
        self._tick_id = None
        self._running = True
        self._tick()

    def _tick(self):
        if not self._running:
            return

        while True:
            try:
                event = self.events.get_nowait()
            except queue.Empty:
                break
            self.screens.handle_event(event) #NEW: the manager decides

        #How long since the last tick? Animations use this.     #NEW
        t = time.perf_counter()
        dt = t - self._last_time
        self._last_time = t
        self.screens.update(dt)
        self.status_bar.update(dt)

        self._tick_id = self.root.after(1000 // FPS, self._tick)

    #handle_event and wheel_position were removed: screens handle events now

    def shutdown(self):
        if not self._running:
            return
        self._running = False
        if self._tick_id is not None:
            self.root.after_cancel(self._tick_id)
        self.knob.stop()
        self.screens.close_all() #Close any open apps (e.g. Chrome)
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pi", action="store_true",
                        help="run fullscreen with no cursor (for the glasses)")
    args = parser.parse_args()
    #Print messages like "Knob connected at 0x49" in the terminal
    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    AriesApp(fullscreen=args.pi).run()