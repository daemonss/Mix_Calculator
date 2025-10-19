# main.py (Final - Perbaikan Logika Kalkulator + Fitur Kuis & Ulasan)
# Nama: Muhammad Arrafi Reva Razqana Arassy
# NIM: 241524017

import sys
import numpy as np
import json
import datetime
import random
import os
import re

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox,
    QLabel, QLineEdit, QTextEdit, QPushButton, QSpinBox, QComboBox,
    QTableWidget, QTableWidgetItem, QMessageBox, QDialog, QStackedWidget,
    QRadioButton, QInputDialog, QCheckBox, QFileDialog, QButtonGroup,
    QScrollArea  # Diperlukan untuk ulasan kuis
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QDoubleValidator, QIcon

# --- Mengimpor Logika dari File Terpisah ---
try:
    import T2_2A_017 as matrix_logic
    import T5_2A_017_Logic_Vektor as vector_logic
except ImportError as e:
    print(f"Error: Pastikan file logika ('T2_2A_017.py' dan 'T5_2A_017_Logic_Vektor.py') ada di folder yang sama.\nDetail: {e}")
    sys.exit(1)


#================================================================================#
# KELAS WIDGET UNTUK KALKULATOR KUIS
#================================================================================#
class QuizCalculatorWidget(QWidget):
    # --- BARU: Sinyal untuk riwayat (Anda mungkin sudah punya ini di MainWindow) ---
    quiz_finished = pyqtSignal(str)
    history_exported = pyqtSignal(str)
    # --- AKHIR BARU ---

    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Variabel status kuis
        self.bank_soal = []
        self.kuis_aktif = []
        self.hasil_kuis = [] # Untuk menyimpan ulasan
        self.soal_sekarang = 0
        self.skor = 0
        
        # UI Utama untuk halaman kuis (menggunakan QStackedWidget)
        self.halaman_kuis = QStackedWidget(self)
        
        # Buat 3 halaman
        self.buat_halaman_menu()
        self.buat_halaman_pengerjaan()
        self.buat_halaman_hasil() # Fungsi ini akan dimodifikasi
        
        # Tambahkan halaman ke stack
        self.halaman_kuis.addWidget(self.halaman_menu)
        self.halaman_kuis.addWidget(self.halaman_pengerjaan)
        self.halaman_kuis.addWidget(self.halaman_hasil)
        
        # Layout utama untuk widget ini
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(self.halaman_kuis)
        
        # Muat bank soal
        self.muat_bank_soal()
        self.halaman_kuis.setCurrentWidget(self.halaman_menu)

    def muat_bank_soal(self):
        """Membaca file quiz_bank.json."""
        file_path = "quiz_bank.json"
        if not os.path.exists(file_path):
            self.error_label_menu.setText("❌ Error: File 'quiz_bank.json' tidak ditemukan!")
            self.mulai_kuis_btn.setEnabled(False)
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.bank_soal = json.load(f)
            
            # Isi combo box topik
            topik = sorted(list(set([soal["tipe"] for soal in self.bank_soal])))
            self.topik_combo.addItems(topik)
            
            # --- BARU: Hubungkan sinyal combo box ke fungsi update ---
            self.topik_combo.currentTextChanged.connect(self.update_max_soal)
            # --- AKHIR BARU ---

            self.error_label_menu.setText(f"Soal berhasil dimuat ({len(self.bank_soal)} soal).")
            self.mulai_kuis_btn.setEnabled(True)

            # --- BARU: Panggil fungsi sekali untuk mengatur max awal ---
            self.update_max_soal(self.topik_combo.currentText())
            # --- AKHIR BARU ---
            
        except Exception as e:
            self.error_label_menu.setText(f"❌ Error: Gagal membaca 'quiz_bank.json'.\n{e}")
            self.mulai_kuis_btn.setEnabled(False)

    # --- BARU: Fungsi untuk validasi jumlah soal ---
    def update_max_soal(self, topik):
        """
        Memperbarui nilai maksimum QSpinBox berdasarkan topik yang dipilih.
        """
        try:
            if topik == "Semua Topik":
                jumlah_tersedia = len(self.bank_soal)
            else:
                jumlah_tersedia = len([s for s in self.bank_soal if s["tipe"] == topik])
            
            if jumlah_tersedia == 0:
                # Jika tidak ada soal, setidaknya 1 (walaupun kuis akan error)
                self.jumlah_soal_spin.setMaximum(1)
                self.mulai_kuis_btn.setEnabled(False) # Nonaktifkan tombol mulai
            else:
                self.jumlah_soal_spin.setMaximum(jumlah_tersedia)
                self.mulai_kuis_btn.setEnabled(True) # Aktifkan tombol mulai
                
            # Jika nilai spinbox saat ini > max baru, paksakan ke max baru
            if self.jumlah_soal_spin.value() > jumlah_tersedia and jumlah_tersedia > 0:
                self.jumlah_soal_spin.setValue(jumlah_tersedia)
        except Exception as e:
            print(f"Error saat update max soal: {e}")
    # --- AKHIR BARU ---

    def buat_halaman_menu(self):
        """Membuat UI untuk halaman menu utama kuis."""
        self.halaman_menu = QWidget()
        layout = QVBoxLayout(self.halaman_menu)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        menu_group = QGroupBox("Selamat Datang di Kuis")
        menu_layout = QVBoxLayout(menu_group)
        menu_layout.setSpacing(15)
        
        menu_layout.addWidget(QLabel("Silakan pilih pengaturan kuis Anda:"))
        
        # Pengaturan Topik
        topik_layout = QHBoxLayout()
        topik_layout.addWidget(QLabel("Pilih Topik:"))
        self.topik_combo = QComboBox()
        self.topik_combo.addItem("Semua Topik")
        topik_layout.addWidget(self.topik_combo)
        
        # Pengaturan Jumlah Soal
        jumlah_layout = QHBoxLayout()
        jumlah_layout.addWidget(QLabel("Jumlah Soal:"))
        self.jumlah_soal_spin = QSpinBox()
        self.jumlah_soal_spin.setMinimum(1)
        self.jumlah_soal_spin.setValue(5)
        
        # --- BARU: Set maksimum sementara yang tinggi ---
        # Nilai ini akan diperbarui oleh 'muat_bank_soal'
        self.jumlah_soal_spin.setMaximum(999) 
        # --- AKHIR BARU ---
        
        jumlah_layout.addWidget(self.jumlah_soal_spin)
        
        # Tombol Mulai
        self.mulai_kuis_btn = QPushButton("Mulai Kuis")
        self.mulai_kuis_btn.setObjectName("btn-mulai-kuis")
        self.mulai_kuis_btn.clicked.connect(self.mulai_kuis)
        
        self.error_label_menu = QLabel("Memuat bank soal...")
        self.error_label_menu.setStyleSheet("color: #F57C00;")
        
        menu_layout.addLayout(topik_layout)
        menu_layout.addLayout(jumlah_layout)
        menu_layout.addSpacing(10)
        menu_layout.addWidget(self.mulai_kuis_btn)
        menu_layout.addWidget(self.error_label_menu)
        menu_layout.addStretch()
        
        layout.addWidget(menu_group)

    def buat_halaman_pengerjaan(self):
        """Membuat UI untuk halaman pengerjaan soal."""
        self.halaman_pengerjaan = QWidget()
        layout = QVBoxLayout(self.halaman_pengerjaan)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        soal_group = QGroupBox("Pengerjaan Kuis")
        soal_layout = QVBoxLayout(soal_group)
        
        self.nomor_soal_label = QLabel("Soal 1 dari 10")
        self.nomor_soal_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        soal_layout.addWidget(self.nomor_soal_label)
        
        self.pertanyaan_text = QTextEdit()
        self.pertanyaan_text.setReadOnly(True)
        self.pertanyaan_text.setMinimumHeight(100)
        soal_layout.addWidget(self.pertanyaan_text)
        
        # Grup untuk pilihan jawaban
        pilihan_group = QGroupBox("Pilih Jawaban:")
        pilihan_layout = QVBoxLayout(pilihan_group)
        
        self.pilihan_grup = QButtonGroup(self) 
        self.pilihan_radios = []
        for i in range(4): # Asumsi maksimal 4 pilihan
            radio = QRadioButton(f"Pilihan {i+1}")
            self.pilihan_grup.addButton(radio, i) 
            self.pilihan_radios.append(radio)
            pilihan_layout.addWidget(radio)
            
        soal_layout.addWidget(pilihan_group)
        
        self.kunci_jawaban_btn = QPushButton("Kunci Jawaban & Lanjut")
        self.kunci_jawaban_btn.clicked.connect(self.kunci_jawaban)
        soal_layout.addWidget(self.kunci_jawaban_btn)
        
        layout.addWidget(soal_group)

    def buat_halaman_hasil(self):
        """Membuat UI untuk halaman hasil akhir kuis DENGAN ULASAN."""
        self.halaman_hasil = QWidget()
        layout = QVBoxLayout(self.halaman_hasil)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        hasil_group = QGroupBox("Hasil Kuis Anda")
        hasil_layout = QVBoxLayout(hasil_group)
        hasil_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.skor_label = QLabel("Skor Anda: 0 / 0")
        self.skor_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #388E3C;")
        
        self.ringkasan_label = QLabel("Jawaban Benar: 0, Jawaban Salah: 0")
        self.ringkasan_label.setStyleSheet("font-size: 16px;")
        
        hasil_layout.addWidget(self.skor_label, 0, Qt.AlignmentFlag.AlignCenter)
        hasil_layout.addWidget(self.ringkasan_label, 0, Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hasil_group)
        
        ulasan_group = QGroupBox("Ulasan Jawaban")
        ulasan_main_layout = QVBoxLayout(ulasan_group)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; }")
        
        review_widget = QWidget()
        self.review_layout = QVBoxLayout(review_widget)
        self.review_layout.setSpacing(10)
        
        scroll_area.setWidget(review_widget)
        ulasan_main_layout.addWidget(scroll_area)
        
        self.ulangi_kuis_btn = QPushButton("Ulangi Kuis")
        self.ulangi_kuis_btn.clicked.connect(self.kembali_ke_menu)
        ulasan_main_layout.addWidget(self.ulangi_kuis_btn)
        
        layout.addWidget(ulasan_group, 1)

    def mulai_kuis(self):
        """Logika untuk memulai kuis."""
        self.skor = 0
        self.soal_sekarang = 0
        self.hasil_kuis = [] 
        
        topik = self.topik_combo.currentText()
        jumlah = self.jumlah_soal_spin.value()
        
        if topik == "Semua Topik":
            soal_terfilter = self.bank_soal[:] 
        else:
            soal_terfilter = [s for s in self.bank_soal if s["tipe"] == topik]
        
        # Validasi ini sekarang seharusnya tidak diperlukan, tapi sebagai pengaman:
        if not soal_terfilter:
            QMessageBox.warning(self, "Kuis Error", "Tidak ada soal yang ditemukan untuk topik ini.")
            return
        
        # Validasi jumlah (pengaman, seharusnya sudah ditangani oleh spinbox max)
        if jumlah > len(soal_terfilter):
            jumlah = len(soal_terfilter)
            
        random.shuffle(soal_terfilter)
        
        self.kuis_aktif = soal_terfilter[:jumlah]
        
        self.tampilkan_soal_berikutnya()
        self.halaman_kuis.setCurrentWidget(self.halaman_pengerjaan)

    def tampilkan_soal_berikutnya(self):
        """Menampilkan soal ke UI."""
        if self.soal_sekarang < len(self.kuis_aktif):
            soal = self.kuis_aktif[self.soal_sekarang]
            
            self.nomor_soal_label.setText(f"Soal {self.soal_sekarang + 1} dari {len(self.kuis_aktif)}")
            self.pertanyaan_text.setText(soal["pertanyaan"])
            
            self.pilihan_grup.setExclusive(False) 
            for i, radio in enumerate(self.pilihan_radios):
                if i < len(soal["pilihan"]):
                    radio.setText(soal["pilihan"][i])
                    radio.show()
                    radio.setChecked(False)
                else:
                    radio.hide() 
            self.pilihan_grup.setExclusive(True)

    def kunci_jawaban(self):
        """Memeriksa jawaban pengguna dan menyimpan untuk ulasan."""
        jawaban_pengguna_idx = self.pilihan_grup.checkedId()
        
        if jawaban_pengguna_idx == -1: 
            QMessageBox.warning(self, "Tidak Ada Jawaban", "Anda harus memilih satu jawaban.")
            return
            
        soal_data = self.kuis_aktif[self.soal_sekarang]
        jawaban_benar_idx = soal_data["jawaban_benar"]
        
        is_correct = (jawaban_pengguna_idx == jawaban_benar_idx)
        if is_correct:
            self.skor += 1
            
        self.hasil_kuis.append({
            "pertanyaan": soal_data["pertanyaan"],
            "pilihan": soal_data["pilihan"],
            "jawaban_pengguna": jawaban_pengguna_idx,
            "jawaban_benar": jawaban_benar_idx,
            "is_correct": is_correct
        })
            
        self.soal_sekarang += 1
        
        if self.soal_sekarang < len(self.kuis_aktif):
            self.tampilkan_soal_berikutnya()
        else:
            self.tampilkan_hasil()

    def tampilkan_hasil(self):
        """Menampilkan halaman hasil akhir DENGAN ULASAN."""
        total_soal = len(self.kuis_aktif)
        
        # --- 1. Update Skor Total ---
        self.skor_label.setText(f"Skor Anda: {self.skor} / {total_soal}")
        salah = total_soal - self.skor
        self.ringkasan_label.setText(f"Jawaban Benar: {self.skor}, Jawaban Salah: {salah}")
        
        # Atur warna skor berdasarkan hasil
        if total_soal > 0 and (self.skor / total_soal) < 0.5:
            self.skor_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #D32F2F;") # Merah
        else:
            self.skor_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #388E3C;") # Hijau
            
        # --- 2. Kosongkan Ulasan Sebelumnya (jika ada) ---
        while self.review_layout.count():
            child = self.review_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        # --- 3. Buat Ulasan Terperinci ---
        ulasan_teks = f"Skor: {self.skor}/{total_soal}\n" # Untuk riwayat
        
        for i, hasil in enumerate(self.hasil_kuis):
            # Buat grup untuk setiap pertanyaan
            if hasil["is_correct"]:
                grup_soal = QGroupBox(f"Pertanyaan {i+1} (BENAR)")
                grup_soal.setStyleSheet("QGroupBox { border: 2px solid #388E3C; }") # Tepi Hijau
            else:
                grup_soal = QGroupBox(f"Pertanyaan {i+1} (SALAH)")
                grup_soal.setStyleSheet("QGroupBox { border: 2px solid #D32F2F; }") # Tepi Merah
                
            layout_grup_soal = QVBoxLayout(grup_soal)
            
            # Tambahkan teks pertanyaan
            pertanyaan_label = QLabel(hasil["pertanyaan"])
            pertanyaan_label.setWordWrap(True)
            layout_grup_soal.addWidget(pertanyaan_label)
            
            ulasan_teks += f"\nSoal {i+1}: {hasil['pertanyaan']}\n"
            
            # Tambahkan pemisah
            separator = QWidget()
            separator.setFixedHeight(1)
            separator.setStyleSheet("background-color: #555555;")
            layout_grup_soal.addWidget(separator)
            
            # --- BLOK INI TELAH DIPERBAIKI ---
            # Loop melalui semua pilihan yang ada
            for j, pilihan_teks in enumerate(hasil["pilihan"]):
                
                # 1. Buat labelnya DULU
                label_pilihan = QLabel(pilihan_teks)
                
                # 2. Tentukan style-nya
                if j == hasil["jawaban_benar"]:
                    # Ini adalah jawaban yang benar
                    label_pilihan.setStyleSheet("color: #388E3C; font-weight: bold; font-size: 14px;")
                    label_pilihan.setText(f"✓ {pilihan_teks}")
                    
                    # (Logika riwayat Anda)
                    if hasil["is_correct"]:
                        ulasan_teks += f"   Jawaban: {pilihan_teks} (Benar)\n"
                    else:
                        ulasan_teks += f"   Jawaban Benar: {pilihan_teks}\n"

                elif j == hasil["jawaban_pengguna"] and not hasil["is_correct"]:
                    # Ini adalah jawaban pengguna yang salah
                    label_pilihan.setStyleSheet("color: #D32F2F; text-decoration: line-through;")
                    label_pilihan.setText(f"✗ {pilihan_teks}")
                    
                    # (Logika riwayat Anda)
                    ulasan_teks += f"   Jawaban Anda: {pilihan_teks} (Salah)\n"
                
                # 3. SELALU tambahkan widget ke layout (INI PERBAIKANNYA)
                #    Baris ini dipindahkan dari dalam 'else' ke luar
                layout_grup_soal.addWidget(label_pilihan)
            # --- AKHIR BLOK PERBAIKAN ---
            
            # Tambahkan grup soal ke layout ulasan
            self.review_layout.addWidget(grup_soal)

        self.review_layout.addStretch() # Dorong semua ulasan ke atas
        self.halaman_kuis.setCurrentWidget(self.halaman_hasil)
        
        # Kirim sinyal ke MainWindow dengan ringkasan lengkap
        self.quiz_finished.emit(f"Kuis Selesai:\n{ulasan_teks}")
        
    def kembali_ke_menu(self):
        """Kembali ke menu utama kuis."""
        self.halaman_kuis.setCurrentWidget(self.halaman_menu)

