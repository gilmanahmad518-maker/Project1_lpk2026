import io
import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from scipy.stats import linregress, norm

st.set_page_config(page_title="KOBA Date with you | Komputasi Data KOBA", page_icon="🧪", layout="wide")

# Fungsi helper untuk membuat file Excel (.xlsx) dari beberapa sheet
def buat_file_excel(sheets_dict):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for nama_sheet, df in sheets_dict.items():
            df.to_excel(writer, sheet_name=nama_sheet[:31], index=False)
    buffer.seek(0)
    return buffer

# Fungsi helper untuk memuat data dari unggahan CSV/Excel dengan validasi kolom
def muat_data_unggah(uploaded_file, kolom_wajib, df_default):
    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith(".csv"):
                df_up = pd.read_csv(uploaded_file)
            else:
                df_up = pd.read_excel(uploaded_file)
            if all(kol in df_up.columns for kol in kolom_wajib):
                st.success("✅ Data berhasil dimuat dari file!")
                return df_up[kolom_wajib].dropna()
            else:
                st.error(f"Nama kolom tidak sesuai. Pastikan file memiliki kolom: {', '.join(kolom_wajib)}")
        except Exception as e:
            st.error(f"Gagal membaca file: {e}")
    return df_default

# Fungsi helper untuk membuat grafik regresi interaktif + error bars (SD)
def buat_grafik_regresi(x, y, slope, intercept, r_sq, judul, label_x, label_y, y_err=None):
    x_line = np.linspace(min(x), max(x), 100)
    y_line = slope * x_line + intercept

    error_dict = dict(type="data", array=y_err, visible=True, color="#0284C7", thickness=1.5, width=4) if y_err is not None else None

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x, y=y, mode="markers", name="Rata-rata Data",
        error_y=error_dict,
        marker=dict(size=10, color="#0284C7", line=dict(width=1.5, color="#FFFFFF"))
    ))
    fig.add_trace(go.Scatter(
        x=x_line, y=y_line, mode="lines", name=f"Regresi (R² = {r_sq:.4f})",
        line=dict(color="#0D9488", width=2.5, dash="dash")
    ))
    fig.update_layout(
        title=dict(text=judul, font=dict(size=15)),
        xaxis_title=label_x,
        yaxis_title=label_y,
        height=350,
        margin=dict(l=20, r=20, t=45, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor="rgba(128,128,128,0.2)")
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor="rgba(128,128,128,0.2)")
    return fig

# Header Aplikasi
st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #0284C7 0%, #0D9488 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.5rem;
    }
    .main-header h1 { margin: 0; font-size: 2rem; }
    .main-header p { margin: 0.3rem 0 0 0; opacity: 0.9; }
    </style>
    <div class="main-header">
        <h1>🧪 Sobat KOBA </h1>
        <p>KOBA Lebih mudah dengan Sobat KOBA</p>
    </div>
""", unsafe_allow_html=True)

# Sidebar Navigasi
st.sidebar.title("🧭 Modul Praktikum")
# --- CSS KUSTOM UNTUK SIDEBAR ALA DASHBOARD ---
st.markdown("""
    <style>
    .sidebar-category {
        font-size: 0.72rem;
        font-weight: 700;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-top: 1.2rem;
        margin-bottom: 0.35rem;
        padding-left: 0.2rem;
    }
    section[data-testid="stSidebar"] div.stButton > button {
        width: 100%;
        text-align: left;
        justify-content: flex-start;
        border: none;
        background-color: transparent;
        color: #334155;
        font-weight: 500;
        padding: 0.5rem 0.75rem;
        border-radius: 8px;
        transition: all 0.2s ease;
        box-shadow: none;
    }
    section[data-testid="stSidebar"] div.stButton > button:hover {
        background-color: #E0F2FE;
        color: #0284C7;
        border: none;
    }
    section[data-testid="stSidebar"] div.stButton > button:focus {
        background-color: #E0F2FE;
        color: #0284C7;
        box-shadow: none;
    }
    </style>
