import os
import shutil
import subprocess
import sys
import tkinter as tk
from pathlib import Path

from config.settings import BG, FG, DIM, FONT
from input.inputs import Event
from ui.screen import Screen

HOME_URL = "https://www.google.com" #The page Chrome opens on
BAR_H = 32 #Height of the Aries bar above Chrome

#Chrome keeps its own settings/history for this app in aries_ui/data/chrome-profile
PROFILE_DIR = Path(__file__).resolve().parent.parent / "data" / "chrome-profile"


def find_chrome():
    """Return the path to Chrome/Chromium, or None if it isn't installed."""
    #Linux (the Pi usually has "chromium-browser" or "chromium")
    for name in ("chromium-browser", "chromium", "google-chrome", "google-chrome-stable"):
        path = shutil.which(name)
        if path:
            return path
    #Mac, for testing on your laptop
    mac_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if Path(mac_path).exists():
        return mac_path
    return None


def can_embed():
    """True when Chrome's window can be attached INSIDE our window.
    That needs Linux running X11 (not Wayland) with xdotool installed,
    which is the setup on the Pi. Anywhere else, Chrome is just placed
    exactly over our window instead."""
    return (
        sys.platform.startswith("linux")
        and bool(os.environ.get("DISPLAY"))
        and not os.environ.get("WAYLAND_DISPLAY")
        and shutil.which("xdotool") is not None
    )


class ChromeScreen(Screen):
    """Opening this app opens Chrome right away, inside the Aries screen,
    under a thin Aries bar. Long press (Esc) closes Chrome and goes Home."""

    def __init__(self, app):
        super().__init__(app)
        self.process = None #The running Chrome program, or None
        self.message = "Opening Chrome..."
        self.frame = None #The spot in our window Chrome gets attached to (Pi)
        self.chrome_window = None #Chrome's window ID once attached (Pi)
        self.embed_wait = 0.0 #Time since we last looked for Chrome's window

    @property
    def browser_open(self):
        """True while our Chrome is still running."""
        return self.process is not None and self.process.poll() is None

    def show(self):
        super().show()
        if self.process is None:
            self.open_browser() #Entering the app = opening Chrome

    def browser_area(self):
        """Where Chrome goes, in screen pixels: everything under the Aries bar."""
        x = self.app.root.winfo_rootx()
        y = self.app.root.winfo_rooty() + BAR_H
        return x, y, self.app.width, self.app.height - BAR_H

    def draw(self):
        w, h = self.app.width, self.app.height

        #The Aries bar across the top. No background fill, so the clock
        #from main.py still shows in the top-right corner.
        self.canvas.create_text(12, BAR_H // 2, anchor="w", text="Chrome", fill=FG,
                                font=(FONT, 14, "bold"), tags=self.tag)
        self.canvas.create_text(w // 2, BAR_H // 2, text="Hold (Esc) to close",
                                fill=DIM, font=(FONT, 10), tags=self.tag)
        self.canvas.create_line(0, BAR_H, w, BAR_H, fill=DIM, tags=self.tag)

        #Shown under Chrome: visible while it loads, or if it closes
        self.canvas.create_text(w // 2, (BAR_H + h) // 2, text=self.message,
                                fill=DIM, font=(FONT, 14), tags=self.tag)

        #On the Pi, Chrome lives inside this frame. Canvas "window" items
        #always sit on top of drawings, so it covers the message.
        if self.frame is not None:
            self.canvas.create_window(0, BAR_H + 1, anchor="nw", window=self.frame,
                                      width=w, height=h - BAR_H - 1, tags=self.tag)

    def update(self, dt):
        #Chrome was quit (Cmd+Q on the Mac) or crashed: go straight back Home
        if self.process is not None and self.process.poll() is not None:
            self.process = None
            self.app.screens.pop() #pop() also calls close(), which cleans up
            return

        #On the Pi: look for Chrome's window 4 times a second until we find
        #it, then attach it inside ours
        if self.browser_open and self.chrome_window is None and can_embed():
            self.embed_wait += dt
            if self.embed_wait >= 0.25:
                self.embed_wait = 0.0
                self.try_embed()

    def handle_event(self, event):
        if event == Event.BACK:
            return False #Manager goes Home, and close() shuts Chrome
        if event == Event.SELECT and not self.browser_open:
            self.open_browser() #Reopen if it was closed
        return True #Wheel etc. don't do anything in Chrome yet

    def open_browser(self):
        chrome = find_chrome()
        if chrome is None:
            self.message = "Chrome / Chromium is not installed"
            self.redraw()
            return
        PROFILE_DIR.mkdir(parents=True, exist_ok=True)
        x, y, w, h = self.browser_area()
        args = [
            chrome,
            f"--user-data-dir={PROFILE_DIR}", #Own profile = own Chrome we can close
            f"--app={HOME_URL}", #No tabs or address bar
            f"--window-size={w},{h}",
            f"--window-position={x},{y}",
            "--no-first-run", #Skip Chrome's welcome screens
            "--no-default-browser-check",
        ]
        if sys.platform.startswith("linux"):
            args.append("--disable-gpu") #The old launcher needed this on the Pi
        #Popen returns immediately, so our UI keeps running while Chrome is open
        self.process = subprocess.Popen(args, stdout=subprocess.DEVNULL,
                                        stderr=subprocess.DEVNULL)
        self.chrome_window = None
        self.embed_wait = 0.0
        self.message = "Opening Chrome..."
        self.redraw()

    def try_embed(self):
        """Pi only: find Chrome's window and attach it inside our window."""
        result = subprocess.run(
            ["xdotool", "search", "--onlyvisible", "--pid", str(self.process.pid)],
            capture_output=True, text=True,
        )
        ids = result.stdout.split()
        if not ids:
            return #Not open yet, try again next time
        self.chrome_window = ids[-1]

        _, _, w, h = self.browser_area()
        self.frame = tk.Frame(self.canvas, bg=BG)
        self.redraw() #draw() places the frame under the bar
        self.canvas.update_idletasks() #Make sure the frame exists on screen
        parent = str(self.frame.winfo_id()) #The frame's own window ID

        for command in (
            ["windowreparent", self.chrome_window, parent], #Move Chrome into the frame
            ["windowmove", self.chrome_window, "0", "0"], #Top-left of the frame
            ["windowsize", self.chrome_window, str(w), str(h - 1)],
        ):
            subprocess.run(["xdotool", *command],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def remove_frame(self):
        if self.frame is not None:
            self.frame.destroy()
            self.frame = None
        self.chrome_window = None

    def close(self):
        #Leaving the app or quitting: shut Chrome first, then remove its frame
        if self.browser_open:
            self.process.terminate() #Ask Chrome to quit
            try:
                self.process.wait(timeout=3) #Give it up to 3 seconds
            except subprocess.TimeoutExpired:
                self.process.kill() #Force it
        self.process = None
        self.remove_frame()
