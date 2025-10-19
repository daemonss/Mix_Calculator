import numpy as np
import re

# Muhammad Arrafi Reva Razqana Arassy
# 241524017

def format_matrix(M, precision=4):
    """Format matriks untuk tampilan yang lebih rapi."""
    # Pastikan numpy diimpor sebagai np di file ini
    return np.array2string(M, precision=precision, suppress_small=True, separator=', ')

# Fungsi Operasi (tambah, kurang, kali)
def tambah(X, Y):
    if isinstance(X, np.ndarray) and isinstance(Y, np.ndarray):
        if X.shape == Y.shape:
            return X + Y
        else:
            raise ValueError("Ordo matriks tidak sama untuk penjumlahan")
    elif isinstance(X, np.ndarray) and isinstance(Y, (int, float)):
        return X + Y
    elif isinstance(X, (int, float)) and isinstance(Y, np.ndarray):
        return X + Y
    else:
        return X + Y  # keduanya skalar

def kurang(X, Y):
    if isinstance(X, np.ndarray) and isinstance(Y, np.ndarray):
        if X.shape == Y.shape:
            return X - Y
        else:
            raise ValueError("Ordo matriks tidak sama untuk pengurangan")
    elif isinstance(X, np.ndarray) and isinstance(Y, (int, float)):
        return X - Y
    elif isinstance(X, (int, float)) and isinstance(Y, np.ndarray):
        return X - Y
    else:
        return X - Y  # keduanya skalar

def kali(X, Y):
    if isinstance(X, np.ndarray) and isinstance(Y, np.ndarray):
        if X.shape[1] == Y.shape[0]:
            return np.dot(X, Y)
        else:
            raise ValueError("Jumlah kolom matriks kiri harus sama dengan jumlah baris matriks kanan")
    elif isinstance(X, np.ndarray) and isinstance(Y, (int, float)):
        return X * Y
    elif isinstance(X, (int, float)) and isinstance(Y, np.ndarray):
        return X * Y
    else:
        return X * Y  # keduanya skalar

# Fungsi untuk memvalidasi dan mem-parsing input matriks dari string
def parse_matriks(input_str):
    try:
        # Menghapus spasi ekstra dan membagi baris
        baris = [baris.strip() for baris in input_str.strip().split(';')]
        # Mengubah setiap baris menjadi list angka
        matriks = [[float(angka) for angka in re.split(r'\s+', baris_angka.strip())] for baris_angka in baris]
        # Memeriksa konsistensi jumlah kolom
        panjang_kolom_pertama = len(matriks[0])
        if not all(len(kolom) == panjang_kolom_pertama for kolom in matriks):
            raise ValueError("Jumlah kolom tidak konsisten di setiap baris.")
        return np.array(matriks)
    except (ValueError, IndexError):
        raise ValueError("Format matriks tidak valid. Gunakan ';' untuk pemisah baris dan spasi untuk angka.")

# Fungsi untuk mengambil input data (variabel) dari pengguna
def input_data():
    variabel_data = {}
    print("="*40)
    print(" Masukkan Variabel (Matriks atau Skalar)")
    print("="*40)
    print("-> Ketik 'selesai' jika sudah selesai memasukkan variabel.")
    print("-> Format Matriks: 1 2 3 ; 4 5 6 (baris dipisah ';')")
    
    while True:
        nama_var = input("Masukkan nama variabel (cth: A, B, x): ").strip()
        if nama_var.lower() == 'selesai':
            break
        if not nama_var.isalpha() or len(nama_var) > 1:
            print("Nama variabel harus satu huruf.")
            continue
        
        nilai_var_str = input(f"Masukkan nilai untuk '{nama_var}': ").strip()
        
        # Cek jika input adalah matriks
        if ';' in nilai_var_str:
            try:
                matriks = parse_matriks(nilai_var_str)
                variabel_data[nama_var.upper()] = matriks
                print(f"Matriks '{nama_var.upper()}' berhasil ditambahkan.")
            except ValueError as e:
                print(f"Error: {e}")
        # Cek jika input adalah skalar
        else:
            try:
                skalar = float(nilai_var_str)
                variabel_data[nama_var.upper()] = skalar
                print(f"Skalar '{nama_var.upper()}' berhasil ditambahkan.")
            except ValueError:
                print("Input tidak valid. Masukkan angka untuk skalar atau format matriks yang benar.")
    return variabel_data

