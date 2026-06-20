import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# ==========================================
# 1. KONFIGURASI HALAMAN
# ==========================================
st.set_page_config(
    page_title="Jakarta Waste Command Center",
    page_icon="♻️",
    layout="wide"
)

# ==========================================
# 2. FUNGSI LOAD DATA
# ==========================================
@st.cache_data
def load_data():
    # Mengecek apakah file ada di folder 'data_clean'
    folder_path = "data_clean"
    
    # Jika script dijalankan dari dalam folder data_clean (kasus tertentu), sesuaikan path
    if not os.path.exists(folder_path):
        if os.path.exists("penanganan_clean.csv"):
            folder_path = "." # File ada di folder yang sama
        else:
            st.error(f"Folder '{folder_path}' tidak ditemukan. Pastikan struktur folder benar.")
            return None, None, None, None

    try:
        # Load data CSV dari folder data_clean
        df_penanganan = pd.read_csv(f"{folder_path}/penanganan_clean.csv")
        df_pengelolaan = pd.read_csv(f"{folder_path}/pengelolaan_clean.csv")
        df_pengurangan = pd.read_csv(f"{folder_path}/pengurangan_clean.csv")
        df_sungai = pd.read_csv(f"{folder_path}/sungai_clean.csv")
        
        # --- CLEANING DATA (PENTING AGAR TIDAK DOUBLE VALUE) ---
        # Membersihkan spasi berlebih dan menyeragamkan kapitalisasi pada nama kecamatan
        df_sungai['kecamatan'] = df_sungai['kecamatan'].astype(str).str.strip().str.title()
        
        # Preprocessing Tambahan untuk Visualisasi Sungai
        # Konversi periode_data (Int YYYYMM) ke Datetime
        df_sungai['tanggal'] = pd.to_datetime(df_sungai['periode_data'], format='%Y%m', errors='coerce')
        df_sungai['bulan_tahun'] = df_sungai['tanggal'].dt.strftime('%Y-%m')
        
        return df_penanganan, df_pengelolaan, df_pengurangan, df_sungai
    
    except Exception as e:
        st.error(f"Terjadi kesalahan saat membaca data: {e}")
        return None, None, None, None

# Load Data
df_penanganan, df_pengelolaan, df_pengurangan, df_sungai = load_data()

# Jika data gagal diload, hentikan program
if df_penanganan is None:
    st.stop()

# ==========================================
# 3. SIDEBAR NAVIGASI
# ==========================================
st.sidebar.title("♻️ Navigasi")
st.sidebar.write("Dashboard Monitoring Sampah DKI Jakarta")

menu = st.sidebar.radio("Pilih Analisis:", [
    "1. Executive Summary (KPI Makro)",
    "2. Analisis Arus Sampah (Waste Flow)", 
    "3. Operasional Sungai (Micro-Level)",
    "4. Spotlight: Case Study Kramat Jati"  # <--- MENU BARU
])

st.sidebar.markdown("---")
st.sidebar.info("Dashboard ini menggunakan data SIPSN & Operasional DKI Jakarta hasil proses ETL.")

