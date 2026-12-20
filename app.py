import os
import requests
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="CERME ANALYTICS",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_URL = os.getenv("CERME_API_URL", "http://127.0.0.1:8000/api").rstrip("/")
PURPLE = "#9B78F5"
PLOT_TEMPLATE = "plotly_dark"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');
:root { --bg:#09080e; --panel:#15131c; --line:#302b39; --purple:#a78bfa; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background: radial-gradient(ellipse at 70% -15%, #291747 0%, #0c0a12 42%, #08080b 78%); color:#f6f4fa; }
[data-testid="stSidebar"] { background:#0d0b12; border-right:1px solid #2b2633; }
[data-testid="stSidebar"] .block-container { padding-top:1.6rem; }
.block-container { padding-top:1.8rem; max-width:1600px; }
h1,h2,h3 { font-family:'Manrope',sans-serif; letter-spacing:-.035em; }
h1 { font-weight:800; }
.eyebrow { color:#bda4ef; font-size:.72rem; font-weight:800; letter-spacing:.16em; text-transform:uppercase; }
.hero { background:linear-gradient(112deg,#191124,#251538 58%,#3a2059); border:1px solid #4a3762; border-radius:20px; padding:2.2rem 2.5rem; margin:.8rem 0 1.5rem; box-shadow:0 18px 65px #0006; }
.hero h1 { font-size:clamp(2.2rem,4vw,3.7rem); line-height:1.05; margin:.7rem 0; }
.hero h1 span { color:#c4a7ff; }
.hero p { color:#c5bbd1; max-width:680px; line-height:1.7; }
.metric-card { background:linear-gradient(145deg,#191720,#121117); border:1px solid #332d3c; border-radius:14px; padding:1rem 1.15rem; min-height:126px; }
.metric-label { color:#aaa2b3; font-size:.8rem; }
.metric-value { color:#fff; font-family:'Manrope',sans-serif; font-size:1.65rem; font-weight:800; margin:.35rem 0 .2rem; }
.metric-note { color:#81798b; font-size:.72rem; }
.panel { background:linear-gradient(145deg,#17151d,#111116); border:1px solid #302b36; border-radius:14px; padding:1rem 1.2rem; }
.small-muted { color:#a59cac; font-size:.85rem; }
div[data-testid="stDataFrame"] { border:1px solid #302b36; border-radius:10px; overflow:hidden; }
.stButton>button, .stDownloadButton>button { border-radius:9px; border:1px solid #7355a8; }
footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)

def api(path, params=None):
    try:
        response = requests.get(f"{API_URL}/{path.lstrip('/')}", params=params, timeout=12)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f"Tidak dapat terhubung ke FastAPI ({API_URL}). Pastikan backend sudah berjalan. Detail: {exc}")
        st.stop()

def money(value, compact=False):
    if value is None or pd.isna(value):
        return "—"
    value = float(value)
    if compact:
        return f"Rp {value/1_000_000:,.2f} jt".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"Rp {value:,.0f}".replace(",", ".")

def metric(label, value, note):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True,
    )

def style_fig(fig, height=360):
    fig.update_layout(
        template=PLOT_TEMPLATE, height=height, margin=dict(l=15,r=15,t=35,b=15),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#ddd6e7"),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,.08)", zerolinecolor="rgba(255,255,255,.08)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,.08)", zerolinecolor="rgba(255,255,255,.08)")
    return fig

with st.sidebar:
    st.markdown("## 🟣 CERME")
    st.caption("ANALYTICS · VILLAGE INTELLIGENCE")
    st.divider()
    page = st.radio(
        "WORKSPACE",
        ["Overview", "Analisis Interaktif", "Perbandingan Desa", "Peringkat Desa",
         "Clustering K-Means", "Insight & Rekomendasi", "Detail Desa", "Laporan & Ekspor",
         "Data & Metodologi"],
        label_visibility="visible",
    )
    st.divider()
    health = api("health")
    st.success(f"API CONNECTED · {health.get('villages', 0)} desa")
    st.caption("Kecamatan Cerme · Kabupaten Gresik")
    st.caption("Platform 1.0 · Streamlit + FastAPI")

profile = pd.DataFrame(api("profile"))
historical = pd.DataFrame(api("historical", {"year_from": 2021, "year_to": 2025}))
overview = api("overview")
insights = api("insights")

st.markdown('<div class="eyebrow">VILLAGE ECONOMIC INTELLIGENCE SYSTEM</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero"><div class="eyebrow">KECAMATAN CERME · KABUPATEN GRESIK</div>'
    '<h1>Understand your<br><span>village economy.</span></h1>'
    '<p>Data yang lebih jelas. Potensi yang lebih terlihat. Keputusan pembangunan yang lebih terarah.</p>'
    '<div class="small-muted">INSIGHT STARTS WITH GOOD DATA · GRESIK, EAST JAVA</div></div>',
    unsafe_allow_html=True,
)

if page == "Overview":
    st.subheader("Economic snapshot")
    st.caption("Ringkasan indikator ekonomi desa berdasarkan dataset yang tersedia.")
    c1,c2,c3,c4 = st.columns(4)
    with c1: metric("Total desa", f"{overview.get('village_count', 0)}", "Dalam Kecamatan Cerme")
    with c2: metric("Rata-rata pendapatan 2024", money(overview.get("mean_2024"), True), "Per desa · ribu rupiah")
    with c3: metric("Total pendapatan 2024", money(overview.get("total_2024"), True), "Akumulasi data tersedia")
    with c4: metric("Data pendapatan tersedia", f"{overview.get('coverage_2024', 0)} / {overview.get('village_count', 0)}", "Cakupan tahun 2024")

    left,right = st.columns([1.2,1])
    with left:
        st.markdown("### Income development")
        st.caption("Rata-rata pendapatan per desa · 2021–2025")
        trend = historical.groupby("tahun", as_index=False)["pendapatan_ribu_rupiah"].mean()
        fig = px.area(trend, x="tahun", y="pendapatan_ribu_rupiah", markers=True,
                      labels={"tahun":"Tahun","pendapatan_ribu_rupiah":"Pendapatan (ribu Rp)"})
        fig.update_traces(line_color=PURPLE, fillcolor="rgba(155,120,245,.20)")
        st.plotly_chart(style_fig(fig, 350), use_container_width=True)
    with right:
        st.markdown("### Top income villages")
        year = st.selectbox("Periode ranking", [2024,2025,2023,2022,2021], index=0)
        ranking = pd.DataFrame(api("ranking", {"year":year}))
        if not ranking.empty:
            top = ranking.head(10).sort_values("pendapatan_ribu_rupiah")
            fig = px.bar(top, x="pendapatan_ribu_rupiah", y="desa", orientation="h",
                         labels={"pendapatan_ribu_rupiah":"Pendapatan (ribu Rp)","desa":"Desa"})
            fig.update_traces(marker_color=PURPLE)
            st.plotly_chart(style_fig(fig, 350), use_container_width=True)
        else:
            st.info("Belum ada data ranking pada tahun tersebut.")

    st.markdown("### Explore village data")
    search = st.text_input("Cari nama desa")
    villages = profile.copy()
    if search:
        villages = villages[villages["desa"].str.contains(search, case=False, na=False)]
    show_cols = ["desa","jumlah_penduduk","luas_wilayah_km2","total_pendapatan_ribu_rupiah"]
    st.dataframe(villages[show_cols], use_container_width=True, hide_index=True)
    a,b = st.columns(2)
    with a:
        st.markdown("### Signals worth noticing")
        high = insights.get("transfer_high") or {}
        low = insights.get("pad_low") or {}
        st.info(f"Ketergantungan transfer tertinggi: **{high.get('desa','—')}** · {high.get('value',0):.1f}%")
        st.warning(f"Kontribusi PADes terendah: **{low.get('desa','—')}** · {low.get('value',0):.1f}%")
    with b:
        st.markdown("### Data export")
        st.caption("Unduh dataset profil desa atau data historis.")
        st.download_button("⬇️ Download profil desa CSV", profile.to_csv(index=False).encode("utf-8-sig"),
                           "cerme_profile.csv", "text/csv", use_container_width=True)
        st.download_button("⬇️ Download data historis CSV", historical.to_csv(index=False).encode("utf-8-sig"),
                           "cerme_historical.csv", "text/csv", use_container_width=True)

elif page == "Analisis Interaktif":
    st.subheader("Analisis interaktif")
    years = sorted(historical["tahun"].dropna().astype(int).unique().tolist())
    selected_years = st.multiselect("Pilih tahun", years, default=years)
    all_villages = sorted(profile["desa"].dropna().unique().tolist())
    selected_villages = st.multiselect("Pilih desa", all_villages, default=all_villages)
    d = historical[
        historical["tahun"].isin(selected_years) &
        historical["desa"].isin(selected_villages)
    ]
    if not d.empty:
        c1,c2 = st.columns(2)
        with c1:
            st.markdown("#### Tren pendapatan")
            fig = px.line(d, x="tahun", y="pendapatan_ribu_rupiah", color="desa", markers=True,
                          labels={"tahun":"Tahun","pendapatan_ribu_rupiah":"Pendapatan (ribu Rp)"})
            st.plotly_chart(style_fig(fig), use_container_width=True)
        with c2:
            st.markdown("#### Distribusi pendapatan")
            fig = px.box(d, x="tahun", y="pendapatan_ribu_rupiah", color="tahun",
                         labels={"tahun":"Tahun","pendapatan_ribu_rupiah":"Pendapatan (ribu Rp)"})
            st.plotly_chart(style_fig(fig), use_container_width=True)
        st.markdown("#### Data terfilter")
        st.dataframe(d.sort_values(["tahun","desa"]), use_container_width=True, hide_index=True)
    else:
        st.info("Tidak ada data untuk kombinasi filter tersebut.")

elif page == "Perbandingan Desa":
    st.subheader("Perbandingan desa")
    chosen = st.multiselect("Pilih 2–8 desa", sorted(profile["desa"].tolist()),
                            default=sorted(profile["desa"].tolist())[:4])
    if chosen:
        p = profile[profile["desa"].isin(chosen)].copy()
        metrics = st.selectbox("Indikator", [
            "total_pendapatan_ribu_rupiah","pades_ribu_rupiah","transfer_ribu_rupiah",
            "belanja_modal","jumlah_penduduk","kepadatan_penduduk"
        ], format_func=lambda x: {
            "total_pendapatan_ribu_rupiah":"Total pendapatan",
            "pades_ribu_rupiah":"PADes","transfer_ribu_rupiah":"Pendapatan transfer",
            "belanja_modal":"Belanja modal","jumlah_penduduk":"Jumlah penduduk",
            "kepadatan_penduduk":"Kepadatan penduduk"
        }[x])
        fig = px.bar(p.sort_values(metrics, ascending=False), x="desa", y=metrics, color="desa",
                     labels={"desa":"Desa",metrics:"Nilai"})
        st.plotly_chart(style_fig(fig, 420), use_container_width=True)
        cols = ["desa", "jumlah_penduduk", "total_pendapatan_ribu_rupiah",
                "pades_ribu_rupiah", "transfer_ribu_rupiah", "belanja_modal"]
        st.dataframe(p[cols], use_container_width=True, hide_index=True)

elif page == "Peringkat Desa":
    st.subheader("Peringkat pendapatan desa")
    year = st.selectbox("Tahun", [2024,2025,2023,2022,2021], index=0)
    r = pd.DataFrame(api("ranking", {"year":year}))
    if not r.empty:
        r["pendapatan_format"] = r["pendapatan_ribu_rupiah"].map(money)
        st.dataframe(r[["peringkat","desa","tahun","pendapatan_format"]].rename(
            columns={"peringkat":"Peringkat","desa":"Desa","tahun":"Tahun","pendapatan_format":"Pendapatan"}
        ), use_container_width=True, hide_index=True)
        fig = px.bar(r.head(15).sort_values("pendapatan_ribu_rupiah"), x="pendapatan_ribu_rupiah",
                     y="desa", orientation="h", color="pendapatan_ribu_rupiah",
                     labels={"pendapatan_ribu_rupiah":"Pendapatan (ribu Rp)","desa":"Desa"},
                     color_continuous_scale="Purples")
        st.plotly_chart(style_fig(fig, 480), use_container_width=True)
    else:
        st.info("Data ranking tidak tersedia untuk tahun tersebut.")

elif page == "Clustering K-Means":
    st.subheader("Clustering K-Means")
    st.caption("Pengelompokan desa berdasarkan jumlah penduduk, luas wilayah, total pendapatan, dan belanja modal.")
    k = st.slider("Jumlah cluster (K)", 2, 6, 3)
    result = api("cluster", {"k":k})
    c1,c2 = st.columns(2)
    with c1: metric("Jumlah cluster", str(result.get("k","—")), "K-Means")
    with c2:
        score = result.get("silhouette")
        metric("Silhouette score", f"{score:.3f}" if score is not None else "—", "Evaluasi pemisahan cluster")
    clustered = pd.DataFrame(result.get("villages", []))
    if not clustered.empty:
        fig = px.scatter(clustered, x="jumlah_penduduk", y="total_pendapatan_ribu_rupiah",
                         color=clustered["cluster"].astype(str), size="belanja_modal",
                         hover_name="desa", labels={"color":"Cluster","jumlah_penduduk":"Jumlah penduduk",
                         "total_pendapatan_ribu_rupiah":"Total pendapatan"})
        st.plotly_chart(style_fig(fig, 430), use_container_width=True)
        st.dataframe(clustered, use_container_width=True, hide_index=True)
        centroids = pd.DataFrame(result.get("centroids", []))
        if not centroids.empty:
            st.markdown("#### Rata-rata karakteristik cluster")
            st.dataframe(centroids, use_container_width=True, hide_index=True)

elif page == "Insight & Rekomendasi":
    st.subheader("Insight & rekomendasi")
    high = insights.get("transfer_high") or {}
    low = insights.get("pad_low") or {}
    c1,c2 = st.columns(2)
    with c1: metric("Transfer tertinggi", high.get("desa","—"), f"{high.get('value',0):.1f}% dari pendapatan")
    with c2: metric("PADes terendah", low.get("desa","—"), f"{low.get('value',0):.1f}% dari pendapatan")
    recs = insights.get("recommendations", [])
    for rec in recs:
        with st.expander(f"🏘️ {rec['desa']} · PADes {rec.get('porsi_pad') or 0:.1f}% · Transfer {rec.get('porsi_transfer') or 0:.1f}%"):
            st.write(f"Belanja modal: {rec.get('porsi_modal') or 0:.1f}%")
            for item in rec.get("rekomendasi", []):
                st.markdown(f"- {item}")

elif page == "Detail Desa":
    st.subheader("Detail desa")
    desa = st.selectbox("Pilih desa", sorted(profile["desa"].tolist()))
    detail = api(f"village/{desa}")
    p = detail.get("profile", {})
    c1,c2,c3,c4 = st.columns(4)
    with c1: metric("Jumlah penduduk", f"{p.get('jumlah_penduduk',0):,.0f}".replace(",", "."), "Jiwa")
    with c2: metric("Luas wilayah", f"{p.get('luas_wilayah_km2',0)} km²", "Luas administratif")
    with c3: metric("Total pendapatan", money(p.get("total_pendapatan_ribu_rupiah"), True), "Ribu rupiah")
    with c4: metric("Kepadatan", f"{p.get('kepadatan_penduduk',0):,.0f}".replace(",", "."), "Jiwa per km²")
    ratios = detail.get("ratios", {})
    st.markdown("#### Komposisi pendapatan dan belanja")
    ratio_df = pd.DataFrame({"Komponen":["PADes","Transfer","Belanja modal"],
                             "Persentase":[ratios.get("pad"),ratios.get("transfer"),ratios.get("modal")]})
    fig = px.bar(ratio_df, x="Komponen", y="Persentase", color="Komponen",
                 labels={"Persentase":"Persentase (%)"})
    st.plotly_chart(style_fig(fig, 320), use_container_width=True)
    hist = pd.DataFrame(detail.get("history", []))
    if not hist.empty:
        st.markdown("#### Riwayat pendapatan")
        fig = px.line(hist, x="tahun", y="pendapatan_ribu_rupiah", markers=True,
                      labels={"tahun":"Tahun","pendapatan_ribu_rupiah":"Pendapatan (ribu Rp)"})
        fig.update_traces(line_color=PURPLE, line_width=3)
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)
        st.dataframe(hist, use_container_width=True, hide_index=True)
    st.markdown("#### Profil lengkap")
    st.dataframe(pd.DataFrame([p]).T.rename(columns={0:"Nilai"}), use_container_width=True)

elif page == "Laporan & Ekspor":
    st.subheader("Laporan & ekspor data")
    st.caption("Unduh data mentah untuk analisis lanjutan.")
    c1,c2 = st.columns(2)
    with c1:
        st.markdown("### Profil desa")
        st.write(f"{len(profile)} baris · {len(profile.columns)} kolom")
        st.download_button("⬇️ Download profil desa", profile.to_csv(index=False).encode("utf-8-sig"),
                           "cerme_profile.csv", "text/csv", use_container_width=True)
    with c2:
        st.markdown("### Data historis")
        st.write(f"{len(historical)} baris · {len(historical.columns)} kolom")
        st.download_button("⬇️ Download data historis", historical.to_csv(index=False).encode("utf-8-sig"),
                           "cerme_historical.csv", "text/csv", use_container_width=True)
    st.info("Ekspor yang tersedia pada versi ini adalah CSV. Tahun 2025 mengikuti label dan isi dataset sumber; jangan ditafsirkan sebagai prediksi tervalidasi tanpa validasi tambahan.")

elif page == "Data & Metodologi":
    st.subheader("Data & metodologi")
    st.markdown("""
    **Sumber data**
    - Dataset profil: `dataset_final_cerme.csv`.
    - Dataset historis/prediksi: `dataset_final_historis_prediksi_cerme.csv`.
    - Data diproses oleh backend FastAPI menggunakan Pandas.

    **Metode analisis**
    - Ranking: pengurutan pendapatan desa per tahun secara menurun.
    - Rasio PADes: PADes dibagi total pendapatan dikali 100%.
    - Rasio transfer: pendapatan transfer dibagi total pendapatan dikali 100%.
    - Rasio belanja modal: belanja modal dibagi total pendapatan dikali 100%.
    - Clustering: K-Means dengan fitur jumlah penduduk, luas wilayah, total pendapatan, dan belanja modal. Fitur distandardisasi menggunakan `StandardScaler`; evaluasi menggunakan silhouette score.

    **Catatan interpretasi**
    - Satuan kolom pendapatan pada dataset adalah ribu rupiah.
    - Hasil clustering bergantung pada nilai K yang dipilih.
    - Rekomendasi merupakan aturan berbasis ambang rasio yang tertulis di kode backend, bukan kesimpulan kausal.
    - Tahun 2025 mengikuti data pada file sumber dan tidak otomatis berarti prediksi yang sudah tervalidasi.
    """)
    st.markdown("#### Status dataset")
    st.write(f"- Profil: **{len(profile)} baris**, **{profile['desa'].nunique()} desa**.")
    st.write(f"- Historis: **{len(historical)} baris**.")
    st.write(f"- Rentang tahun: **{historical['tahun'].min()}–{historical['tahun'].max()}**.")