# Fungsi evaluasi ekspresi menggunakan algoritma Shunting-yard
def evaluasi(ekspresi, variabel):
    # Fungsi untuk menentukan prioritas operator
    def precedence(op):
        if op == '+': return 1
        if op == '-': return 1
        if op == '*': return 2
        return 0

    # Fungsi untuk menerapkan operasi ke dua operan
    def apply_op(ops, values):
        op = ops.pop()
        right = values.pop()
        left = values.pop()
        if op == '+': values.append(tambah(left, right))
        elif op == '-': values.append(kurang(left, right))
        elif op == '*': values.append(kali(left, right))

    values = []
    ops = []
    i = 0
    tokens = re.findall(r"([A-Z])|(\d+\.?\d*)|([\+\-\*\(\)])", ekspresi.replace(" ", ""))
    
    for token_tuple in tokens:
        token = next(filter(None, token_tuple))
        
        if token.isalpha(): # Jika token adalah variabel
            if token not in variabel:
                raise ValueError(f"Variabel '{token}' tidak terdefinisi.")
            values.append(variabel[token])
            
        elif token.replace('.', '', 1).isdigit(): # Jika token adalah angka
            values.append(float(token))
            
        elif token == '(':
            ops.append(token)
            
        elif token == ')':
            while ops and ops[-1] != '(':
                apply_op(ops, values)
            if not ops or ops[-1] != '(':
                raise ValueError("Kurung tutup ')' tidak memiliki pasangan kurung buka '('")
            ops.pop() # Hapus kurung buka dari stack

        else: # Jika token adalah operator
            while (ops and ops[-1] != '(' and precedence(ops[-1]) >= precedence(token)):
                apply_op(ops, values)
            ops.append(token)
        
    while ops:
        if ops[-1] == '(':
             raise ValueError("Kurung buka '(' tidak memiliki pasangan kurung tutup ')'")
        apply_op(ops, values)
        
    if len(values) != 1:
        raise ValueError("Ekspresi tidak valid")
        
    return values[0]

# --- TAMBAHAN: FUNGSI DETERMINAN MENGGUNAKAN OBE ---
def determinan_obe(matriks):
    """
    Menghitung determinan matriks menggunakan Operasi Baris Elementer (OBE)
    dan mengembalikan determinan beserta langkah-langkahnya.
    """
    if matriks.shape[0] != matriks.shape[1]:
        raise ValueError("Determinan hanya bisa dihitung untuk matriks persegi.")

    n = matriks.shape[0]
    A = np.copy(matriks).astype(float) # Buat salinan untuk dimodifikasi
    determinan = 1.0
    langkah = []

    langkah.append(f"Matriks Awal:\n{A}\nDeterminan awal = {determinan}\n" + "="*30)

    for i in range(n):
        # Cari pivot (elemen terbesar di kolom saat ini) untuk stabilitas numerik
        pivot_row = i
        max_val = abs(A[i, i])
        for j in range(i + 1, n):
            if abs(A[j, i]) > max_val:
                max_val = abs(A[j, i])
                pivot_row = j

        # Jika pivot row bukan baris saat ini, tukar baris
        if pivot_row != i:
            A[[i, pivot_row]] = A[[pivot_row, i]]
            determinan *= -1
            langkah.append(f"Tukar Baris {i+1} dengan Baris {pivot_row+1}. Determinan dikali -1.\nDeterminan saat ini = {determinan}\nMatriks menjadi:\n{A}\n" + "="*30)

        # Jika elemen diagonal (pivot) adalah nol, cari baris lain untuk ditukar
        if np.isclose(A[i, i], 0):
            # Jika semua elemen di bawahnya juga nol, determinan adalah 0
            is_all_zero = True
            for k in range(i + 1, n):
                if not np.isclose(A[k, i], 0):
                    # Temukan baris non-nol dan tambahkan ke baris saat ini
                    # Operasi ini tidak mengubah determinan
                    A[i] += A[k]
                    langkah.append(f"Pivot di Baris {i+1} adalah nol. Tambahkan Baris {k+1} ke Baris {i+1} (Determinan tidak berubah).\nMatriks menjadi:\n{A}\n" + "="*30)
                    is_all_zero = False
                    break
            if is_all_zero:
                langkah.append("Ditemukan kolom nol setelah eliminasi, determinan adalah 0.")
                return 0, langkah

        pivot_val = A[i, i]
        
        # Proses eliminasi untuk membuat elemen di bawah pivot menjadi nol
        for j in range(i + 1, n):
            if not np.isclose(A[j, i], 0):
                faktor = A[j, i] / pivot_val
                A[j] -= faktor * A[i]
                # Operasi Tipe 3 (menambahkan kelipatan baris ke baris lain) tidak mengubah determinan
                langkah.append(f"Buat nol di B{j+1},K{i+1}: B{j+1} = B{j+1} - ({faktor:.2f}) * B{i+1}.\n(Determinan tidak berubah).\nMatriks menjadi:\n{A}\n" + "="*30)

    # Determinan adalah hasil perkalian elemen-elemen diagonal dari matriks segitiga atas
    det_final = determinan
    diagonal_product = 1
    for i in range(n):
        diagonal_product *= A[i, i]
    
    det_final *= diagonal_product
    
    langkah.append(f"Matriks akhir (bentuk eselon baris):\n{A}\n")
    langkah.append(f"Determinan dihitung dari perkalian diagonal: {diagonal_product:.4f}")
    langkah.append(f"Determinan akhir = (Faktor pengali dari tukar baris) * (Hasil perkalian diagonal)")
    langkah.append(f"Determinan akhir = {determinan} * {diagonal_product:.4f} = {det_final:.4f}")

    return det_final, langkah

