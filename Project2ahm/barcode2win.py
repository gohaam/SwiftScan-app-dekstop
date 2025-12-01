import customtkinter as ctk
from tkinter import messagebox, Toplevel, ttk
from datetime import datetime
import pandas as pd
import os
import re
from PIL import Image
import threading
import sys
import pygame

# --- Data Statis & File Konfigurasi --- #
CUSTOMER_FILE = "customers.txt"

def get_resource_path(relative_path):
    """Mendapatkan path absolut untuk sumber daya dalam mode PyInstaller atau pengembangan."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# --- Inisialisasi GUI ---
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

root = ctk.CTk()

# --- Fungsi-fungsi Logika ---
def load_customers():
    """Memuat daftar customer dari file, jika ada. Jika tidak, menggunakan data default."""
    default_customers = [
        "TOKAI", "TOYODA", "UNIVANCE", "YEID", "YIMM", "YMMWJ", "YPMI",
        "PT.GLOBAL EXPRESS", "PT.JTEKT", "PT.MEIWA", "PT.YUSEN AIR", "PT.YUSEN SEA",
        "SATO SHOJI", "SOMIC", "SUZUYO", "TAKAGI", "KINGDUAN", "KOBAYASHI", "KOYAMA",
        "KYOWA", "MARUTAKE", "MUSASHI", "NISHITATA", "POD", "PT NSSI INDUSTRY INDONESIA",
        "FUJITA", "HI-LEX", "HNY", "HONDA TRADING", "HPM", "INTERFREIGHT", "KAJI MACHINERY",
        "KAWASAKI", "KAYABA"
    ]
    try:
        with open(CUSTOMER_FILE, "r") as f:
            customers_list = [line.strip() for line in f if line.strip()]
        if not customers_list:
            return default_customers
        return customers_list
    except FileNotFoundError:
        return default_customers

def save_customers(customers_list):
    """Menyimpan daftar customer ke dalam file."""
    try:
        with open(CUSTOMER_FILE, "w") as f:
            for customer in customers_list:
                f.write(customer + "\n")
    except Exception as e:
        messagebox.showerror("Error", f"Gagal menyimpan data customer: {e}")

customers = load_customers()
customers.sort()

# --- Variabel Global & Konfigurasi --- #
scanned_barcode_buffer = ""
last_keypress_time = 0
customer_var = None
customer_button = None
delete_customer_var = None
delete_customer_button = None
delete_customer_button_text = None
entry_pic_scan = None
tree = None
notification_label = None
entry_search = None
entry_new_customer = None
dialog_response = None # Variabel Global untuk menyimpan respons dari jendela modal

def clear_inputs():
    """Mengosongkan input field PIC Scan."""
    if entry_pic_scan:
        entry_pic_scan.delete(0, ctk.END)

def adjust_column_width():
    """Menyesuaikan lebar kolom Treeview secara otomatis berdasarkan konten."""
    # (Fungsi ini tidak diubah dan tetap sama)
    items = tree.get_children('')
    columns = tree["columns"]
    max_widths = {col: 0 for col in columns}

    for col in columns:
        header_text = tree.heading(col, "text")
        max_widths[col] = len(str(header_text))

    for item in items:
        values = tree.item(item, 'values')
        for i, value in enumerate(values):
            col = columns[i]
            max_widths[col] = max(max_widths[col], len(str(value)))

    for col, max_width in max_widths.items():
        padding = 15
        width = max_width * 8 + padding
        tree.column(col, width=width, stretch=False)

def show_notification(message, duration=3000):
    """Menampilkan notifikasi di label dan menghapusnya setelah durasi tertentu."""
    notification_label.configure(text=message, text_color="#289b22")
    root.after(duration, lambda: notification_label.configure(text="", text_color="green"))

def play_notification_sound():
    try:
        sound_file = get_resource_path("Alert.wav")
        if os.path.exists(sound_file):
            sound_obj = pygame.mixer.Sound(sound_file)
            sound_obj.play()
    except Exception:
        pass

def play_scan_sound():
    try:
        sound_file = get_resource_path("Notificatio.wav")
        if os.path.exists(sound_file):
            sound_obj = pygame.mixer.Sound(sound_file)
            sound_obj.play()
    except Exception:
        pass

# --- Jendela Modal Kustom untuk Peringatan Part Number ---
def show_part_number_warning(new_part, existing_part):
    # (Fungsi ini tidak diubah dan tetap sama)
    global dialog_response
    dialog_response = False 

    dialog = ctk.CTkToplevel(root)
    dialog.title("Konfirmasi Part Number")
    dialog.attributes('-topmost', True)
    dialog.attributes('-toolwindow', True)

    main_window_x = root.winfo_rootx()
    main_window_y = root.winfo_rooty()
    main_window_width = root.winfo_width()
    main_window_height = root.winfo_height()

    dialog_width = 400
    dialog_height = 250
    x = main_window_x + (main_window_width - dialog_width) // 2
    y = main_window_y + (main_window_height - dialog_height) // 2
    dialog.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")

    dialog_frame = ctk.CTkFrame(dialog)
    dialog_frame.pack(fill="both", expand=True, padx=20, pady=20)

    ctk.CTkLabel(dialog_frame, text="Peringatan!", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(10, 5))
    message_text = f"Part Number berbeda.\n\nPart Number Baru: {new_part}\nPart Number Saat Ini: {existing_part}\n\nApakah Anda ingin melanjutkan dan menambahkan data ini?"
    ctk.CTkLabel(dialog_frame, text=message_text, justify="center").pack(pady=(0, 20))

    def on_yes():
        global dialog_response
        dialog_response = True
        dialog.destroy()

    def on_no():
        global dialog_response
        dialog_response = False
        dialog.destroy()

    button_frame = ctk.CTkFrame(dialog_frame, fg_color="transparent")
    button_frame.pack(pady=(0, 10))

    ctk.CTkButton(button_frame, text="Ya", command=on_yes, fg_color="#2b6cb0", hover_color="#245d94", width=100).pack(side="left", padx=10)
    ctk.CTkButton(button_frame, text="Tidak", command=on_no, fg_color="#CC3333", hover_color="#A32C2C", width=100).pack(side="right", padx=10)

    dialog.grab_set() 
    root.wait_window(dialog)

    return dialog_response


def add_data_from_scanner(barcode_data):
    """
    Menambahkan data dari scanner barcode ke tabel.
    """
    try:
        split_data = barcode_data.strip().split('|')
        data_len = len(split_data)

        if data_len >= 11:
            # Mengambil data dari barcode (11 data)
            new_part_number = split_data[0].upper()
            supplier_id_data = split_data[1].upper()
            qty_data = split_data[2].upper()
            lot_hti_data = split_data[3].upper()
            lot_qt_data = split_data[4].upper()
            lot_gsn_data = split_data[5].upper()
            heat_number_data = split_data[6].upper()
            part_name_data = split_data[7].upper()
            pic_req_data = split_data[8].upper()
            tanggal_label_data = split_data[9].upper()
            supplier_data = split_data[10].upper()
            
            pic_scan_data = entry_pic_scan.get().upper()

            # Cek Part Number Conflict
            existing_part_number = None
            if tree.get_children():
                first_item_id = tree.get_children()[0]
                existing_part_number = tree.item(first_item_id, "values")[0] 
                
            if existing_part_number and new_part_number != existing_part_number:
                threading.Thread(target=play_notification_sound).start()
                response = show_part_number_warning(new_part_number, existing_part_number)
                if not response:
                    return
            
            # Data yang akan ditambahkan - MAPPING KE 12 KOLOM
            data_values = (
                new_part_number, supplier_id_data, qty_data, lot_hti_data, lot_qt_data, 
                lot_gsn_data, heat_number_data, part_name_data, pic_req_data, 
                tanggal_label_data, supplier_data, pic_scan_data,
            )

            tree.insert("", "end", values=data_values)
            adjust_column_width()

            threading.Thread(target=play_scan_sound).start()
            show_notification("DATA BERHASIL DI SCAN!")
        else:
            messagebox.showwarning("Peringatan", f"Format barcode tidak sesuai. Diharapkan minimal 11 data (Part Number s/d Supplier), tetapi ditemukan {data_len} data.")

    except Exception as e:
        messagebox.showerror("Error", f"Terjadi kesalahan saat menambahkan data: {e}")

# --- FUNGSI UTAMA YANG DIPERBAIKI UNTUK KOMPATIBILITAS BARCODE2WIN ---
def handle_keypress(event):
    """
    Fungsi yang telah dioptimalkan untuk menangani input Barcode2Win.
    Membedakan antara input manual dan scanner berdasarkan kecepatan (0.1 detik)
    dan memfilter karakter yang valid.
    """
    global scanned_barcode_buffer, last_keypress_time

    # 1. CEK KONDISI APLIKASI
    # Abaikan jika ada modal window aktif (misalnya jendela konfirmasi Part Number)
    if any(isinstance(w, ctk.CTkToplevel) and w.winfo_exists() for w in root.winfo_children()):
        return

    # Wajib mengisi PIC Scan sebelum menerima scan barcode
    if not entry_pic_scan.get().strip():
        # Hanya tampilkan peringatan jika tombol Return ditekan, untuk membedakan dari input ketikan biasa
        if event.keysym == 'Return':
            messagebox.showwarning("Peringatan", "Mohon isi nama PIC Scan terlebih dahulu.")
            entry_pic_scan.focus_set()
        return

    # Jika fokus ada di entry PIC Scan atau Search, biarkan input keyboard manual bekerja
    if root.focus_get() == entry_pic_scan or root.focus_get() == entry_search or root.focus_get() == entry_new_customer:
        return
        
    # 2. LOGIKA BUFFER SCANNER (Keyboard Global)
    current_time = datetime.now().timestamp()
    
    # Reset buffer jika jeda penekanan tombol lebih dari 0.1 detik (standar kecepatan scanner)
    if (current_time - last_keypress_time) > 0.1:
        scanned_barcode_buffer = ""

    # Proses Tombol Enter/Return - Ini adalah sinyal terminator dari Barcode2Win
    if event.keysym == 'Return':
        final_barcode = scanned_barcode_buffer.strip() 
        if final_barcode:
            add_data_from_scanner(final_barcode)
        scanned_barcode_buffer = "" # Selalu bersihkan buffer setelah diproses
    # Proses Karakter Lain - Hanya terima karakter yang memiliki representasi (bukan karakter kontrol seperti Shift, Ctrl, dll.)
    elif event.char and len(event.char) == 1 and event.char.isprintable() or event.char == '|':
        # Menambahkan pengecualian untuk '|' yang penting dalam format data
        scanned_barcode_buffer += event.char
    
    last_keypress_time = current_time

# --- Fungsi Lainnya (Tidak Ada Perubahan Logika Signifikan) ---

def save_to_excel():
    # (Fungsi ini tidak diubah dan tetap sama)
    data_to_save = []
    for item in tree.get_children():
        data_to_save.append(tree.item(item, "values"))

    if not data_to_save:
        messagebox.showwarning("Peringatan", "Tidak ada data untuk disimpan!")
        return

    columns = [
        "Part Number", "Supplier ID", "Qty", "Lot HTI", "Lot QT", 
        "Lot GSN/Plating", "Heat Number", "Part Name", "PIC Req", 
        "Tanggal Label", "Supplier", "PIC Scan"
    ]
    df = pd.DataFrame(data_to_save, columns=columns)

    customer_name = customer_var.get() 
    pic_scan_name = entry_pic_scan.get()
    current_date = datetime.now().strftime("%Y-%m-%d")

    if not pic_scan_name:
        messagebox.showwarning("Peringatan", "Mohon isi 'PIC Scan' sebelum menyimpan!")
        return

    try:
        base_filename = f"{customer_name} - {current_date} - {pic_scan_name}"
        sanitized_filename = re.sub(r'[\\/*?:"<>|]', '', base_filename)
        file_path = f"{sanitized_filename}.xlsx"

        counter = 1
        while os.path.exists(file_path):
            file_path = f"{sanitized_filename} ({counter}).xlsx"
            counter += 1

        df.to_excel(file_path, index=False)

        messagebox.showinfo("Berhasil", f"Data berhasil disimpan ke {os.path.basename(file_path)}")

        for item in tree.get_children():
            tree.delete(item)
        clear_inputs()
        adjust_column_width()
    except Exception as e:
        messagebox.showerror("Error", f"Terjadi kesalahan saat menyimpan data: {e}")

def search_data():
    # (Fungsi ini tidak diubah dan tetap sama)
    query = entry_search.get().lower()
    for item in tree.get_children():
        values = tree.item(item, 'values')
        found = False
        for value in values:
            if query in str(value).lower():
                found = True
                break
        
        tree.item(item, tags=())
        if found:
            tree.item(item, tags=("highlight",))

    tree.tag_configure('highlight', background='yellow')

def treeview_sort_column(tv, col, reverse):
    # (Fungsi ini tidak diubah dan tetap sama)
    l = [(tv.set(k, col), k) for k in tv.get_children('')]
    try:
        l.sort(key=lambda t: int(t[0]), reverse=reverse)
    except ValueError:
        l.sort(reverse=reverse)

    for index, (val, k) in enumerate(l):
        tv.move(k, '', index)

    tv.heading(col, command=lambda: treeview_sort_column(tv, col, not reverse))

def open_customer_dropdown():
    # (Fungsi ini tidak diubah dan tetap sama)
    global customer_button

    x = root.winfo_rootx() + customer_button.winfo_x()
    y = root.winfo_rooty() + customer_button.winfo_y() + customer_button.winfo_height()

    dropdown = ctk.CTkToplevel(root)
    dropdown.title("")
    dropdown.geometry(f"250x300+{x}+{y}")
    dropdown.overrideredirect(True)

    dropdown_frame = ctk.CTkFrame(dropdown, corner_radius=10)
    dropdown_frame.pack(fill="both", expand=True, padx=5, pady=5)

    search_entry = ctk.CTkEntry(dropdown_frame, placeholder_text="Cari Customer...")
    search_entry.pack(fill="x", padx=10, pady=(10, 5))
    search_entry.focus_set()

    options_frame = ctk.CTkScrollableFrame(dropdown_frame, fg_color="#F0F0F0")
    options_frame.pack(fill="both", expand=True, padx=10, pady=5)

    def set_customer(customer_name):
        customer_var.set(customer_name)
        customer_button.configure(text=customer_name)
        dropdown.destroy()

    def update_options(event=None):
        query = search_entry.get().upper()

        for widget in options_frame.winfo_children():
            widget.destroy()

        filtered_customers = [c for c in customers if query in c]
        if not filtered_customers:
            ctk.CTkLabel(options_frame, text="Tidak ditemukan").pack(pady=5)

        for customer_name in filtered_customers:
            option_button = ctk.CTkButton(options_frame, text=customer_name, command=lambda c=customer_name: set_customer(c),
                                            fg_color="transparent", hover_color="#B8E1FF", anchor="w", text_color="black")
            option_button.pack(fill="x", pady=2)

    search_entry.bind("<KeyRelease>", update_options)
    update_options()

    dropdown.bind("<FocusOut>", lambda e: dropdown.destroy())

def open_delete_customer_dropdown():
    # (Fungsi ini tidak diubah dan tetap sama)
    global delete_customer_button
    x = root.winfo_rootx() + delete_customer_button.winfo_x()
    y = root.winfo_rooty() + delete_customer_button.winfo_y() + delete_customer_button.winfo_height()

    dropdown = ctk.CTkToplevel(root)
    dropdown.title("")
    dropdown.geometry(f"250x300+{x}+{y}")
    dropdown.overrideredirect(True)

    dropdown_frame = ctk.CTkFrame(dropdown, corner_radius=10)
    dropdown_frame.pack(fill="both", expand=True, padx=5, pady=5)

    options_frame = ctk.CTkScrollableFrame(dropdown_frame, fg_color="#F0F0F0")
    options_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def set_delete_customer(customer_name):
        delete_customer_var.set(customer_name)
        delete_customer_button.configure(text=customer_name)
        dropdown.destroy()

    for customer_name in customers:
        option_button = ctk.CTkButton(options_frame, text=customer_name, command=lambda c=customer_name: set_delete_customer(c),
                                            fg_color="transparent", hover_color="#B8E1FF", anchor="w", text_color="black")
        option_button.pack(fill="x", pady=2)

    dropdown.bind("<FocusOut>", lambda e: dropdown.destroy())

def add_new_customer():
    # (Fungsi ini tidak diubah dan tetap sama)
    new_customer_name = entry_new_customer.get().strip().upper()
    if new_customer_name and new_customer_name not in customers:
        customers.append(new_customer_name)
        customers.sort()
        save_customers(customers)
        messagebox.showinfo("Berhasil", f"Customer '{new_customer_name}' berhasil ditambahkan.")
        entry_new_customer.delete(0, ctk.END)
    elif new_customer_name in customers:
        messagebox.showwarning("Peringatan", "Customer sudah ada dalam daftar!")
    else:
        messagebox.showwarning("Peringatan", "Nama customer tidak boleh kosong.")

def delete_customer():
    # (Fungsi ini tidak diubah dan tetap sama)
    customer_to_delete = delete_customer_var.get()
    if customer_to_delete and customer_to_delete != "Pilih Customer":
        if messagebox.askyesno("Konfirmasi", f"Apakah Anda yakin ingin menghapus customer '{customer_to_delete}'?"):
            customers.remove(customer_to_delete)
            save_customers(customers)
            messagebox.showinfo("Berhasil", f"Customer '{customer_to_delete}' berhasil dihapus.")
            delete_customer_var.set("Pilih Customer")
            delete_customer_button.configure(text="Pilih Customer")
    else:
        messagebox.showwarning("Peringatan", "Mohon pilih customer yang akan dihapus.")

def show_main_app_content():
    # (Setup GUI, tidak ada perubahan logika, hanya penambahan focus_force)
    global customer_var, customer_button, delete_customer_var, delete_customer_button, delete_customer_button_text, entry_pic_scan, tree, notification_label, entry_search, entry_new_customer

    root.overrideredirect(False)
    root.title("SwiftScan")

    window_width = 1200
    window_height = 600
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()

    x = (screen_width / 2) - (window_width / 2)
    y = (screen_height / 2) - (window_height / 2)

    root.geometry(f'{window_width}x{window_height}+{int(x)}+{int(y)}')

    try:
        root.iconbitmap(get_resource_path("qr-code-scan.ico"))
    except Exception as e:
        print(f"Gagal memuat ikon: {e}")

    try:
        pygame.mixer.init()
    except Exception as e:
        print(f"Gagal menginisialisasi pygame mixer: {e}")

    left_frame = ctk.CTkFrame(root, corner_radius=10)
    left_frame.pack(side="left", fill="y", padx=10, pady=10)

    right_frame = ctk.CTkFrame(root, corner_radius=10)
    right_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

    input_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
    input_frame.pack(padx=20, pady=20, fill="x")

    labels = ["Tanggal", "Customer", "PIC Scan"]
    entries = {}

    row_index = 0
    for label_text in labels:
        ctk.CTkLabel(input_frame, text=label_text).grid(row=row_index, column=0, sticky="w", pady=10, padx=(0,20))

        if label_text == "Tanggal":
            date_entry = ctk.CTkEntry(input_frame, placeholder_text=datetime.now().strftime("%d/%m/%y"))
            date_entry.grid(row=row_index, column=1, sticky="ew")
            date_entry.insert(0, datetime.now().strftime("%d/%m/%y"))
            date_entry.configure(state="readonly")
            entries[label_text] = date_entry
        elif label_text == "Customer":
            customer_var = ctk.StringVar(root)
            customer_var.set(customers[0] if customers else "Pilih Customer")
            customer_button = ctk.CTkButton(input_frame, textvariable=customer_var, command=open_customer_dropdown)
            customer_button.grid(row=row_index, column=1, sticky="ew")
            entries[label_text] = customer_button
        else:
            entry_widget = ctk.CTkEntry(input_frame, placeholder_text=label_text)
            entry_widget.grid(row=row_index, column=1, sticky="ew")
            entries[label_text] = entry_widget

        row_index += 1

    entry_pic_scan = entries["PIC Scan"]

    btn_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
    btn_frame.pack(pady=10)

    ctk.CTkButton(btn_frame, text="Save to Excel", command=save_to_excel, fg_color="#2b6cb0", hover_color="#245d94", width=120).pack(side="left", padx=5, pady=5)

    manage_customer_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
    manage_customer_frame.pack(padx=20, pady=20, anchor="w", fill="x")

    add_customer_frame = ctk.CTkFrame(manage_customer_frame)
    add_customer_frame.pack(fill="x", pady=(0, 10))

    ctk.CTkLabel(add_customer_frame, text="Tambah Customer Baru", font=ctk.CTkFont(weight="bold")).pack(side="top", anchor="w", pady=(10, 5), padx=10)
    entry_new_customer = ctk.CTkEntry(add_customer_frame, placeholder_text="Masukkan nama customer")
    entry_new_customer.pack(side="top", fill="x", padx=10, pady=5)
    ctk.CTkButton(add_customer_frame, text="Tambah", command=add_new_customer, fg_color="#336699", hover_color="#2A527A").pack(side="top", fill="x", pady=(0, 10), padx=10)

    delete_customer_frame = ctk.CTkFrame(manage_customer_frame)
    delete_customer_frame.pack(fill="x", pady=(10, 0))

    ctk.CTkLabel(delete_customer_frame, text="Hapus Customer", font=ctk.CTkFont(weight="bold")).pack(side="top", anchor="w", pady=(10, 5), padx=10)
    delete_customer_var = ctk.StringVar(root, value="Pilih Customer")
    delete_customer_button = ctk.CTkButton(delete_customer_frame, textvariable=delete_customer_var, command=open_delete_customer_dropdown)
    delete_customer_button.pack(side="top", fill="x", padx=10, pady=5)

    delete_customer_button_text = ctk.StringVar(value="Hapus")
    ctk.CTkButton(delete_customer_frame, textvariable=delete_customer_button_text, command=delete_customer, fg_color="#CC3333", hover_color="#A32C2C").pack(side="top", fill="x", pady=(0, 10), padx=10)

    search_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
    search_frame.pack(fill="x", pady=5, padx=5)
    ctk.CTkLabel(search_frame, text="Cari (Highlight):").pack(side="left", padx=(0, 5))
    entry_search = ctk.CTkEntry(search_frame)
    entry_search.pack(side="left", expand=True, fill="x", padx=5)
    ctk.CTkButton(search_frame, text="Cari", command=search_data).pack(side="left", padx=5)

    columns = (
        "Part Number", "Supplier ID", "Qty", "Lot HTI", "Lot QT",
        "Lot GSN/Plating", "Heat Number", "Part Name", "PIC Req",
        "Tanggal Label", "Supplier", "PIC Scan"
    )
    style = ttk.Style()
    style.theme_use("default")
    style.configure("Treeview.Heading", background="#2b6cb0", foreground="white", font=('Arial', 10, 'bold'))
    style.configure("Treeview", rowheight=25, background="#FFFFFF", foreground="black", fieldbackground="#F0F0F0")

    tree = ttk.Treeview(right_frame, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col, command=lambda c=col: treeview_sort_column(tree, col, False))
        tree.column(col, anchor='center')
    
    tree.column("Part Number", anchor='w')

    tree.pack(fill="both", expand=True, padx=5, pady=5)

    scrollbar_horizontal = ctk.CTkScrollbar(tree, orientation="horizontal", command=tree.xview)
    tree.configure(xscrollcommand=scrollbar_horizontal.set)
    scrollbar_horizontal.pack(side="bottom", fill="x")

    scrollbar_vertical = ctk.CTkScrollbar(tree, orientation="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar_vertical.set)
    scrollbar_vertical.pack(side="right", fill="y")
    
    adjust_column_width()

    notification_label = ctk.CTkLabel(right_frame, text="", font=ctk.CTkFont(size=14, weight="bold"))
    notification_label.pack(side="bottom", fill="x", pady=(5, 0))

    # Binding global keypress handler
    root.bind("<Key>", handle_keypress)
    
    # MEMAKSA FOKUS KE JENDELA UTAMA. Ini sangat penting untuk Barcode2Win.
    root.focus_force() 

    def on_closing():
        if root.winfo_exists():
            root.after_cancel(root.after_idle(lambda: None))
            root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)

# --- Splash Screen
def show_splash_screen():
    # (Fungsi ini tidak diubah dan tetap sama)
    root.overrideredirect(True)
    root.title("Welcome")
    root.geometry("500x400")

    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - 500) / 2
    y = (screen_height - 400) / 2
    root.geometry(f'500x400+{int(x)}+{int(y)}')

    splash_frame = ctk.CTkFrame(root, corner_radius=10)
    splash_frame.pack(fill="both", expand=True, padx=20, pady=20)

    try:
        logo_image_path = get_resource_path("qr-code-scan.png")
        logo_image = ctk.CTkImage(Image.open(logo_image_path), size=(150, 150))
        logo_label = ctk.CTkLabel(splash_frame, image=logo_image, text="")
        logo_label.pack(pady=(30, 10))
    except FileNotFoundError:
        ctk.CTkLabel(splash_frame, text="Logo Not Found").pack(pady=(30, 10))

    ctk.CTkLabel(splash_frame, text="SwiftScan", font=ctk.CTkFont(size=40, weight="bold"), text_color="#2b6cb0").pack(pady=5)
    ctk.CTkLabel(splash_frame, text="Solusi Cerdas untuk Data Barcode Anda.", font=ctk.CTkFont(size=18)).pack(pady=5)

    def transition_to_main():
        if root.winfo_exists():
            for widget in splash_frame.winfo_children():
                widget.destroy()
            splash_frame.destroy()
            show_main_app_content()

    root.after(3000, transition_to_main)
    root.mainloop()

if __name__ == "__main__":
    show_splash_screen()