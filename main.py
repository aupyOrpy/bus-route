# main.py  <-- PROGRAM ETA DIYE SHURU HOY
# Dhaka Bus Route Finder & Fare Feedback System (CSC 4162 Mid-Term)

import tkinter as tk
from gui import App


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
