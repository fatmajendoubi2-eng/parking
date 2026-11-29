import tkinter as tk
import database as db
from gui import ParkingApp

if __name__ == "__main__":
    db.init_db()
    root = tk.Tk()
    app = ParkingApp(root)
    root.protocol("WM_DELETE_WINDOW", app.fermer)
    root.mainloop()