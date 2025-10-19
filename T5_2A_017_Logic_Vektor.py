import numpy as np

# BAGIAN 1: PEMBUATAN VEKTOR
# Membuat vektor dari list Python
def create_vector_from_list(items):
    return np.array(items, dtype=float)

# Membuat vektor nol
def create_zeros_vector(size):
    return np.zeros(size)

# Membuat vektor satu
def create_ones_vector(size):
    return np.ones(size)

# Membuat vektor dengan rentang berjarak
def create_arange_vector(start, stop, step):
    return np.arange(start, stop, step, dtype=float)

# Membuat vektor dengan jumlah titik merata
def create_linspace_vector(start, stop, num_points):
    return np.linspace(start, stop, num_points)

# BAGIAN 2: OPERASI DASAR
# Penjumlahan vektor (u + v)
def add_vectors(u, v):
    if u.shape != v.shape:
        raise ValueError("Dimensi vektor harus sama untuk penjumlahan.")
    return u + v

# Pengurangan vektor (u - v)
def subtract_vectors(u, v):
    if u.shape != v.shape:
        raise ValueError("Dimensi vektor harus sama untuk pengurangan.")
    return u - v

# BAGIAN 3: PRODUK TITIK & PANJANG (NORMA)
# Menghitung dot product (produk titik)
def dot_product(u, v):
    return np.dot(u.flatten(), v.flatten())

# Menghitung norma L2 (panjang) dari sebuah vektor
def vector_norm(u):
    return np.linalg.norm(u)

# BAGIAN 4: SUDUT ANTAR VEKTOR
# Menghitung sudut di antara dua vektor
def angle_between_vectors(u, v, in_degrees=True):
    norm_u, norm_v = np.linalg.norm(u), np.linalg.norm(v)
    if norm_u == 0 or norm_v == 0:
        return 0.0
    
    dot_uv = dot_product(u, v)
    cos_theta = np.clip(dot_uv / (norm_u * norm_v), -1.0, 1.0)
    theta_rad = np.arccos(cos_theta)
    
    return np.degrees(theta_rad) if in_degrees else theta_rad

# BAGIAN 5: PROYEKSI VEKTOR & CROSS PRODUCT
# Menghitung proyeksi vektor u pada vektor v
def project_vector(u, v):
    v_norm_sq = dot_product(v, v)
    if v_norm_sq == 0:
        raise ValueError("Vektor basis (v) tidak boleh vektor nol.")
    return (dot_product(u, v) / v_norm_sq) * v

# Menghitung cross product dari dua vektor 3D
def cross_product(u, v):
    u_flat, v_flat = u.flatten(), v.flatten()
    if len(u_flat) != 3 or len(v_flat) != 3:
        raise ValueError("Cross product hanya terdefinisi untuk vektor 3D.")
    return np.cross(u_flat, v_flat)

# BAGIAN 6: MENYELESAIKAN SPL (Sistem Persamaan Linear)
# (Fungsi solve_spl dan solve_cramer tidak berubah)
def solve_spl(A, b):
    if A.shape[0] != A.shape[1]: 
        raise ValueError("Matriks A harus persegi.")
    if A.shape[0] != len(b.flatten()): 
        raise ValueError("Dimensi matriks A dan vektor b tidak sesuai.")
    try: return np.linalg.solve(A, b)
    except np.linalg.LinAlgError: 
        raise np.linalg.LinAlgError("Matriks A singular (determinan = 0), tidak ada solusi unik.")
    