# ==========================================
# 4. HALAMAN 1: EXECUTIVE SUMMARY
# ==========================================
if menu == "1. Executive Summary (KPI Makro)":
    st.title("Executive Summary: Kinerja Pengelolaan Sampah")
    st.markdown("Analisis performa makro berdasarkan indikator SIPSN (Pengurangan & Penanganan).")
    
    # --- A. Scorecard Utama (Tahun Terakhir) ---
    last_year = df_pengelolaan['periode_data'].max()
    df_last = df_pengelolaan[df_pengelolaan['periode_data'] == last_year]
    
    avg_kelola = df_last['persentase_pengelolaan_sampah'].mean()
    avg_kurang = df_last['persentase_pengurangan_sampah'].mean()
    avg_tangan = df_last['persentase_penanganan_sampah'].mean()
    
    st.subheader(f"Capaian Rata-Rata DKI Jakarta ({last_year})")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Pengelolaan (Target: 100%)", f"{avg_kelola:.2f}%", delta_color="normal")
    col2.metric("Pengurangan (Target: 30%)", f"{avg_kurang:.2f}%", delta_color="normal")
    col3.metric("Penanganan (Target: 70%)", f"{avg_tangan:.2f}%", delta_color="normal")
    
    st.markdown("---")
    
    # --- B. Grafik Tren & Ranking ---
    col_kiri, col_kanan = st.columns(2)
    
    with col_kiri:
        st.subheader(f"Peringkat Ketaatan Wilayah ({last_year})")
        # Urutkan berdasarkan persentase pengelolaan
        df_rank = df_last.sort_values('persentase_pengelolaan_sampah', ascending=True)
        
        fig_rank = px.bar(df_rank, x='persentase_pengelolaan_sampah', y='wilayah', 
                          orientation='h', color='persentase_pengelolaan_sampah',
                          text_auto='.2f',
                          title=f"Peringkat Pengelolaan Sampah ({last_year})",
                          color_continuous_scale='Blugrn')
        fig_rank.update_layout(xaxis_title="Persentase (%)", yaxis_title=None)
        st.plotly_chart(fig_rank, use_container_width=True)
        
    with col_kanan:
        st.subheader("Tren Kinerja Tahunan")
        # Line chart perbandingan tahun
        fig_trend = px.line(df_pengelolaan, x='periode_data', y='persentase_pengelolaan_sampah',
                            color='wilayah', markers=True,
                            title="Evolusi % Pengelolaan Sampah per Tahun")
        fig_trend.update_xaxes(type='category', title="Tahun") 
        fig_trend.update_yaxes(title="Persentase (%)")
        st.plotly_chart(fig_trend, use_container_width=True)

    st.markdown("---")
    
    # --- C. REKOMENDASI KEBIJAKAN OTOMATIS ---
    st.subheader("Rekomendasi Kebijakan Pengangkutan")
    st.write("Sistem memberikan rekomendasi berbasis data historis untuk optimalisasi operasional.")

    rec_col1, rec_col2 = st.columns(2)

    with rec_col1:
        st.markdown("#### Prioritas Penambahan Armada (Darat)")
        # Logika: Cari wilayah dengan % Penanganan terendah
        low_handling = df_last.sort_values('persentase_penanganan_sampah').head(1)
        wilayah_low = low_handling['wilayah'].values[0]
        score_low = low_handling['persentase_penanganan_sampah'].values[0]
        
        st.error(f"**Wilayah Kritis: {wilayah_low}**")
        st.write(f"Tingkat penanganan sampah hanya **{score_low:.2f}%**. Masih ada sampah yang tidak terangkut ke TPA.")
        st.info(f"**Rekomendasi Kebijakan:** \n1. Tambah armada truk sampah (compactor) khusus untuk rute {wilayah_low}.\n2. Evaluasi jadwal pengangkutan; ubah menjadi malam hari untuk menghindari kemacetan.")

    with rec_col2:
        st.markdown("#### Prioritas Pembersihan Sungai (Air)")
        # Logika: Cari Kecamatan dengan volume sungai tertinggi di bulan terakhir
        # Filter bulan terakhir
        last_month_sungai = df_sungai['periode_data'].max()
        df_sungai_last = df_sungai[df_sungai['periode_data'] == last_month_sungai]
        top_kec_sungai = df_sungai_last.groupby('kecamatan')['volume_sampah'].sum().sort_values(ascending=False).head(3).index.tolist()
        
        st.warning(f"**Zona Merah: {', '.join(top_kec_sungai)}**")
        st.write("Volume sampah di badan air kecamatan ini konsisten tinggi.")
        st.info(f"**Rekomendasi Kebijakan:** \n1. Instalasi 'Trash Boom' (penahan sampah) di perbatasan sungai kecamatan {top_kec_sungai[0]}.\n2. Tingkatkan frekuensi patroli perahu pembersih menjadi 2x sehari.")

