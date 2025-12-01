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

# --- Variabel Global untuk menyimpan respons dari jendela modal ---
dialog_response = None

def clear_inputs():
    """Mengosongkan input field PIC Scan."""
    entry_pic_scan.delete(0, ctk.END)

def adjust_column_width():
    """Menyesuaikan lebar kolom Treeview secara otomatis berdasarkan konten."""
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
        tree.column(col, width=width)

def show_notification(message, duration=3000):
    """Menampilkan notifikasi di label dan menghapusnya setelah durasi tertentu."""
    notification_label.configure(text=message, text_color="#289b22")
    root.after(duration, lambda: notification_label.configure(text="", text_color="green"))

def play_notification_sound():
    try:
        # Note: Pastikan file 'Alert.wav' ada di path yang benar
        sound_file = get_resource_path("Alert.wav")
        if not os.path.exists(sound_file):
            print("File 'Alert.wav' tidak ditemukan.")
            return
        sound_obj = pygame.mixer.Sound(sound_file)
        sound_obj.play()
    except Exception as e:
        print(f"Gagal memainkan suara: {e}")

def play_scan_sound():
    try:
        # Note: Pastikan file 'Notificatio.wav' ada di path yang benar
        sound_file = get_resource_path("Notificatio.wav")
        if not os.path.exists(sound_file):
            print("File 'Notificatio.wav' tidak ditemukan.")
            return
        sound_obj = pygame.mixer.Sound(sound_file)
        sound_obj.play()
    except Exception as e:
        print(f"Gagal memainkan suara scan: {e}")

# --- Jendela Modal Kustom untuk Peringatan Part Number ---
def show_part_number_warning(new_part, existing_part):
    """
    Menampilkan jendela modal kustom untuk peringatan Part Number yang berbeda.
    Menggunakan grab_set() untuk memblokir input ke jendela lain.
    """
    global dialog_response
    dialog_response = False  # Reset response

    dialog = ctk.CTkToplevel(root)
    dialog.title("Konfirmasi Part Number")
    dialog.attributes('-topmost', True)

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

    dialog.grab_set()  # Mengatur jendela ini sebagai jendela modal
    root.wait_window(dialog) # Menunggu hingga jendela ditutup

    return dialog_response


def add_data_from_scanner(barcode_data):
    """
    Menambahkan data dari scanner barcode ke tabel.
    Memperbaiki mapping data: Supplier kini diambil dari split_data[10] (Barcode)
    sesuai permintaan user.
    
    Asumsi Barcode (11 Fields):
    [0] Part Number | [1] SUPPLIER ID | [2] Qty | [3] Lot HTI | [4] Lot QT | 
    [5] Lot GSN/Plating | [6] Heat Number | [7] Part Name | [8] PIC Req | 
    [9] Tanggal Label | [10] Supplier (Vendor Name)
    
    Kolom Treeview: 12 Columns
    [0] Part Number | ... | [10] Supplier | [11] PIC Scan
    """
    try:
        split_data = barcode_data.strip().split('|')
        data_len = len(split_data)

        # Kami membutuhkan minimal 11 data (dari Part Number s/d Supplier)
        if data_len >= 11:

            # --- Ambil data dari barcode (11 data, sesuai urutan user) ---
            new_part_number = split_data[0].upper()      # Index 0: Part Number
            supplier_id_data = split_data[1].upper()     # Index 1: Supplier ID
            qty_data = split_data[2].upper()             # Index 2: Qty
            lot_hti_data = split_data[3].upper()         # Index 3: Lot HTI
            lot_qt_data = split_data[4].upper()          # Index 4: Lot QT
            lot_gsn_data = split_data[5].upper()         # Index 5: Lot GSN/Plating
            heat_number_data = split_data[6].upper()     # Index 6: Heat Number
            part_name_data = split_data[7].upper()       # Index 7: Part Name
            pic_req_data = split_data[8].upper()         # Index 8: PIC Req
            tanggal_label_data = split_data[9].upper()   # Index 9: Tanggal Label
            supplier_data = split_data[10].upper()       # Index 10: Supplier (Vendor Name) DARI BARCODE
            
            # --- Ambil data dari GUI ---
            pic_scan_data = entry_pic_scan.get().upper()

            # --- Cek Part Number Conflict ---
            existing_part_numbers = [tree.item(item, "values")[0] for item in tree.get_children()]

            if existing_part_numbers and new_part_number not in existing_part_numbers:
                first_item_id = tree.get_children()[0]
                first_item_values = tree.item(first_item_id, "values")
                existing_part_number = first_item_values[0] 
                
                if new_part_number != existing_part_number:
                    threading.Thread(target=play_notification_sound).start()
                    response = show_part_number_warning(new_part_number, existing_part_number)
                    if not response:
                        return
            
            # Data yang akan ditambahkan - MAPPING KE 12 KOLOM
            data_values = (
                new_part_number,        # 0. Part Number
                supplier_id_data,       # 1. Supplier ID
                qty_data,               # 2. Qty
                lot_hti_data,           # 3. Lot HTI
                lot_qt_data,            # 4. Lot QT
                lot_gsn_data,           # 5. Lot GSN/Plating
                heat_number_data,       # 6. Heat Number
                part_name_data,         # 7. Part Name
                pic_req_data,           # 8. PIC Req
                tanggal_label_data,     # 9. Tanggal Label
                supplier_data,          # 10. Supplier (DARI BARCODE)
                pic_scan_data,          # 11. PIC Scan (DARI GUI PIC Scan Entry)
            )

            tree.insert("", "end", values=data_values)
            adjust_column_width()

            threading.Thread(target=play_scan_sound).start()
            
            show_notification("DATA BERHASIL DI SCAN!")
        else:
            messagebox.showwarning("Peringatan", f"Format barcode tidak sesuai. Diharapkan minimal 11 data (Part Number s/d Supplier), tetapi ditemukan {data_len} data.")

    except Exception as e:
        messagebox.showerror("Error", f"Terjadi kesalahan saat menambahkan data: {e}")

