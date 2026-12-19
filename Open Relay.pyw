"""Double-click entry point for Windows with Python 3.11+."""
import os
from pathlib import Path
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox

base = Path(__file__).resolve().parent
os.chdir(base)
root = tk.Tk()
root.title('Relay')
root.configure(bg='#101427')
label = tk.Label(root, text='Preparing Relay…', bg='#101427', fg='#ddd8ff',
                 padx=40, pady=30, font=('Segoe UI', 12))
label.pack()
root.update()
venv = base / '.venv' / 'Scripts'
python = venv / 'python.exe'


def run(*args):
    return subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW).returncode


try:
    if not python.exists() and run(Path(sys.executable).with_name('python.exe'), '-m', 'venv', '.venv'):
        raise RuntimeError
    if run(python, '-c', 'import server,uvicorn,keyring.backends.Windows'):
        label.config(text='Installing Relay dependencies…\nKeep this window open.')
        root.update()
        if run(python, '-m', 'pip', 'install', '--disable-pip-version-check', '-r', 'requirements.txt'):
            raise RuntimeError
    subprocess.Popen([venv / 'pythonw.exe', 'launch.py', *sys.argv[1:]], cwd=base)
except Exception:
    messagebox.showerror('Relay', 'Extract all files to a writable folder. Check internet access and install Python 3.11+ with pip and Tkinter, then retry.')
finally:
    root.destroy()