# ==========================================
# 5. HALAMAN 2: ANALISIS ARUS SAMPAH
# ==========================================
elif menu == "2. Analisis Arus Sampah (Waste Flow)":
    st.title("Analisis Arus Sampah: Dari Hulu ke Hilir")
    
    # Filter Tahun
    list_tahun = sorted(df_pengurangan['periode_data'].unique(), reverse=True)
    tahun_filter = st.selectbox("Pilih Tahun Data:", list_tahun)
    
    # Filter data berdasarkan tahun
    df_kurang_th = df_pengurangan[df_pengurangan['periode_data'] == tahun_filter]
    df_tangan_th = df_penanganan[df_penanganan['periode_data'] == tahun_filter]
    
    # --- A. Komposisi Pengurangan ---
    st.subheader("1. Komposisi Strategi Pengurangan Sampah di Sumber")
    st.write("Grafik ini menunjukkan metode mana yang paling efektif mengurangi sampah (Daur Ulang, Pembatasan, atau Pemanfaatan Kembali).")
    
    # Melt data agar bisa di-stack (mengubah kolom jadi baris)
    df_stack = df_kurang_th.melt(id_vars=['wilayah'], 
                                 value_vars=['pembatasan_sampah', 'pemanfaatan_kembali_sampah', 'pendauran_ulang_sampah'],
                                 var_name='Metode', value_name='Volume (Ton)')
    
    # Ganti nama label agar lebih cantik
    label_map = {
        'pembatasan_sampah': 'Pembatasan',
        'pemanfaatan_kembali_sampah': 'Pemanfaatan Kembali (Reuse)',
        'pendauran_ulang_sampah': 'Daur Ulang (Recycle)'
    }
    df_stack['Metode'] = df_stack['Metode'].map(label_map)
    
    fig_stack = px.bar(df_stack, x='wilayah', y='Volume (Ton)', color='Metode',
                       title=f"Komposisi Metode Pengurangan Sampah ({tahun_filter})",
                       color_discrete_sequence=px.colors.qualitative.Pastel)
    st.plotly_chart(fig_stack, use_container_width=True)
    
    with st.expander("Insight Penting"):
        st.info("""
        - **Daur Ulang** biasanya mendominasi angka pengurangan.
        - Jika **Pemanfaatan Kembali (Reuse)** angkanya rendah, ini menandakan minimnya praktik ekonomi sirkular di level rumah tangga.
        """)

    st.markdown("---")

    # --- B. Efisiensi Pengangkutan ---
    st.subheader("2. Kapasitas Penanganan vs Total Sampah")
    st.write("Grafik ini membandingkan jumlah sampah yang dihasilkan warga (Timbulan) dengan jumlah yang berhasil diangkut petugas. Titik di bawah garis putus-putus menandakan adanya sampah yang belum terangkut.")
    
    fig_scatter = px.scatter(df_tangan_th, x='timbulan_sampah', y='sampah_terangkut',
                             size='sampah_terangkut', color='wilayah',
                             hover_name='wilayah', text='wilayah',
                             title=f"Korelasi Timbulan vs Terangkut ({tahun_filter})")
    
    # Tambah garis diagonal (Target ideal x=y)
    max_val = max(df_tangan_th['timbulan_sampah'].max(), df_tangan_th['sampah_terangkut'].max())
    fig_scatter.add_shape(type="line", line=dict(dash="dash", color="gray"),
                          x0=0, y0=0, x1=max_val, y1=max_val)
    
    fig_scatter.update_layout(xaxis_title="Total Timbulan Sampah (Ton)", yaxis_title="Sampah Terangkut (Ton)")
    st.plotly_chart(fig_scatter, use_container_width=True)

