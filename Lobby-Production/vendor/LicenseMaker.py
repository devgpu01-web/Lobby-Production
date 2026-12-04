"""Double-click window for making license keys. Needs: pip install cryptography"""
import tkinter as tk
from tkinter import messagebox
from make_license import sign, REG

DURATIONS = {"Lifetime (never expires)": (None, None), "Trial: 7 days": (None, 7), "Trial: 14 days": (None, 14), "1 month": (1, None), "3 months": (3, None), "6 months": (6, None), "12 months": (12, None), "24 months": (24, None)}
root = tk.Tk(); root.title("Lobby License Maker"); root.geometry("580x470"); pad = {"padx": 14, "pady": 4, "anchor": "w"}
tk.Label(root, text="Machine ID from the customer's Activate screen").pack(**pad)
mid = tk.Entry(root, width=48, font=("Consolas", 13)); mid.pack(**pad)
tk.Label(root, text="Cafe name").pack(**pad); name = tk.Entry(root, width=48); name.pack(**pad)
tk.Label(root, text="Valid for").pack(**pad); dur = tk.StringVar(value="12 months"); tk.OptionMenu(root, dur, *DURATIONS).pack(**pad)
out = tk.Text(root, height=7, width=64, wrap="char"); out.pack(padx=14, pady=8)
def make():
    m, d = DURATIONS[dur.get()]
    try: lic, exp = sign(mid.get(), name.get(), m, d)
    except (ValueError, FileNotFoundError) as e: messagebox.showerror("Cannot create key", str(e)); return
    out.delete("1.0", "end"); out.insert("1.0", lic); root.clipboard_clear(); root.clipboard_append(lic)
    status.config(text=("Expires " + exp if exp else "Never expires") + ". Key copied to clipboard. Logged in " + REG.name)
tk.Button(root, text="Create key and copy", command=make).pack(**pad); status = tk.Label(root, text="", fg="#2a7"); status.pack(**pad)
root.mainloop()
