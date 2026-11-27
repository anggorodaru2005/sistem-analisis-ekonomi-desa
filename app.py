        }), use_container_width=True, hide_index=True)

with tab2:
    st.subheader("Peringkat pendapatan desa")
    rank_years = sorted(historis["tahun"].dropna().astype(int).unique().tolist())
    rank_year = st.selectbox("Pilih tahun peringkat", rank_years, index=rank_years.index(2024) if 2024 in rank_years else len(rank_years)-1)
    rank = historis[(historis["tahun"] == rank_year) & (historis["desa"].isin(selected_desa))].dropna(subset=["pendapatan_ribu_rupiah"]).sort_values("pendapatan_ribu_rupiah", ascending=False).copy()
    rank.insert(0, "Peringkat", range(1, len(rank)+1))
    rank["Pendapatan (Rp)"] = rank["pendapatan_ribu_rupiah"] * 1000
    st.dataframe(rank[["Peringkat", "desa", "tahun", "Pendapatan (Rp)"]].rename(columns={"desa":"Desa","tahun":"Tahun"}), use_container_width=True, hide_index=True)
    if not rank.empty:
        fig = px.bar(rank, x="desa", y="pendapatan_ribu_rupiah",
                     labels={"desa":"Desa","pendapatan_ribu_rupiah":"Pendapatan (ribu rupiah)"},
                     title=f"Ranking pendapatan desa tahun {rank_year}")
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader("Pengelompokan karakteristik desa dengan K-Means")
    st.caption("Variabel yang digunakan: jumlah penduduk, luas wilayah, total pendapatan, dan belanja modal dari dataset profil desa.")
    cluster_features = ["jumlah_penduduk", "luas_wilayah_km2", "total_pendapatan_ribu_rupiah", "belanja_modal"]
    cl = profil[["desa"] + cluster_features].copy()
    for col in cluster_features:
        cl[col] = pd.to_numeric(cl[col], errors="coerce")
    cl = cl.dropna(subset=cluster_features)
    k = st.slider("Jumlah cluster (K)", min_value=2, max_value=min(6, len(cl)-1), value=3)
    if len(cl) > k:
        scaler = StandardScaler()
        X = scaler.fit_transform(cl[cluster_features])
        model = KMeans(n_clusters=k, random_state=42, n_init=10)
        cl["cluster"] = model.fit_predict(X).astype(str)
        sil = silhouette_score(X, cl["cluster"].astype(int))
        st.metric("Silhouette score", f"{sil:.3f}")
        fig = px.scatter(cl, x="jumlah_penduduk", y="total_pendapatan_ribu_rupiah",
                         color="cluster", hover_name="desa", size="luas_wilayah_km2",
                         labels={"jumlah_penduduk":"Jumlah penduduk","total_pendapatan_ribu_rupiah":"Total pendapatan (ribu rupiah)","cluster":"Cluster"},
                         title="Cluster desa: penduduk vs pendapatan")
        st.plotly_chart(fig, use_container_width=True)
        profile = cl.groupby("cluster")[cluster_features].mean().reset_index()
        st.write("Rata-rata karakteristik setiap cluster")
        st.dataframe(profile, use_container_width=True, hide_index=True)
        st.dataframe(cl[["desa","cluster"]].sort_values(["cluster","desa"]).rename(columns={"desa":"Desa","cluster":"Cluster"}), use_container_width=True, hide_index=True)
        st.caption("Cluster dihitung ulang berdasarkan pilihan K. Label cluster hanya kode kelompok, bukan peringkat kualitas desa.")
    else:
        st.info("Data tidak cukup untuk jumlah cluster yang dipilih.")

with tab4:
    st.subheader("Dataset historis dan profil desa")
    st.write("Data historis yang sedang ditampilkan mengikuti filter desa dan tahun di sidebar.")
    st.dataframe(filtered.sort_values(["desa","tahun"]).rename(columns={
        "desa":"Desa", "tahun":"Tahun", "pendapatan_ribu_rupiah":"Pendapatan (ribu rupiah)"
    }), use_container_width=True, hide_index=True)
    st.subheader("Catatan kualitas dan interpretasi data")
    missing_2021 = historis[(historis["tahun"] == 2021) & historis["pendapatan_ribu_rupiah"].isna()]["desa"].tolist()
    if missing_2021:
        st.write("Nilai pendapatan 2021 yang kosong:", ", ".join(missing_2021))
    st.markdown("""
    - Satuan kolom pendapatan historis adalah **ribu rupiah**.
    - Tahun 2021–2024 merupakan data historis.
    - Tahun 2025 merupakan baseline Naive yang menyalin nilai 2024.
    - Hasil clustering bergantung pada variabel dan jumlah cluster (K) yang dipilih.
    - Hubungan antarvariabel tidak otomatis menunjukkan hubungan sebab-akibat.
    """)
    st.subheader("Profil desa")
    st.dataframe(profil, use_container_width=True, hide_index=True)

st.caption("Dashboard prototipe untuk analisis data Kecamatan Cerme. Periksa kembali definisi, satuan, dan sumber data sebelum digunakan sebagai dasar keputusan resmi.")


