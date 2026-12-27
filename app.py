import streamlit as st
import pandas as pd
import time
import matplotlib.pyplot as plt
import math

# --- KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="Analisis Kompleksitas Penjadwalan Ujian (O(n!))",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- PALET WARNA 60-30-10 ---
BG_COLOR = "#F8FAFC"       # 60% Off-White (Background)
NAVY_COLOR = "#1E293B"     # 30% Slate Navy (Sidebar, Teks Judul, Card Gelap)
BLUE_ACCENT = "#2563EB"    # 10% Electric Blue (Tombol Utama & Data Iteratif)
TEAL_ACCENT = "#0D9488"    # Aksen Pendukung (Data Rekursif & Highlight)

# --- CUSTOM CSS UNTUK UI/UX NYAMAN & PROFESIONAL ---
st.markdown(f"""
    <style>
    /* 1. Background Utama (60% Off-White) */
    .stApp {{
        background-color: {BG_COLOR};
        color: {NAVY_COLOR};
    }}
    
    /* 2. Sidebar (30% Slate Navy) */
    [data-testid="stSidebar"] {{
        background-color: {NAVY_COLOR};
    }}
    [data-testid="stSidebar"] * {{
        color: #F1F5F9 !important;
    }}
    [data-testid="stSidebar"] hr {{
        border-color: #334155 !important;
    }}

    /* 3. Hero Banner Header */
    .hero-card {{
        background: linear-gradient(135deg, {NAVY_COLOR} 0%, #0F172A 100%);
        padding: 1.8rem 2rem;
        border-radius: 14px;
        margin-bottom: 1.5rem;
        border-left: 6px solid {BLUE_ACCENT};
        box-shadow: 0 4px 12px rgba(30, 41, 59, 0.08);
    }}
    .hero-title {{
        font-size: 1.9rem;
        font-weight: 700;
        color: #FFFFFF;
        margin: 0 0 0.4rem 0;
    }}
    .hero-subtitle {{
        font-size: 0.98rem;
        color: #CBD5E1;
        margin: 0;
        line-height: 1.5;
    }}
    .badge-blue {{
        background-color: {BLUE_ACCENT};
        color: white;
        padding: 2px 10px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 6px;
    }}
    .badge-teal {{
        background-color: {TEAL_ACCENT};
        color: white;
        padding: 2px 10px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
    }}

    /* 4. Kartu Metrik (KPI Cards) */
    [data-testid="stMetric"] {{
        background-color: #FFFFFF;
        padding: 1rem 1.2rem;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        border-top: 4px solid {BLUE_ACCENT};
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }}
    [data-testid="stMetricLabel"] {{
        color: #475569 !important;
        font-weight: 600;
    }}
    [data-testid="stMetricValue"] {{
        color: {NAVY_COLOR} !important;
        font-weight: 700;
    }}

    /* 5. Tombol Utama (10% Electric Blue) */
    .stButton > button[kind="primary"] {{
        background-color: {BLUE_ACCENT};
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        padding: 0.65rem 1.5rem;
        font-weight: 600;
        letter-spacing: 0.2px;
        transition: all 0.2s ease;
        box-shadow: 0 3px 10px rgba(37, 99, 235, 0.25);
    }}
    .stButton > button[kind="primary"]:hover {{
        background-color: #1D4ED8;
        transform: translateY(-1px);
    }}

    /* 6. Tab Navigasi */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        background-color: #E2E8F0;
        padding: 6px;
        border-radius: 12px;
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 8px;
        padding: 8px 18px;
        color: {NAVY_COLOR};
        font-weight: 600;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: #FFFFFF !important;
        color: {BLUE_ACCENT} !important;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08);
    }}

    /* 7. Judul Section */
        .section-title {{
            color: {NAVY_COLOR};
            font-size: 1.25rem;
            font-weight: 700;
            margin-top: 1rem;
            margin-bottom: 0.6rem;
            padding-bottom: 0.3rem;
            border-bottom: 2px solid #E2E8F0;
        }}
        /* 8. Perbaikan Warna Tab yang Tidak Aktif (Biar Tidak Nyaru) */
            .stTabs [data-baseweb="tab"] {{
                color: #334155 !important;
                opacity: 1 !important;
            }}
            .stTabs [data-baseweb="tab"]:hover {{
                color: #2563EB !important;
            }}
        
            /* 9. Perbaikan Warna Teks & Header Tabel (st.table) */
            .stTable, .stTable table, table {{
                background-color: #FFFFFF !important;
                color: #1E293B !important;
                border-radius: 10px;
                overflow: hidden;
            }}
            .stTable thead th, table thead th {{
                background-color: #1E293B !important;
                color: #FFFFFF !important;
                font-weight: 700 !important;
                padding: 10px 14px !important;
                border-bottom: 2px solid #2563EB !important;
            }}
            .stTable tbody td, .stTable tbody th, table tbody td, table tbody th {{
                color: #1E293B !important;
                background-color: #FFFFFF !important;
                padding: 10px 14px !important;
                border-color: #E2E8F0 !important;
            }}
            .stTable tbody tr:nth-child(even) td, table tbody tr:nth-child(even) td {{
                background-color: #F8FAFC !important;
            }}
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

# --- HERO HEADER ---
st.markdown(f"""
    <div class="hero-card">
        <div style="margin-bottom: 0.6rem;">
            <span class="badge-blue">O(n!) Faktorial</span>
            <span class="badge-teal">Iteratif vs Rekursif</span>
        </div>
        <p class="hero-title">📅 Dashboard Analisis Kompleksitas Penjadwalan Ujian</p>
        <p class="hero-subtitle">
            Perbandingan performa <b>Heap's Algorithm (Iteratif)</b> dan <b>Backtracking (Rekursif)</b> 
            dalam membangkitkan permutasi jadwal ujian berdasarkan dataset <i>Students Performance in Exams</i>.
        </p>
    </div>
""", unsafe_allow_html=True)

# --- SIDEBAR (30% SLATE NAVY) ---
st.sidebar.markdown("### ⚙️ Konfigurasi Pengujian")
st.sidebar.markdown("---")

algo_choice = st.sidebar.radio(
    "Pilih Metode Algoritma:",
    ("Keduanya (Bandingkan)", "Iteratif", "Rekursif")
)

max_n = st.sidebar.slider(
    "Tentukan Input Size Maksimal (n):",
    min_value=1,
    max_value=9,
    value=7,
    help="Jumlah mata kuliah yang akan disusun permutasi jadwalnya. n=9 menghasilkan 362.880 jadwal!"
)

st.sidebar.markdown(
    f"""
    <div style="background-color:#0F172A; padding:12px; border-radius:10px; border-left:4px solid {TEAL_ACCENT}; margin-top:10px;">
        <div style="font-size:0.8rem; color:#94A3B8;">Total Permutasi (n={max_n})</div>
        <div style="font-size:1.35rem; font-weight:700; color:#FFFFFF;">{math.factorial(max_n):,}</div>
        <div style="font-size:0.75rem; color:#CBD5E1;">kemungkinan urutan jadwal</div>
    </div>
    """,
    unsafe_allow_html=True
)

if max_n >= 9:
    st.sidebar.warning("⚠️ Nilai n ≥ 9 membutuhkan waktu komputasi dan memori yang lebih besar.")

st.sidebar.markdown("---")
st.sidebar.caption("Tugas Besar Analisis Kompleksitas Algoritma\nSemester Ganjil 2026/2027")

# Daftar mata kuliah / sesi ujian
base_courses = [
    "Matematika", "Membaca", "Menulis", "Fisika",
    "Kimia", "Biologi", "Sejarah", "Ekonomi", "Sosiologi"
]

# Helper styling matplotlib biar serasi dengan palet warna
def style_plot(ax, title, xlabel, ylabel):
    ax.set_facecolor("#FFFFFF")
    ax.set_title(title, color=NAVY_COLOR, fontsize=11, fontweight="bold", pad=12)
    ax.set_xlabel(xlabel, color="#334155", fontsize=9.5, fontweight="bold")
    ax.set_ylabel(ylabel, color="#334155", fontsize=9.5, fontweight="bold")
    ax.tick_params(colors="#475569", labelsize=8.5)
    ax.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color("#CBD5E1")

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
        st.markdown('<div class="section-title">📌 Ringkasan Hasil (Pada n Maksimal)</div>', unsafe_allow_html=True)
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

        # Kesimpulan cepat pemenang dengan warna aksen yang selaras
        if algo_choice == "Keduanya (Bandingkan)":
            t_it = last_row["Iteratif (detik)"]
            t_re = last_row["Rekursif (detik)"]
            if t_it < t_re:
                diff = ((t_re - t_it) / t_re) * 100
                winner_color = BLUE_ACCENT
                winner_text = f"Algoritma <b>Iteratif (Heap's)</b> lebih cepat <b>{diff:.1f}%</b> dibandingkan Rekursif (Backtracking) pada n = {max_n}."
            else:
                diff = ((t_it - t_re) / t_it) * 100
                winner_color = TEAL_ACCENT
                winner_text = f"Algoritma <b>Rekursif (Backtracking)</b> lebih cepat <b>{diff:.1f}%</b> dibandingkan Iteratif (Heap's) pada n = {max_n}."

            st.markdown(
                f"""
                <div style="background-color:#FFFFFF; padding:12px 16px; border-radius:10px; border-left:5px solid {winner_color}; border:1px solid #E2E8F0; border-left-width:5px; margin-top:12px; color:{NAVY_COLOR};">
                    🏆 <b>Hasil Perbandingan:</b> {winner_text}
                </div>
                """,
                unsafe_allow_html=True
            )

        # --- TABEL & PREVIEW ---
        st.markdown('<div class="section-title">📋 Data Pengujian & Contoh Jadwal</div>', unsafe_allow_html=True)
        col_table, col_preview = st.columns([1.2, 1])

        with col_table:
            st.caption("Tabel Perbandingan Running Time")
            st.dataframe(df_results, use_container_width=True, hide_index=True)

            csv_data = df_results.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Download Tabel Hasil (.csv)",
                data=csv_data,
                file_name=f"hasil_pengujian_n{max_n}.csv",
                mime="text/csv"
            )

        with col_preview:
            st.caption(f"Contoh 10 Jadwal Teratas (n={max_n})")
            preview_df = pd.DataFrame({
                "No": range(1, len(sample_schedules) + 1),
                "Urutan Sesi Ujian": [" → ".join(s) for s in sample_schedules]
            })
            st.dataframe(preview_df, use_container_width=True, hide_index=True)

        # --- DUA GRAFIK VISUALISASI ---
        st.markdown('<div class="section-title">📈 Visualisasi Grafik Running Time</div>', unsafe_allow_html=True)
        g_col1, g_col2 = st.columns(2)

        with g_col1:
            fig1, ax1 = plt.subplots(figsize=(6, 4))
            fig1.patch.set_facecolor("#FFFFFF")
            if "Iteratif (detik)" in df_results.columns:
                ax1.plot(df_results["Ukuran Input (n)"], df_results["Iteratif (detik)"],
                         marker="o", linewidth=2.5, markersize=6, color=BLUE_ACCENT, label="Iteratif (Heap's)")
            if "Rekursif (detik)" in df_results.columns:
                ax1.plot(df_results["Ukuran Input (n)"], df_results["Rekursif (detik)"],
                         marker="s", linewidth=2.5, markersize=6, linestyle="--", color=TEAL_ACCENT, label="Rekursif (Backtracking)")
            style_plot(ax1, "Skala Linear — Pertumbuhan Faktorial O(n!)", "Ukuran Input (n)", "Running Time (detik)")
            ax1.legend(frameon=True, facecolor="#F8FAFC", edgecolor="#E2E8F0")
            plt.tight_layout()
            st.pyplot(fig1)

        with g_col2:
            fig2, ax2 = plt.subplots(figsize=(6, 4))
            fig2.patch.set_facecolor("#FFFFFF")
            if "Iteratif (detik)" in df_results.columns:
                ax2.plot(df_results["Ukuran Input (n)"], df_results["Iteratif (detik)"],
                         marker="o", linewidth=2.5, markersize=6, color=BLUE_ACCENT, label="Iteratif (Heap's)")
            if "Rekursif (detik)" in df_results.columns:
                ax2.plot(df_results["Ukuran Input (n)"], df_results["Rekursif (detik)"],
                         marker="s", linewidth=2.5, markersize=6, linestyle="--", color=TEAL_ACCENT, label="Rekursif (Backtracking)")
            ax2.set_yscale("log")
            style_plot(ax2, "Skala Logaritmik — Detail pada n Kecil", "Ukuran Input (n)", "Running Time - Log (detik)")
            ax2.legend(frameon=True, facecolor="#F8FAFC", edgecolor="#E2E8F0")
            plt.tight_layout()
            st.pyplot(fig2)

    else:
        st.markdown(
            f"""
            <div style="background-color:#FFFFFF; padding:2rem; border-radius:12px; text-align:center; border:1px dashed #CBD5E1; margin-top:1rem;">
                <p style="font-size:1.1rem; color:{NAVY_COLOR}; font-weight:600; margin-bottom:0.4rem;">
                    Siap Melakukan Pengujian
                </p>
                <p style="color:#64748B; margin:0;">
                    Pilih metode algoritma dan geser slider <b>Input Size (n)</b> di panel sebelah kiri, 
                    lalu klik tombol <b>Jalankan Pengujian Sekarang</b>.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

with tab2:
    st.markdown('<div class="section-title">📊 Eksplorasi Dataset: Students Performance in Exams</div>', unsafe_allow_html=True)
    if data_loaded:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Data Siswa", f"{len(df):,}")
        c2.metric("Rata-rata Math", f"{df['math score'].mean():.2f}")
        c3.metric("Rata-rata Reading", f"{df['reading score'].mean():.2f}")
        c4.metric("Rata-rata Writing", f"{df['writing score'].mean():.2f}")

        col_ds1, col_ds2 = st.columns([1.3, 1])
        with col_ds1:
            st.caption("50 Baris Pertama Dataset")
            st.dataframe(df.head(50), use_container_width=True, height=340)

        with col_ds2:
            st.caption("Distribusi Rata-Rata Skor Ujian")
            fig_d, ax_d = plt.subplots(figsize=(5.5, 3.8))
            fig_d.patch.set_facecolor("#FFFFFF")
            means = [df['math score'].mean(), df['reading score'].mean(), df['writing score'].mean()]
            labels = ['Math Score', 'Reading Score', 'Writing Score']
            bars = ax_d.bar(labels, means, color=[NAVY_COLOR, BLUE_ACCENT, TEAL_ACCENT], width=0.55)
            ax_d.set_ylim(0, 100)
            style_plot(ax_d, "Rata-Rata Nilai per Mata Ujian", "Mata Ujian", "Skor Rata-Rata")
            for bar in bars:
                yval = bar.get_height()
                ax_d.text(bar.get_x() + bar.get_width()/2, yval + 2, f"{yval:.2f}",
                          ha='center', fontweight='bold', color=NAVY_COLOR, fontsize=9)
            plt.tight_layout()
            st.pyplot(fig_d)
    else:
        st.error("File `StudentsPerformance.csv` tidak ditemukan di folder proyek.")

with tab3:
    st.markdown('<div class="section-title">📘 Perbandingan Kompleksitas Algoritma</div>', unsafe_allow_html=True)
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