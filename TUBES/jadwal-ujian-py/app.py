import streamlit as st
import pandas as pd
import time
import matplotlib.pyplot as plt
import math

# --- KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="Analisis Kompleksitas Penjadwalan Ujian (O(n!))",
    page_icon="📅",
    layout="wide"
)

# Custom CSS biar tampilan kartu metrik & header makin rapi
st.markdown("""
    <style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0;
    }
    .sub-title {
        font-size: 1rem;
        color: #4B5563;
        margin-bottom: 1.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# --- LOAD DATASET ---
@st.cache_data
def load_data():
    return pd.read_csv("StudentsPerformance.csv")

try:
    df = load_data()
    data_loaded = True
except FileNotFoundError:
    df = None
    data_loaded = False

# --- ALGORITMA ---
# 1. Algoritma Rekursif (Backtracking)
def permute_recursive(arr):
    results = []
    def backtrack(start):
        if start == len(arr):
            results.append(arr[:])
            return
        for i in range(start, len(arr)):
            arr[start], arr[i] = arr[i], arr[start]
            backtrack(start + 1)
            arr[start], arr[i] = arr[i], arr[start]
    backtrack(0)
    return results

# 2. Algoritma Iteratif (Heap's Algorithm Iteratif)
def permute_iterative(arr):
    a = arr[:]
    n = len(a)
    c = [0] * n
    results = [a[:]]
    i = 0
    while i < n:
        if c[i] < i:
            if i % 2 == 0:
                a[0], a[i] = a[i], a[0]
            else:
                a[c[i]], a[i] = a[i], a[c[i]]
            results.append(a[:])
            c[i] += 1
            i = 0
        else:
            c[i] = 0
            i += 1
    return results

# --- HEADER ---
st.markdown('<p class="main-title">📅 Analisis Kompleksitas Algoritma: Penjadwalan Ujian</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Perbandingan Efisiensi Waktu Algoritma <b>Iteratif (Heap\'s Algorithm)</b> vs <b>Rekursif (Backtracking)</b> dengan Kompleksitas <b>O(n!)</b> pada dataset <i>Students Performance in Exams</i></p>', unsafe_allow_html=True)

# --- SIDEBAR (KONTROL PENGGUNA) ---
st.sidebar.header("⚙️ Konfigurasi Pengujian")
algo_choice = st.sidebar.radio(
    "Pilih Metode Algoritma:",
    ("Keduanya (Bandingkan)", "Iteratif", "Rekursif")
)

max_n = st.sidebar.slider(
    "Tentukan Input Size Maksimal (n):",
    min_value=1,
    max_value=9,
    value=7,
    help="Jumlah mata kuliah yang akan disusun permutasi jadwalnya. Hati-hati, n=9 menghasilkan 362.880 jadwal!"
)

st.sidebar.info(f"🔢 Untuk **n = {max_n}**, akan dihasilkan **{math.factorial(max_n):,}** kemungkinan urutan jadwal.")

if max_n >= 9:
    st.sidebar.warning("⚠️ Nilai n ≥ 9 membutuhkan waktu komputasi dan memori yang cukup besar.")

st.sidebar.markdown("---")
st.sidebar.caption("Tugas Besar Analisis Kompleksitas Algoritma\nSemester Ganjil 2026/2027")

# Daftar mata kuliah / sesi ujian
base_courses = [
    "Matematika", "Membaca", "Menulis", "Fisika",
    "Kimia", "Biologi", "Sejarah", "Ekonomi", "Sosiologi"
]

# --- TAB NAVIGASI UTAMA ---
tab1, tab2, tab3 = st.tabs(["🚀 Pengujian & Grafik", "📊 Dataset Kaggle", "📘 Ringkasan Teori"])

with tab1:
    run_btn = st.button("▶️ Jalankan Pengujian Sekarang", type="primary", use_container_width=True)

    if run_btn:
        records = []
        sample_schedules = []

        with st.spinner("Sedang menghitung permutasi dan mengukur running time..."):
            for n in range(1, max_n + 1):
                items = base_courses[:n]
                row = {
                    "Ukuran Input (n)": n,
                    "Jumlah Jadwal (n!)": math.factorial(n)
                }

                if algo_choice in ("Iteratif", "Keduanya (Bandingkan)"):
                    t0 = time.perf_counter()
                    res_iter = permute_iterative(items)
                    t1 = time.perf_counter()
                    row["Iteratif (detik)"] = t1 - t0
                    if n == max_n:
                        sample_schedules = res_iter[:10]

                if algo_choice in ("Rekursif", "Keduanya (Bandingkan)"):
                    t0 = time.perf_counter()
                    res_rec = permute_recursive(items)
                    t1 = time.perf_counter()
                    row["Rekursif (detik)"] = t1 - t0
                    if n == max_n and not sample_schedules:
                        sample_schedules = res_rec[:10]

                records.append(row)

        df_results = pd.DataFrame(records)

        # --- KARTU METRIK RINGKASAN ---
        st.subheader("📌 Ringkasan Hasil (Pada n Maksimal)")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Input Size (n)", f"{max_n} Matkul")
        col2.metric("Total Permutasi (n!)", f"{math.factorial(max_n):,}")

        last_row = df_results.iloc[-1]
        if "Iteratif (detik)" in df_results.columns:
            col3.metric("Waktu Iteratif", f"{last_row['Iteratif (detik)']:.6f} dtk")
        else:
            col3.metric("Waktu Iteratif", "-")

        if "Rekursif (detik)" in df_results.columns:
            col4.metric("Waktu Rekursif", f"{last_row['Rekursif (detik)']:.6f} dtk")
        else:
            col4.metric("Waktu Rekursif", "-")

        # Kesimpulan cepat pemenang
        if algo_choice == "Keduanya (Bandingkan)":
            t_it = last_row["Iteratif (detik)"]
            t_re = last_row["Rekursif (detik)"]
            if t_it < t_re:
                diff = ((t_re - t_it) / t_re) * 100
                st.success(f"🏆 Pada n={max_n}, algoritma **Iteratif (Heap's)** lebih cepat **{diff:.1f}%** dibandingkan Rekursif (Backtracking).")
            else:
                diff = ((t_it - t_re) / t_it) * 100
                st.success(f"🏆 Pada n={max_n}, algoritma **Rekursif (Backtracking)** lebih cepat **{diff:.1f}%** dibandingkan Iteratif (Heap's).")

        st.markdown("---")

        # --- TABEL & GRAFIK ---
        col_table, col_preview = st.columns([1.2, 1])

        with col_table:
            st.subheader("📋 Tabel Perbandingan Running Time")
            st.dataframe(df_results, use_container_width=True, hide_index=True)

            # Tombol download CSV untuk laporan
            csv_data = df_results.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Download Tabel Hasil (.csv)",
                data=csv_data,
                file_name=f"hasil_pengujian_n{max_n}.csv",
                mime="text/csv"
            )

        with col_preview:
            st.subheader(f"🗓️ Contoh 10 Jadwal Teratas (n={max_n})")
            preview_df = pd.DataFrame({
                "No": range(1, len(sample_schedules) + 1),
                "Urutan Sesi Ujian": [" → ".join(s) for s in sample_schedules]
            })
            st.dataframe(preview_df, use_container_width=True, hide_index=True)

        # --- DUA GRAFIK VISUALISASI ---
        st.subheader("📈 Visualisasi Grafik Running Time")
        g_col1, g_col2 = st.columns(2)

        with g_col1:
            fig1, ax1 = plt.subplots(figsize=(6, 4))
            if "Iteratif (detik)" in df_results.columns:
                ax1.plot(df_results["Ukuran Input (n)"], df_results["Iteratif (detik)"], marker="o", linewidth=2, label="Iteratif (Heap's)")
            if "Rekursif (detik)" in df_results.columns:
                ax1.plot(df_results["Ukuran Input (n)"], df_results["Rekursif (detik)"], marker="s", linewidth=2, linestyle="--", label="Rekursif (Backtracking)")
            ax1.set_xlabel("Ukuran Input (n)")
            ax1.set_ylabel("Running Time (detik)")
            ax1.set_title("Skala Linear — Pertumbuhan Faktorial O(n!)")
            ax1.legend()
            ax1.grid(True, linestyle="--", alpha=0.5)
            st.pyplot(fig1)

        with g_col2:
            fig2, ax2 = plt.subplots(figsize=(6, 4))
            if "Iteratif (detik)" in df_results.columns:
                ax2.plot(df_results["Ukuran Input (n)"], df_results["Iteratif (detik)"], marker="o", linewidth=2, label="Iteratif (Heap's)")
            if "Rekursif (detik)" in df_results.columns:
                ax2.plot(df_results["Ukuran Input (n)"], df_results["Rekursif (detik)"], marker="s", linewidth=2, linestyle="--", label="Rekursif (Backtracking)")
            ax2.set_yscale("log")
            ax2.set_xlabel("Ukuran Input (n)")
            ax2.set_ylabel("Running Time - Skala Log (detik)")
            ax2.set_title("Skala Logaritmik — Perbandingan Detail di n Kecil")
            ax2.legend()
            ax2.grid(True, which="both", linestyle="--", alpha=0.5)
            st.pyplot(fig2)

    else:
        st.info("👈 Pilih metode algoritma dan geser slider **Input Size (n)** di panel sebelah kiri, lalu klik tombol **Jalankan Pengujian Sekarang**.")

with tab2:
    st.subheader("📊 Eksplorasi Dataset: Students Performance in Exams")
    if data_loaded:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Data Siswa", f"{len(df):,}")
        c2.metric("Rata-rata Math", f"{df['math score'].mean():.2f}")
        c3.metric("Rata-rata Reading", f"{df['reading score'].mean():.2f}")
        c4.metric("Rata-rata Writing", f"{df['writing score'].mean():.2f}")

        st.write("**50 Baris Pertama Dataset:**")
        st.dataframe(df.head(50), use_container_width=True)

        st.write("**Distribusi Rata-Rata Skor Ujian:**")
        fig_d, ax_d = plt.subplots(figsize=(7, 3.5))
        means = [df['math score'].mean(), df['reading score'].mean(), df['writing score'].mean()]
        labels = ['Math Score', 'Reading Score', 'Writing Score']
        bars = ax_d.bar(labels, means, color=['#2563EB', '#10B981', '#F59E0B'])
        ax_d.set_ylim(0, 100)
        ax_d.set_ylabel("Rata-rata Nilai")
        for bar in bars:
            yval = bar.get_height()
            ax_d.text(bar.get_x() + bar.get_width()/2, yval + 1.5, f"{yval:.2f}", ha='center', fontweight='bold')
        st.pyplot(fig_d)
    else:
        st.error("File `StudentsPerformance.csv` tidak ditemukan di folder proyek.")

with tab3:
    st.subheader("📘 Perbandingan Kompleksitas Algoritma")
    comp_df = pd.DataFrame({
        "Aspek": ["Pendekatan", "Kompleksitas Waktu", "Kompleksitas Ruang", "Kelebihan", "Kekurangan"],
        "Iteratif (Heap's Algorithm)": [
            "Perulangan while + array kontrol c[]",
            "O(n!)",
            "O(n) — tanpa call stack",
            "Tidak berisiko Stack Overflow, overhead fungsi rendah",
            "Alur indeks pertukaran lebih sulit dibaca"
        ],
        "Rekursif (Backtracking)": [
            "Pemanggilan fungsi diri sendiri + swap",
            "O(n!)",
            "O(n) — tumpukan call stack",
            "Kode lebih pendek, intuitif, dan mudah dipahami",
            "Ada overhead pemanggilan fungsi pada setiap level"
        ]
    })
    st.table(comp_df)