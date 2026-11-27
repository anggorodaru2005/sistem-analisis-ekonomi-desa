import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

st.set_page_config(page_title="Dashboard Ekonomi Desa Cerme", page_icon="📊", layout="wide")

st.title("Dashboard Analisis Ekonomi Desa Kecamatan Cerme")
st.caption("Kabupaten Gresik | Analisis pendapatan, karakteristik desa, clustering, dan baseline prediksi")

@st.cache_data
def load_data():
    historis = pd.read_csv("dataset_final_historis_prediksi_cerme.csv")
    profil = pd.read_csv("dataset_final_cerme.csv")
    historis["tahun"] = pd.to_numeric(historis["tahun"], errors="coerce").astype("Int64")
    historis["pendapatan_ribu_rupiah"] = pd.to_numeric(historis["pendapatan_ribu_rupiah"], errors="coerce")
    return historis, profil

try:
    historis, profil = load_data()
except Exception as e:
    st.error("File dataset belum ditemukan. Pastikan kedua CSV berada satu folder dengan app.py.")
    st.code("dataset_final_historis_prediksi_cerme.csv\ndataset_final_cerme.csv")
    st.stop()

required_hist = {"desa", "tahun", "pendapatan_ribu_rupiah"}
required_profile = {"desa", "jumlah_penduduk", "luas_wilayah_km2", "total_pendapatan_ribu_rupiah", "belanja_modal"}
if not required_hist.issubset(historis.columns) or not required_profile.issubset(profil.columns):
    st.error("Struktur kolom CSV tidak sesuai dengan dataset proyek.")
    st.stop()

# Sidebar filters
st.sidebar.header("Filter dashboard")
desa_options = sorted(historis["desa"].dropna().unique().tolist())
selected_desa = st.sidebar.multiselect("Pilih desa", desa_options, default=desa_options)
years = sorted(historis["tahun"].dropna().astype(int).unique().tolist())
selected_years = st.sidebar.multiselect("Pilih tahun", years, default=years)

filtered = historis[
    historis["desa"].isin(selected_desa) &
    historis["tahun"].isin(selected_years)
].copy()

# Exclude 2025 from historical trend calculations; it is a naive baseline.
historical_only = filtered[filtered["tahun"] <= 2024].copy()
latest_hist = historis[historis["tahun"] == 2024].copy()
baseline_2025 = historis[historis["tahun"] == 2025].copy()

def rupiah_miliar(x):
    return f"Rp {x / 1_000_000:,.2f} miliar"

valid_latest = latest_hist["pendapatan_ribu_rupiah"].dropna()
mean_latest = valid_latest.mean() if len(valid_latest) else np.nan
sum_latest = valid_latest.sum() if len(valid_latest) else np.nan
top_latest = latest_hist.dropna(subset=["pendapatan_ribu_rupiah"]).sort_values("pendapatan_ribu_rupiah", ascending=False)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Jumlah desa", f"{profil['desa'].nunique()}")
c2.metric("Rata-rata pendapatan 2024", rupiah_miliar(mean_latest) if pd.notna(mean_latest) else "—")
c3.metric("Total pendapatan 2024", rupiah_miliar(sum_latest) if pd.notna(sum_latest) else "—")
c4.metric("Desa dengan data 2024", f"{len(valid_latest)}")

st.divider()
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Ringkasan & tren", "Peringkat desa", "Clustering K-Means", "Data & catatan", "Rekomendasi desa"])

with tab1:
    st.subheader("Perkembangan pendapatan desa")
    trend = historical_only.dropna(subset=["pendapatan_ribu_rupiah"]).groupby("tahun", as_index=False)["pendapatan_ribu_rupiah"].mean()
    if not trend.empty:
        fig = px.line(trend, x="tahun", y="pendapatan_ribu_rupiah", markers=True,
                      labels={"tahun": "Tahun", "pendapatan_ribu_rupiah": "Rata-rata pendapatan (ribu rupiah)"},
                      title="Rata-rata pendapatan per desa (2021–2024)")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Pilih tahun historis 2021–2024 untuk melihat tren.")

    st.subheader("Perbandingan pendapatan per desa")
    if not historical_only.empty:
        chosen_year = st.selectbox("Tahun untuk dibandingkan", sorted(historical_only["tahun"].dropna().astype(int).unique()), index=len(sorted(historical_only["tahun"].dropna().astype(int).unique()))-1)
        bar_data = historical_only[historical_only["tahun"] == chosen_year].dropna(subset=["pendapatan_ribu_rupiah"]).sort_values("pendapatan_ribu_rupiah", ascending=False)
        fig = px.bar(bar_data, x="desa", y="pendapatan_ribu_rupiah",
                     labels={"desa": "Desa", "pendapatan_ribu_rupiah": "Pendapatan (ribu rupiah)"},
                     title=f"Pendapatan desa tahun {chosen_year}")
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Baseline tahun 2025")
    st.warning("Nilai 2025 pada dataset merupakan baseline Naive: nilai pendapatan 2024 disalin sebagai acuan 2025. Ini bukan ramalan tren yang telah tervalidasi.")
    b = baseline_2025[baseline_2025["desa"].isin(selected_desa)].dropna(subset=["pendapatan_ribu_rupiah"])
    if not b.empty:
        st.metric("Rata-rata baseline 2025", rupiah_miliar(b["pendapatan_ribu_rupiah"].mean()))
        st.dataframe(b.sort_values("pendapatan_ribu_rupiah", ascending=False).rename(columns={
            "desa": "Desa", "tahun": "Tahun", "pendapatan_ribu_rupiah": "Pendapatan (ribu rupiah)"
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
