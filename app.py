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
# REFERENCES / DAFTAR PUSTAKA
# =========================
elif menu == "Daftar Pustaka":
    st.markdown("""
    <div class="hero">
        <div class="hero-label">SCIENTIFIC SOURCES · DATA & METHODS</div>
        <div class="hero-title">Daftar Pustaka</div>
        <div class="hero-subtitle">Sumber data, dasar teori, dan metode statistik yang digunakan dalam ENSO Drought Observatory.</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Sitasi dalam aplikasi")
    st.write(
        "Penjelasan SPI merujuk pada McKee et al. (1993) dan WMO (2012); "
        "penanganan probabilitas nol pada SPI mengacu pada Stagge et al. (2015); "
        "identifikasi El Niño Modoki mengacu pada Ashok et al. (2007); "
        "indeks hari kering berturut-turut mengacu pada Zhang et al. (2011); "
        "sedangkan pengujian berganda dan interpretasi signifikansi mengacu "
        "pada Benjamini dan Hochberg (1995) serta Wilks (2016). Dataset "
        "curah hujan yang digunakan adalah CHIRPS v3 (Funk et al., 2026)."
    )
    st.caption("Catatan: daftar berikut menggabungkan referensi yang tercantum pada draf laporan Kelompok 8 dengan rujukan metode/data yang relevan. Periksa kembali kesesuaian setiap sumber dengan sitasi yang benar-benar digunakan pada naskah final.")

    references = [
        "Alim MK, Maulana DA. 2025. Prediksi kekeringan ekstrem di Jawa Timur menggunakan Generalized Pareto Distribution (GPD). MATHunesa: Jurnal Ilmiah Matematika. 13(2):597–606. doi:10.26740/mathunesa.v13n2.p597-606.",
        "Apsari BS, Fitriani V, Yuristiawan ST. 2026. Sebaran kekeringan meteorologis dan implikasinya di Kabupaten Jember. Makalah Geografi Indonesia. 40(1):67–73. doi:10.22146/mgi.",
        "Ariefianty D, Susanto AB, Waskita AA. 2026. Spatiotemporal dynamics of El Niño Modoki impacts on East Java rainfall using EOF, BIRCH clustering, and wavelet coherence. Journal of Informatics and Vocational Education. 9(3):101–113.",
        "Ariska M, Suhadi, Supari, Irfan M, Iskandar I. 2024. Spatio-temporal variations of Indonesian rainfall and their links to Indo-Pacific modes. Atmosphere. 15(9):1036. doi:10.3390/atmos15091036.",
        "Ashok K, Behera SK, Rao SA, Weng H, Yamagata T. 2007. El Niño Modoki and its possible teleconnection. Journal of Geophysical Research: Oceans. 112(C11). doi:10.1029/2006JC003798.",
        "Avia LQ, Yulihastin E, Izzaturrahim MH, Muharsyah R, Satyawardhana H. 2023. The spatial distribution of a comprehensive drought risk index in Java, Indonesia. Kuwait Journal of Science. 50:753–760. doi:10.1016/j.kjs.2023.02.031.",
        "Benjamini Y, Hochberg Y. 1995. Controlling the false discovery rate: a practical and powerful approach to multiple testing. Journal of the Royal Statistical Society: Series B (Methodological). 57(1):289–300. doi:10.1111/j.2517-6161.1995.tb02031.x.",
        "Bimaprawira AK, Rejeki HA. 2021. Keterkaitan periodisitas curah hujan di daerah pesisir dan pegunungan provinsi Jawa Timur dengan variabilitas cuaca skala global dan regional. Jurnal Sains & Teknologi Modifikasi Cuaca. 22(2):51–59.",
        "Chang CWJ, Hsu HH, Wu CR, Sheu WJ. 2008. Interannual mode of sea level in the South China Sea and the roles of El Niño and El Niño Modoki. Geophysical Research Letters. 35(3). doi:10.1029/2007GL032562.",
        "Climate Hazards Center. 2025. CHIRPS: Rainfall Estimates from Rain Gauge and Satellite Observations, Version 3.0. UCSB. doi:10.15780/G2JQ0P.",
        "Funk C, Peterson P, Harrison L, Saldivar R, Landsfeld M, Pedreros D, Shukla S, Fink AH, Davenport F, Peterson SH, Turner W, Sonnier A, Budde M, Tabor K, Verdin J, Hauzaree ND, Naim M, Alaso D, Husak G. 2026. The Climate Hazards Center Infrared Precipitation with Stations, Version 3. Scientific Data. 13:718. doi:10.1038/s41597-026-07096-4.",
        "Iskandar I, Lestrai DO, Nur M. 2019. Impact of El Niño and El Niño Modoki events on Indonesian rainfall. Makara Journal of Science. 23(4):217–222. doi:10.7454/mss.v23i4.11517.",
        "Kurniadi A, Weller E, Min SK, Seong MG. 2021. Independent ENSO and IOD impacts on rainfall extremes over Indonesia. International Journal of Climatology. 41(6):3640–3656. doi:10.1002/joc.7040.",
        "McKee TB, Doesken NJ, Kleist J. 1993. The relationship of drought frequency and duration to time scales. Proceedings of the 8th Conference on Applied Climatology. Anaheim, California: American Meteorological Society. hlm 179–183.",
        "Nabila A, Nurdiati S, Purnaba IGP, Najib MK. 2026. Analysis of drought characteristics in West Java based on return period of consecutive dry days. Jambura Geoscience Review. 8(1):30–40. doi:10.37905/jgeosrev.v8i1.32484.",
        "Niati BS, Khakim MYN, Affandi AK. 2025. Analisis kekeringan menggunakan SDCI serta kaitannya dengan ENSO dan IOD di KHG Sungai Sibumbung–Sungai Talangrimba (2018–2020). Jurnal Penelitian Sains. 27(2b):1–10. doi:10.56064/jps.v27i2.1202.",
        "Nur’Utami MN, Hayasaka T. 2022. Interannual variability of the Indonesian rainfall and air–sea interaction over the Indo–Pacific associated with Interdecadal Pacific Oscillation phases in the dry season. Journal of the Meteorological Society of Japan. 100(1):77–97. doi:10.2151/jmsj.2022-004.",
        "Pascolini-Campbell M, Zanchettin D, Bothe O, Timmreck C, Matei D, et al. 2015. Toward a record of Central Pacific El Niño events since 1880. Theoretical and Applied Climatology. 119(1):379–389. doi:10.1007/s00704-014-1114-2.",
        "Prasetyo, Pusparini N. 2019. Respon curah hujan terhadap El Niño Modoki di Sulawesi. Jurnal Meteorologi dan Geofisika. 20(1):21–29. doi:10.31172/jmg.v20i1.517.",
        "Saji NH, Goswami BN, Vinayachandran PN, Yamagata T. 1999. A dipole mode in the tropical Indian Ocean. Nature. 401(6751):360–363. doi:10.1038/43854.",
        "Sandi YA, Harisuseno D, Lufira RD. 2024. Analisis indeks kekeringan metode standardized precipitation index (SPI) untuk pemetaan kekeringan di DAS Pekalen Kabupaten Probolinggo. JTRESDA. 4(2):1338–1347.",
        "Setiawan AM, Lee W-S, Rhee J. 2017. Spatio-temporal characteristics of Indonesian drought related to El Niño events and its predictability using the multi-model ensemble. International Journal of Climatology. 37:4700–4719. doi:10.1002/joc.5117.",
        "Stagge JH, Tallaksen LM, Gudmundsson L, Van Loon AF, Stahl K. 2015. Candidate distributions for climatological drought indices (SPI and SPEI). International Journal of Climatology. 35(13):4027–4040. doi:10.1002/joc.4267.",
        "Timmermann A, An SI, Kug JS, Jin FF, Cai W, et al. 2018. El Niño–Southern Oscillation complexity. Nature. 559:535–545. doi:10.1038/s41586-018-0252-6.",
        "Trenberth KE. 1997. The definition of El Niño. Bulletin of the American Meteorological Society. 78(12):2771–2778. doi:10.1175/1520-0477(1997)078<2771:TDOENO>2.0.CO;2.",
        "Weng H, Ashok K, Behera SK, Rao SA, Yamagata T. 2007. Impacts of recent El Niño Modoki on dry/wet conditions in the Pacific rim during boreal summer. Climate Dynamics. 29(2):113–129. doi:10.1007/s00382-007-0234-0.",
        "Wilks D. 2016. ‘The stippling shows statistically significant grid points’: How research results are routinely overstated and overinterpreted, and what to do about it. Bulletin of the American Meteorological Society. 97(12):2263–2273. doi:10.1175/BAMS-D-15-00267.1.",
        "Wilks DS. 2020. Statistical Methods in The Atmospheric Sciences. Vol. 2. Elsevier.",
        "Windari EH, Faqih A, Hermawan E. 2012. El Niño Modoki dan pengaruhnya terhadap perilaku curah hujan monsunal di Indonesia. Jurnal Meteorologi dan Geofisika. 13(3). doi:10.31172/jmg.v13i3.130.",
        "Wirahma S, Santikayasa IP, Taufik M, Renggono F. 2022. Analisis perambatan kekeringan meteorologi menuju kekeringan hidrologi di DAS Brantas Hulu, Jawa Timur. Jurnal Sains & Teknologi Modifikasi Cuaca. 23(2):53–62.",
        "World Meteorological Organization. 2012. Standardized Precipitation Index User Guide. WMO-No. 1090. Geneva: WMO.",
        "Yudi MN, Maryanto S, Efani A, Kurniawan A. 2025. Alternatif perhitungan signifikansi ENSO terhadap curah hujan: Bootstrap ganda dan triwulan penuh. Jurnal Geosaintek. 11(2):239–251. doi:10.12962/j25023659.v11i2.6396.",
        "Zhang X, Alexander L, Hegerl GC, Jones P, Tank AK, et al. 2011. Indices for monitoring changes in extremes based on daily temperature and precipitation data. Wiley Interdisciplinary Reviews: Climate Change. 2(6):851–870. doi:10.1002/wcc.147."
    ]

    search_ref = st.text_input("Cari referensi", placeholder="Ketik nama penulis, tahun, atau kata kunci...")
    filtered_refs = [r for r in references if search_ref.lower() in r.lower()] if search_ref else references
    st.caption(f"Menampilkan {len(filtered_refs)} dari {len(references)} referensi")
    for i, ref in enumerate(filtered_refs, start=1):
        st.markdown(f"{i}. {ref}")

    st.download_button(
        "⬇️ Unduh daftar pustaka (.txt)",
        data="\n\n".join(references),
        file_name="daftar_pustaka_enso_drought_observatory.txt",
        mime="text/plain",
        use_container_width=True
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
