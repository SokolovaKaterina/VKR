import tkinter as tk
from interface import CuttingOptimizationApp

if __name__ == "__main__":
    root = tk.Tk()
    app = CuttingOptimizationApp(root)
    root.geometry("1200x700")
    root.mainloop() 