# --- FUNGSI BARU: OPERASI MATRIKS TUNGGAL ---

def transpose_matriks(matriks):
    """Menghitung transpose dari sebuah matriks."""
    return np.transpose(matriks)

def determinan_kofaktor(matriks):
    """Menghitung determinan menggunakan ekspansi kofaktor (via numpy)."""
    if matriks.shape[0] != matriks.shape[1]:
        raise ValueError("Determinan hanya bisa dihitung untuk matriks persegi.")
    # NumPy menggunakan metode efisien (mirip eliminasi Gauss), bukan kofaktor murni,
    # tapi hasilnya sama dan sesuai untuk tujuan ini.
    return np.linalg.det(matriks)

def invers_matriks(matriks):
    """Menghitung invers matriks menggunakan numpy."""
    if matriks.shape[0] != matriks.shape[1]:
        raise ValueError("Invers hanya bisa dihitung untuk matriks persegi.")
    try:
        # NumPy menghitung invers secara numerik.
        return np.linalg.inv(matriks)
    except np.linalg.LinAlgError:
        # Ini terjadi jika determinan sangat dekat dengan nol (singular).
        raise ValueError("Matriks ini singular (determinan = 0) dan tidak memiliki invers.")
    

# Tambahkan FUNGSI BARU ini ke T2_2A_017.py
def invers_matriks_steps(matriks):
    """
    Menghitung invers matriks menggunakan OBE [A|I] -> [I|A⁻¹]
    dan mengembalikan invers beserta langkah-langkahnya.
    """
    if matriks.shape[0] != matriks.shape[1]:
        raise ValueError("Invers hanya bisa dihitung untuk matriks persegi.")
    
    n = matriks.shape[0]
    A = matriks.astype(float)
    
    # Buat matriks identitas
    I = np.identity(n)
    
    # Buat matriks augmented [A|I]
    M = np.hstack([A, I])
    
    langkah = [f"Bentuk matriks augmented [A|I]:\n{format_matrix(M)}\n" + "="*40]
    tol = 1e-8 # Toleransi

    # --- FASE ELIMINASI MAJU (membuat A menjadi segitiga atas) ---
    for i in range(n):
        # 1. Pivoting
        pivot_row = i
        max_val = abs(M[i, i])
        for k in range(i + 1, n):
            if abs(M[k, i]) > max_val:
                max_val = abs(M[k, i])
                pivot_row = k
        
        # 2. Penukaran Baris
        if pivot_row != i:
            M[[i, pivot_row]] = M[[pivot_row, i]]
            langkah.append(f"Tukar Baris {i+1} <-> Baris {pivot_row+1}:\n{format_matrix(M)}\n" + "="*40)

        # 3. Cek Pivot Nol
        pivot_val = M[i, i]
        if abs(pivot_val) < tol:
            langkah.append(f"Pivot di B{i+1},K{i+1} adalah nol setelah pivoting.")
            raise np.linalg.LinAlgError("Matriks singular (determinan = 0), tidak memiliki invers.")

        # 4. Normalisasi Baris Pivot (buat pivot menjadi 1)
        if abs(pivot_val - 1.0) > tol:
            M[i] = M[i] / pivot_val
            langkah.append(f"Normalisasi Baris {i+1} (B{i+1} = B{i+1} / {pivot_val:.4f}):\n{format_matrix(M)}\n" + "="*40)

        # 5. Eliminasi Elemen di Bawah Pivot
        for k in range(i + 1, n):
            faktor = M[k, i]
            if abs(faktor) > tol:
                M[k] = M[k] - faktor * M[i]
                langkah.append(f"Eliminasi B{k+1} (B{k+1} = B{k+1} - ({faktor:.4f})*B{i+1}):\n{format_matrix(M)}\n" + "="*40)

    # --- FASE SUBSTITUSI MUNDUR (membuat A menjadi identitas) ---
    for i in range(n - 1, -1, -1):
        # Pivot seharusnya sudah 1
        
        # Eliminasi Elemen di Atas Pivot (Kolom i)
        for k in range(i - 1, -1, -1):
            faktor = M[k, i]
            if abs(faktor) > tol:
                M[k] = M[k] - faktor * M[i]
                langkah.append(f"Eliminasi Atas B{k+1} (B{k+1} = B{k+1} - ({faktor:.4f})*B{i+1}):\n{format_matrix(M)}\n" + "="*40)

    # --- Ambil Hasil ---
    # Invers adalah bagian kanan dari matriks M
    invers = M[:, n:]
    
    langkah.append(f"Bentuk [I|A⁻¹] akhir tercapai:\n{format_matrix(M)}")
    langkah.append(f"Matriks Invers (A⁻¹) ditemukan:\n{format_matrix(invers)}")
    
    return invers, langkah

