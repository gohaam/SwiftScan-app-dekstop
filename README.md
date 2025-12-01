# SwiftScan AHM – Barcode & QR Code Scanning System

SwiftScan AHM adalah aplikasi desktop berbasis Python yang digunakan untuk membaca Barcode dan QR Code secara realtime. Sistem ini dibuat untuk mendukung proses operasional, validasi data, tracking, dan pencatatan log secara cepat. Aplikasi ini dilengkapi suara notifikasi, splash screen, dan mode scanning yang responsif.

---

## 🚀 Fitur Utama

### 🔹 1. Realtime QR & Barcode Scanner
- Menggunakan kamera/webcam untuk membaca barcode dan QR Code.
- Akurasi tinggi dan cepat.
- Mendukung berbagai format kode.

### 🔹 2. Integrasi Dengan Database Excel / File Text
- File `customers.txt` dan Excel internal digunakan untuk mapping data.
- Sistem dapat dikembangkan untuk integrasi ke database lain.

### 🔹 3. Splash Screen Otomatis
- Ketika aplikasi dijalankan, muncul tampilan loading profesional sebelum masuk ke menu utama.

### 🔹 4. Notifikasi Suara
Aplikasi menyediakan tiga jenis suara:
- `Alert.wav` → gagal atau data tidak sesuai  
- `Notificatio.wav` → notifikasi standar  
- `scan.wav` → scan berhasil

### 🔹 5. Multi Program Mode
Tersedia beberapa script:
- `SwiftScanAhm.py` → versi utama untuk AHM  
- `SwiftScan.py` → versi standar  
- `barcode2win.py` → mode konversi barcode → input keyboard  
- `splash_screen.py` → modul tampilan splash

### 🔹 6. Output Aplikasi Portable
Tersedia folder `dist/` berisi file `.exe` hasil kompilasi.

---

## 📦 File & Struktur Proyek

```
Project2ahm/
│── Alert.wav
│── Notificatio.wav
│── scan.wav
│── barcode2win.py             # Utility scanner ke input keyboard
│── SwiftScan.py               # Scanner versi standar
│── SwiftScanAhm.py            # Scanner versi AHM (main app)
│── splash_screen.py           # Tampilan splash saat startup
│── customers.txt              # Data referensi pelanggan / mapping
│── FUJITA - 2025-09-16 - s.xlsx  # Contoh file sumber data
│── qr-code-scan.png           # Icon aplikasi
│── qr-code-scan.ico           # Icon untuk build .exe
│── SwiftScan.spec
│── SwiftScanAhm.spec
│── dist/                      # Output .exe
│── build/                     # File build PyInstaller
```

---

## 🛠️ Teknologi yang Digunakan

- Python 3.x
- Tkinter (GUI)
- OpenCV (kamera)
- pyzbar (decode barcode/QR)
- Pillow (gambar)
- PyInstaller (build .exe)
- Sound (winsound / pygame)
- Excel via openpyxl

---

## 🔧 Instalasi Dependency

Jika menjalankan dari source code:

```bash
pip install opencv-python
pip install pyzbar
pip install pillow
pip install openpyxl
pip install pygame
```

---

## ▶️ Cara Menjalankan Aplikasi

### **Mode Scanner AHM**
```bash
python SwiftScanAhm.py
```

### **Mode Scanner Standar**
```bash
python SwiftScan.py
```

### **Mode Barcode to Windows Input**
```bash
python barcode2win.py
```

---

## 🔊 Notifikasi Suara

Pastikan file berikut tidak dihapus:
- `Alert.wav`
- `scan.wav`
- `Notificatio.wav`

Suara digunakan untuk:
- Validasi sukses
- Peringatan gagal
- Notifikasi proses tertentu

---

## 🖥️ Build Aplikasi Menjadi EXE

Gunakan PyInstaller:

### Metode 1 — build langsung:
```bash
pyinstaller --onefile --windowed SwiftScanAhm.py
```

### Metode 2 — menggunakan spec file:
```bash
pyinstaller SwiftScanAhm.spec
```

EXE akan keluar di folder:
```
dist/
```

---

## 📄 Lisensi
Proyek ini menggunakan **MIT License** dan dapat tidak digunakan secara bebas, dimodifikasi, maupun dikembangkan lebih lanjut.

---

## 📬 Kontak
Untuk request fitur, integrasi sistem, atau build versi lain:

```
Author : (Igo Fatahilah Ilham
GitHub : gohaam
Email  : goo.fatahillah@gmail.com
```

---

## ⭐ Catatan
- Jangan menghapus file `.wav` atau `.ico` karena digunakan oleh aplikasi.
- Jika kamera tidak terdeteksi, pastikan OpenCV sudah terinstall dengan benar.
- File `customers.txt` digunakan sebagai referensi, dapat diupdate sesuai kebutuhan produksi.