def solve_cramer(A, b):
    """
    Menyelesaikan SPL Ax=b menggunakan Aturan Cramer
    dan mengembalikan solusi beserta langkah-langkahnya.
    """
    n = A.shape[0]
    if A.shape[0] != n or A.shape[1] != n: 
        raise ValueError("Aturan Cramer hanya berlaku untuk matriks persegi.")
    
    b_flat = b.flatten() # Pastikan b adalah vektor 1D
    if len(b_flat) != n: 
        raise ValueError("Dimensi matriks A dan vektor b tidak sesuai.")

    # Gunakan fungsi format_matrix yang sudah ada di file ini
    langkah = [f"Matriks A:\n{format_matrix(A)}\n\nVektor b:\n{format_matrix(b_flat.reshape(-1,1))}\n" + "="*40]
    
    # Hitung determinan utama
    det_A = np.linalg.det(A)
    langkah.append(f"Langkah 1: Hitung Determinan Matriks A (Det(A)).")
    langkah.append(f"Det(A) = {det_A:.4f}\n" + "="*40)
    
    # Cek jika determinan 0
    if np.isclose(det_A, 0):
        langkah.append("Det(A) adalah 0. Sistem tidak memiliki solusi unik. Aturan Cramer tidak dapat dilanjutkan.")
        # Kita bisa cek lebih lanjut apakah inkonsisten atau tak hingga solusi, tapi untuk Cramer,
        # cukup untuk mengatakan tidak ada solusi unik.
        raise ValueError("Determinan matriks A adalah nol. Sistem tidak memiliki solusi unik (Aturan Cramer gagal).")
        
    x = np.zeros(n)
    det_Ais = [] # List untuk menyimpan nilai determinan A_i
    
    # Iterasi untuk setiap kolom/variabel
    for j in range(n):
        Ai = A.copy()
        Ai[:, j] = b_flat # Ganti kolom j dengan vektor b
        
        det_Ai = np.linalg.det(Ai)
        det_Ais.append(det_Ai) # Simpan nilainya
        
        langkah.append(f"Langkah {j+2}: Hitung Determinan Matriks A{j+1} (kolom {j+1} diganti b).")
        langkah.append(f"Matriks A{j+1}:\n{format_matrix(Ai)}")
        langkah.append(f"Det(A{j+1}) = {det_Ai:.4f}\n" + "="*40)
        
        # Hitung solusi untuk x_j
        x[j] = det_Ai / det_A
    
    # Tambahkan ringkasan perhitungan akhir
    langkah.append(f"Langkah {n+2}: Hitung solusi akhir x_i = Det(A_i) / Det(A).")
    for j in range(n):
        langkah.append(f"x_{j+1} = Det(A{j+1}) / Det(A) = {det_Ais[j]:.4f} / {det_A:.4f} = {x[j]:.4f}")
    
    return x, langkah

# --- FUNGSI BARU: OPERASI VEKTOR LAINNYA ---

def scalar_multiply(vektor, skalar):
    """Mengalikan vektor dengan skalar."""
    # Pastikan input adalah numpy array dan skalar adalah angka
    if not isinstance(vektor, np.ndarray):
        raise TypeError("Input 'vektor' harus berupa numpy array.")
    if not isinstance(skalar, (int, float, np.number)):
        raise TypeError("Input 'skalar' harus berupa angka.")
    return skalar * vektor

def unit_vector(vektor):
    """Menghitung vektor satuan dari vektor yang diberikan."""
    if not isinstance(vektor, np.ndarray):
        raise TypeError("Input 'vektor' harus berupa numpy array.")
    norm = vector_norm(vektor)
    if np.isclose(norm, 0):
        # Vektor nol tidak punya arah, jadi tidak punya vektor satuan.
        raise ValueError("Tidak dapat membuat vektor satuan dari vektor nol.")
    return vektor / norm

# --- FUNGSI BARU: ELIMINASI GAUSS-JORDAN DENGAN LANGKAH ---

def format_matrix(M, precision=4):
    """Format matriks untuk tampilan yang lebih rapi."""
    return np.array2string(M, precision=precision, suppress_small=True, separator=', ')