def cek_jenis_matriks(matriks):
    """
    Menganalisis sebuah matriks dan mengembalikan daftar propertinya.
    Memenuhi test case 1(f).
    """
    if not isinstance(matriks, np.ndarray):
        # Ini terjadi jika pengguna memasukkan skalar
        return ["Bukan matriks (kemungkinan skalar)."]

    baris, kolom = matriks.shape
    jenis = []

    # 1. Cek Bentuk Dasar (Persegi atau Bukan)
    if baris == kolom:
        jenis.append(f"Matriks Persegi (ordo {baris}x{kolom})")
        
        # Cek properti khusus Matriks Persegi
        
        # Cek Identitas
        if np.array_equal(matriks, np.identity(baris)):
            jenis.append("Matriks Identitas")
            
        # Cek Simetris (A = A transpose)
        if np.array_equal(matriks, matriks.T):
            jenis.append("Matriks Simetris (A = A^T)")
            
        # Cek Segitiga Atas (semua elemen di bawah diagonal utama adalah 0)
        if np.all(np.tril(matriks, k=-1) == 0):
            jenis.append("Matriks Segitiga Atas")
            
        # Cek Segitiga Bawah (semua elemen di atas diagonal utama adalah 0)
        if np.all(np.triu(matriks, k=1) == 0):
            jenis.append("Matriks Segitiga Bawah")
            
    else:
        jenis.append(f"Matriks Non-Persegi (ordo {baris}x{kolom})")

    # 2. Cek Properti Umum (berlaku untuk semua bentuk)
    
    # Cek Matriks Nol
    if np.all(matriks == 0):
        jenis.append("Matriks Nol")
        
    # 3. Cek Bentuk Vektor
    if baris == 1:
        jenis.append("Matriks Baris (Vektor Baris)")
    if kolom == 1:
        jenis.append("Matriks Kolom (Vektor Kolom)")

    if not jenis:
        # Jika tidak ada properti khusus yang terdeteksi
        jenis.append("Matriks Persegi Umum (tidak ada properti khusus)")

    return jenis

# Main (jika file dijalankan langsung)
if __name__ == "__main__":
    try:
        data_input = input_data()

        print("\n" + "="*40)
        print(" Variabel yang Telah Definisikan:")
        print("="*40)
        for nama, nilai in data_input.items():
            print(f"-> Variabel '{nama}':")
            print(nilai, "\n")

        ekspresi_input = input("Masukkan operator operasi (contoh: A * B + C): ").strip().upper()
        if not ekspresi_input:
            print("Operator tidak boleh kosong.")
        else:
            hasil_akhir = evaluasi(ekspresi_input, data_input)
            print("\n" + "="*40)
            print(" HASIL AKHIR")
            print("="*40)
            print(f"Operator: {ekspresi_input}")
            print(f"Nilai:\n{hasil_akhir}")
            
    except Exception as e:
        print(f"\nTerjadi error: {e}")