def handle_keypress(event):
    """
    Menangani semua penekanan tombol, membedakan antara input manual dan scanner.
    """
    global scanned_barcode_buffer, last_keypress_time

    if not entry_pic_scan.get().strip():
        messagebox.showwarning("Peringatan", "Mohon isi nama PIC Scan terlebih dahulu.")
        entry_pic_scan.focus_set()
        return

    if root.focus_get() == entry_pic_scan:
        return

    current_time = datetime.now().timestamp()
    if (current_time - last_keypress_time) > 0.1:
        scanned_barcode_buffer = ""

    scanned_barcode_buffer += event.char
    last_keypress_time = current_time

    if event.keysym == 'Return' and scanned_barcode_buffer:
        final_barcode = scanned_barcode_buffer[:-1]
        add_data_from_scanner(final_barcode)
        scanned_barcode_buffer = ""

def save_to_excel():
    """Mengambil data dari tabel dan menyimpannya ke file Excel."""
    data_to_save = []
    for item in tree.get_children():
        data_to_save.append(tree.item(item, "values"))

    if not data_to_save:
        messagebox.showwarning("Peringatan", "Tidak ada data untuk disimpan!")
        return

    # Urutan Kolom untuk Excel (Sesuai Header Tabel)
    columns = [
        "Part Number", "Supplier ID", "Qty", "Lot HTI", "Lot QT", 
        "Lot GSN/Plating", "Heat Number", "Part Name", "PIC Req", 
        "Tanggal Label", "Supplier", "PIC Scan"
    ]
    df = pd.DataFrame(data_to_save, columns=columns)

    # Catatan: customer_var.get() di sini adalah nilai dari dropdown, 
    # yang mungkin tidak digunakan jika Supplier diambil dari barcode, 
    # tapi kita gunakan untuk nama file.
    # Jika Anda ingin menggunakan Supplier dari data tabel (barcode), ganti customer_name 
    # dengan df['Supplier'].iloc[0] jika semua baris memiliki supplier yang sama.
    
    # Kita tetap menggunakan customer_var.get() agar nama file konsisten dengan yang dipilih, 
    # kecuali ada alasan bisnis yang mengharuskan nama file menggunakan Supplier dari barcode.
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
    """Mencari data di tabel berdasarkan query dari pengguna."""
    query = entry_search.get().lower()
    for item in tree.get_children():
        values = tree.item(item, 'values')
        found = False
        for value in values:
            if query in str(value).lower():
                found = True
                break
        if found:
            tree.item(item, tags=("highlight",))
        else:
            tree.item(item, tags=())

    tree.tag_configure('highlight', background='yellow')
    tree.selection_set()

