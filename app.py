import os
import re
import json
import unicodedata
import numpy as np
import pandas as pd
import geopandas as gpd
import xarray as xr
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# =========================
# 1. PAGE CONFIG (WAJIB PALING ATAS)
# =========================
st.set_page_config(
    page_title="ENSO Drought Observatory",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================
# 2. HELPER & CACHED LOADERS
# =========================
OUTPUT_DIR = "output"

def normalize_region(name):
    name = str(name).upper().strip()
    name = unicodedata.normalize("NFKD", name)
    name = "".join(c for c in name if not unicodedata.combining(c))
    name = re.sub(r"\bKABUPATEN\b|\bKAB\b|\bKOTA\b", "", name)
    name = re.sub(r"[^A-Z0-9]", "", name)
    return name

@st.cache_data
def load_jatim_shapefile(shp_path="data/jatim_kabkota.shp"):
    gdf = gpd.read_file(shp_path)
    if "NAME_1" in gdf.columns:
        filtered = gdf[gdf["NAME_1"].astype(str).str.upper() == "JAWA TIMUR"]
        jatim = filtered.copy() if not filtered.empty else gdf.copy()
    else:
        jatim = gdf.copy()
    jatim = jatim.to_crs("EPSG:4326").reset_index(drop=True)
    if "GID_2" in jatim.columns:
        jatim["map_id"] = jatim["GID_2"].astype(str)
    return jatim

def get_output_path(filename):
    return os.path.join(OUTPUT_DIR, filename)

def output_exists(filename):
    return os.path.exists(get_output_path(filename))

def show_output_image(filename, caption=None):
    path = get_output_path(filename)
    if output_exists(filename):
        st.image(path, caption=caption, use_container_width=True)
    else:
        st.warning(f"File belum ditemukan: {path}")

# =========================
# 3. GLOBAL STYLING & ANIMATIONS
# =========================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;700;800&display=swap');

.stApp {
    background: radial-gradient(circle at 85% 20%, #162B45 0%, #0B1726 55%, #07101B 100%);
    color: #E8EDF3;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background: #111F30;
    border-right: 1px solid #263A50;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2.5rem;
}

h1, h2, h3 {
    font-family: 'Manrope', sans-serif;
    color: #F1F5F9 !important;
}

/* Metric Cards */
div[data-testid="stMetric"] {
    background: #17283B;
    border: 1px solid #293F56;
    padding: 18px;
    border-radius: 14px;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
div[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    border-color: #F4A261;
}
div[data-testid="stMetricLabel"] { color: #91A6BB !important; }
div[data-testid="stMetricValue"] { color: #F4A261 !important; }

/* Hero Banner Inside Pages */
.hero {
    background: linear-gradient(120deg, #17283B, #203951);
    padding: 28px 32px;
    border-radius: 18px;
    border: 1px solid #314A63;
    margin-bottom: 22px;
}
.hero-label {
    color: #F4A261;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}
.hero-title {
    font-size: 30px;
    font-weight: 800;
    color: #F1F5F9;
    margin-top: 8px;
    line-height: 1.25;
}
.hero-subtitle {
    color: #A9BCCD;
    font-size: 14px;
    margin-top: 10px;
    line-height: 1.65;
}

/* Cover Animations & Cards */
@keyframes floatGlobe {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-8px); }
}
@keyframes spinOrbit {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}
@keyframes pulseSun {
    0%, 100% { box-shadow: 0 0 25px rgba(244, 162, 97, 0.35); }
    50% { box-shadow: 0 0 45px rgba(244, 162, 97, 0.65); }
}

.orbit-stage {
    position: relative;
    width: 150px;
    height: 150px;
    margin: 10px auto 18px auto;
    display: flex;
    align-items: center;
    justify-content: center;
    animation: floatGlobe 4.5s ease-in-out infinite;
}
.orbit-ring {
    position: absolute;
    width: 144px;
    height: 144px;
    border-radius: 50%;
    border: 1.5px dashed rgba(244, 162, 97, 0.55);
    animation: spinOrbit 18s linear infinite;
}
.orbit-satellite {
    position: absolute;
    top: -6px;
    left: 50%;
    transform: translateX(-50%);
    width: 12px;
    height: 12px;
    background: #F4A261;
    border-radius: 50%;
    box-shadow: 0 0 10px #F4A261;
}
.earth-core {
    width: 88px;
    height: 88px;
    border-radius: 50%;
    background: linear-gradient(135deg, #1E6091 0%, #2A9D8F 55%, #F4A261 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 40px;
    animation: pulseSun 4s ease-in-out infinite;
}

.cover-pill {
    display: inline-block;
    background: rgba(244, 162, 97, 0.14);
    border: 1px solid rgba(244, 162, 97, 0.45);
    color: #F4A261;
    padding: 5px 14px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.4px;
    margin-bottom: 14px;
}

.cover-main-title {
    font-family: 'Manrope', sans-serif;
    font-size: 52px;
    font-weight: 800;
    line-height: 1.08;
    color: #F8FAFC;
    margin-bottom: 18px;
}
.cover-main-title span {
    background: linear-gradient(90deg, #F4A261, #E76F51);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.meta-card {
    background: rgba(23, 40, 59, 0.75);
    border: 1px solid #293F56;
    border-radius: 14px;
    padding: 14px 18px;
}
.meta-card-label {
    font-size: 11px;
    color: #8CA3B8;
    letter-spacing: 1.2px;
    text-transform: uppercase;
}
.meta-card-val {
    font-size: 16px;
    font-weight: 700;
    color: #F1F5F9;
    margin-top: 3px;
}

.pacific-strip {
    background: #102033;
    border: 1px solid #263E57;
    border-radius: 12px;
    padding: 12px 14px;
    margin-top: 10px;
    font-size: 13px;
    color: #CBD5E1;
}
/* Card khusus alas peta: punya alas terang-gelap kontras & efek hover interaktif */
div[data-testid="stVerticalBlockBorderWrapper"]:has(.map-card-marker) {
    background: linear-gradient(160deg, #17283B 0%, #132233 100%);
    border: 1px solid #2D4663 !important;
    border-radius: 18px !important;
    padding: 18px 20px 14px 20px !important;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28);
    transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
}

div[data-testid="stVerticalBlockBorderWrapper"]:has(.map-card-marker):hover {
    transform: translateY(-3px);
    border-color: #F4A261 !important;
    box-shadow: 0 16px 36px rgba(0, 0, 0, 0.42);
}
</style>
""", unsafe_allow_html=True)

# =========================
# 4. INTERACTIVE COVER PAGE
# =========================
if "show_cover" not in st.session_state:
    st.session_state.show_cover = True

if st.session_state.show_cover:
    # Sembunyikan sidebar sepenuhnya agar cover full-screen & bersih
    st.markdown("""
    <style>
        [data-testid="stSidebar"], [data-testid="collapsedControl"] {
            display: none !important;
        }
    </style>
    """, unsafe_allow_html=True)

    st.caption("◉  TROPICAL CLIMATOLOGY RESEARCH  ·  IPB UNIVERSITY")
    st.write("")

    left, right = st.columns([1.35, 0.95], gap="large")

    with left:
        st.markdown('<div class="cover-pill">🌤️ CLIMATE OBSERVATORY · EAST JAVA</div>', unsafe_allow_html=True)

        st.markdown("""
        <div class="cover-main-title">
            ENSO &amp; <span>DROUGHT</span><br>
            OBSERVATORY
        </div>
        """, unsafe_allow_html=True)

        st.markdown(
            """
            <p style="font-size: 16px; color: #B4C5D6; line-height: 1.7; max-width: 580px;">
            Menjelajahi jejak anomali suhu muka laut Pasifik hingga dampaknya terhadap
            <b>bahaya kekeringan meteorologis</b> di 38 Kabupaten/Kota Jawa Timur
            pada kejadian <b>El Niño Konvensional</b> dan <b>El Niño Modoki</b>.
            </p>
            """,
            unsafe_allow_html=True
        )

        st.write("")

        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown("""
            <div class="meta-card">
                <div class="meta-card-label">📍 Study Region</div>
                <div class="meta-card-val">Jawa Timur</div>
            </div>
            """, unsafe_allow_html=True)
        with m2:
            st.markdown("""
            <div class="meta-card">
                <div class="meta-card-label">🗓️ Climatology</div>
                <div class="meta-card-val">1991 — 2020</div>
            </div>
            """, unsafe_allow_html=True)
        with m3:
            st.markdown("""
            <div class="meta-card">
                <div class="meta-card-label">📊 Indicators</div>
                <div class="meta-card-val">SPI-3 &amp; CDD</div>
            </div>
            """, unsafe_allow_html=True)

        st.write("")
        st.write("")

        btn_col1, btn_col2 = st.columns([1.2, 1])
        with btn_col1:
            if st.button(
                "🚀  MASUK KE OBSERVATORY",
                type="primary",
                use_container_width=True,
                key="enter_observatory"
            ):
                st.session_state.show_cover = False
                st.rerun()
        with btn_col2:
            st.caption("Klik untuk membuka peta spasial, komposit iklim, dan analisis korelasi parsial.")

    with right:
        with st.container(border=True):
            st.markdown(
                "<div style='text-align:center; font-size:11px; letter-spacing:1.5px; color:#91A6BB;'>"
                "INTERACTIVE ENSO SIGNAL PREVIEW</div>",
                unsafe_allow_html=True
            )

            # Animasi Orbit Bumi & Sinyal Iklim
            st.markdown("""
            <div class="orbit-stage">
                <div class="orbit-ring">
                    <div class="orbit-satellite"></div>
                </div>
                <div class="earth-core">🌏</div>
            </div>
            """, unsafe_allow_html=True)

            # Mini-interaktif: Pengguna bisa intip beda Konvensional vs Modoki langsung di cover!
            preview_mode = st.radio(
                "Pilih Sinyal Pasifik:",
                ["🔥 El Niño Konvensional", "🎯 El Niño Modoki"],
                horizontal=True,
                label_visibility="collapsed"
            )

            if "Konvensional" in preview_mode:
                st.markdown("""
                <div class="pacific-strip">
                    <b>Pemanasan Pasifik Timur (Niño 3 / 3.4)</b><br>
                    <span style="color:#F4A261;">●</span> Kolam air hangat bergeser jauh ke timur Pasifik.<br>
                    <span style="color:#91A6BB;">➔ Cenderung memicu defisit curah hujan luas saat JJA–SON di Jawa Timur.</span>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div class="pacific-strip">
                    <b>Pemanasan Pasifik Tengah (EMI)</b><br>
                    <span style="color:#E76F51;">●</span> Anomali hangat terpusat di Pasifik ekuator tengah, diapit suhu lebih dingin di barat &amp; timur.<br>
                    <span style="color:#91A6BB;">➔ Pola respon kekeringan spasialnya berbeda dibanding tipe konvensional.</span>
                </div>
                """, unsafe_allow_html=True)

    st.write("")
    st.divider()

    f1, f2, f3 = st.columns([1.2, 1, 1.2])
    with f1:
        st.caption("MATA KULIAH")
        st.markdown("**Klimatologi Tropika**")
    with f2:
        st.caption("TIM PENELITI")
        st.markdown("**Kelompok 8**")
    with f3:
        st.caption("INSTITUSI")
        st.markdown("**IPB University · 2026**")

    with st.expander("👥 Lihat Daftar Anggota Kelompok 8 & Dosen Pengampu"):
        col_tim, col_dosen = st.columns(2)
        with col_tim:
            st.markdown("**Anggota Kelompok 8**")
            st.markdown("""
            1. Siti Nur Fadilah Nasrudy — `G2401231077`
            2. Elzi Saputra — `G2401241007`
            3. Muhammad Fazza Ilham Ersafero — `G2401241025`
            4. Khaerunisa Sinta Dewi — `G2401241035`
            5. Buana Zaky Depasko — `G2401241052`
            6. Areetha Alma Ginitri — `G2401241053`
            7. Finky Intania — `G2401241073`
            8. Puspita Devianti Sukma — `G2401241075`
            """)
        with col_dosen:
            st.markdown("**Dosen Pengampu**")
            st.markdown("""
            - Dr. Drs. Bambang Dwi Dasanto, M.Si.
            - Dr. Akhmad Faqih, S.Si.
            """)

    st.stop()

# =========================
# LOAD STUDY AREA
# =========================

gadm = gpd.read_file("data/gadm41_IDN_2.shp")
jatim = gadm[gadm["NAME_1"] == "Jawa Timur"].copy()
jatim = jatim.to_crs("EPSG:4326")
jatim = jatim.reset_index(drop=True)
geojson_jatim = jatim.__geo_interface__

# =========================
# EAST JAVA MAP
# =========================

import json

jatim = jatim.reset_index(drop=True)
jatim["map_id"] = jatim["GID_2"].astype(str)

geojson_jatim = json.loads(jatim.to_json())

fig_map = go.Figure(
    go.Choropleth(
        geojson=geojson_jatim,
        locations=jatim["map_id"],
        z=[1] * len(jatim),
        featureidkey="properties.map_id",
        colorscale=[
            [0, "#26445F"],
            [1, "#26445F"]
        ],
        showscale=False,
        marker_line_color="#F4A261",
        marker_line_width=0.8,
        hovertext=jatim["NAME_2"],
        hovertemplate="<b>%{hovertext}</b><extra></extra>"
    )
)

fig_map.update_geos(
    fitbounds="locations",
    visible=False,
    bgcolor="#17283B"
)

fig_map.update_layout(
    height=400,
    margin=dict(l=0, r=0, t=0, b=0),
    paper_bgcolor="#17283B",
    plot_bgcolor="#17283B"
)

# =========================
# STYLE
# =========================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;600;700;800&display=swap');

.stApp {
    background: #0B1726;
    color: #E8EDF3;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background: #111F30;
    border-right: 1px solid #263A50;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    font-family: 'Manrope', sans-serif;
    color: #F1F5F9 !important;
}

div[data-testid="stMetric"] {
    background: #17283B;
    border: 1px solid #293F56;
    padding: 18px;
    border-radius: 14px;
}

div[data-testid="stMetricLabel"] {
    color: #91A6BB !important;
}

div[data-testid="stMetricValue"] {
    color: #F4A261 !important;
}

.hero {
    background: linear-gradient(120deg, #17283B, #203951);
    padding: 30px;
    border-radius: 18px;
    border: 1px solid #314A63;
    margin-bottom: 20px;
}

.hero-label {
    color: #F4A261;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}

.hero-title {
    font-size: 32px;
    font-weight: 800;
    color: #F1F5F9;
    margin-top: 10px;
    line-height: 1.25;
}

.hero-subtitle {
    color: #A9BCCD;
    font-size: 14px;
    margin-top: 12px;
    line-height: 1.7;
}

.panel {
    background: #17283B;
    border: 1px solid #293F56;
    border-radius: 16px;
    padding: 22px;
}

.panel-title {
    font-size: 17px;
    font-weight: 700;
    color: #F1F5F9;
}

.panel-subtitle {
    font-size: 12px;
    color: #91A6BB;
    margin-top: 4px;
}

.small-label {
    font-size: 11px;
    color: #91A6BB;
    letter-spacing: 1px;
}

.big-number {
    color: #F4A261;
    font-size: 26px;
    font-weight: 800;
}

div[data-testid="stPlotlyChart"] {
    background: transparent;
}

hr {
    border-color: #293F56;
}


/* Research Focus */
.focus-item {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 16px 0;
    border-bottom: 1px solid #30465D;
}

.focus-item:last-child {
    border-bottom: none;
}

.focus-number {
    color: #F4A261;
    font-size: 13px;
    font-weight: 700;
    min-width: 28px;
    padding-top: 2px;
}

.focus-name {
    color: #F1F5F9;
    font-size: 15px;
    font-weight: 700;
    margin-bottom: 5px;
}

.focus-desc {
    color: #94AFC9;
    font-size: 12px;
    line-height: 1.6;
}

</style>
""", unsafe_allow_html=True)

# =========================
# 6. SIDEBAR NAVIGATION
# =========================
with st.sidebar:
    st.markdown("""
    <div style="padding: 6px 0 14px;">
        <div style="font-size: 26px;">🌤️</div>
        <div style="font-size: 19px; font-weight: 800; color: #F1F5F9; line-height: 1.2;">
            ENSO Drought
        </div>
        <div style="font-size: 11px; color: #8298AD; letter-spacing: 1.2px; margin-top: 2px;">
            OBSERVATORY · EAST JAVA
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    menu_options = [
        "Overview",
        "Drought Hazard",
        "Hazard Comparison",
        "Climate Composite",
        "Partial Correlation",
        "Spatial Characteristics",
        "Regional Analysis"
    ]

    if "selected_menu" not in st.session_state:
        st.session_state.selected_menu = "Overview"

    menu = st.radio(
        "NAVIGATION",
        menu_options,
        key="selected_menu"
    )

    st.divider()

    st.markdown("""
    <div style="font-size: 11px; color: #8298AD; letter-spacing: 1px;">STUDY PERIOD</div>
    <div style="font-size: 15px; font-weight: 700; color: #E8EDF3; margin-bottom: 10px;">1991 — 2020</div>
    <div style="font-size: 11px; color: #8298AD; letter-spacing: 1px;">STUDY AREA</div>
    <div style="font-size: 15px; font-weight: 700; color: #E8EDF3;">East Java (38 Kab/Kota)</div>
    """, unsafe_allow_html=True)

    st.write("")
    if st.button("✦  Kembali ke Cover", use_container_width=True, key="back_to_cover"):
        st.session_state.show_cover = True
        st.rerun()

    st.caption("Tropical Climatology · Kelompok 8")

# =========================================================
# OVERVIEW
# =========================================================

if menu == "Overview":
    st.title("East Java Drought Research")
    st.caption(
        "Comparative analysis of meteorological drought "
        "during Conventional El Niño and El Niño Modoki"
    )

    st.markdown("---")

    # Research information
    st.markdown("### Research Overview")

    st.write(
        """
        Penelitian ini menganalisis perbedaan karakteristik bahaya
        kekeringan meteorologis di Jawa Timur selama kejadian
        El Niño Konvensional dan El Niño Modoki pada periode 1991–2020.

        Analisis mencakup distribusi spasial tingkat bahaya kekeringan,
        perbandingan komposit SPI-3 dan CDD, serta hubungan parsial
        indeks ENSO terhadap indikator kekeringan dengan mempertimbangkan
        pengaruh DMI.
        """
    )

    st.markdown("---")

    
    # =====================================================
    # RESEARCH OUTPUT EXPLORER
    # =====================================================

    st.markdown("### Research Output Explorer")
    st.caption(
        "Explore spatial and statistical results of meteorological drought analysis."
    )

    selected_analysis = st.selectbox(
        "Select analysis",
        [
            "Drought Hazard",
            "Climate Composite",
            "Partial Correlation"
        ],
        key="overview_analysis"
    )

    # Informasi setiap analisis
    analysis_info = {
        "Drought Hazard": {
            "file": "fig_bahaya.png",
            "description": (
                "Spatial distribution of drought hazard across "
                "districts and cities in East Java."
            )
        },
        "Climate Composite": {
            "file": "fig_komposit.png",
            "description": (
                "Comparison of SPI-3 and consecutive dry days "
                "during different ENSO conditions and seasons."
            )
        },
        "Partial Correlation": {
            "file": "fig_korelasi_parsial.png",
            "description": (
                "Partial relationship between ENSO indices "
                "and drought indicators while controlling for DMI."
            )
        }
    }

    selected_info = analysis_info[selected_analysis]

    st.markdown(
        f"#### {selected_analysis}"
    )

    st.write(selected_info["description"])

    # Visualisasi satu per satu
    show_output_image(
        selected_info["file"]
    )

    st.markdown("---")

    # =====================================================
    # RESEARCH MODULES
    # =====================================================

    st.markdown("### Research Modules")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("**01 — Drought Hazard**")
        st.caption(
            "Spatial assessment of drought hazard conditions."
        )

    with col2:
        st.markdown("**02 — Climate Composite**")
        st.caption(
            "ENSO-based composite analysis of SPI and CDD."
        )

    with col3:
        st.markdown("**03 — Partial Correlation**")
        st.caption(
            "Statistical relationships between climate indices and drought."
        )

# =========================
# DROUGHT HAZARD
# =========================
elif menu == "Drought Hazard":

    st.markdown("""
    <div class="hero">
        <div class="hero-label">SPATIAL HAZARD ASSESSMENT · 1991—2020</div>
        <div class="hero-title">Meteorological Drought Hazard</div>
        <div class="hero-subtitle">
            Spatial distribution and regional characteristics of drought hazard
            across East Java during Conventional El Niño and El Niño Modoki.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # =====================================================
    # DATA
    # =====================================================
    hazard_path = "output/bahaya_kabkota.csv"

    if not os.path.exists(hazard_path):
        st.error(f"Data tidak ditemukan: {hazard_path}")

    else:

        hazard_df = pd.read_csv(hazard_path)

        # =================================================
        # FILTER
        # =================================================
        with st.container(border=True):
            st.caption("FILTER PARAMETER")
            col1, col2 = st.columns(2)

            with col1:
                selected_type = st.selectbox(
                    "ENSO Event",
                    ["Modoki", "Konvensional"],
                    key="hazard_type"
                )

            with col2:
                selected_season = st.selectbox(
                    "Season",
                    ["Annual Seasonal Average", "JJA", "SON"],
                    key="hazard_season"
                )
        st.write("")

        # =================================================
        # SELECT SCORE
        # =================================================
        score_mapping = {
            "Annual Seasonal Average": "skor_akhir",
            "JJA": "skor_JJA",
            "SON": "skor_SON"
        }

        score_column = score_mapping[selected_season]

        # =================================================
        # JOIN SHAPEFILE
        # =================================================
        map_df = hazard_df[
            hazard_df["tipe"] == selected_type
        ].copy()

        map_df["key"] = map_df["kab_kota"].apply(
            normalize_region
        )

        boundary = jatim.copy()

        boundary["key"] = boundary["NAME_2"].apply(
            normalize_region
        )

        merged_hazard = boundary.merge(
            map_df,
            on="key",
            how="left"
        )

        # =================================================
        # METRICS
        # =================================================
        if selected_season == "Annual Seasonal Average":

            low_count = (
                merged_hazard["kelas"] == "Rendah"
            ).sum()

            moderate_count = (
                merged_hazard["kelas"] == "Sedang"
            ).sum()

            high_count = (
                merged_hazard["kelas"] == "Tinggi"
            ).sum()

        else:

            # Untuk JJA/SON, skor ditampilkan secara kontinu.
            # Kelas tercile pada CSV merupakan kelas skor akhir,
            # bukan kelas musim individual.
            low_count = moderate_count = high_count = 0

        with st.container(border=True):
            st.caption("RINGKASAN JUMLAH WILAYAH")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Low Hazard",
                    low_count
                )

            with col2:
                st.metric(
                    "Moderate Hazard",
                    moderate_count
                )

            with col3:
                st.metric(
                    "High Hazard",
                    high_count
                )

        st.write("")

        # =================================================
        # MAP
        # =================================================
        if selected_season == "Annual Seasonal Average":

            fig_hazard = px.choropleth(
                merged_hazard,
                geojson=merged_hazard.__geo_interface__,
                locations=merged_hazard["GID_2"],
                featureidkey="properties.GID_2",
                color="kelas",
                hover_name="NAME_2",

                hover_data={
                    "tipe": True,
                    "kelas": True,
                    "skor_akhir": ":.3f",
                    "skor_JJA": ":.3f",
                    "skor_SON": ":.3f",
                    "frekuensi_JJA": ":.2f",
                    "frekuensi_SON": ":.2f",
                    "SPI_rerata_JJA": ":.2f",
                    "SPI_rerata_SON": ":.2f",
                    "anomali_CDD_JJA": ":.2f",
                    "anomali_CDD_SON": ":.2f",
                    "GID_2": False,
                    "key": False
                },

                color_discrete_map={
                    "Rendah": "#E5F2E9",
                    "Sedang": "#F4C95D",
                    "Tinggi": "#D1493F"
                },

                category_orders={
                    "kelas": ["Rendah", "Sedang", "Tinggi"]
                }
            )

        else:

            fig_hazard = px.choropleth(
                merged_hazard,
                geojson=merged_hazard.__geo_interface__,
                locations=merged_hazard["GID_2"],
                featureidkey="properties.GID_2",
                color=score_column,
                hover_name="NAME_2",

                hover_data={
                    "tipe": True,
                    "kelas": True,
                    "skor_akhir": ":.3f",
                    "skor_JJA": ":.3f",
                    "skor_SON": ":.3f",
                    "frekuensi_JJA": ":.2f",
                    "frekuensi_SON": ":.2f",
                    "SPI_rerata_JJA": ":.2f",
                    "SPI_rerata_SON": ":.2f",
                    "anomali_CDD_JJA": ":.2f",
                    "anomali_CDD_SON": ":.2f",
                    "GID_2": False,
                    "key": False
                },

                color_continuous_scale=[
                    "#F5C77E",
                    "#E84908",
                    "#800000"
                ]
            )

            fig_hazard.update_coloraxes(
                colorbar_title="Hazard Score"
            )

        # =================================================
        # MAP LAYOUT (DI DALAM CARD INTERAKTIF)
        # =================================================
        fig_hazard.update_geos(
            fitbounds="locations",
            visible=False,
            bgcolor="rgba(0,0,0,0)"
        )

        fig_hazard.update_layout(
            height=650,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#E8EDF3"),
            margin=dict(l=0, r=0, t=45, b=0),
            title=dict(
                text=f"{selected_type} · {selected_season}",
                x=0.02,
                font=dict(size=18)
            ),
            legend=dict(
                title="Hazard Class",
                bgcolor="rgba(11, 23, 38, 0.75)",
                bordercolor="#2D4663",
                borderwidth=1
            )
        )

        with st.container(border=True):
            st.markdown('<div class="map-card-marker"></div>', unsafe_allow_html=True)

            head_l, head_r = st.columns([4, 1])
            with head_l:
                st.caption("INTERACTIVE CHOROPLETH MAP · SCROLL TO ZOOM · HOVER FOR DETAILS")
            with head_r:
                with st.popover("💡 Info Peta", use_container_width=True):
                    st.markdown(f"**Mode:** {selected_type} — *{selected_season}*")
                    st.caption(
                        "Arahkan kursor ke tiap kabupaten/kota untuk melihat skor, kelas bahaya, "
                        "frekuensi, SPI rerata, dan anomali CDD."
                    )

            st.plotly_chart(
                fig_hazard,
                use_container_width=True,
                config={
                    "scrollZoom": True,
                    "displayModeBar": True
                }
            )

        # =================================================
        # REGIONAL RANKING
        # =================================================
        st.write("")
        with st.container(border=True):
            st.markdown("### Regional Hazard Ranking")

            ranking = map_df.sort_values(
                score_column,
                ascending=False
            ).reset_index(drop=True)

            ranking.index = ranking.index + 1

            ranking_display = ranking[
                [
                    "kab_kota",
                    "kelas",
                    "skor_akhir",
                    "skor_JJA",
                    "skor_SON",
                    "frekuensi_JJA",
                    "frekuensi_SON"
                ]
            ].copy()

            ranking_display.columns = [
                "Kabupaten/Kota",
                "Hazard Class",
                "Overall Score",
                "JJA Score",
                "SON Score",
                "JJA Frequency",
                "SON Frequency"
            ]

            st.dataframe(
                ranking_display.round(3),
                use_container_width=True,
                hide_index=True
            )

elif menu == "Hazard Comparison":

    st.markdown("""
    <div class="hero">
        <div class="hero-label">COMPARATIVE HAZARD · 1991—2020</div>
        <div class="hero-title">Hazard Comparison</div>
        <div class="hero-subtitle">
            Comparative analysis of meteorological drought hazard between El Niño Modoki and Conventional El Niño.
        </div>
    </div>
    """, unsafe_allow_html=True)

    hazard_file = "output/bahaya_kabkota.csv"

    if not os.path.exists(hazard_file):
        st.error("File bahaya_kabkota.csv tidak ditemukan.")
    else:
        hazard_df = pd.read_csv(hazard_file)

        # Season selector
        with st.container(border=True):
            st.caption("PERIODE ANALISIS")
            selected_season = st.selectbox(
                "Select Analysis Period",
                ["Annual Seasonal Average", "JJA", "SON"],
                key="comparison_season"
            )

        st.write("")

        score_mapping = {
            "Annual Seasonal Average": "skor_akhir",
            "JJA": "skor_JJA",
            "SON": "skor_SON"
        }

        score_col = score_mapping[selected_season]

        # Regional key
        jatim_comparison = jatim.copy()
        jatim_comparison["region_key"] = jatim_comparison["NAME_2"].apply(normalize_region)

        hazard_df["region_key"] = hazard_df["kab_kota"].apply(normalize_region)

        colors_hazard = {
            "Low": "#E5F2E9",
            "Moderate": "#F4C95D",
            "High": "#D1493F"
        }

        def create_comparison_map(enso_type, score_col, selected_season):

            df_type = hazard_df[
                hazard_df["tipe"].astype(str).str.lower() == enso_type.lower()
            ].copy()

            merged = jatim_comparison.merge(
                df_type,
                on="region_key",
                how="left"
            )

            if selected_season == "Annual Seasonal Average":

                fig = px.choropleth(
                    merged,
                    geojson=merged.geometry.__geo_interface__,
                    locations=merged.index,
                    color="kelas",
                    color_discrete_map=colors_hazard,
                    category_orders={
                        "kelas": ["Low", "Moderate", "High"]
                    },
                    hover_name="NAME_2",
                    hover_data={
                        "kelas": True,
                        "skor_akhir": ":.3f",
                        "skor_JJA": ":.3f",
                        "skor_SON": ":.3f",
                        "NAME_2": False
                    }
                )

            else:

                fig = px.choropleth(
                    merged,
                    geojson=merged.geometry.__geo_interface__,
                    locations=merged.index,
                    color=score_col,
                    color_continuous_scale=[
                        "#E5F2E9",
                        "#F4C95D",
                        "#D1493F"
                    ],
                    range_color=(
                        comparison_min,
                        comparison_max
                    ),
                    hover_name="NAME_2",
                    hover_data={
                        "kelas": True,
                        "skor_akhir": ":.3f",
                        "skor_JJA": ":.3f",
                        "skor_SON": ":.3f",
                        "NAME_2": False
                    }
                )

            fig.update_geos(
                fitbounds="locations",
                visible=False,
                bgcolor="rgba(0,0,0,0)"
            )

            fig.update_layout(
                height=520,
                margin=dict(l=0, r=0, t=15, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#E8EDF3"),
                legend=dict(
                    title=dict(text="Hazard Class"),
                    bgcolor="rgba(23,40,59,0.75)",
                    bordercolor="#293F56",
                    borderwidth=1,
                    font=dict(color="#E8EDF3")
                ),
                coloraxis_colorbar=dict(
                    title=dict(
                        text="Hazard Score",
                        font=dict(color="#E8EDF3")
                    ),
                    tickfont=dict(color="#E8EDF3")
                )
            )

            return fig, merged

        # Shared scale for JJA / SON comparison
        if selected_season != "Annual Seasonal Average":

            score_values = pd.to_numeric(
                hazard_df[score_col],
                errors="coerce"
            ).dropna()

            comparison_min = float(score_values.min())
            comparison_max = float(score_values.max())

        else:
            comparison_min = 0
            comparison_max = 1

        # Two maps
        col1, col2 = st.columns(2)

        with col1:
            with st.container(border=True):
                st.markdown('<div class="map-card-marker"></div>', unsafe_allow_html=True)
                c1_top_l, c1_top_r = st.columns([3, 1])
                with c1_top_l:
                    st.subheader("El Niño Modoki")
                with c1_top_r:
                    with st.popover("📌 Info", use_container_width=True):
                        st.caption("Peta bahaya kekeringan pada kejadian El Niño Modoki.")

                fig_modoki, data_modoki = create_comparison_map(
                    "Modoki",
                    score_col,
                    selected_season
                )

                st.plotly_chart(
                    fig_modoki,
                    use_container_width=True,
                    key="comparison_modoki"
                )

        with col2:
            with st.container(border=True):
                st.markdown('<div class="map-card-marker"></div>', unsafe_allow_html=True)
                c2_top_l, c2_top_r = st.columns([3, 1])
                with c2_top_l:
                    st.subheader("El Niño Konvensional")
                with c2_top_r:
                    with st.popover("📌 Info", use_container_width=True):
                        st.caption("Peta bahaya kekeringan pada kejadian El Niño Konvensional.")

                fig_conventional, data_conventional = create_comparison_map(
                    "Konvensional",
                    score_col,
                    selected_season
                )

                st.plotly_chart(
                    fig_conventional,
                    use_container_width=True,
                    key="comparison_conventional"
                )

        # Summary metrics
        score_modoki = pd.to_numeric(
            data_modoki[score_col],
            errors="coerce"
        )

        score_conventional = pd.to_numeric(
            data_conventional[score_col],
            errors="coerce"
        )

        mean_modoki = score_modoki.mean()
        mean_conventional = score_conventional.mean()
        difference = mean_modoki - mean_conventional

        st.divider()
        st.subheader("Comparative Summary")

        m1, m2, m3 = st.columns(3)

        m1.metric(
            "Mean Hazard Score — Modoki",
            f"{mean_modoki:.3f}"
        )

        m2.metric(
            "Mean Hazard Score — Conventional",
            f"{mean_conventional:.3f}"
        )

        m3.metric(
            "Mean Score Difference (M − C)",
            f"{difference:+.3f}"
        )

        # Comparison table
        comparison_table = pd.DataFrame({
            "Kabupaten/Kota": data_modoki["NAME_2"],
            "Modoki": score_modoki.values,
            "Konvensional": score_conventional.values
        })

        comparison_table["Difference (M − C)"] = (
            comparison_table["Modoki"] -
            comparison_table["Konvensional"]
        )

        comparison_table = comparison_table.sort_values(
            "Difference (M − C)",
            ascending=False
        )

        st.subheader("Regional Score Comparison")

        st.dataframe(
            comparison_table,
            width="stretch",
            hide_index=True
        )


elif menu == "Climate Composite":
    from config import ALPHA_LOCAL
    st.markdown("""
    <div class="hero">
        <div class="hero-label">CLIMATE COMPOSITE · 1991—2020</div>
        <div class="hero-title">Climate Composite Explorer</div>
        <div class="hero-subtitle">
            Spatial anomalies of drought indicators during ENSO events
            and their statistical significance.
        </div>
    </div>
    """, unsafe_allow_html=True)

    nc_file = "output/komposit_selisih.nc"
    csv_file = "output/ringkasan_signifikansi.csv"

    if not os.path.exists(nc_file):
        st.error("File komposit_selisih.nc tidak ditemukan.")

    elif not os.path.exists(csv_file):
        st.error("File ringkasan_signifikansi.csv tidak ditemukan.")

    else:

        # =========================
        # SELECTORS
        # =========================

        c1, c2, c3 = st.columns(3)

        with c1:
            variable_selected = st.selectbox(
                "Drought Indicator",
                ["SPI", "CDD"],
                key="composite_variable"
            )

        with c2:
            season_selected = st.selectbox(
                "Season",
                ["JJA", "SON"],
                key="composite_season"
            )

        with c3:
            contrast_selected = st.selectbox(
                "Climate Comparison",
                [
                    "Modoki − Netral",
                    "Konvensional − Netral",
                    "Modoki − Konvensional"
                ],
                key="composite_contrast"
            )

        contrast_mapping = {
            "Modoki − Netral": "MN",
            "Konvensional − Netral": "KN",
            "Modoki − Konvensional": "MK"
        }

        contrast_code = contrast_mapping[contrast_selected]

        variable_name = (
            f"{variable_selected}_{season_selected}_"
            f"{contrast_code}_selisih"
        )

        # =========================
        # LOAD NETCDF & CSV
        # =========================

        ds_composite = xr.open_dataset(nc_file)
        summary_composite = pd.read_csv(csv_file)

        try:

            if variable_name not in ds_composite:
                st.error(
                    f"Variabel {variable_name} tidak ditemukan "
                    "di NetCDF."
                )

            else:

                diff = ds_composite[variable_name]

                p_data = ds_composite[
                    f"{variable_selected}_{season_selected}_"
                    f"{contrast_code}_p"
                ]

                fdr_data = ds_composite[
                    f"{variable_selected}_{season_selected}_"
                    f"{contrast_code}_lolosFDR"
                ]

                lon = ds_composite["lon"].values
                lat = ds_composite["lat"].values

                z = diff.values
                p_values = p_data.values
                fdr_mask = fdr_data.values.astype(bool)

                # =========================
                # SIGNIFICANCE SELECTOR
                # =========================

                significance_selected = st.radio(
                    "Significance Overlay",
                    [
                        "None",
                        "Local p-value ≤ 0.05",
                        "FDR Significant"
                    ],
                    horizontal=True,
                    key="composite_significance"
                )

                # =========================
                # COLOR SCALE
                # =========================

                if contrast_code in ["MN", "KN"]:

                    if variable_selected == "SPI":
                        color_scale = "YlOrRd_r"
                        zmin, zmax = -1.5, 0

                    else:
                        color_scale = "YlOrRd"
                        zmin, zmax = 0, 20

                else:

                    if variable_selected == "SPI":
                        color_scale = "YlOrRd_r"
                        zmin, zmax = -1, 1

                    else:
                        color_scale = "YlOrRd"
                        zmin, zmax = -20, 20

                # =========================
                # MAP
                # =========================

                fig = go.Figure()

                fig.add_trace(
                    go.Heatmap(
                        x=lon,
                        y=lat,
                        z=z,
                        colorscale=color_scale,
                        zmin=zmin,
                        zmax=zmax,
                        colorbar=dict(
                            title=dict(
                                text=(
                                    "SPI-3 Difference"
                                    if variable_selected == "SPI"
                                    else "CDD Difference (days)"
                                ),
                                font=dict(color="#E8EDF3")
                            ),
                            tickfont=dict(color="#E8EDF3")
                        ),
                        hovertemplate=(
                            "Longitude: %{x:.2f}<br>"
                            "Latitude: %{y:.2f}<br>"
                            "Difference: %{z:.3f}"
                            "<extra></extra>"
                        )
                    )
                )

                # =========================
                # SIGNIFICANCE POINTS
                # =========================

                if significance_selected == "Local p-value ≤ 0.05":

                    sig_mask = (
                        (p_values <= ALPHA_LOCAL)
                        & np.isfinite(z)
                    )

                    yy, xx = np.where(sig_mask)

                    fig.add_trace(
                        go.Scatter(
                            x=lon[xx],
                            y=lat[yy],
                            mode="markers",
                            marker=dict(
                                size=3,
                                color="#737373"
                            ),
                            name="Local Significance",
                            hoverinfo="skip"
                        )
                    )

                elif significance_selected == "FDR Significant":

                    sig_mask = (
                        fdr_mask
                        & np.isfinite(z)
                    )

                    yy, xx = np.where(sig_mask)

                    fig.add_trace(
                        go.Scatter(
                            x=lon[xx],
                            y=lat[yy],
                            mode="markers",
                            marker=dict(
                                size=4,
                                color="black"
                            ),
                            name="FDR Significant",
                            hoverinfo="skip"
                        )
                    )

                # =========================
                # DISTRICT BOUNDARIES
                # =========================

                for geom in jatim.geometry:

                    if geom is None:
                        continue

                    boundaries = (
                        [geom]
                        if geom.geom_type == "Polygon"
                        else list(geom.geoms)
                        if geom.geom_type == "MultiPolygon"
                        else []
                    )

                    for polygon in boundaries:

                        coords = list(polygon.exterior.coords)

                        fig.add_trace(
                            go.Scatter(
                                x=[p[0] for p in coords],
                                y=[p[1] for p in coords],
                                mode="lines",
                                line=dict(
                                    color="#E8EDF3",
                                    width=0.6
                                ),
                                hoverinfo="skip",
                                showlegend=False
                            )
                        )

                        for interior in polygon.interiors:

                            coords = list(interior.coords)

                            fig.add_trace(
                                go.Scatter(
                                    x=[p[0] for p in coords],
                                    y=[p[1] for p in coords],
                                    mode="lines",
                                    line=dict(
                                        color="#E8EDF3",
                                        width=0.4
                                    ),
                                    hoverinfo="skip",
                                    showlegend=False
                                )
                            )

                # =========================
                # LAYOUT
                # =========================

                fig.update_layout(
                    height=650,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#E8EDF3"),
                    margin=dict(l=10, r=10, t=40, b=10),
                    title=dict(
                        text=(
                            f"{variable_selected} · "
                            f"{season_selected} · "
                            f"{contrast_selected}"
                        ),
                        x=0.02,
                        font=dict(size=17)
                    ),
                    xaxis=dict(
                        title="Longitude",
                        gridcolor="#293F56",
                        zeroline=False
                    ),
                    yaxis=dict(
                        title="Latitude",
                        gridcolor="#293F56",
                        zeroline=False,
                        scaleanchor="x",
                        scaleratio=1
                    )
                )

                with st.container(border=True):
                    st.markdown('<div class="map-card-marker"></div>', unsafe_allow_html=True)
                    top_l, top_r = st.columns([4, 1])
                    with top_l:
                        st.caption("COMPOSITE ANOMALY MAP · SIGNIFICANCE OVERLAY READY")
                    with top_r:
                        with st.popover("💡 Info", use_container_width=True):
                            st.markdown(f"**Indikator:** `{variable_selected}` ({season_selected})")
                            st.markdown(f"**Kontras:** {contrast_selected}")
                            st.caption(f"Overlay aktif: **{significance_selected}**.")

                    st.plotly_chart(
                        fig,
                        use_container_width=True,
                        config={
                            "scrollZoom": True,
                            "displayModeBar": True
                        }
                    )

                # =========================
                # SIGNIFICANCE SUMMARY
                # =========================

                selected_summary = summary_composite[
                    (summary_composite["variabel"] == variable_selected)
                    & (summary_composite["musim"] == season_selected)
                    & (summary_composite["kontras"] == contrast_selected)
                ]

                st.divider()
                st.subheader("Statistical Summary")

                if not selected_summary.empty:

                    row = selected_summary.iloc[0]

                    m1, m2, m3 = st.columns(3)

                    m1.metric(
                        "Mean Difference",
                        f"{row['rata2_selisih']:.3f}"
                    )

                    m2.metric(
                        "Local Significant Grid",
                        f"{row['persen_sel_p_lokal']:.1f}%"
                    )

                    m3.metric(
                        "FDR Significant Grid",
                        f"{row['persen_sel_lolos_FDR']:.1f}%"
                    )

                st.caption(
                    "Local significance is based on permutation testing. "
                    "FDR significance represents grid cells passing "
                    "multiple-testing correction."
                )

        finally:
            ds_composite.close()


elif menu == "Regional Analysis":

    st.title("Regional Drought Analysis")
    st.caption("District-level drought characteristics across ENSO conditions.")

    hazard_file = "output/bahaya_kabkota.csv"

    if not os.path.exists(hazard_file):
        st.error("File bahaya_kabkota.csv tidak ditemukan.")

    else:

        df_regional = pd.read_csv(hazard_file)

        # =========================
        # SELECTORS
        # =========================

        col1, col2 = st.columns(2)

        with col1:
            selected_region = st.selectbox(
                "Kabupaten/Kota",
                sorted(df_regional["kab_kota"].dropna().unique()),
                key="regional_region"
            )

        with col2:
            selected_enso = st.selectbox(
                "ENSO Type",
                ["Modoki", "Konvensional"],
                key="regional_enso"
            )

        df_selected = df_regional[
            (df_regional["kab_kota"] == selected_region)
            & (df_regional["tipe"] == selected_enso)
        ].copy()

        if df_selected.empty:

            st.warning("Data wilayah tidak ditemukan.")

        else:

            row = df_selected.iloc[0]

            # =========================
            # METRICS
            # =========================

            st.subheader("Regional Hazard Profile")

            m1, m2, m3, m4 = st.columns(4)

            m1.metric(
                "Hazard Score",
                f"{row['skor_akhir']:.3f}"
            )

            m2.metric(
                "Hazard Class",
                str(row["kelas"])
            )

            m3.metric(
                "Mean SPI-3",
                f"{row['SPI_rerata_JJA']:.3f}"
            )

            m4.metric(
                "CDD Anomaly",
                f"{row['anomali_CDD_JJA']:.2f} days"
            )

            # =========================
            # SEASONAL PROFILE
            # =========================

            st.divider()
            st.subheader("Seasonal Hazard Profile")

            seasonal_data = pd.DataFrame({
                "Season": ["JJA", "SON"],
                "Hazard Score": [
                    row["skor_JJA"],
                    row["skor_SON"]
                ]
            })

            fig_season = px.bar(
                seasonal_data,
                x="Season",
                y="Hazard Score",
                color="Season",
                color_discrete_map={
                    "JJA": "#F4A261",
                    "SON": "#4E79A7"
                },
                text_auto=".3f"
            )

            fig_season.update_layout(
                height=400,
                paper_bgcolor="#0B1726",
                plot_bgcolor="#17283B",
                font=dict(color="white"),
                showlegend=False,
                yaxis=dict(
                    title="Hazard Score",
                    gridcolor="#30465C"
                ),
                xaxis=dict(
                    title="Season"
                )
            )

            st.plotly_chart(
                fig_season,
                width="stretch"
            )

            # =========================
            # REGIONAL RANKING
            # =========================

            st.divider()
            st.subheader("Regional Hazard Ranking")

            ranking = df_regional[
                df_regional["tipe"] == selected_enso
            ].copy()

            ranking = ranking.sort_values(
                "skor_akhir",
                ascending=False
            ).reset_index(drop=True)

            ranking["Rank"] = ranking.index + 1

            ranking["Selected"] = (
                ranking["kab_kota"] == selected_region
            )

            ranking["skor_akhir"] = ranking["skor_akhir"].round(3)

            ranking_display = ranking[
                [
                    "Rank",
                    "kab_kota",
                    "skor_akhir",
                    "kelas",
                    "Selected"
                ]
            ]

            st.dataframe(
                ranking_display,
                width="stretch",
                hide_index=True
            )

            # =========================
            # REGIONAL INTERPRETATION
            # =========================

            st.divider()
            st.subheader("Regional Interpretation")

            rank_selected = int(
                ranking.loc[
                    ranking["kab_kota"] == selected_region,
                    "Rank"
            ].iloc[0])

            total_region = len(ranking)

            st.markdown(
                f"""
                **{selected_region}** berada pada peringkat **{rank_selected}**
                dari **{total_region} kabupaten/kota** berdasarkan skor bahaya
                kekeringan pada kondisi El Niño **{selected_enso}**.

                Kelas bahaya wilayah ini adalah **{row['kelas']}**,
                dengan skor akhir **{row['skor_akhir']:.3f}**.
                """
            )


elif menu == "Spatial Characteristics":

    st.title("Spatial Characteristics")
    st.caption("Spatial distribution and regional concentration of meteorological drought hazard.")

    hazard_file = "output/bahaya_kabkota.csv"

    if not os.path.exists(hazard_file):
        st.error("File bahaya_kabkota.csv tidak ditemukan.")

    else:

        spatial_df = pd.read_csv(hazard_file)

        # =========================
        # SELECTORS
        # =========================

        col1, col2 = st.columns(2)

        with col1:
            selected_enso_spatial = st.selectbox(
                "ENSO Type",
                ["Modoki", "Konvensional"],
                key="spatial_enso"
            )

        with col2:
            selected_period_spatial = st.selectbox(
                "Analysis Period",
                ["Annual Seasonal Average", "JJA", "SON"],
                key="spatial_period"
            )

        score_mapping_spatial = {
            "Annual Seasonal Average": "skor_akhir",
            "JJA": "skor_JJA",
            "SON": "skor_SON"
        }

        selected_score_spatial = score_mapping_spatial[
            selected_period_spatial
        ]

        # =========================
        # FILTER DATA
        # =========================

        filtered_spatial = spatial_df[
            spatial_df["tipe"] == selected_enso_spatial
        ].copy()

        filtered_spatial[selected_score_spatial] = pd.to_numeric(
            filtered_spatial[selected_score_spatial],
            errors="coerce"
        )

        filtered_spatial = filtered_spatial.dropna(
            subset=[selected_score_spatial]
        )

        filtered_spatial = filtered_spatial.sort_values(
            selected_score_spatial,
            ascending=False
        )

        # =========================
        # SUMMARY METRICS
        # =========================

        mean_score = filtered_spatial[selected_score_spatial].mean()
        max_score = filtered_spatial[selected_score_spatial].max()
        min_score = filtered_spatial[selected_score_spatial].min()

        highest_region = filtered_spatial.iloc[0]["kab_kota"]
        lowest_region = filtered_spatial.iloc[-1]["kab_kota"]

        st.subheader("Spatial Summary")

        m1, m2, m3 = st.columns(3)

        m1.metric(
            "Mean Hazard Score",
            f"{mean_score:.3f}"
        )

        m2.metric(
            "Highest Score",
            f"{max_score:.3f}",
            highest_region
        )

        m3.metric(
            "Lowest Score",
            f"{min_score:.3f}",
            lowest_region
        )

        # =========================
        # SCORE DISTRIBUTION
        # =========================

        st.divider()
        st.subheader("Hazard Score Distribution")

        fig_dist = px.histogram(
            filtered_spatial,
            x=selected_score_spatial,
            nbins=10,
            color_discrete_sequence=["#F4A261"],
            labels={
                selected_score_spatial: "Hazard Score",
                "count": "Number of Regions"
            }
        )

        fig_dist.update_layout(
            height=380,
            paper_bgcolor="#0B1726",
            plot_bgcolor="#17283B",
            font=dict(color="white"),
            xaxis=dict(
                title="Hazard Score",
                gridcolor="#30465C"
            ),
            yaxis=dict(
                title="Number of Regions",
                gridcolor="#30465C"
            )
        )

        st.plotly_chart(
            fig_dist,
            width="stretch"
        )

        # =========================
        # SPATIAL DISTRIBUTION
        # =========================

        st.divider()
        st.subheader("Spatial Distribution of Hazard Scores")

        spatial_map = jatim.copy()

        spatial_map["region_key"] = spatial_map["NAME_2"].apply(
            normalize_region
        )

        filtered_spatial["region_key"] = filtered_spatial[
            "kab_kota"
        ].apply(normalize_region)

        spatial_map = spatial_map.merge(
            filtered_spatial,
            on="region_key",
            how="left"
        )

        # Representative point for each district/city
        spatial_map["representative_point"] = spatial_map.geometry.apply(
            lambda geom: geom.representative_point()
            if geom is not None else None
        )

        spatial_map["longitude"] = spatial_map[
            "representative_point"
        ].apply(
            lambda p: p.x if p is not None else np.nan
        )

        spatial_map["latitude"] = spatial_map[
            "representative_point"
        ].apply(
            lambda p: p.y if p is not None else np.nan
        )

        spatial_map = spatial_map.dropna(
            subset=[
                "longitude",
                "latitude",
                selected_score_spatial
            ]
        )

        fig_spatial = px.scatter(
            spatial_map,
            x="longitude",
            y="latitude",
            color=selected_score_spatial,
            size=selected_score_spatial,
            size_max=24,
            color_continuous_scale=[
                "#E5F2E9",
                "#F4C95D",
                "#D1493F"
            ],
            hover_name="NAME_2",
            hover_data={
                selected_score_spatial: ":.3f",
                "longitude": ":.3f",
                "latitude": ":.3f"
            }
        )

        # District boundary
        for geom in jatim.geometry:

            if geom is None:
                continue

            boundaries = (
                [geom]
                if geom.geom_type == "Polygon"
                else list(geom.geoms)
                if geom.geom_type == "MultiPolygon"
                else []
            )

            for polygon in boundaries:

                coords = list(polygon.exterior.coords)

                fig_spatial.add_trace(
                    go.Scatter(
                        x=[p[0] for p in coords],
                        y=[p[1] for p in coords],
                        mode="lines",
                        line=dict(
                            color="rgba(220,230,240,0.45)",
                            width=0.6
                        ),
                        hoverinfo="skip",
                        showlegend=False
                    )
                )

        fig_spatial.update_layout(
            height=600,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="white"),
            margin=dict(l=10, r=10, t=30, b=10),
            xaxis=dict(
                title="Longitude",
                gridcolor="#30465C"
            ),
            yaxis=dict(
                title="Latitude",
                gridcolor="#30465C",
                scaleanchor="x",
                scaleratio=1
            ),
            coloraxis_colorbar=dict(
                title=dict(
                    text="Hazard Score",
                    font=dict(color="white")
                ),
                tickfont=dict(color="white")
            )
        )

        with st.container(border=True):
            st.markdown('<div class="map-card-marker"></div>', unsafe_allow_html=True)
            sp_l, sp_r = st.columns([4, 1])
            with sp_l:
                st.caption("PROPORTIONAL POINT MAP · REPRESENTATIVE COORDINATES PER REGION")
            with sp_r:
                with st.popover("💡 Info", use_container_width=True):
                    st.markdown(f"**ENSO:** {selected_enso_spatial}")
                    st.markdown(f"**Periode:** {selected_period_spatial}")
                    st.caption("Ukuran & warna titik mewakili skor bahaya di titik representatif tiap wilayah.")

            st.plotly_chart(
                fig_spatial,
                use_container_width=True
            )

        # =========================
        # TOP 10 REGIONS
        # =========================

        st.divider()
        st.subheader("Top 10 Regions by Hazard Score")

        top10_spatial = filtered_spatial.head(10).copy()

        fig_top10 = px.bar(
            top10_spatial,
            x=selected_score_spatial,
            y="kab_kota",
            orientation="h",
            color=selected_score_spatial,
            color_continuous_scale=[
                "#E5F2E9",
                "#F4C95D",
                "#D1493F"
            ],
            text_auto=".3f"
        )

        fig_top10.update_layout(
            height=500,
            paper_bgcolor="#0B1726",
            plot_bgcolor="#17283B",
            font=dict(color="white"),
            yaxis=dict(
                title="",
                autorange="reversed"
            ),
            xaxis=dict(
                title="Hazard Score",
                gridcolor="#30465C"
            )
        )

        st.plotly_chart(
            fig_top10,
            width="stretch"
        )

        # =========================
        # COMPLETE RANKING
        # =========================

        st.divider()
        st.subheader("Complete Regional Distribution")

        ranking_spatial = filtered_spatial[
            [
                "kab_kota",
                selected_score_spatial,
                "kelas"
            ]
        ].copy()

        ranking_spatial.insert(
            0,
            "Rank",
            range(1, len(ranking_spatial) + 1)
        )

        ranking_spatial = ranking_spatial.rename(
            columns={
                "kab_kota": "Kabupaten/Kota",
                selected_score_spatial: "Hazard Score",
                "kelas": "Hazard Class"
            }
        )

        st.dataframe(
            ranking_spatial.round(3),
            width="stretch",
            hide_index=True
        )

# =========================
# PARTIAL CORRELATION
# =========================
elif menu == "Partial Correlation":

    st.markdown("""
    <div class="hero">
        <div class="hero-label">CLIMATE RELATIONSHIP · 1991—2020</div>
        <div class="hero-title">Partial Correlation Explorer</div>
        <div class="hero-subtitle">
            Spatial relationship between ENSO indices and meteorological drought
            indicators, controlling for DMI.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # =====================================================
    # MAP SELECTION
    # =====================================================
    c1, c2, c3 = st.columns(3)

    with c1:
        index_selected = st.selectbox(
            "ENSO Index",
            ["EMI", "Niño3.4"],
            key="pc_index"
        )

    with c2:
        variable_selected = st.selectbox(
            "Drought Indicator",
            ["SPI-3", "CDD"],
            key="pc_variable"
        )

    with c3:
        season_selected = st.selectbox(
            "Season",
            ["JJA", "SON"],
            key="pc_season"
        )

    # =====================================================
    # SIGNIFICANCE OPTION
    # =====================================================
    significance_option = st.selectbox(
        "Significance overlay",
        [
            "None",
            "Local significance (p ≤ 0.05)",
            "FDR significance (q ≤ 0.05)"
        ],
        key="pc_significance"
    )

    st.markdown("---")

    # =====================================================
    # VARIABLE NAME
    # =====================================================
    variable_code = {
        "SPI-3": "SPI",
        "CDD": "CDD"
    }

    nc_variable = (
        f"{variable_code[variable_selected]}_"
        f"{season_selected}_"
        f"{index_selected}_r"
    )

    nc_pvalue = (
        f"{variable_code[variable_selected]}_"
        f"{season_selected}_"
        f"{index_selected}_p"
    )

    nc_path = "output/korelasi_parsial.nc"

    # =====================================================
    # BENJAMINI-HOCHBERG FDR
    # =====================================================
    def calculate_fdr_mask(p_values, alpha=0.05):

        p = np.asarray(p_values, dtype=float)

        valid = np.isfinite(p)
        p_valid = p[valid]

        mask = np.zeros(p.shape, dtype=bool)

        if len(p_valid) == 0:
            return mask

        sorted_p = np.sort(p_valid)
        n = len(sorted_p)

        thresholds = (
            alpha * np.arange(1, n + 1) / n
        )

        passed = sorted_p <= thresholds

        if not np.any(passed):
            return mask

        cutoff = sorted_p[np.where(passed)[0][-1]]

        mask = valid & (p <= cutoff)

        return mask

    # =====================================================
    # LOAD NETCDF
    # =====================================================
    try:

        if not os.path.exists(nc_path):
            st.error(f"File NetCDF tidak ditemukan: {nc_path}")

        else:

            with xr.open_dataset(nc_path) as ds:

                correlation = ds[nc_variable].values
                p_value = ds[nc_pvalue].values

                lon = ds["lon"].values
                lat = ds["lat"].values

            lon_grid, lat_grid = np.meshgrid(lon, lat)

            valid = (
                np.isfinite(correlation)
                & np.isfinite(p_value)
            )

            # =================================================
            # SIGNIFICANCE MASK
            # =================================================
            local_mask = valid & (p_value <= 0.05)

            fdr_mask = (
                calculate_fdr_mask(p_value, alpha=0.05)
                & valid
            )

            if significance_option == "Local significance (p ≤ 0.05)":
                sig_mask = local_mask

            elif significance_option == "FDR significance (q ≤ 0.05)":
                sig_mask = fdr_mask

            else:
                sig_mask = np.zeros_like(valid, dtype=bool)

            # =================================================
            # CREATE MAP
            # =================================================
            fig = go.Figure()

            # -------------------------
            # CORRELATION GRID
            # -------------------------
            fig.add_trace(
                go.Heatmap(
                    x=lon,
                    y=lat,
                    z=np.where(valid, correlation, np.nan),

                    colorscale="RdBu",
                    zmin=-0.7,
                    zmax=0.7,
                    zmid=0,

                    colorbar=dict(
                        title=dict(text="Partial r"),
                        thickness=15,
                        len=0.78,
                        tickvals=[
                            -0.7, -0.5, -0.3, 0,
                            0.3, 0.5, 0.7
                        ]
                    ),

                    customdata=p_value,

                    hovertemplate=(
                        "<b>Partial Correlation</b><br>"
                        "Longitude: %{x:.2f}°<br>"
                        "Latitude: %{y:.2f}°<br>"
                        "r: %{z:.3f}<br>"
                        "p-value: %{customdata:.4f}"
                        "<extra></extra>"
                    ),

                    name="Correlation",
                    connectgaps=False
                )
            )

            # =================================================
            # SIGNIFICANCE POINTS
            # =================================================
            if significance_option != "None" and np.any(sig_mask):

                fig.add_trace(
                    go.Scatter(
                        x=lon_grid[sig_mask],
                        y=lat_grid[sig_mask],

                        mode="markers",

                        marker=dict(
                            size=3.5,
                            color="#FFFFFF",
                            opacity=0.85,
                            line=dict(
                                width=0.3,
                                color="#17283B"
                            )
                        ),

                        customdata=np.column_stack([
                            correlation[sig_mask],
                            p_value[sig_mask]
                        ]),

                        hovertemplate=(
                            "<b>Significant Grid Point</b><br>"
                            "Longitude: %{x:.2f}°<br>"
                            "Latitude: %{y:.2f}°<br>"
                            "Partial r: %{customdata[0]:.3f}<br>"
                            "p-value: %{customdata[1]:.4f}"
                            "<extra></extra>"
                        ),

                        name="Significant",
                        showlegend=True
                    )
                )

            # =================================================
            # DISTRICT BOUNDARIES
            # =================================================
            boundary_lon = []
            boundary_lat = []

            for geom in jatim.geometry:

                if geom is None:
                    continue

                polygons = (
                    [geom]
                    if geom.geom_type == "Polygon"
                    else list(geom.geoms)
                )

                for polygon in polygons:

                    # Exterior
                    coords = list(polygon.exterior.coords)

                    boundary_lon.extend(
                        [p[0] for p in coords]
                    )
                    boundary_lat.extend(
                        [p[1] for p in coords]
                    )

                    boundary_lon.append(None)
                    boundary_lat.append(None)

                    # Interior rings, if any
                    for ring in polygon.interiors:

                        coords = list(ring.coords)

                        boundary_lon.extend(
                            [p[0] for p in coords]
                        )
                        boundary_lat.extend(
                            [p[1] for p in coords]
                        )

                        boundary_lon.append(None)
                        boundary_lat.append(None)

            fig.add_trace(
                go.Scatter(
                    x=boundary_lon,
                    y=boundary_lat,

                    mode="lines",

                    line=dict(
                        color="#E8EDF3",
                        width=0.7
                    ),

                    hoverinfo="skip",
                    showlegend=False,
                    name="District Boundary"
                )
            )

            # =================================================
            # MAP LAYOUT
            # =================================================
            fig.update_layout(

                height=680,

                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",

                font=dict(
                    color="#E8EDF3",
                    family="DM Sans"
                ),

                margin=dict(
                    l=35,
                    r=35,
                    t=55,
                    b=35
                ),

                title=dict(
                    text=(
                        f"<b>{index_selected}</b> vs "
                        f"<b>{variable_selected}</b> "
                        f"· {season_selected}"
                    ),
                    x=0.02,
                    font=dict(size=18)
                ),

                xaxis=dict(
                    title="Longitude",
                    showgrid=True,
                    gridcolor="#263A50",
                    zeroline=False,
                    color="#91A6BB",
                    scaleanchor="y",
                    scaleratio=0.99
                ),

                yaxis=dict(
                    title="Latitude",
                    showgrid=True,
                    gridcolor="#263A50",
                    zeroline=False,
                    color="#91A6BB"
                ),

                legend=dict(
                    bgcolor="rgba(11, 23, 38, 0.75)",
                    bordercolor="#2D4663",
                    borderwidth=1
                )
            )

            # =================================================
            # DISPLAY (DI DALAM CARD INTERAKTIF)
            # =================================================
            with st.container(border=True):
                st.markdown('<div class="map-card-marker"></div>', unsafe_allow_html=True)
                pc_l, pc_r = st.columns([4, 1])
                with pc_l:
                    st.caption("PARTIAL CORRELATION MAP · DMI CONTROLLED")
                with pc_r:
                    with st.popover("💡 Info", use_container_width=True):
                        st.markdown(f"**Indeks:** {index_selected} → `{variable_selected}`")
                        st.markdown(f"**Musim:** {season_selected}")
                        st.caption(f"Overlay signifikansi: **{significance_option}**.")

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={
                        "scrollZoom": True,
                        "displayModeBar": True,
                        "modeBarButtonsToRemove": [
                            "lasso2d",
                            "select2d"
                        ]
                    }
                )

            # =================================================
            # DISPLAY
            # =================================================
            st.plotly_chart(
                fig,
                width="stretch",
                config={
                    "scrollZoom": True,
                    "displayModeBar": True,
                    "modeBarButtonsToRemove": [
                        "lasso2d",
                        "select2d"
                    ]
                }
            )

            # =================================================
            # SUMMARY
            # =================================================
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Mean Partial Correlation",
                    f"{np.nanmean(correlation):.3f}"
                )

            with col2:
                st.metric(
                    "Significant Grid Points",
                    f"{np.sum(local_mask):,}"
                )

            with col3:
                st.metric(
                    "FDR Significant Points",
                    f"{np.sum(fdr_mask):,}"
                )

            st.caption(
                "Partial correlation controls for DMI. "
                "The map displays the spatial correlation coefficient "
                "(r), with significance based on local p-values "
                "and Benjamini–Hochberg FDR correction."
            )

    except Exception as e:

        st.error(
            f"Gagal memuat peta korelasi: {e}"
        )

# =========================
# OTHER PAGES
# =========================
else:

    descriptions = {
        "Drought Hazard": "Karakteristik bahaya kekeringan meteorologis.",
        "Hazard Comparison": "Perbandingan bahaya kekeringan El Niño Modoki dan Konvensional.",
        "Climate Composite": "Analisis anomali SPI dan CDD berdasarkan tipe ENSO.",
        "Spatial Characteristics": "Karakteristik spasial SPI dan CDD pada kondisi iklim berbeda.",
        "Regional Analysis": "Analisis distribusi bahaya kekeringan per wilayah."
    }

    st.markdown(f"# {menu}")
    st.markdown(descriptions[menu])

    st.info("Section ini akan dikembangkan setelah Overview selesai.")