def solve_gauss_jordan_steps(A, b, tol=1e-10):
    """
    Menyelesaikan SPL Ax = b menggunakan Eliminasi Gauss-Jordan.
    Mengembalikan solusi (string) dan langkah-langkah (list).
    Dapat menangani solusi unik, tak hingga (parametrik), dan tidak konsisten.
    """
    
    # Validasi input
    if not isinstance(A, np.ndarray) or not isinstance(b, np.ndarray):
        A = np.array(A, dtype=float)
        b = np.array(b, dtype=float)

    if b.ndim == 1:
        b = b.reshape(-1, 1)

    if A.shape[0] != b.shape[0]:
        raise ValueError(f"Jumlah baris A ({A.shape[0]}) tidak sama dengan jumlah elemen b ({b.shape[0]})")
    
    baris, kolom = A.shape
    langkah = [f"Memulai Eliminasi Gauss-Jordan pada matriks augmented:"]
    
    # Buat matriks augmented [A|b]
    M = np.hstack([A, b])
    langkah.append(format_matrix(M) + "\n" + "="*40)

    # --- FASE 1: Eliminasi Maju (Forward Elimination) ---
    pivot_row = 0
    for j in range(kolom): # Iterasi per kolom A
        if pivot_row >= baris:
            break # Selesai memproses baris

        # Cari pivot (elemen non-nol) di kolom j, mulai dari baris pivot_row
        i = pivot_row
        while i < baris and abs(M[i, j]) < tol:
            i += 1
            
        if i == baris:
            # Tidak ada pivot di kolom ini, lanjut ke kolom berikutnya
            langkah.append(f"Kolom {j+1}: Tidak ada pivot, lanjut.")
            continue
            
        # Tukar baris i dengan pivot_row agar pivot ada di posisi [pivot_row, j]
        if i != pivot_row:
            M[[i, pivot_row]] = M[[pivot_row, i]]
            langkah.append(f"Tukar B{i+1} <-> B{pivot_row+1}:\\n{format_matrix(M)}\n" + "="*40)

        # Normalisasi baris pivot (jadikan pivot = 1)
        pivot_val = M[pivot_row, j]
        if abs(pivot_val - 1) > tol:
            M[pivot_row] = M[pivot_row] / pivot_val
            langkah.append(f"Normalisasi B{pivot_row+1} (B{pivot_row+1} = B{pivot_row+1} / {pivot_val:.4f}):\\n{format_matrix(M)}\n" + "="*40)

        # Eliminasi elemen lain di kolom j
        for i_elim in range(baris):
            if i_elim == pivot_row:
                continue # Lewati baris pivot sendiri
                
            faktor = M[i_elim, j]
            if abs(faktor) > tol:
                M[i_elim] = M[i_elim] - faktor * M[pivot_row]
                langkah.append(f"Eliminasi B{i_elim+1} (B{i_elim+1} = B{i_elim+1} - ({faktor:.4f})*B{pivot_row+1}):\\n{format_matrix(M)}\n" + "="*40)
        
        pivot_row += 1

    # --- FASE 2: Analisis Solusi (Setelah RREF) ---
    langkah.append(f"Bentuk Eselon Baris Tereduksi (RREF) tercapai.\\n" + "="*40)

    # Cek Inkonsistensi (Baris [0 0 ... 0 | b] di mana b != 0)
    for i in range(baris):
        row_A = M[i, :-1]
        val_b = M[i, -1]
        if np.all(np.abs(row_A) < tol) and abs(val_b) > tol:
            langkah.append(f"Sistem Inkonsisten: Ditemukan baris [0 0 ... | {val_b:.4f}] pada B{i+1}.")
            raise ValueError(f"Sistem tidak konsisten (tidak ada solusi). Ditemukan baris [0 ... 0 | {val_b:.4f}]")

    # Identifikasi Variabel Pivot dan Variabel Bebas
    pivot_cols = []
    free_cols = []
    
    pivot_row = 0
    for j in range(kolom): # Iterasi per kolom variabel
        if pivot_row < baris and abs(M[pivot_row, j] - 1) < tol:
            # Cek apakah ini benar-benar pivot (satu-satunya '1' di kolomnya)
            is_pivot = True
            for i_cek in range(baris):
                if i_cek != pivot_row and abs(M[i_cek, j]) > tol:
                    is_pivot = False
                    break
            
            if is_pivot:
                pivot_cols.append((pivot_row, j)) # Simpan (baris, kolom) dari pivot
                pivot_row += 1
            else:
                free_cols.append(j) # Bukan pivot sejati (mungkin dari baris nol)
        else:
            free_cols.append(j) # Tidak ada pivot di [pivot_row, j]

    langkah.append(f"Analisis RREF:")
    langkah.append(f"  - Variabel Utama (Pivot): {[f'x{j+1}' for _, j in pivot_cols]}")
    langkah.append(f"  - Variabel Bebas: {[f'x{j+1}' for j in free_cols]}")
    
    # --- FASE 3: Susun Solusi ---

    # Kasus 1: Solusi Unik
    if not free_cols:
        solusi_vektor = M[:kolom, -1] # Ambil solusi dari kolom terakhir
        langkah.append(f"Sistem memiliki solusi unik.")
        solusi_str_list = [f"x{i+1} = {solus:.4f}" for i, solus in enumerate(solusi_vektor)]
        solusi_final = "\n".join(solusi_str_list)
        langkah.append(f"Solusi:\n{solusi_final}")
        return solusi_final, "\n".join(langkah)

    # Kasus 2: Solusi Tak Hingga (Parametrik)
    else:
        langkah.append("Sistem memiliki tak hingga solusi. Menyusun solusi parametrik...")
        
        # Nama parameter: s, t, r, p, q, ...
        parameters = ['s', 't', 'r', 'p', 'q', 'v', 'w', 'z'] 
        param_map = {col_idx: parameters[i] for i, col_idx in enumerate(free_cols)}
        
        solusi_expressions = {} # Menyimpan ekspresi string untuk setiap x_i

        # 1. Variabel bebas menjadi parameternya
        for col_idx in free_cols:
            solusi_expressions[col_idx] = param_map[col_idx]
            
        # 2. Variabel pivot diekspresikan dalam parameter
        for row_idx, col_idx in pivot_cols:
            row = M[row_idx]
            b_val = row[-1]
            
            expression_parts = []
            
            # Tambahkan konstanta (dari kolom b)
            if abs(b_val) > tol:
                expression_parts.append(f"{b_val:.4f}")
                
            # Tambahkan bagian variabel bebas (pindahkan ke sisi kanan)
            for free_col_idx in free_cols:
                koef = row[free_col_idx]
                if abs(koef) > tol:
                    # Pindahkan ke sisi kanan, jadi tanda berubah
                    sign = "-" if koef > 0 else "+"
                    abs_koef = abs(koef)
                    
                    if abs(abs_koef - 1) < tol:
                        # Jangan tulis "1.0000s", cukup "s"
                        expression_parts.append(f" {sign} {param_map[free_col_idx]}")
                    else:
                        expression_parts.append(f" {sign} {abs_koef:.4f}{param_map[free_col_idx]}")
            
            if not expression_parts:
                solusi_expressions[col_idx] = "0"
            else:
                # --- BLOK YANG DIPERBAIKI ---
                # Sebelumnya saya salah ketik 'solus_str' di sini
                
                solusi_str = " ".join(expression_parts).strip()
                
                # Rapikan tanda di awal (misal " - s" menjadi "- s")
                if solusi_str.startswith("+ ") or solusi_str.startswith("- "):
                    solusi_str = solusi_str[0] + solusi_str[2:]
                    
                solusi_expressions[col_idx] = solusi_str
        
        # Format output string
        solusi_final = "Solusi Parametrik:\n"
        for i in range(kolom): # Urutkan dari x1, x2, ...
            solusi_final += f"x{i+1} = {solusi_expressions.get(i, '0')}\n" # Gunakan .get() untuk keamanan
        
        langkah.append(solusi_final)
        return solusi_final.strip(), "\n".join(langkah)