def treeview_sort_column(tv, col, reverse):
    """Mengurutkan data di Treeview saat header kolom diklik."""
    l = [(tv.set(k, col), k) for k in tv.get_children('')]
    try:
        l.sort(key=lambda t: int(t[0]), reverse=reverse)
    except ValueError:
        l.sort(reverse=reverse)

    for index, (val, k) in enumerate(l):
        tv.move(k, '', index)

    tv.heading(col, command=lambda: treeview_sort_column(tv, col, not reverse))

def open_customer_dropdown():
    """Membuka jendela dropdown kustom dengan fitur pencarian."""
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
        """Memilih customer, memperbarui tombol utama dan menutup jendela pop-up."""
        customer_var.set(customer_name)
        customer_button.configure(text=customer_name)
        dropdown.destroy()

    def update_options(event=None):
        """Memperbarui daftar pilihan berdasarkan input pencarian."""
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
    """Membuka jendela dropdown kustom untuk menghapus customer."""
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
    """Menambahkan customer baru ke daftar statis dan mengurutkannya."""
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
    """Menghapus customer dari daftar statis."""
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
    """Menampilkan konten aplikasi utama."""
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
            # customer_var tetap digunakan untuk menyimpan data pilihan customer
            # Meskipun data 'Supplier' di tabel kini diambil dari barcode, 
            # ini masih digunakan untuk keperluan nama file dan manajemen data.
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
    search_frame.pack(fill="x", pady=5)
    ctk.CTkLabel(search_frame, text="Cari berdasarkan Customer:").pack(side="left", padx=(0, 5))
    entry_search = ctk.CTkEntry(search_frame)
    entry_search.pack(side="left", expand=True, fill="x", padx=5)
    ctk.CTkButton(search_frame, text="Cari", command=search_data).pack(side="left", padx=5)

    # --- PERUBAHAN UTAMA DI SINI: MENGUBAH URUTAN KOLOM ---
    columns = (
        "Part Number", "Supplier ID", "Qty", "Lot HTI", "Lot QT",
        "Lot GSN/Plating", "Heat Number", "Part Name", "PIC Req",
        "Tanggal Label", "Supplier", "PIC Scan"
    )
    tree = ttk.Treeview(right_frame, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col, command=lambda c=col: treeview_sort_column(tree, col, False))
        tree.column(col)

    tree.pack(fill="both", expand=True)

    scrollbar_horizontal = ttk.Scrollbar(right_frame, orient="horizontal", command=tree.xview)
    tree.configure(xscrollcommand=scrollbar_horizontal.set)
    scrollbar_horizontal.pack(side="bottom", fill="x")

    scrollbar_vertical = ttk.Scrollbar(right_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar_vertical.set)
    scrollbar_vertical.pack(side="right", fill="y")

    notification_label = ctk.CTkLabel(right_frame, text="", font=ctk.CTkFont(size=14, weight="bold"))
    notification_label.pack(side="bottom", fill="x", pady=(5, 0))

    root.bind("<Key>", handle_keypress)

    def on_closing():
        if root.winfo_exists():
            root.after_cancel(root.after_idle(lambda: None))
            root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)

# --- Splash Screen
def show_splash_screen():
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
        # Note: Pastikan file 'qr-code-scan.png' ada di path yang benar
        logo_image_path = get_resource_path("qr-code-scan.png")
        logo_image = ctk.CTkImage(Image.open(logo_image_path), size=(150, 150))
        logo_label = ctk.CTkLabel(splash_frame, image=logo_image, text="")
        logo_label.pack(pady=(30, 10))
    except FileNotFoundError:
        ctk.CTkLabel(splash_frame, text="Logo Not Found").pack(pady=(30, 10))

    ctk.CTkLabel(splash_frame, text="SwiftScan", font=ctk.CTkFont(size=40, weight="bold"), text_color="#2b6cb0").pack(pady=5)
    ctk.CTkLabel(splash_frame, text="Solusi Cerdas untuk Data Barcode Anda.", font=ctk.CTkFont(size=18)).pack(pady=5)

    def transition_to_main():
        for widget in splash_frame.winfo_children():
            widget.destroy()
        splash_frame.destroy()
        show_main_app_content()

    root.after(3000, transition_to_main)
    root.mainloop()

if __name__ == "__main__":
    show_splash_screen()