# ==========================================
# 6. HALAMAN 3: OPERASIONAL SUNGAI
# ==========================================
elif menu == "3. Operasional Sungai (Micro-Level)":
    st.title("Deep Dive: Monitoring Sampah Sungai")
    st.markdown("Analisis granularitas tinggi (per Kecamatan & Bulan) untuk mendeteksi titik rawan.")
    
    # Filter Wilayah Multiselect
    all_wilayah = df_sungai['wilayah'].unique()
    pilih_wilayah = st.multiselect("Filter Wilayah:", all_wilayah, default=all_wilayah)
    
    # Filter DataFrame
    df_sungai_filt = df_sungai[df_sungai['wilayah'].isin(pilih_wilayah)]
    
    if df_sungai_filt.empty:
        st.warning("Silakan pilih minimal satu wilayah.")
    else:
        # --- A. Top Kecamatan Rawan ---
        st.subheader("Top 15 Kecamatan Paling Rawan")
        st.write("Kecamatan dengan akumulasi volume sampah sungai tertinggi.")
        
        # Agregasi total volume per kecamatan (GroupBy Kecamatan Only)
        kec_risk = df_sungai_filt.groupby(['kecamatan'])['volume_sampah'].sum().reset_index()
        kec_risk = kec_risk.sort_values('volume_sampah', ascending=False).head(15)
        
        fig_risk = px.bar(kec_risk, x='volume_sampah', y='kecamatan', 
                          orientation='h', 
                          title="Ranking Volume Sampah Sungai per Kecamatan",
                          color='volume_sampah',
                          color_continuous_scale='Reds',
                          text_auto='.0f')
        
        fig_risk.update_layout(yaxis={'categoryorder':'total ascending'}, xaxis_title="Total Volume (m3)")
        st.plotly_chart(fig_risk, use_container_width=True)
        
        st.markdown("---")
        
        # --- B. Tren Musiman ---
        st.subheader("Tren Musiman: Deteksi Banjir Sampah")
        st.write("Melihat fluktuasi volume sampah dari bulan ke bulan.")
        
        # Agregasi per bulan
        trend_sungai = df_sungai_filt.groupby(['bulan_tahun', 'wilayah'])['volume_sampah'].sum().reset_index()
        
        fig_line_sungai = px.line(trend_sungai, x='bulan_tahun', y='volume_sampah', color='wilayah',
                                  markers=True, title="Tren Volume Sampah Sungai Bulanan")
        fig_line_sungai.update_layout(xaxis_title="Bulan", yaxis_title="Volume (m3)")
        st.plotly_chart(fig_line_sungai, use_container_width=True)
        
        with st.expander("Analisis Anomali & Musiman"):
            st.markdown("""
            - **Lonjakan Awal Tahun:** Perhatikan bulan Januari-Februari. Jika grafik naik tajam, ini berkorelasi dengan musim hujan/banjir.
            - **Indikasi Kegagalan:** Jika volume sampah sungai naik tapi sampah darat (penanganan) turun, ada kemungkinan sampah darat tidak terangkut dan hanyut ke sungai.
            """)

