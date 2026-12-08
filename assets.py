import os
import tkinter as tk

IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "images")


class Assets:
    def __init__(self):
        self.cache = {}

    def get(self, name):
        if name not in self.cache:
            path = os.path.join(IMG_DIR, name + ".png")
            img = None
            if os.path.exists(path):
                try:
                    img = tk.PhotoImage(file=path)
                except tk.TclError:
                    img = None
            self.cache[name] = img
        return self.cache[name]


_instance = None


def set_instance(a):
    global _instance
    _instance = a


def get_instance():
    return _instance