""", unsafe_allow_html=True)

# --- INISIALISASI HALAMAN AKTIF ---
if "modul_aktif" not in st.session_state:
    st.session_state.modul_aktif = "1. Preparasi & Rendemen (Bab I, IX-XI)"

# --- SIDEBAR NAVIGASI BERKELOMPOK ---
with st.sidebar:
    st.markdown("<div class='sidebar-category'>MENU UTAMA</div>", unsafe_allow_html=True)
    if st.button("⚖️  Preparasi & Rendemen", use_container_width=True):
        st.session_state.modul_aktif = "1. Preparasi & Rendemen (Bab I, IX-XI)"
    if st.button("🔬  Skrining Fitokimia", use_container_width=True):
        st.session_state.modul_aktif = "2. Skrining Fitokimia (Bab II)"

    st.markdown("<div class='sidebar-category'>ANALISIS & PENGUJIAN</div>", unsafe_allow_html=True)
    if st.button("📈  Kurva Standar TPC & FRAP", use_container_width=True):
        st.session_state.modul_aktif = "3. Kurva Standar TPC & FRAP (Bab III, V)"
    if st.button("🛡️  Uji IC50 (DPPH & Antiinflamasi)", use_container_width=True):
        st.session_state.modul_aktif = "4. Uji IC50: DPPH & Antiinflamasi (Bab IV, VIII)"
    if st.button("🦐  Toksisitas LC50 BSLT", use_container_width=True):
        st.session_state.modul_aktif = "5. Toksisitas LC50 BSLT (Bab VI)"
    if st.button("🧫  Zona Hambat & KLT Rf", use_container_width=True):
        st.session_state.modul_aktif = "6. Zona Hambat & KLT Rf (Bab VII, IX-XI)"

    st.markdown("<div class='sidebar-category'>DOKUMENTASI</div>", unsafe_allow_html=True)
    if st.button("📚  Tentang & Rumus Kimia", use_container_width=True):
        st.session_state.modul_aktif = "7. Tentang & Rumus Kimia"

modul = st.session_state.modul_aktif

# --- MODUL 1: PREPARASI & RENDEMEN ---
if modul == "1. Preparasi & Rendemen (Bab I, IX-XI)":
    st.subheader("⚖️ Kalkulator Rendemen Ekstraksi / Isolasi & Pengenceran")
    tab1, tab2 = st.tabs(["Rendemen Ekstrak/Isolat", "Pengenceran Larutan"])
    
    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            nama_sampel = st.text_input("Nama Sampel / Simplisia", value="Ekstrak Etanol Rimpang")
            bobot_awal = st.number_input("Bobot Sampel Awal (gram)", min_value=0.0001, value=100.0, step=1.0)
            bobot_hasil = st.number_input("Bobot Ekstrak Kental / Isolat (gram)", min_value=0.0, value=12.5, step=0.1)
            vol_pelarut = st.number_input("Volume Pelarut Digunakan (mL)", min_value=1.0, value=500.0, step=10.0)
        with col2:
            rendemen = (bobot_hasil / bobot_awal) * 100
            rasio = vol_pelarut / bobot_awal
            st.metric("Persentase Rendemen (%)", f"{rendemen:.2f} %")
            st.metric("Rasio Sampel : Pelarut", f"1 : {rasio:.1f} (b/v)")
            
            df_ringkasan = pd.DataFrame({
                "Parameter": ["Nama Sampel", "Bobot Awal (g)", "Bobot Hasil (g)", "Volume Pelarut (mL)", "Rendemen (%)", "Rasio (b/v)"],
                "Nilai": [nama_sampel, bobot_awal, bobot_hasil, vol_pelarut, round(rendemen, 2), f"1 : {rasio:.1f}"]
            })
            excel_data = buat_file_excel({"Rendemen": df_ringkasan})
            st.download_button("📥 Unduh Laporan Rendemen (.xlsx)", excel_data, "Laporan_Rendemen.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            c1 = st.number_input("Konsentrasi Induk / C1 (ppm atau M)", min_value=0.0001, value=1000.0)
            c2 = st.number_input("Konsentrasi Target / C2 (ppm atau M)", min_value=0.0001, value=100.0)
            v2 = st.number_input("Volume Akhir Target / V2 (mL)", min_value=0.1, value=10.0)
        with col2:
            if c2 <= c1:
                v1 = (c2 * v2) / c1
                st.metric("Volume Larutan Induk Diambil (V1)", f"{v1:.3f} mL")
                st.info(f"Pipet **{v1:.3f} mL** larutan induk, lalu tambahkan pelarut hingga tanda batas **{v2} mL**.")
            else:
                st.error("Konsentrasi target (C2) tidak boleh lebih besar dari konsentrasi induk (C1).")

# --- MODUL 2: SKRINING FITOKIMIA ---
elif modul == "2. Skrining Fitokimia (Bab II)":
    st.subheader("🔬 Rekapitulasi Uji Kualitatif Skrining Fitokimia")
    senyawa_list = [
        "Alkaloid", "Flavonoid", "Fenolik", "Terpenoid", "Saponin",
        "Tanin", "Steroid Tak Jenuh", "Glikosida Steroid", "Antrakuinon"
    ]
    df_skrining = pd.DataFrame({
        "Golongan Senyawa": senyawa_list,
        "Hasil Uji": ["Positif (+)" for _ in senyawa_list],
        "Keterangan Pengamatan (Warna / Endapan)": ["" for _ in senyawa_list]
    })
    edited_df = st.data_editor(
        df_skrining,
        column_config={
            "Hasil Uji": st.column_config.SelectboxColumn("Hasil Uji", options=["Positif (+)", "Negatif (-)"])
        },
        use_container_width=True,
        hide_index=True
    )
    excel_data = buat_file_excel({"Skrining_Fitokimia": edited_df})
    st.download_button("📥 Unduh Tabel Skrining (.xlsx)", excel_data, "Laporan_Skrining_Fitokimia.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

# --- MODUL 3: KURVA STANDAR TPC & FRAP ---
elif modul == "3. Kurva Standar TPC & FRAP (Bab III, V)":
    st.subheader("📈 Kalkulator Kurva Standar & Penetapan Kadar (TPC / FRAP)")
    replikasi = st.radio("Jumlah Replikasi Pengukuran:", ["Simplo (1x)", "Duplo (2x)", "Triplo (3x)"], horizontal=True, key="rep_std")
    
    col1, col2 = st.columns([1.15, 1.15])
    with col1:
        st.markdown("**1. Data Deret Larutan Standar**")
        if replikasi == "Simplo (1x)":
            kol_std = ["Konsentrasi (ppm)", "Absorbansi"]
            df_std_default = pd.DataFrame({
                "Konsentrasi (ppm)": [10.0, 20.0, 40.0, 60.0, 80.0],
                "Absorbansi": [0.125, 0.240, 0.475, 0.710, 0.945]
            })
        elif replikasi == "Duplo (2x)":
            kol_std = ["Konsentrasi (ppm)", "Abs_1", "Abs_2"]
            df_std_default = pd.DataFrame({
                "Konsentrasi (ppm)": [10.0, 20.0, 40.0, 60.0, 80.0],
                "Abs_1": [0.125, 0.240, 0.475, 0.710, 0.945],
                "Abs_2": [0.128, 0.244, 0.480, 0.705, 0.950]
            })
        else:
            kol_std = ["Konsentrasi (ppm)", "Abs_1", "Abs_2", "Abs_3"]
            df_std_default = pd.DataFrame({
                "Konsentrasi (ppm)": [10.0, 20.0, 40.0, 60.0, 80.0],
                "Abs_1": [0.125, 0.240, 0.475, 0.710, 0.945],
                "Abs_2": [0.128, 0.244, 0.480, 0.705, 0.950],
                "Abs_3": [0.123, 0.238, 0.472, 0.714, 0.942]
            })

        with st.expander("📂 Unggah Data Standar (Excel/CSV)"):
            tpl_std = buat_file_excel({"Template_Standar": df_std_default})
            st.download_button("📄 Unduh Template Excel", tpl_std, "Template_Kurva_Standar.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            file_std = st.file_uploader("Pilih file .xlsx atau .csv", type=["xlsx", "csv"], key="up_std")
        
        df_std = muat_data_unggah(file_std, kol_std, df_std_default)
        input_std = st.data_editor(df_std, num_rows="dynamic", use_container_width=True)
        
        st.markdown("**2. Data Pengukuran Sampel**")
        c_s1, c_s2 = st.columns(2)
        with c_s1:
            if replikasi == "Simplo (1x)":
                abs_sampel = st.number_input("Absorbansi Sampel", value=0.510, format="%.4f")
                sd_sampel = 0.0
            elif replikasi == "Duplo (2x)":
                s1 = st.number_input("Absorbansi Sampel 1", value=0.510, format="%.4f")
                s2 = st.number_input("Absorbansi Sampel 2", value=0.516, format="%.4f")
                abs_sampel = np.mean([s1, s2])
                sd_sampel = np.std([s1, s2], ddof=1)
            else:
                s1 = st.number_input("Absorbansi Sampel 1", value=0.510, format="%.4f")
                s2 = st.number_input("Absorbansi Sampel 2", value=0.516, format="%.4f")
                s3 = st.number_input("Absorbansi Sampel 3", value=0.508, format="%.4f")
                abs_sampel = np.mean([s1, s2, s3])
                sd_sampel = np.std([s1, s2, s3], ddof=1)
            fp = st.number_input("Faktor Pengenceran (FP)", value=1.0)
        with c_s2:
            vol_ekstrak = st.number_input("Volume Total Larutan Sampel (mL)", value=10.0)
            bobot_sampel = st.number_input("Bobot Sampel Ekstrak (gram)", value=0.0100, format="%.4f")

    with col2:
        if len(input_std) >= 2:
            hasil_std = input_std.copy()
            kol_abs = kol_std[1:]
            hasil_std["Mean_Absorbansi"] = hasil_std[kol_abs].mean(axis=1)
            hasil_std["SD_Absorbansi"] = hasil_std[kol_abs].std(axis=1, ddof=1).fillna(0.0) if len(kol_abs) > 1 else 0.0

            slope, intercept, r_val, _, _ = linregress(hasil_std["Konsentrasi (ppm)"], hasil_std["Mean_Absorbansi"])
            r_sq = r_val ** 2
            c_terukur = (abs_sampel - intercept) / slope
            kadar_total = (c_terukur * (vol_ekstrak / 1000) * fp) / bobot_sampel
            sd_kadar = ((sd_sampel / slope) * (vol_ekstrak / 1000) * fp) / bobot_sampel if sd_sampel > 0 else 0.0

            fig = buat_grafik_regresi(
                hasil_std["Konsentrasi (ppm)"], hasil_std["Mean_Absorbansi"],
                slope, intercept, r_sq,
                "Kurva Kalibrasi Larutan Standar", "Konsentrasi (ppm)", "Absorbansi",
                y_err=hasil_std["SD_Absorbansi"] if len(kol_abs) > 1 else None
            )
            st.plotly_chart(fig, use_container_width=True)
            
            m1, m2, m3 = st.columns(3)
            m1.metric("R²", f"{r_sq:.4f}")
            m2.metric("Konsentrasi (C)", f"{c_terukur:.2f} ppm")
            kadar_teks = f"{kadar_total:.2f} ± {sd_kadar:.2f}" if len(kol_abs) > 1 else f"{kadar_total:.2f}"
            m3.metric("Kadar Total (mg/g)", kadar_teks)
            st.caption(f"Persamaan Regresi: **y = {slope:.4f}x + ({intercept:.4f})**")

            # Validasi Kualitas Linearitas (R²)
            if r_sq >= 0.99:
                st.success(f"✅ Linearitas sangat baik (R² = {r_sq:.4f} ≥ 0.99). Kurva kalibrasi valid!")
            elif r_sq >= 0.95:
                st.warning(f"⚠️ Linearitas cukup (R² = {r_sq:.4f}). Pastikan tidak ada kesalahan pipet pada titik tertentu.")
            else:
                st.error(f"❌ Linearitas rendah (R² = {r_sq:.4f} < 0.95). Disarankan memeriksa outlier atau membuat ulang deret standar.")

            df_hasil = pd.DataFrame({
                "Parameter": ["Persamaan Regresi", "R²", "Mean Absorbansi Sampel", "SD Absorbansi Sampel", "Konsentrasi Terukur (ppm)", "Kadar Total (mg/g)", "SD Kadar Total (mg/g)"],
                "Nilai": [f"y = {slope:.4f}x + ({intercept:.4f})", round(r_sq, 4), round(abs_sampel, 4), round(sd_sampel, 4), round(c_terukur, 2), round(kadar_total, 2), round(sd_kadar, 2)]
            })
            excel_data = buat_file_excel({"Kurva_Standar": hasil_std, "Hasil_Kadar": df_hasil})
            st.download_button("📥 Unduh Laporan TPC/FRAP (.xlsx)", excel_data, "Laporan_Kurva_Standar.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

# --- MODUL 4: UJI IC50 ---
elif modul == "4. Uji IC50: DPPH & Antiinflamasi (Bab IV, VIII)":
    st.subheader("🛡️ Kalkulator Persen Inhibisi & Nilai IC₅₀")
    replikasi_ic = st.radio("Jumlah Replikasi Pengukuran:", ["Simplo (1x)", "Duplo (2x)", "Triplo (3x)"], horizontal=True, key="rep_ic")
    
    col1, col2 = st.columns([1.15, 1.15])
    with col1:
        abs_kontrol = st.number_input("Absorbansi Kontrol Negatif (Blanko)", value=0.850, format="%.4f")
        if replikasi_ic == "Simplo (1x)":
            kol_ic = ["Konsentrasi (ppm)", "Abs_Sampel"]
            df_ic_default = pd.DataFrame({
                "Konsentrasi (ppm)": [10.0, 25.0, 50.0, 100.0, 200.0],
                "Abs_Sampel": [0.760, 0.620, 0.440, 0.250, 0.110]
            })
        elif replikasi_ic == "Duplo (2x)":
            kol_ic = ["Konsentrasi (ppm)", "Abs_1", "Abs_2"]
            df_ic_default = pd.DataFrame({
                "Konsentrasi (ppm)": [10.0, 25.0, 50.0, 100.0, 200.0],
                "Abs_1": [0.760, 0.620, 0.440, 0.250, 0.110],
                "Abs_2": [0.755, 0.615, 0.446, 0.255, 0.114]
            })
        else:
            kol_ic = ["Konsentrasi (ppm)", "Abs_1", "Abs_2", "Abs_3"]
            df_ic_default = pd.DataFrame({
                "Konsentrasi (ppm)": [10.0, 25.0, 50.0, 100.0, 200.0],
                "Abs_1": [0.760, 0.620, 0.440, 0.250, 0.110],
                "Abs_2": [0.755, 0.615, 0.446, 0.255, 0.114],
                "Abs_3": [0.764, 0.623, 0.438, 0.248, 0.108]
            })

        with st.expander("📂 Unggah Data Uji IC50 (Excel/CSV)"):
            tpl_ic = buat_file_excel({"Template_IC50": df_ic_default})
            st.download_button("📄 Unduh Template Excel", tpl_ic, "Template_Uji_IC50.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            file_ic = st.file_uploader("Pilih file .xlsx atau .csv", type=["xlsx", "csv"], key="up_ic")

        df_ic = muat_data_unggah(file_ic, kol_ic, df_ic_default)
        input_ic = st.data_editor(df_ic, num_rows="dynamic", use_container_width=True)

    with col2:
        if len(input_ic) >= 2 and abs_kontrol > 0:
            hasil_ic = input_ic.copy()
            kol_abs_ic = kol_ic[1:]
            # Hitung inhibisi tiap replikasi agar SD akurat
            inhibisi_cols = []
            for k in kol_abs_ic:
                col_inh = f"Inh_{k}"
                hasil_ic[col_inh] = ((abs_kontrol - hasil_ic[k]) / abs_kontrol) * 100
                inhibisi_cols.append(col_inh)
            
            hasil_ic["Mean_Inhibisi (%)"] = hasil_ic[inhibisi_cols].mean(axis=1)
            hasil_ic["SD_Inhibisi (%)"] = hasil_ic[inhibisi_cols].std(axis=1, ddof=1).fillna(0.0) if len(kol_abs_ic) > 1 else 0.0
            
            slope, intercept, r_val, _, _ = linregress(hasil_ic["Konsentrasi (ppm)"], hasil_ic["Mean_Inhibisi (%)"])
            r_sq = r_val ** 2
            ic50 = (50 - intercept) / slope
            
            if ic50 < 50:
                kategori = "Sangat Kuat (< 50 ppm)"
            elif ic50 <= 100:
                kategori = "Kuat (50–100 ppm)"
            elif ic50 <= 150:
                kategori = "Sedang (101–150 ppm)"
            else:
                kategori = "Lemah (> 150 ppm)"

            fig = buat_grafik_regresi(
                hasil_ic["Konsentrasi (ppm)"], hasil_ic["Mean_Inhibisi (%)"],
                slope, intercept, r_sq,
                "Kurva Regresi Persen Inhibisi vs Konsentrasi", "Konsentrasi (ppm)", "Inhibisi (%)",
                y_err=hasil_ic["SD_Inhibisi (%)"] if len(kol_abs_ic) > 1 else None
            )
            st.plotly_chart(fig, use_container_width=True)
            
            c_a, c_b = st.columns(2)
            c_a.metric("Nilai IC₅₀", f"{ic50:.2f} ppm")
            c_b.metric("Kategori Aktivitas", kategori.split(" (")[0])
            st.caption(f"Persamaan: **y = {slope:.4f}x + ({intercept:.4f})** | R² = **{r_sq:.4f}**")

            df_ringkasan_ic = pd.DataFrame({
                "Parameter": ["Absorbansi Kontrol", "Persamaan Regresi", "R²", "Nilai IC50 (ppm)", "Kategori"],
                "Nilai": [abs_kontrol, f"y = {slope:.4f}x + ({intercept:.4f})", round(r_sq, 4), round(ic50, 2), kategori]
            })
            excel_data = buat_file_excel({"Data_Inhibisi": hasil_ic, "Hasil_IC50": df_ringkasan_ic})
            st.download_button("📥 Unduh Laporan IC50 (.xlsx)", excel_data, "Laporan_Uji_IC50.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

            # --- PERBANDINGAN DENGAN KONTROL POSITIF ---
            st.markdown("---")
            bandingkan = st.checkbox("Bandingkan dengan Kontrol Positif (misal: Vit C / Na Diklofenak)")
            if bandingkan:
                c_k1, c_k2 = st.columns(2)
                nama_kp = c_k1.text_input("Nama Kontrol Positif", value="Asam Askorbat (Vit C)")
                ic50_kp = c_k2.number_input("IC₅₀ Kontrol Positif (ppm)", min_value=0.01, value=12.5)
                
                rasio_potensi = ic50 / ic50_kp
                st.info(f"📊 Aktivitas sampel ekstrak sekitar **{rasio_potensi:.2f}× lebih lemah** dibanding {nama_kp} (semakin kecil IC₅₀, semakin kuat aktivitasnya).")
                
                fig_bar = go.Figure(data=[
                    go.Bar(name="Sampel Ekstrak", x=["Sampel Ekstrak", nama_kp], y=[ic50, ic50_kp],
                           marker_color=["#0284C7", "#0D9488"], text=[f"{ic50:.2f}", f"{ic50_kp:.2f}"], textposition="auto")
                ])
                fig_bar.update_layout(
                    title="Perbandingan Nilai IC₅₀ (ppm)", height=260,
                    margin=dict(l=20, r=20, t=40, b=20),
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
                )
                st.plotly_chart(fig_bar, use_container_width=True)

# --- MODUL 5: TOKSISITAS BSLT ---
elif modul == "5. Toksisitas LC50 BSLT (Bab VI)":
    st.subheader("🦐 Kalkulator Mortalitas & LC₅₀ Metode BSLT")
    replikasi_bslt = st.radio("Jumlah Replikasi Wadah:", ["Simplo (1x)", "Duplo (2x)", "Triplo (3x)"], horizontal=True, key="rep_bslt")
    
    col1, col2 = st.columns([1.15, 1.15])
    with col1:
        c_b1, c_b2 = st.columns(2)
        total_larva = c_b1.number_input("Total Larva per Wadah", min_value=1, value=10)
        mati_kontrol = c_b2.number_input("Rata-rata Mati Kontrol", min_value=0.0, value=0.0, step=0.5)
        
        if replikasi_bslt == "Simplo (1x)":
            kol_bslt = ["Konsentrasi (ppm)", "Mati_1"]
            df_bslt_default = pd.DataFrame({
                "Konsentrasi (ppm)": [10.0, 50.0, 100.0, 500.0, 1000.0],
                "Mati_1": [1, 3, 5, 8, 9]
            })
        elif replikasi_bslt == "Duplo (2x)":
            kol_bslt = ["Konsentrasi (ppm)", "Mati_1", "Mati_2"]
            df_bslt_default = pd.DataFrame({
                "Konsentrasi (ppm)": [10.0, 50.0, 100.0, 500.0, 1000.0],
                "Mati_1": [1, 3, 5, 8, 9],
                "Mati_2": [1, 4, 5, 7, 10]
            })
        else:
            kol_bslt = ["Konsentrasi (ppm)", "Mati_1", "Mati_2", "Mati_3"]
            df_bslt_default = pd.DataFrame({
                "Konsentrasi (ppm)": [10.0, 50.0, 100.0, 500.0, 1000.0],
                "Mati_1": [1, 3, 5, 8, 9],
                "Mati_2": [1, 4, 5, 7, 10],
                "Mati_3": [2, 3, 6, 8, 9]
            })

        with st.expander("📂 Unggah Data BSLT (Excel/CSV)"):
            tpl_bslt = buat_file_excel({"Template_BSLT": df_bslt_default})
            st.download_button("📄 Unduh Template Excel", tpl_bslt, "Template_Data_BSLT.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            file_bslt = st.file_uploader("Pilih file .xlsx atau .csv", type=["xlsx", "csv"], key="up_bslt")

        df_bslt = muat_data_unggah(file_bslt, kol_bslt, df_bslt_default)
        input_bslt = st.data_editor(df_bslt, num_rows="dynamic", use_container_width=True)

    with col2:
        if len(input_bslt) >= 2:
            hasil_bslt = input_bslt.copy()
            kol_mati = kol_bslt[1:]
            hasil_bslt["Mean_Mati"] = hasil_bslt[kol_mati].mean(axis=1)
            hasil_bslt["SD_Mati"] = hasil_bslt[kol_mati].std(axis=1, ddof=1).fillna(0.0) if len(kol_mati) > 1 else 0.0
            
            p_kontrol = mati_kontrol / total_larva
            p_sampel = hasil_bslt["Mean_Mati"] / total_larva
            mortalitas = np.clip(((p_sampel - p_kontrol) / (1 - p_kontrol)) * 100, 1.0, 99.0)
            probit = norm.ppf(mortalitas / 100) + 5
            log_kons = np.log10(hasil_bslt["Konsentrasi (ppm)"])
            
            hasil_bslt["Log_Konsentrasi"] = log_kons
            hasil_bslt["Mortalitas (%)"] = mortalitas
            hasil_bslt["Nilai_Probit"] = probit
            
            slope, intercept, r_val, _, _ = linregress(log_kons, probit)
            r_sq = r_val ** 2
            log_lc50 = (5 - intercept) / slope
            lc50 = 10 ** log_lc50
            status = "Toksik / Berpotensi Bioaktif (< 1000 ppm)" if lc50 < 1000 else "Tidak Toksik (≥ 1000 ppm)"

            fig = buat_grafik_regresi(
                log_kons, probit,
                slope, intercept, r_sq,
                "Kurva Regresi Probit vs Log Konsentrasi", "Log Konsentrasi", "Nilai Probit"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            c_a, c_b = st.columns(2)
            c_a.metric("Nilai LC₅₀", f"{lc50:.2f} ppm")
            c_b.metric("Status BSLT", status.split(" (")[0])
            st.caption(f"Persamaan Probit: **y = {slope:.4f}x + ({intercept:.4f})** | R² = **{r_sq:.4f}**")

            df_ringkasan_bslt = pd.DataFrame({
                "Parameter": ["Total Larva/Wadah", "Rata-rata Mati Kontrol", "Persamaan Probit", "R²", "Nilai LC50 (ppm)", "Status Toksisitas"],
                "Nilai": [total_larva, mati_kontrol, f"y = {slope:.4f}x + ({intercept:.4f})", round(r_sq, 4), round(lc50, 2), status]
            })
            excel_data = buat_file_excel({"Data_BSLT": hasil_bslt, "Hasil_LC50": df_ringkasan_bslt})
            st.download_button("📥 Unduh Laporan BSLT (.xlsx)", excel_data, "Laporan_Toksisitas_BSLT.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

# --- MODUL 6: ZONA HAMBAT & KLT ---
elif modul == "6. Zona Hambat & KLT Rf (Bab VII, IX-XI)":
    st.subheader("🧫 Kalkulator Zona Hambat Antimikroba & Nilai Rf KLT")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**1. Uji Difusi Kertas Cakram**")
        d_vertikal = st.number_input("Diameter Bening Vertikal (mm)", value=14.5)
        d_horizontal = st.number_input("Diameter Bening Horizontal (mm)", value=14.0)
        d_cakram = st.number_input("Diameter Kertas Cakram (mm)", value=6.0)
        zona_bersih = ((d_vertikal + d_horizontal) / 2) - d_cakram
        st.metric("Zona Hambat Bersih", f"{zona_bersih:.2f} mm")

    with col2:
        st.markdown("**2. Pemantauan Fraksi KLT**")
        jarak_noda = st.number_input("Jarak Tempuh Noda (cm)", value=3.4)
        jarak_eluen = st.number_input("Jarak Tempuh Batas Eluen (cm)", min_value=0.1, value=5.0)
        rf = jarak_noda / jarak_eluen
        st.metric("Nilai Retention Factor (Rf)", f"{rf:.2f}")

    df_modul6 = pd.DataFrame({
        "Pengujian": ["Zona Hambat Antimikroba (mm)", "Nilai Rf KLT"],
        "Hasil": [round(zona_bersih, 2), round(rf, 2)]
    })
    excel_data = buat_file_excel({"Antimikroba_KLT": df_modul6})
    st.download_button("📥 Unduh Laporan Zona Hambat & KLT (.xlsx)", excel_data, "Laporan_Antimikroba_KLT.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

# --- MODUL 7: TENTANG & RUMUS KIMIA ---
elif modul == "7. Tentang & Rumus Kimia":
    st.subheader("📚 Dokumentasi Persamaan & Dasar Perhitungan")
    st.markdown("""
    **PhytoCalc** dikembangkan untuk membantu pengolahan data kuantitatif pada praktikum **Kimia Organik Bahan Alam (KOBA)**. Berikut adalah persamaan matematis yang digunakan di balik setiap modul:
    """)
    
    st.markdown("#### 1. Rendemen Ekstraksi & Pengenceran")
    st.latex(r"\text{Rendemen (\%)} = \frac{\text{Bobot Ekstrak atau Isolat (g)}}{\text{Bobot Sampel Awal (g)}} \times 100\%")
    st.latex(r"V_1 \cdot C_1 = V_2 \cdot C_2")

    st.markdown("#### 2. Penetapan Kadar Total (TPC / FRAP)")
    st.latex(r"y = bx + a \implies C_{\text{terukur}} = \frac{A_{\text{sampel}} - a}{b}")
    st.latex(r"\text{Kadar Total (mg/g)} = \frac{C_{\text{terukur}} \times V_{\text{total (L)}} \times \text{FP}}{\text{Bobot Sampel (g)}}")

    st.markdown("#### 3. Persen Inhibisi & Nilai $\text{IC}_{50}$ (DPPH & Antiinflamasi)")
    st.latex(r"\text{Inhibisi (\%)} = \frac{A_{\text{kontrol}} - A_{\text{sampel}}}{A_{\text{kontrol}}} \times 100\%")
    st.latex(r"\text{IC}_{50} = \frac{50 - a}{b}")

    st.markdown("#### 4. Koreksi Mortalitas Abbott & Analisis Probit $\text{LC}_{50}$ (BSLT)")
    st.latex(r"\text{Mortalitas Terkoreksi (\%)} = \frac{P_{\text{sampel}} - P_{\text{kontrol}}}{1 - P_{\text{kontrol}}} \times 100\%")
    st.latex(r"\text{Probit} = \Phi^{-1}\left(\frac{\text{Mortalitas (\%)}}{100}\right) + 5 \implies \text{LC}_{50} = 10^{\left(\frac{5 - a}{b}\right)}")

    st.markdown("#### 5. Zona Hambat Antimikroba & Nilai $R_f$ KLT")
    st.latex(r"\text{Zona Hambat Bersih (mm)} = \left(\frac{D_{\text{vertikal}} + D_{\text{horizontal}}}{2}\right) - D_{\text{cakram}}")
    st.latex(r"R_f = \frac{\text{Jarak Tempuh Noda (cm)}}{\text{Jarak Tempuh Batas Eluen (cm)}}")