# ==========================================
# 7. HALAMAN 4: SPOTLIGHT KRAMAT JATI (REVISI TOTAL)
# ==========================================
elif menu == "4. Spotlight: Case Study Kramat Jati":
    st.title("Spotlight: Kegagalan Sistemik Kramat Jati & Jakarta Timur")
    st.markdown("Investigasi mengapa Kecamatan Kramat Jati menjadi salah satu kontributor sampah terbesar, dilihat dari perspektif kegagalan sistem pengangkutan kota.")
    st.markdown("---")

    # --- 1. FAKTA DATA: DAMPAK DI HILIR (SUNGAI) ---
    target_kec = 'Kramat Jati'
    df_kramat = df_sungai[df_sungai['kecamatan'] == target_kec]
    
    if df_kramat.empty:
        st.error(f"Data Kecamatan {target_kec} tidak ditemukan. Cek kembali ejaan nama kecamatan.")
    else:
        # Hitung total volume
        vol_kramat = df_kramat['volume_sampah'].sum()
        
        # Hitung rata-rata kecamatan lain
        df_others = df_sungai[df_sungai['kecamatan'] != target_kec]
        avg_others = df_others.groupby('kecamatan')['volume_sampah'].sum().mean()
        
        # Rasio
        ratio = vol_kramat / avg_others
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.error(f"**Volume Sampah Sungai**")
            st.metric(label=f"Kecamatan {target_kec}", value=f"{vol_kramat:,.0f} m³")
            st.metric(label="Rata-rata Kecamatan Lain", value=f"{avg_others:,.0f} m³")
            st.caption(f"Volume di {target_kec} **{ratio:.1f}x lipat** lebih tinggi dari rata-rata Jakarta.")
            
        with col2:
            # Grafik Perbandingan
            comparison_data = pd.DataFrame({
                'Entitas': [target_kec, 'Rata-rata Kecamatan Lain'],
                'Volume': [vol_kramat, avg_others]
            })
            fig_comp = px.bar(comparison_data, x='Volume', y='Entitas', orientation='h',
                              color='Entitas', 
                              title=f"Benchmarking: {target_kec} vs Rata-rata Jakarta",
                              color_discrete_map={target_kec: '#E63946', 'Rata-rata Kecamatan Lain': '#A8DADC'})
            fig_comp.update_layout(template="plotly_white", showlegend=False)
            st.plotly_chart(fig_comp, use_container_width=True)

        st.markdown("---")

        # --- 2. ANALISIS AKAR MASALAH (HULU: JAKARTA TIMUR) ---
        st.subheader(f"Akar Masalah: Defisit Kapasitas di Jakarta Timur")
        st.write(f"Tingginya sampah di Kramat Jati adalah **simptom (gejala)**. Penyakit utamanya ada di sistem pengangkutan **Jakarta Timur** yang memiliki gap terbesar se-DKI.")
        
        # Ambil data Jakarta Timur tahun terakhir
        df_penanganan['wilayah_norm'] = df_penanganan['wilayah'].str.lower()
        df_pengurangan['wilayah_norm'] = df_pengurangan['wilayah'].str.lower()
        
        # FOKUS KE JAKARTA TIMUR
        df_jaktim_ops = df_penanganan[df_penanganan['wilayah_norm'].str.contains('jakarta timur')].sort_values('periode_data').tail(1)
        df_jaktim_red = df_pengurangan[df_pengurangan['wilayah_norm'].str.contains('jakarta timur')].sort_values('periode_data').tail(1)

        if not df_jaktim_ops.empty and not df_jaktim_red.empty:
            col_a, col_b = st.columns(2)
            
            with col_a:
                st.markdown("#### 1. Gap Pengangkutan Terbesar")
                timbulan = df_jaktim_ops['timbulan_sampah'].values[0]
                terangkut = df_jaktim_ops['sampah_terangkut'].values[0]
                gap = timbulan - terangkut
                
                # Donut Chart: Terangkut vs Gap
                labels = ['Terangkut Resmi', 'Tidak Terangkut (Gap)']
                values = [terangkut, max(0, gap)] 
                
                fig_pie_gap = px.pie(
                    names=labels, values=values, hole=0.4,
                    title="Proporsi Penanganan Sampah di Jakarta Timur",
                    color_discrete_sequence=['#2A9D8F', '#E76F51']
                )
                st.plotly_chart(fig_pie_gap, use_container_width=True)
                st.error(f"Jakarta Timur memiliki 'utang' pengangkutan sebesar **{gap:,.0f} ton/tahun**. Sampah inilah yang berpotensi meluber ke jalan dan sungai di wilayah padat seperti Kramat Jati.")

            with col_b:
                st.markdown("#### 2. Ketergantungan pada Daur Ulang")
                # Data pengurangan
                recycle = df_jaktim_red['pendauran_ulang_sampah'].values[0]
                reuse = df_jaktim_red['pemanfaatan_kembali_sampah'].values[0]
                reduce_act = df_jaktim_red['pembatasan_sampah'].values[0]
                
                fig_red = px.bar(
                    x=['Daur Ulang', 'Pembatasan', 'Guna Ulang'],
                    y=[recycle, reduce_act, reuse],
                    title="Metode Pengurangan Sampah di Jakarta Timur",
                    labels={'x': 'Metode', 'y': 'Volume (Ton)'},
                    color_discrete_sequence=['#457B9D']
                )
                st.plotly_chart(fig_red, use_container_width=True)
                st.info("Meskipun angka daur ulang tinggi, upaya pembatasan sampah (source reduction) masih minim, sehingga beban timbulan harian tetap sangat berat.")

        else:
            st.warning("Data detail untuk Jakarta Timur tidak ditemukan di dataset.")

        st.markdown("---")
        
        # --- 3. REKOMENDASI SPESIFIK ---
        st.subheader(f"Rekomendasi Solusi Terintegrasi")
        st.markdown(f"""
        Untuk menyelesaikan masalah di Kramat Jati, intervensi harus dilakukan di dua level:
        
        1.  **Level Kota (Hulu): Tambah Kapasitas Armada**
            * Prioritas pengadaan truk *compactor* baru harus dialokasikan ke Jakarta Timur untuk menutup *gap* pengangkutan 250.000 ton/tahun.
            * Tanpa ini, pembersihan sungai di Kramat Jati hanya akan bersifat sementara.
        
        2.  **Level Kecamatan (Hilir): Infrastruktur Sungai**
            * Mengingat volume yang tinggi, instalasi **Saringan Sampah Otomatis (Rotary Screen)** di pintu air Kramat Jati mutlak diperlukan untuk menggantikan jaring manual.
        
        3.  **Pengelolaan Kawasan Pasar:**
            * Kramat Jati memiliki Pasar Induk. Diperlukan skema pengangkutan khusus "Business-to-Business" (B2B) yang terpisah dari jalur reguler warga agar tidak membebani armada kecamatan.
        """)