import customtkinter as ctk
import os
import sys
from PIL import Image
import subprocess
import threading
import time

def get_resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def start_main_app():
    # Perintah untuk menjalankan aplikasi utama.
    # Nama file .exe harus sesuai dengan yang Anda buat dengan PyInstaller.
    if getattr(sys, 'frozen', False):
        exe_path = os.path.join(os.path.dirname(sys.executable), "SwiftScan.exe")
        subprocess.Popen([exe_path])
    else:
        # Jika dijalankan sebagai skrip, gunakan python.exe
        subprocess.Popen([sys.executable, "SwiftScan.py"])

def show_splash_screen():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("green")
    
    splash_root = ctk.CTk()
    splash_root.title("Welcome")
    splash_root.geometry("500x400")
    splash_root.overrideredirect(True)
    
    screen_width = splash_root.winfo_screenwidth()
    screen_height = splash_root.winfo_screenheight()
    x = (screen_width - 500) / 2
    y = (screen_height - 400) / 2
    splash_root.geometry(f'500x400+{int(x)}+{int(y)}')
    
    try:
        logo_image_path = get_resource_path("qr-code-scan.png")
        logo_image = ctk.CTkImage(Image.open(logo_image_path), size=(150, 150))
        logo_label = ctk.CTkLabel(splash_root, image=logo_image, text="")
        logo_label.pack(pady=(30, 10))
    except FileNotFoundError:
        ctk.CTkLabel(splash_root, text="Logo Not Found").pack(pady=(30,10))
    
    ctk.CTkLabel(splash_root, text="SwiftScan", font=ctk.CTkFont(size=40, weight="bold"), text_color="#2b6cb0").pack(pady=5)
    ctk.CTkLabel(splash_root, text="Solusi Cerdas untuk Data Barcode Anda.", font=ctk.CTkFont(size=18)).pack(pady=5)
    
    def on_splash_close():
        # Memastikan jendela utama tidak langsung dibuka jika splash window ditutup terlalu cepat
        start_main_app()
        splash_root.destroy()
    
    splash_root.after(3000, on_splash_close)
    
    splash_root.mainloop()

if __name__ == "__main__":
    show_splash_screen()