with tab5:
    st.subheader("Rekomendasi awal pengembangan ekonomi desa")
    st.info("Rekomendasi ini merupakan indikasi awal berbasis komposisi pendapatan, penduduk, kepadatan, dan belanja pada dataset. Rekomendasi bukan keputusan otomatis; perlu divalidasi dengan kondisi lapangan, potensi lokal, dan aspirasi warga.")

    rec = profil.copy()
    numeric_cols = ["jumlah_penduduk", "kepadatan_penduduk", "pades_ribu_rupiah", "transfer_ribu_rupiah", "lain_lain_ribu_rupiah", "total_pendapatan_ribu_rupiah", "belanja_modal", "belanja_barang_jasa", "belanja_pegawai"]
    for col in numeric_cols:
        rec[col] = pd.to_numeric(rec[col], errors="coerce")
    rec["porsi_pad"] = rec["pades_ribu_rupiah"] / rec["total_pendapatan_ribu_rupiah"].replace(0, np.nan) * 100
    rec["porsi_transfer"] = rec["transfer_ribu_rupiah"] / rec["total_pendapatan_ribu_rupiah"].replace(0, np.nan) * 100
    rec["porsi_modal"] = rec["belanja_modal"] / (rec["belanja_modal"] + rec["belanja_barang_jasa"] + rec["belanja_pegawai"]).replace(0, np.nan) * 100

    def make_recommendation(row):
        items = []
        if pd.notna(row["porsi_pad"]) and row["porsi_pad"] < 5:
            items.append("Petakan aset dan potensi usaha desa; evaluasi peluang peningkatan PADes secara realistis tanpa membebani warga.")
        if pd.notna(row["porsi_transfer"]) and row["porsi_transfer"] >= 85:
            items.append("Susun strategi diversifikasi sumber pendapatan desa dan tingkatkan kapasitas pengelolaan unit usaha/BUM Desa bila layak.")
        if pd.notna(row["porsi_modal"]) and row["porsi_modal"] < 30:
            items.append("Tinjau kebutuhan infrastruktur dan sarana produktif melalui musyawarah desa serta evaluasi manfaat belanja modal.")
        if pd.notna(row["kepadatan_penduduk"]) and row["kepadatan_penduduk"] >= 2000:
            items.append("Prioritaskan pemetaan kebutuhan layanan dasar, sanitasi, drainase, dan akses ekonomi sesuai kondisi lingkungan setempat.")
        if pd.notna(row["jumlah_penduduk"]) and row["jumlah_penduduk"] >= 4000:
            items.append("Pertimbangkan program ekonomi yang menyerap tenaga kerja dan menjangkau kelompok warga secara luas.")
        if not items:
            items.append("Pertahankan pemantauan pendapatan dan belanja; identifikasi potensi unggulan desa melalui pendataan usaha, aset, dan kebutuhan warga.")
        return items

    rec["rekomendasi"] = rec.apply(make_recommendation, axis=1)
    rec["ringkasan_indikator"] = rec.apply(
        lambda r: f"PADes {r['porsi_pad']:.1f}% | Transfer {r['porsi_transfer']:.1f}% | Belanja modal {r['porsi_modal']:.1f}%"
        if pd.notna(r["porsi_pad"]) and pd.notna(r["porsi_transfer"]) and pd.notna(r["porsi_modal"]) else "Indikator tidak lengkap", axis=1
    )

    rec_village = st.selectbox("Pilih desa untuk melihat rekomendasi", sorted(rec["desa"].dropna().unique()), key="recommendation_village")
    row = rec[rec["desa"] == rec_village].iloc[0]
    m1, m2, m3 = st.columns(3)
    m1.metric("Porsi PADes", f"{row['porsi_pad']:.1f}%" if pd.notna(row['porsi_pad']) else "—")
    m2.metric("Porsi transfer", f"{row['porsi_transfer']:.1f}%" if pd.notna(row['porsi_transfer']) else "—")
    m3.metric("Porsi belanja modal", f"{row['porsi_modal']:.1f}%" if pd.notna(row['porsi_modal']) else "—")
    st.markdown(f"**Rekomendasi untuk Desa {rec_village}**")
    for i, item in enumerate(row["rekomendasi"], start=1):
        st.markdown(f"{i}. {item}")
    st.caption("Porsi dihitung dari data profil pada CSV. Belanja modal dibandingkan dengan total tiga kategori belanja yang tersedia (pegawai, barang/jasa, dan modal); belanja tak terduga tidak masuk penyebut.")

    st.subheader("Ringkasan rekomendasi seluruh desa")
    rec_table = rec[["desa", "porsi_pad", "porsi_transfer", "porsi_modal"]].copy()
    rec_table["Rekomendasi awal"] = rec["rekomendasi"].apply(lambda x: " ".join(x))
    rec_table = rec_table.rename(columns={"desa":"Desa", "porsi_pad":"PADes (%)", "porsi_transfer":"Transfer (%)", "porsi_modal":"Belanja modal (%)"})
    st.dataframe(rec_table.round(1), use_container_width=True, hide_index=True)