#================================================================================#
# KELAS WIDGET UNTUK KALKULATOR SPL (VERSI LENGKAP)
#================================================================================#
class SPLCalculatorWidget(QWidget):
    """
    Kelas ini berisi semua logika dan UI untuk kalkulator SPL.
    KINI MENDUKUNG FITUR BANK SOAL (Menyimpan banyak problem dalam 1 file)
    """
    calculation_done = pyqtSignal(str) 
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.matrix_a_inputs = []
        self.vector_b_inputs = []
        self.current_file_path = None # --- BARU: Menyimpan path file yang sedang aktif
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # --- BAGIAN 1: INPUT UKURAN & METODE ---
        setup_group = QGroupBox("Pengaturan Sistem Persamaan Linear")
        setup_layout = QVBoxLayout(setup_group)
        setup_layout.setSpacing(10)
        
        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("Jumlah Variabel (n x n):"))
        self.size_spinbox = QSpinBox()
        self.size_spinbox.setMinimum(2)
        self.size_spinbox.setValue(3)
        size_layout.addWidget(self.size_spinbox)
        
        create_grid_btn = QPushButton("Buat/Reset Grid Input")
        create_grid_btn.clicked.connect(self.create_input_grids)
        size_layout.addWidget(create_grid_btn)
        
        setup_layout.addLayout(size_layout)
        
        method_layout = QHBoxLayout()
        method_layout.addWidget(QLabel("Metode Penyelesaian:"))
        self.method_combo = QComboBox()
        self.method_combo.addItems(["Eliminasi Gauss-Jordan", "Aturan Cramer", "Matriks Invers"])
        method_layout.addWidget(self.method_combo)
        
        setup_layout.addLayout(method_layout)
        
        # --- BAGIAN 2: INPUT MATRIKS A DAN VEKTOR B ---
        input_group = QGroupBox("Input Matriks (Ax = b)")
        self.input_main_layout = QHBoxLayout(input_group)
        
        self.matrix_a_group = QGroupBox("Matriks A")
        self.matrix_a_layout = QGridLayout(self.matrix_a_group)
        self.input_main_layout.addWidget(self.matrix_a_group)
        
        self.vector_b_group = QGroupBox("Vektor b")
        self.vector_b_layout = QGridLayout(self.vector_b_group)
        self.input_main_layout.addWidget(self.vector_b_group)
        
        # --- BARU: BAGIAN 3: IMPORT/EXPORT (NAMA DIPERBARUI) ---
        io_group = QGroupBox("Bank Soal SPL")
        io_layout = QHBoxLayout(io_group)
        
        # Tombol ini sekarang memuat dari bank soal
        self.btn_import_spl = QPushButton("Muat Problem dari File...")
        self.btn_import_spl.setObjectName("btn-import")
        io_layout.addWidget(self.btn_import_spl)
        
        # Tombol ini sekarang menyimpan ke bank soal
        self.btn_export_spl = QPushButton("Simpan Problem ke File...")
        self.btn_export_spl.setObjectName("btn-export")
        io_layout.addWidget(self.btn_export_spl)
        
        self.btn_import_spl.clicked.connect(self.import_spl_handler)
        self.btn_export_spl.clicked.connect(self.export_spl_handler)
        # --- AKHIR BAGIAN BARU ---

        # --- BAGIAN 4: TOMBOL AKSI & HASIL ---
        action_group = QGroupBox("Aksi dan Hasil")
        action_layout = QVBoxLayout(action_group)
        
        self.solve_button = QPushButton("Selesaikan SPL")
        self.solve_button.clicked.connect(self.solve_spl_handler)
        action_layout.addWidget(self.solve_button)
        
        self.show_steps_check = QCheckBox("Tampilkan langkah perhitungan (jika tersedia)")
        self.show_steps_check.setChecked(True)
        action_layout.addWidget(self.show_steps_check)
        
        action_layout.addWidget(QLabel("Hasil Perhitungan:"))
        self.result_display = QTextEdit()
        self.result_display.setReadOnly(True)
        action_layout.addWidget(self.result_display)
        
        layout.addWidget(setup_group)
        layout.addWidget(input_group)
        layout.addWidget(io_group) # <-- Posisi grup IO
        layout.addWidget(action_group, 1) 
        
        self.create_input_grids()

    # --- FUNGSI UI (TIDAK BERUBAH) ---
    def create_input_grids(self):
        for i in reversed(range(self.matrix_a_layout.count())): 
            widget = self.matrix_a_layout.itemAt(i).widget()
            if widget: widget.setParent(None)
        for i in reversed(range(self.vector_b_layout.count())): 
            widget = self.vector_b_layout.itemAt(i).widget()
            if widget: widget.setParent(None)
        n = self.size_spinbox.value()
        self.matrix_a_inputs = []
        self.vector_b_inputs = []
        for i in range(n):
            row_inputs = []
            for j in range(n):
                entry = QLineEdit()
                entry.setPlaceholderText(f"A[{i+1},{j+1}]")
                entry.setValidator(QDoubleValidator())
                self.matrix_a_layout.addWidget(entry, i, j)
                row_inputs.append(entry)
            self.matrix_a_inputs.append(row_inputs)
        for i in range(n):
            entry = QLineEdit()
            entry.setPlaceholderText(f"b[{i+1}]")
            entry.setValidator(QDoubleValidator())
            self.vector_b_layout.addWidget(entry, i, 0)
            self.vector_b_inputs.append(entry)

    # --- FUNGSI PARSING (TIDAK BERUBAH) ---
    def get_spl_inputs(self):
        try:
            n = self.size_spinbox.value()
            A = np.zeros((n, n))
            b = np.zeros(n)
            for i in range(n):
                for j in range(n):
                    text = self.matrix_a_inputs[i][j].text()
                    if not text: raise ValueError(f"Input A[{i+1},{j+1}] kosong.")
                    A[i, j] = float(text)
            for i in range(n):
                text = self.vector_b_inputs[i].text()
                if not text: raise ValueError(f"Input b[{i+1}] kosong.")
                b[i] = float(text)
            return A, b
        except ValueError as e:
            QMessageBox.warning(self, "Error Input", f"Semua kolom harus diisi dengan angka yang valid.\n\nError: {e}")
            return None, None

    # --- HANDLER SOLUSI (TIDAK BERUBAH) ---
    def solve_spl_handler(self):
        A, b = self.get_spl_inputs()
        if A is None or b is None: return
        method = self.method_combo.currentText()
        show_steps = self.show_steps_check.isChecked()
        result_text = f"Metode: {method}\n"
        result_text += f"Matriks A:\n{A}\n\nVektor b:\n{b.reshape(-1, 1)}\n"
        result_text += "=" * 40 + "\n"
        try:
            if method == "Eliminasi Gauss-Jordan":
                solusi_str, langkah = vector_logic.solve_gauss_jordan_steps(A, b, tol=1e-10)
                if show_steps:
                    result_text += "Menampilkan Langkah-Langkah Gauss-Jordan:\n\n"
                    result_text += langkah
                else:
                    result_text += "Langkah-langkah disembunyikan.\n"
                result_text += "\n" + "=" * 40 + "\n"
                result_text += solusi_str
                self.result_display.setText(result_text)
                self.calculation_done.emit(f"Kalkulator SPL:\n{result_text}")
            else:
                x_array = np.array([])
                if method == "Aturan Cramer":
                    solusi_arr, langkah = vector_logic.solve_cramer(A, b)
                    x_array = solusi_arr
                    if show_steps:
                        result_text += "Menampilkan Langkah-Langkah Aturan Cramer:\n\n"
                        result_text += "\n".join(langkah)
                    else:
                        result_text += "Langkah-langkah disembunyikan.\n"
                elif method == "Matriks Invers":
                    inv_A = None
                    if show_steps:
                        inv_A, langkah_invers = matrix_logic.invers_matriks_steps(A)
                        result_text += "Langkah 1: Menghitung Invers Matriks A (A⁻¹) via OBE [A|I]:\n\n"
                        result_text += "\n".join(langkah_invers)
                        result_text += "\n" + "=" * 40 + "\n"
                        result_text += "Langkah 2: Menghitung Solusi: x = A⁻¹ * b\n"
                    else:
                        inv_A = matrix_logic.invers_matriks(A)
                        result_text += "Langkah-langkah disembunyikan.\n"
                    x_array = inv_A @ b
                    if show_steps:
                        result_text += f"x = \n{inv_A}\n * \n{b.reshape(-1, 1)}\n"
                result_text += "\n" + "=" * 40 + "\n"
                result_text += f"Solusi (x) ditemukan:\n{x_array.reshape(-1, 1)}"
                self.result_display.setText(result_text)
                self.calculation_done.emit(f"Kalkulator SPL:\n{result_text}")
        except np.linalg.LinAlgError as e:
            err_msg = f"Error: Matriks A singular (determinan = 0).\nDetail: {e}"
            self.result_display.setText(err_msg)
            self.calculation_done.emit(f"Kalkulator SPL (Error):\n{err_msg}")
        except ValueError as e:
            err_msg = f"Error Logika: {e}"
            self.result_display.setText(result_text + "\n" + err_msg)
            self.calculation_done.emit(f"Kalkulator SPL (Error):\n{result_text}\n{err_msg}")
        except Exception as e:
            err_msg = f"Terjadi kesalahan tak terduga: {e}"
            self.result_display.setText(err_msg)
            self.calculation_done.emit(f"Kalkulator SPL (Error):\n{err_msg}")
            QMessageBox.critical(self, "Error Perhitungan", err_msg)

    # --- BARU: FUNGSI HANDLER IMPORT/EXPORT (LOGIKA BARU) ---
    
    def export_spl_handler(self):
        """
        Menyimpan problem SPL saat ini ke dalam 'Bank Soal' (file .json).
        """
        # 1. Dapatkan data grid saat ini
        n = self.size_spinbox.value()
        matrix_a_data = []
        vector_b_data = []
        try:
            for i in range(n):
                row_data = []
                for j in range(n):
                    text = self.matrix_a_inputs[i][j].text()
                    if not text: raise ValueError(f"Input A[{i+1},{j+1}] kosong.")
                    row_data.append(text)
                matrix_a_data.append(row_data)
            for i in range(n):
                text = self.vector_b_inputs[i].text()
                if not text: raise ValueError(f"Input b[{i+1}] kosong.")
                vector_b_data.append(text)
        except ValueError as e:
            QMessageBox.warning(self, "Tidak Bisa Menyimpan", f"Harap isi semua kolom sebelum menyimpan.\nError: {e}")
            return

        # 2. Minta nama untuk problem ini
        problem_name, ok = QInputDialog.getText(self, "Simpan Problem", "Masukkan nama untuk problem SPL ini (cth: 'Latihan 1'):")
        if not ok or not problem_name:
            QMessageBox.information(self, "Batal", "Penyimpanan dibatalkan.")
            return

        # 3. Tentukan file Bank Soal (jika sudah ada, gunakan lagi, jika tidak, tanya)
        if not self.current_file_path:
            filePath, _ = QFileDialog.getSaveFileName(self, "Pilih atau Buat File Bank Soal SPL", "", "JSON Files (*.json);;All Files (*)")
            if not filePath:
                return
            self.current_file_path = filePath
        else:
            # Konfirmasi untuk menyimpan ke file yang sama
            reply = QMessageBox.question(self, "Konfirmasi Simpan", 
                                         f"Simpan problem '{problem_name}' ke file:\n{self.current_file_path}?",
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.No:
                # Beri kesempatan memilih file lain
                filePath, _ = QFileDialog.getSaveFileName(self, "Pilih File Bank Soal Lain", "", "JSON Files (*.json);;All Files (*)")
                if not filePath:
                    return
                self.current_file_path = filePath

        # 4. Baca bank soal yang ada (jika ada)
        all_problems = {}
        try:
            if os.path.exists(self.current_file_path):
                with open(self.current_file_path, 'r') as f:
                    all_problems = json.load(f)
                    if not isinstance(all_problems, dict):
                        all_problems = {}
        except json.JSONDecodeError:
            all_problems = {} # Timpa file jika korup

        # 5. Cek jika problem sudah ada -> Timpa?
        if problem_name in all_problems:
            reply = QMessageBox.question(self, "Konfirmasi Timpa",
                                         f"Problem dengan nama '{problem_name}' sudah ada di file ini. Timpa?",
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.No:
                QMessageBox.information(self, "Batal", "Penyimpanan dibatalkan.")
                return

        # 6. Susun data dan tambahkan/update ke bank soal
        data_to_save = {
            "size": n,
            "matrix_a_data": matrix_a_data,
            "vector_b_data": vector_b_data
        }
        all_problems[problem_name] = data_to_save

        # 7. Tulis kembali SEMUA problem ke file
        try:
            with open(self.current_file_path, 'w') as f:
                json.dump(all_problems, f, indent=4)
            QMessageBox.information(self, "Export Berhasil", f"Problem '{problem_name}' telah disimpan ke:\n{self.current_file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Export Error", f"Terjadi kesalahan saat menyimpan file: {e}")

    def import_spl_handler(self):
        """
        Memuat problem SPL dari 'Bank Soal' (file .json).
        """
        # 1. Pilih file bank soal
        filePath, _ = QFileDialog.getOpenFileName(self, "Pilih File Bank Soal SPL", "", "JSON Files (*.json);;All Files (*)")
        if not filePath:
            return
        
        self.current_file_path = filePath # Simpan path file yang dibuka
        all_problems = {}

        # 2. Baca file
        try:
            with open(self.current_file_path, 'r') as f:
                all_problems = json.load(f)
            if not isinstance(all_problems, dict) or not all_problems:
                QMessageBox.warning(self, "File Kosong", "File ini tidak berisi problem SPL yang tersimpan.")
                return
        except Exception as e:
            QMessageBox.critical(self, "Import Error", f"Tidak bisa membaca file. Format mungkin rusak.\nError: {e}")
            return

        # 3. Dapatkan daftar nama problem dan tampilkan dialog pilihan
        problem_names = list(all_problems.keys())
        problem_to_load, ok = QInputDialog.getItem(self, "Pilih Problem", 
                                                 "Pilih problem SPL yang ingin dimuat:",
                                                 problem_names, 0, False)
        
        if not ok or not problem_to_load:
            return # Pengguna membatalkan

        # 4. Ambil data problem yang dipilih
        try:
            data_loaded = all_problems[problem_to_load]
            size = data_loaded.get("size")
            matrix_a_data = data_loaded.get("matrix_a_data")
            vector_b_data = data_loaded.get("vector_b_data")

            # 5. Validasi data
            if size is None or matrix_a_data is None or vector_b_data is None:
                raise ValueError("Format data di file tidak valid (key hilang).")
            
            # 6. Set SpinBox dan buat ulang grid
            self.size_spinbox.setValue(size)
            self.create_input_grids()
            
            # 7. Isi grid dengan data
            for i in range(size):
                for j in range(size):
                    self.matrix_a_inputs[i][j].setText(str(matrix_a_data[i][j]))
            for i in range(size):
                self.vector_b_inputs[i].setText(str(vector_b_data[i]))

            QMessageBox.information(self, "Import Berhasil", f"Problem '{problem_to_load}' telah dimuat.")

        except Exception as e:
            QMessageBox.critical(self, "Import Error", f"Gagal memuat problem.\nError: {e}")
    # --- AKHIR BAGIAN BARU ---


#================================================================================#
# KELAS WIDGET UNTUK KALKULATOR VEKTOR (VERSI LENGKAP)
#================================================================================#
class VectorCalculatorWidget(QWidget):
    """
    Kelas ini berisi semua logika dan UI untuk kalkulator Vektor.
    """
    calculation_done = pyqtSignal(str) # Sinyal untuk history

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_file_path = None # --- BARU: Menyimpan path file yang sedang aktif
        self.init_ui()

    # Fungsi helper untuk mem-parsing input string vektor
    def parse_vektor(self, input_str):
        try:
            # Menggunakan regex untuk memisahkan angka (bisa pakai spasi atau koma)
            angka = [float(a) for a in re.split(r'[\s,]+', input_str.strip()) if a]
            if not angka:
                raise ValueError("Input vektor kosong.")
            return np.array(angka)
        except Exception:
            raise ValueError(f"Format vektor tidak valid: '{input_str}'. \nGunakan spasi atau koma sebagai pemisah, cth: 1 2 3")

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # --- GRUP INPUT VEKTOR ---
        self.group_input_vektor = QGroupBox("Input Vektor")
        layout_input = QGridLayout(self.group_input_vektor)

        layout_input.addWidget(QLabel("k1:"), 0, 0)
        self.input_skalar_k1 = QLineEdit("1.0")
        self.input_skalar_k1.setValidator(QDoubleValidator())
        self.input_skalar_k1.setMaximumWidth(60)
        layout_input.addWidget(self.input_skalar_k1, 0, 1)
        
        layout_input.addWidget(QLabel("Vektor u:"), 0, 2)
        self.input_vektor_u = QLineEdit()
        self.input_vektor_u.setPlaceholderText("cth: 1 2 3 atau 1, 2, 3")
        layout_input.addWidget(self.input_vektor_u, 0, 3)

        layout_input.addWidget(QLabel("k2:"), 1, 0)
        self.input_skalar_k2 = QLineEdit("1.0")
        self.input_skalar_k2.setValidator(QDoubleValidator())
        self.input_skalar_k2.setMaximumWidth(60)
        layout_input.addWidget(self.input_skalar_k2, 1, 1)

        layout_input.addWidget(QLabel("Vektor v:"), 1, 2)
        self.input_vektor_v = QLineEdit()
        self.input_vektor_v.setPlaceholderText("cth: 4 5 6")
        layout_input.addWidget(self.input_vektor_v, 1, 3)

        # --- GRUP OPERASI ---
        self.group_operasi_vektor = QGroupBox("Operasi")
        layout_operasi = QVBoxLayout(self.group_operasi_vektor)
        
        self.combo_operasi_vektor = QComboBox()
        self.combo_operasi_vektor.addItems([
            "Penjumlahan (k1*u + k2*v)",
            "Pengurangan (k1*u - k2*v)",
            "Dot Product (u . v)",
            "Cross Product (u x v)",
            "Proyeksi (u pada v)",
            "Sudut (antara u dan v)",
            "Norma/Panjang (||u||)",
            "Vektor Satuan (u)"
        ])
        layout_operasi.addWidget(self.combo_operasi_vektor)
        
        self.btn_hitung_vektor = QPushButton("Hitung Operasi Vektor")
        layout_operasi.addWidget(self.btn_hitung_vektor)

        self.btn_hitung_vektor.clicked.connect(self.hitung_operasi_vektor)
        
        # --- BARU: GRUP IMPORT/EXPORT (BANK SOAL) ---
        self.group_io_vektor = QGroupBox("Bank Soal Vektor")
        layout_io = QHBoxLayout(self.group_io_vektor)
        
        self.btn_import_vector = QPushButton("Muat Problem dari File...")
        self.btn_import_vector.setObjectName("btn-import")
        layout_io.addWidget(self.btn_import_vector)
        
        self.btn_export_vector = QPushButton("Simpan Problem ke File...")
        self.btn_export_vector.setObjectName("btn-export")
        layout_io.addWidget(self.btn_export_vector)
        
        self.btn_import_vector.clicked.connect(self.import_vector_handler)
        self.btn_export_vector.clicked.connect(self.export_vector_handler)
        # --- AKHIR BAGIAN BARU ---
        
        # --- GRUP HASIL ---
        hasil_group = QGroupBox("Hasil Perhitungan")
        hasil_layout = QVBoxLayout(hasil_group)
        self.result_display = QTextEdit()
        self.result_display.setReadOnly(True)
        hasil_layout.addWidget(self.result_display)
        
        # Menambahkan semua grup ke layout utama
        layout.addWidget(self.group_input_vektor)
        layout.addWidget(self.group_operasi_vektor)
        layout.addWidget(self.group_io_vektor) # <-- BARU DITAMBAHKAN
        layout.addWidget(hasil_group, 1)

    # --- HANDLER HITUNG (TIDAK BERUBAH) ---
    def hitung_operasi_vektor(self):
        try:
            operasi = self.combo_operasi_vektor.currentText()
            u_str = self.input_vektor_u.text()
            if not u_str: raise ValueError("Vektor 'u' tidak boleh kosong.")
            u = self.parse_vektor(u_str)
            output = f"Operasi: {operasi}\n"
            output += f"Vektor u: {u}\n"

            if operasi.startswith("Norma") or operasi.startswith("Vektor Satuan"):
                if operasi.startswith("Norma"):
                    hasil = vector_logic.vector_norm(u)
                    output += f"\nHasil Norma/Panjang: {hasil:.4f}"
                else:
                    hasil = vector_logic.unit_vector(u)
                    output += f"\nHasil Vektor Satuan:\n{hasil}"
            else:
                v_str = self.input_vektor_v.text()
                if not v_str: raise ValueError("Vektor 'v' tidak boleh kosong untuk operasi ini.")
                v = self.parse_vektor(v_str)
                output += f"Vektor v: {v}\n"

                if operasi.startswith("Penjumlahan") or operasi.startswith("Pengurangan"):
                    k1 = float(self.input_skalar_k1.text() or "1.0")
                    k2 = float(self.input_skalar_k2.text() or "1.0")
                    scaled_u = vector_logic.scalar_multiply(u, k1)
                    scaled_v = vector_logic.scalar_multiply(v, k2)
                    output += f"\n(Dengan k1={k1}, k2={k2})\n"
                    if operasi.startswith("Penjumlahan"):
                        hasil = vector_logic.add_vectors(scaled_u, scaled_v)
                        output += f"Hasil (k1*u + k2*v):\n{hasil}"
                    else:
                        hasil = vector_logic.subtract_vectors(scaled_u, scaled_v)
                        output += f"Hasil (k1*u - k2*v):\n{hasil}"
                elif operasi.startswith("Dot Product"):
                    hasil = vector_logic.dot_product(u, v)
                    output += f"\nHasil Dot Product: {hasil:.4f}"
                elif operasi.startswith("Cross Product"):
                    hasil = vector_logic.cross_product(u, v)
                    output += f"\nHasil Cross Product:\n{hasil}"
                elif operasi.startswith("Proyeksi"):
                    hasil = vector_logic.project_vector(u, v)
                    output += f"\nHasil Proyeksi u pada v:\n{hasil}"
                elif operasi.startswith("Sudut"):
                    hasil = vector_logic.angle_between_vectors(u, v, in_degrees=True)
                    output += f"\nHasil Sudut: {hasil:.2f} derajat"

            self.result_display.setText(output)
            self.calculation_done.emit(f"Kalkulator Vektor:\n{output}")
        except Exception as e:
            output_error = f"Terjadi Error:\n{e}"
            self.result_display.setText(output_error)
            self.calculation_done.emit(f"Kalkulator Vektor (Error):\n{output_error}")
            QMessageBox.warning(self, "Error Kalkulasi Vektor", f"Terjadi kesalahan: {e}")

    # --- BARU: FUNGSI HANDLER IMPORT/EXPORT (LOGIKA BANK SOAL) ---
    
    def export_vector_handler(self):
        """
        Menyimpan problem vektor saat ini ke dalam 'Bank Soal' (file .json).
        """
        # 1. Dapatkan data input saat ini
        try:
            k1_text = self.input_skalar_k1.text()
            k2_text = self.input_skalar_k2.text()
            u_text = self.input_vektor_u.text()
            v_text = self.input_vektor_v.text()
            if not u_text and not v_text:
                raise ValueError("Vektor u dan v tidak boleh kosong.")
        except ValueError as e:
            QMessageBox.warning(self, "Tidak Bisa Menyimpan", f"Harap isi setidaknya Vektor u dan v sebelum menyimpan.\nError: {e}")
            return

        # 2. Minta nama untuk problem ini
        problem_name, ok = QInputDialog.getText(self, "Simpan Problem", "Masukkan nama untuk problem Vektor ini (cth: 'Test Case 1'):")
        if not ok or not problem_name:
            QMessageBox.information(self, "Batal", "Penyimpanan dibatalkan.")
            return

        # 3. Tentukan file Bank Soal
        if not self.current_file_path:
            filePath, _ = QFileDialog.getSaveFileName(self, "Pilih atau Buat File Bank Soal Vektor", "", "JSON Files (*.json);;All Files (*)")
            if not filePath:
                return
            self.current_file_path = filePath
        else:
            reply = QMessageBox.question(self, "Konfirmasi Simpan", 
                                         f"Simpan problem '{problem_name}' ke file:\n{self.current_file_path}?",
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.No:
                filePath, _ = QFileDialog.getSaveFileName(self, "Pilih File Bank Soal Lain", "", "JSON Files (*.json);;All Files (*)")
                if not filePath:
                    return
                self.current_file_path = filePath

        # 4. Baca bank soal yang ada (jika ada)
        all_problems = {}
        try:
            if os.path.exists(self.current_file_path):
                with open(self.current_file_path, 'r') as f:
                    all_problems = json.load(f)
                    if not isinstance(all_problems, dict):
                        all_problems = {}
        except json.JSONDecodeError:
            all_problems = {} # Timpa file jika korup

        # 5. Cek jika problem sudah ada -> Timpa?
        if problem_name in all_problems:
            reply = QMessageBox.question(self, "Konfirmasi Timpa",
                                         f"Problem dengan nama '{problem_name}' sudah ada di file ini. Timpa?",
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.No:
                QMessageBox.information(self, "Batal", "Penyimpanan dibatalkan.")
                return

        # 6. Susun data dan tambahkan/update ke bank soal
        data_to_save = {
            "skalar_k1": k1_text,
            "skalar_k2": k2_text,
            "vektor_u": u_text,
            "vektor_v": v_text
        }
        all_problems[problem_name] = data_to_save

        # 7. Tulis kembali SEMUA problem ke file
        try:
            with open(self.current_file_path, 'w') as f:
                json.dump(all_problems, f, indent=4)
            QMessageBox.information(self, "Export Berhasil", f"Problem '{problem_name}' telah disimpan ke:\n{self.current_file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Export Error", f"Terjadi kesalahan saat menyimpan file: {e}")

    def import_vector_handler(self):
        """
        Memuat problem vektor dari 'Bank Soal' (file .json).
        """
        # 1. Pilih file bank soal
        filePath, _ = QFileDialog.getOpenFileName(self, "Pilih File Bank Soal Vektor", "", "JSON Files (*.json);;All Files (*)")
        if not filePath:
            return
        
        self.current_file_path = filePath # Simpan path file yang dibuka
        all_problems = {}

        # 2. Baca file
        try:
            with open(self.current_file_path, 'r') as f:
                all_problems = json.load(f)
            if not isinstance(all_problems, dict) or not all_problems:
                QMessageBox.warning(self, "File Kosong", "File ini tidak berisi problem Vektor yang tersimpan.")
                return
        except Exception as e:
            QMessageBox.critical(self, "Import Error", f"Tidak bisa membaca file. Format mungkin rusak.\nError: {e}")
            return

        # 3. Dapatkan daftar nama problem dan tampilkan dialog pilihan
        problem_names = list(all_problems.keys())
        problem_to_load, ok = QInputDialog.getItem(self, "Pilih Problem", 
                                                 "Pilih problem Vektor yang ingin dimuat:",
                                                 problem_names, 0, False)
        
        if not ok or not problem_to_load:
            return # Pengguna membatalkan

        # 4. Ambil data problem yang dipilih
        try:
            data_loaded = all_problems[problem_to_load]
            k1_text = data_loaded.get("skalar_k1", "1.0")
            k2_text = data_loaded.get("skalar_k2", "1.0")
            u_text = data_loaded.get("vektor_u", "")
            v_text = data_loaded.get("vektor_v", "")

            # 5. Isi QLineEdit dengan data
            self.input_skalar_k1.setText(k1_text)
            self.input_skalar_k2.setText(k2_text)
            self.input_vektor_u.setText(u_text)
            self.input_vektor_v.setText(v_text)

            QMessageBox.information(self, "Import Berhasil", f"Problem '{problem_to_load}' telah dimuat.")

        except Exception as e:
            QMessageBox.critical(self, "Import Error", f"Gagal memuat problem.\nError: {e}")
    # --- AKHIR BAGIAN BARU ---

#================================================================================#
# KELAS DIALOG UNTUK INPUT MATRIKS
#================================================================================#
class MatrixInputDialog(QDialog):
    def __init__(self, parent=None, edit_mode=False, existing_matrix=None, var_name=""):
        super().__init__(parent)
        self.setWindowTitle("Input Matriks" if not edit_mode else f"Edit Matriks {var_name}")
        self.setModal(True)
        self.layout = QVBoxLayout(self)
        
        # UI Elements
        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("Baris:"))
        self.rows_input = QSpinBox()
        self.rows_input.setMinimum(1)
        size_layout.addWidget(self.rows_input)
        size_layout.addWidget(QLabel("Kolom:"))
        self.cols_input = QSpinBox()
        self.cols_input.setMinimum(1)
        size_layout.addWidget(self.cols_input)
        confirm_size_btn = QPushButton("Buat/Ubah Ukuran")
        confirm_size_btn.clicked.connect(self.create_matrix_table)
        size_layout.addWidget(confirm_size_btn)
        self.layout.addLayout(size_layout)
        
        self.matrix_table = QTableWidget()
        self.layout.addWidget(self.matrix_table)
        
        button_layout = QHBoxLayout()
        confirm_btn = QPushButton("Konfirmasi")
        confirm_btn.clicked.connect(self.confirm_matrix)
        cancel_btn = QPushButton("Batal")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(confirm_btn)
        button_layout.addWidget(cancel_btn)
        self.layout.addLayout(button_layout)
        
        if edit_mode and existing_matrix is not None:
            self.populate_existing_matrix(existing_matrix)

    def create_matrix_table(self):
        rows, cols = self.rows_input.value(), self.cols_input.value()
        self.matrix_table.setRowCount(rows)
        self.matrix_table.setColumnCount(cols)
        for i in range(rows):
            for j in range(cols):
                self.matrix_table.setItem(i, j, QTableWidgetItem(""))

    def populate_existing_matrix(self, matrix):
        rows, cols = matrix.shape
        self.rows_input.setValue(rows)
        self.cols_input.setValue(cols)
        self.create_matrix_table()
        for i in range(rows):
            for j in range(cols):
                self.matrix_table.setItem(i, j, QTableWidgetItem(str(matrix[i, j])))

    def confirm_matrix(self):
        try:
            rows, cols = self.matrix_table.rowCount(), self.matrix_table.columnCount()
            data = [[float(self.matrix_table.item(i, j).text()) for j in range(cols)] for i in range(rows)]
            self.matrix = np.array(data)
            self.accept()
        except (ValueError, AttributeError):
            QMessageBox.warning(self, "Error", "Semua sel harus diisi dengan angka yang valid.")


#================================================================================#
# KELAS WIDGET UNTUK KALKULATOR MATRIKS
#================================================================================#
class MatrixCalculatorWidget(QWidget):
    """
    Kelas ini berisi semua logika dan UI untuk kalkulator Matriks.
    Logika ini DIPULIHKAN ke versi yang berfungsi.
    """
    calculation_done = pyqtSignal(str) 

    def __init__(self, parent=None):
        super().__init__(parent)
        self.variables = {}
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)
        
        # --- Panel Kiri ---
        left_panel = QGroupBox("Input Variabel")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setSpacing(10)
        self.var_type = QComboBox()
        self.var_type.addItems(["Matriks", "Skalar"])
        self.var_name = QLineEdit()
        self.var_name.setMaxLength(1)
        self.scalar_input = QLineEdit()
        self.scalar_input.setValidator(QDoubleValidator())
        self.add_var_btn = QPushButton("➕ Tambah Variabel")
        self.add_var_btn.clicked.connect(self.add_variable)
        self.vars_list = QTextEdit()
        self.vars_list.setReadOnly(True)
        self.var_manage_combo = QComboBox()
        self.edit_var_btn = QPushButton("✏️ Edit")
        self.edit_var_btn.clicked.connect(self.edit_variable)
        self.delete_var_btn = QPushButton("🗑️ Hapus")
        self.delete_var_btn.clicked.connect(self.delete_variable)
        
        left_layout.addWidget(QLabel("Jenis:"))
        left_layout.addWidget(self.var_type)
        left_layout.addWidget(QLabel("Nama Variabel (1 Huruf):"))
        left_layout.addWidget(self.var_name)
        self.scalar_label = QLabel("Nilai Skalar:")
        left_layout.addWidget(self.scalar_label)
        left_layout.addWidget(self.scalar_input)
        left_layout.addWidget(self.add_var_btn)
        left_layout.addWidget(QLabel("Variabel Tersedia:"))
        left_layout.addWidget(self.vars_list)
        left_layout.addWidget(QLabel("Kelola Variabel:"))
        left_layout.addWidget(self.var_manage_combo)
        
        manage_buttons_layout = QHBoxLayout()
        manage_buttons_layout.addWidget(self.edit_var_btn)
        manage_buttons_layout.addWidget(self.delete_var_btn)
        left_layout.addLayout(manage_buttons_layout)
        
        # --- Grup Import / Export ---
        io_group = QGroupBox("Simpan / Muat Sesi Variabel")
        io_layout = QHBoxLayout(io_group)
        
        self.import_btn = QPushButton("Import Variabel")
        self.import_btn.setObjectName("btn-import") # Untuk styling
        self.import_btn.clicked.connect(self.import_variables)
        io_layout.addWidget(self.import_btn)
        
        self.export_btn = QPushButton("Export Variabel")
        self.export_btn.setObjectName("btn-export") # Untuk styling
        self.export_btn.clicked.connect(self.export_variables)
        io_layout.addWidget(self.export_btn)
        
        left_layout.addWidget(io_group) # Tambahkan grup baru ke layout kiri
        
        left_panel.setMaximumWidth(350)
        self.var_type.currentTextChanged.connect(self.toggle_input_type)
        self.toggle_input_type()

        # --- Panel Kanan ---
        right_panel = QGroupBox("Operasi dan Hasil")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setSpacing(10)
        
        # Grup Operasi Ekspresi
        expr_group = QGroupBox("Operasi Ekspresi")
        expr_layout = QVBoxLayout(expr_group)
        self.expression_input = QLineEdit()
        self.expression_input.setPlaceholderText("Contoh: A * B + 2")
        self.calc_btn = QPushButton("🚀 Hitung Ekspresi")
        self.calc_btn.clicked.connect(self.calculate_expression)
        expr_layout.addWidget(QLabel("Ekspresi (cth: A + B):"))
        expr_layout.addWidget(self.expression_input)
        expr_layout.addWidget(self.calc_btn)
        
        # Grup Operasi Matriks Tunggal
        single_op_group = QGroupBox("Operasi Matriks Tunggal")
        single_op_layout = QVBoxLayout(single_op_group)
        single_op_layout.setSpacing(10)
        
        det_layout = QHBoxLayout()
        self.det_matrix_combo = QComboBox()
        det_layout.addWidget(QLabel("Matriks:"))
        det_layout.addWidget(self.det_matrix_combo)
        
        self.det_obe_btn = QPushButton("Determinan (OBE)")
        self.det_obe_btn.clicked.connect(self.calculate_determinant_obe)
        self.det_cramer_btn = QPushButton("Determinan (Kofaktor)")
        self.det_cramer_btn.clicked.connect(self.calculate_determinant_kofaktor)
        self.inverse_btn = QPushButton("Invers (Adjoin)")
        self.inverse_btn.clicked.connect(self.calculate_inverse)
        self.transpose_btn = QPushButton("Transpose")
        self.transpose_btn.clicked.connect(self.calculate_transpose)
        self.cek_jenis_btn = QPushButton("Cek jenis Matriks")
        self.cek_jenis_btn.clicked.connect(self.calculate_cek_jenis)
        
        self.show_steps_check = QCheckBox("Tampilkan langkah perhitungan")
        self.show_steps_check.setChecked(True)
        
        single_op_layout.addLayout(det_layout)
        det_btn_layout = QHBoxLayout()
        det_btn_layout.addWidget(self.det_obe_btn)
        det_btn_layout.addWidget(self.det_cramer_btn)
        single_op_layout.addLayout(det_btn_layout)
        
        other_btn_layout = QHBoxLayout()
        other_btn_layout.addWidget(self.inverse_btn)
        other_btn_layout.addWidget(self.transpose_btn)
        other_btn_layout.addWidget(self.cek_jenis_btn)
        single_op_layout.addLayout(other_btn_layout)
        single_op_layout.addWidget(self.show_steps_check)
        
        # Grup Hasil
        result_group = QGroupBox("Hasil")
        result_layout = QVBoxLayout(result_group)
        self.result_display = QTextEdit()
        self.result_display.setReadOnly(True)
        self.clear_result_btn = QPushButton("🧹 Hapus Hasil")
        self.clear_result_btn.clicked.connect(self.result_display.clear)
        result_layout.addWidget(self.result_display)
        result_layout.addWidget(self.clear_result_btn)
        
        right_layout.addWidget(expr_group)
        right_layout.addWidget(single_op_group)
        right_layout.addWidget(result_group, 1) # Beri sisa ruang untuk hasil
        
        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel)

    def toggle_input_type(self):
        is_matrix = self.var_type.currentText() == "Matriks"
        self.scalar_label.setVisible(not is_matrix)
        self.scalar_input.setVisible(not is_matrix)

    def add_variable(self):
        var_name = self.var_name.text().strip().upper()
        if not (len(var_name) == 1 and var_name.isalpha()):
            QMessageBox.warning(self, "Error", "Nama variabel harus 1 huruf (A-Z).")
            return
        if var_name in self.variables:
            QMessageBox.warning(self, "Error", f"Variabel '{var_name}' sudah ada.")
            return

        if self.var_type.currentText() == "Matriks":
            dialog = MatrixInputDialog(self)
            if dialog.exec():
                self.variables[var_name] = dialog.matrix
                self.update_ui_lists()
        else: # Skalar
            try:
                self.variables[var_name] = float(self.scalar_input.text())
                self.update_ui_lists()
            except ValueError:
                QMessageBox.warning(self, "Error", "Nilai skalar harus berupa angka.")

    def edit_variable(self):
        var_name = self.var_manage_combo.currentText()
        if not var_name: 
            return
        
        value = self.variables[var_name]
        if isinstance(value, np.ndarray): # Matriks
            dialog = MatrixInputDialog(self, edit_mode=True, existing_matrix=value, var_name=var_name)
            if dialog.exec():
                self.variables[var_name] = dialog.matrix
        else: # Skalar
            new_val, ok = QInputDialog.getDouble(self, "Edit Skalar", f"Nilai baru untuk {var_name}:", value)
            if ok: 
                self.variables[var_name] = new_val
        
        self.update_ui_lists()

    def delete_variable(self):
        var_name = self.var_manage_combo.currentText()
        if not var_name: 
            return
        if QMessageBox.question(self, "Konfirmasi", f"Yakin ingin menghapus '{var_name}'?") == QMessageBox.StandardButton.Yes:
            del self.variables[var_name]
            self.update_ui_lists()

    def update_ui_lists(self):
        self.vars_list.clear()
        self.var_manage_combo.clear()
        self.det_matrix_combo.clear() # Perbarui juga combo box determinan
        
        matrix_vars = []
        for name, value in sorted(self.variables.items()):
            self.var_manage_combo.addItem(name)
            if isinstance(value, np.ndarray):
                self.vars_list.append(f"-> {name} (Matriks {value.shape}):\n{value}\n")
                matrix_vars.append(name) # Tambahkan ke list untuk combo box
            else:
                self.vars_list.append(f"-> {name} (Skalar): {value}\n")
        
        self.det_matrix_combo.addItems(matrix_vars) # Masukkan semua var matriks ke combo box
        self.var_name.clear()
        self.scalar_input.clear()

    def export_variables(self):
        if not self.variables:
            QMessageBox.warning(self, "Tidak Ada Variabel", "Tidak ada variabel untuk diexport.")
            return

        data_to_save = {}
        for name, value in self.variables.items():
            if isinstance(value, np.ndarray):
                data_to_save[name] = {
                    "type": "matrix",
                    "value": value.tolist()  # Konversi numpy.ndarray ke list
                }
            else:
                data_to_save[name] = {
                    "type": "scalar",
                    "value": float(value)
                }
        
        filePath, _ = QFileDialog.getSaveFileName(self, "Export Variabel", "", "JSON Files (*.json);;All Files (*)")
        
        if filePath:
            try:
                with open(filePath, 'w') as f:
                    json.dump(data_to_save, f, indent=4)
                QMessageBox.information(self, "Export Berhasil", f"Variabel berhasil diexport ke:\n{filePath}")
            except Exception as e:
                QMessageBox.critical(self, "Export Gagal", f"Terjadi error: {e}")

    def import_variables(self): # Versi MERGE
        filePath, _ = QFileDialog.getOpenFileName(self, "Import Variabel", "", "JSON Files (*.json);;All Files (*)")
        
        if filePath:
            try:
                with open(filePath, 'r') as f:
                    data_loaded = json.load(f)
                
                new_variables = {}
                for name, data in data_loaded.items():
                    if data.get("type") == "matrix":
                        new_variables[name] = np.array(data["value"])
                    elif data.get("type") == "scalar":
                        new_variables[name] = float(data["value"])
                
                # LOGIKA MERGE: update kamus, bukan timpa
                self.variables.update(new_variables) 
                
                self.update_ui_lists() # Perbarui GUI
                QMessageBox.information(self, "Import Berhasil", f"Variabel telah ditambahkan/diperbarui dari:\n{filePath}")
            
            except Exception as e:
                QMessageBox.critical(self, "Import Gagal", f"Gagal membaca file atau file korup: {e}")

    def calculate_expression(self):
        expression = self.expression_input.text().strip().upper()
        if not expression:
            QMessageBox.warning(self, "Input Kosong", "Silakan masukkan ekspresi matematika.")
            return
            
        result_text = ""
        try:
            result = matrix_logic.evaluasi(expression, self.variables)
            result_text = f"Ekspresi: {expression}\n\nHASIL:\n{result}"
            self.result_display.setText(result_text)
            
            # Kirim sinyal bahwa perhitungan selesai
            self.calculation_done.emit(f"Kalkulator Matriks (Ekspresi):\n{result_text}")
            
        except Exception as e:
            result_text = f"Ekspresi: {expression}\n\nERROR:\n{e}"
            self.result_display.setText(result_text)
            self.calculation_done.emit(f"Kalkulator Matriks (Error):\n{result_text}") # Kirim error ke history
            QMessageBox.critical(self, "Error Perhitungan", str(e))

    def calculate_determinant_obe(self):
        var_name = self.det_matrix_combo.currentText()
        if not var_name:
            QMessageBox.warning(self, "Tidak Ada Matriks", "Pilih matriks dari daftar.")
            return
            
        matriks = self.variables[var_name]
        result_text = ""
        try:
            # Panggil fungsi logika
            det, langkah = matrix_logic.determinan_obe(matriks)
            
            result_text = f"Menghitung Determinan Matriks '{var_name}' menggunakan OBE\n"
            result_text += "="*50 + "\n\n"
            
            if self.show_steps_check.isChecked():
                result_text += "\n".join(langkah)
            else:
                result_text += "Langkah-langkah perhitungan disembunyikan."
                
            result_text += "\n\n" + "="*50 + "\n"
            result_text += f"HASIL AKHIR: Determinan({var_name}) = {det:.4f}"
            self.result_display.setText(result_text)
            
            # Kirim sinyal bahwa perhitungan selesai
            self.calculation_done.emit(f"Kalkulator Matriks (Determinan OBE):\n{result_text}")

        except Exception as e:
            result_text = f"Error saat menghitung determinan matriks {var_name}:\n{e}"
            self.result_display.setText(result_text)
            self.calculation_done.emit(f"Kalkulator Matriks (Error):\n{result_text}") # Kirim error ke history
            QMessageBox.critical(self, "Error Perhitungan", str(e))

    def calculate_determinant_kofaktor(self): 
        self._execute_single_matrix_op("Determinan Kofaktor", matrix_logic.determinan_kofaktor)

    def calculate_inverse(self): 
        self._execute_single_matrix_op("Invers", matrix_logic.invers_matriks)

    def calculate_transpose(self): 
        self._execute_single_matrix_op("Transpose", matrix_logic.transpose_matriks)

    def calculate_cek_jenis(self):
        """
        Menjalankan fungsi cek_jenis_matriks dari file logika.
        """
        var_name = self.det_matrix_combo.currentText()
        if not var_name:
            QMessageBox.warning(self, "Tidak Ada Matriks", "Pilih matriks dari daftar.")
            return

        matriks = self.variables[var_name]
        result_text = ""
        try:
            hasil_list = matrix_logic.cek_jenis_matriks(matriks)
            result_text = f"Menganalisis Jenis Matriks '{var_name}'\n"
            result_text += "="*50 + "\n\n"
            result_text += f"Matriks:\n{matriks}\n\n"
            result_text += "HASIL ANALISIS:\n"
            for jenis in hasil_list:
                result_text += f"- {jenis}\n"
            self.result_display.setText(result_text)
            self.calculation_done.emit(f"Kalkulator Matriks (Cek Jenis):\n{result_text}")
        except Exception as e:
            result_text = f"Error saat menganalisis matriks {var_name}:\n{e}"
            self.result_display.setText(result_text)
            self.calculation_done.emit(f"Kalkulator Matriks (Error):\n{result_text}")
            QMessageBox.critical(self, "Error Perhitungan", str(e))
    
    def _execute_single_matrix_op(self, operation_name, logic_function):
        """
        Fungsi helper PRIBADI untuk menjalankan operasi matriks tunggal.
        """
        var_name = self.det_matrix_combo.currentText()
        if not var_name:
            QMessageBox.warning(self, "Tidak Ada Matriks", "Pilih matriks dari daftar.")
            return

        matriks = self.variables[var_name]
        result_text = ""
        try:
            hasil = logic_function(matriks)
            result_text = f"Menghitung {operation_name} Matriks '{var_name}'\n"
            result_text += "="*50 + "\n\n"
            result_text += f"Matriks Awal:\n{matriks}\n\n"
            result_text += f"HASIL AKHIR:\n{hasil}"
            self.result_display.setText(result_text)
            self.calculation_done.emit(f"Kalkulator Matriks ({operation_name}):\n{result_text}")
        except Exception as e:
            result_text = f"Error saat menghitung {operation_name} matriks {var_name}:\n{e}"
            self.result_display.setText(result_text)
            self.calculation_done.emit(f"Kalkulator Matriks (Error):\n{result_text}")
            QMessageBox.critical(self, "Error Perhitungan", str(e))

#================================================================================#
# KELAS UTAMA APLIKASI
#================================================================================#
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kalkulator - Matriks, Vektor, SPL & Kuis")
        self.setGeometry(50, 50, 1000, 800)
        
        self.calculation_history = [] 
        
        self.main_widget = QWidget()
        self.main_layout = QHBoxLayout(self.main_widget)
        self.main_layout.setSpacing(0)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        
        self.create_nav_menu()
        self.create_pages() 
        
        self.main_layout.addWidget(self.nav_menu_container, 1) 
        self.main_layout.addWidget(self.page_container, 4)   
        
        self.setCentralWidget(self.main_widget)
        self.setup_styling()
        
        # Hubungkan sinyal dari widget kalkulator ke slot
        self.matrix_page.calculation_done.connect(self.add_to_history)
        self.vector_page.calculation_done.connect(self.add_to_history)
        self.spl_page.calculation_done.connect(self.add_to_history)
        
        self.stacked_pages.setCurrentWidget(self.matrix_page)

    def create_nav_menu(self):
        self.nav_menu_container = QWidget()
        self.nav_menu_container.setObjectName("nav-menu")
        nav_layout = QVBoxLayout(self.nav_menu_container)
        nav_layout.setContentsMargins(10, 10, 10, 10)
        nav_layout.setSpacing(10)
        
        header_container = QWidget()
        header_container.setObjectName("header-container")
        header_layout = QHBoxLayout(header_container)
        icon_label = QLabel("🧮")
        icon_label.setStyleSheet("font-size: 24px;")
        title_label = QLabel("KALKULATOR")
        title_label.setObjectName("header-title")
        header_layout.addWidget(icon_label)
        header_layout.addWidget(title_label)
        
        self.matrix_nav_btn = QPushButton("Kalkulator Matriks")
        self.matrix_nav_btn.setObjectName("main-menu-btn")
        self.matrix_nav_btn.clicked.connect(lambda: self.stacked_pages.setCurrentWidget(self.matrix_page))
        
        self.vector_nav_btn = QPushButton("Kalkulator Vektor")
        self.vector_nav_btn.setObjectName("main-menu-btn")
        self.vector_nav_btn.clicked.connect(lambda: self.stacked_pages.setCurrentWidget(self.vector_page))
        
        self.spl_nav_btn = QPushButton("Kalkulator SPL")
        self.spl_nav_btn.setObjectName("main-menu-btn")
        self.spl_nav_btn.clicked.connect(lambda: self.stacked_pages.setCurrentWidget(self.spl_page))
        
        self.history_nav_btn = QPushButton("Riwayat Perhitungan")
        self.history_nav_btn.setObjectName("main-menu-btn")
        self.history_nav_btn.clicked.connect(lambda: self.stacked_pages.setCurrentWidget(self.history_page))
        
        self.quiz_nav_btn = QPushButton("Kuis")
        self.quiz_nav_btn.setObjectName("main-menu-btn-quiz")
        self.quiz_nav_btn.clicked.connect(lambda: self.stacked_pages.setCurrentWidget(self.quiz_page))
        
        nav_layout.addWidget(header_container)
        nav_layout.addSpacing(20)
        nav_layout.addWidget(self.matrix_nav_btn)
        nav_layout.addWidget(self.vector_nav_btn)
        nav_layout.addWidget(self.spl_nav_btn)
        nav_layout.addWidget(self.history_nav_btn)
        nav_layout.addWidget(self.quiz_nav_btn)
        nav_layout.addStretch()

    def create_pages(self):
        self.page_container = QWidget()
        self.page_container.setObjectName("page-container")
        page_layout = QVBoxLayout(self.page_container)
        
        self.stacked_pages = QStackedWidget()
        page_layout.addWidget(self.stacked_pages)
        
        self.matrix_page = MatrixCalculatorWidget()
        self.vector_page = VectorCalculatorWidget()
        self.spl_page = SPLCalculatorWidget()
        self.create_history_page()
        self.quiz_page = QuizCalculatorWidget()
        
        self.stacked_pages.addWidget(self.matrix_page)
        self.stacked_pages.addWidget(self.vector_page)
        self.stacked_pages.addWidget(self.spl_page)
        self.stacked_pages.addWidget(self.history_page)
        self.stacked_pages.addWidget(self.quiz_page)

    def create_history_page(self):
        self.history_page = QWidget()
        layout = QVBoxLayout(self.history_page)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        history_group = QGroupBox("Riwayat Semua Perhitungan")
        group_layout = QVBoxLayout(history_group)
        
        self.history_display = QTextEdit()
        self.history_display.setReadOnly(True)
        self.history_display.setPlaceholderText("Belum ada riwayat perhitungan...")
        group_layout.addWidget(self.history_display)
        
        self.clear_history_btn = QPushButton("Hapus Riwayat")
        self.clear_history_btn.setObjectName("btn-hapus")
        self.clear_history_btn.clicked.connect(self.clear_history)
        group_layout.addWidget(self.clear_history_btn)
        
        history_group.setLayout(group_layout)
        layout.addWidget(history_group)

    # --- Fungsi untuk mengelola riwayat ---
    def add_to_history(self, calculation_text):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        history_entry = f"--- {timestamp} ---\n{calculation_text}\n" + "="*50
        self.calculation_history.append(history_entry)
        self.update_history_display()

    def update_history_display(self):
        full_history_text = "\n\n".join(reversed(self.calculation_history))
        self.history_display.setText(full_history_text)

    def clear_history(self):
        if not self.calculation_history: 
            return
            
        reply = QMessageBox.question(self, "Konfirmasi Hapus Riwayat", 
                                     "Apakah Anda yakin ingin menghapus semua riwayat perhitungan? Aksi ini tidak dapat dibatalkan.",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                     QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            self.calculation_history = []
            self.history_display.clear()
            self.history_display.setPlaceholderText("Riwayat telah dihapus...")

    def setup_styling(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #2b2b2b;
                color: #ffffff;
                font-family: 'Segoe UI', 'SF Pro Display', 'Roboto', 'Helvetica Neue', Arial, sans-serif;
                font-size: 14px;
            }
            /* --- Navigasi Menu --- */
            QWidget#nav-menu {
                background-color: #3c3c3c;
                border-right: 2px solid #555555;
            }
            QWidget#header-container {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                                  stop:0 #F57C00, stop:1 #D32F2F);
                border-radius: 8px;
            }
            QLabel#header-title {
                font-size: 18px;
                font-weight: 600;
                color: white;
            }
            QPushButton.main-menu-btn {
                background-color: #4a4a4a;
                color: #ffffff;
                font-weight: 500;
                font-size: 14px;
                padding: 12px;
                border: 1px solid #555555;
                border-radius: 6px;
                text-align: left;
                padding-left: 20px;
            }
            QPushButton.main-menu-btn:hover {
                background-color: #5a5a5a;
            }
            
            /* Styling Tombol Kuis */
            QPushButton#main-menu-btn-quiz {
                background-color: #6A1B9A; /* Ungu */
                color: #ffffff;
                font-weight: 500;
                font-size: 14px;
                padding: 12px;
                border: 1px solid #9C27B0;
                border-radius: 6px;
                text-align: left;
                padding-left: 20px;
            }
            QPushButton#main-menu-btn-quiz:hover {
                background-color: #8E24AA;
            }
            QPushButton#btn-mulai-kuis {
                background-color: #388E3C;
                font-size: 14px;
                padding: 12px;
            }
            QPushButton#btn-mulai-kuis:hover {
                background-color: #2E7D32;
            }
            
            /* --- Konten Halaman --- */
            QWidget#page-container {
                background-color: #2b2b2b;
            }
            QGroupBox {
                font-weight: 600; 
                font-size: 16px; 
                background-color: #3c3c3c; 
                border: 2px solid #555555; 
                border-radius: 8px; 
                margin-top: 1ex;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 10px;
                color: #ffffff;
            }
            QLabel {
                font-weight: 500; 
                font-size: 13px;
                color: #ffffff;
            }
            QRadioButton {
                font-size: 13px;
                padding: 5px;
            }
            QLineEdit, QTextEdit, QSpinBox, QComboBox {
                font-size: 13px;
                padding: 8px; 
                border: 1px solid #666666; 
                border-radius: 4px; 
                background-color: #4a4a4a; 
                color: #ffffff;
            }
            QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QComboBox:focus {
                border: 1px solid #F57C00;
            }
            QPushButton {
                color: white; 
                font-weight: 600; 
                font-size: 12px; 
                padding: 8px; 
                border: none; 
                border-radius: 6px;
                background-color: #F57C00; /* Oranye default */
            }
            QPushButton:hover {
                background-color: #E65100;
            }
            
            /* Tombol Aksi Spesifik */
            QPushButton[text*='Hitung'], 
            QPushButton[text*='Tambah'],
            QPushButton[text*='Selesaikan'],
            QPushButton[text*='Buat/Reset'] {
                background-color: #388E3C; /* Hijau */
            }
            QPushButton[text*='Hitung']:hover, 
            QPushButton[text*='Tambah']:hover,
            QPushButton[text*='Selesaikan']:hover,
            QPushButton[text*='Buat/Reset']:hover {
                background-color: #2E7D32;
            }
            QPushButton[text*='Edit'] {
                background-color: #F57C00; /* Oranye */
            }
            QPushButton[text*='Edit']:hover {
                background-color: #E65100;
            }
            QPushButton[text*='Hapus'],
            QPushButton#btn-hapus {
                background-color: #D32F2F; /* Merah */
            }
            QPushButton[text*='Hapus']:hover,
            QPushButton#btn-hapus:hover {
                background-color: #C62828;
            }
            
            /* Tombol Import/Export */
            QPushButton#btn-import {
                background-color: #388E3C; /* Hijau */
            }
            QPushButton#btn-import:hover {
                background-color: #2E7D32;
            }
            QPushButton#btn-export {
                background-color: #0277BD; /* Biru */
            }
            QPushButton#btn-export:hover {
                background-color: #01579B;
            }
            
            QTableWidget {
                font-family: 'Fira Code', 'JetBrains Mono', 'Consolas', monospace;
                gridline-color: #666666;
                background-color: #4a4a4a;
            }
            QHeaderView::section {
                background-color: #3a3a3a;
                font-weight: 600;
                padding: 8px;
            }
        """)

# --- Titik Masuk Aplikasi ---
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())