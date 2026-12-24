from pathlib import Path
from io import BytesIO
import pandas as pd
import numpy as np
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

BASE = Path(__file__).parent / "data"
PROFILE = pd.read_csv(BASE / "dataset_final_cerme.csv")
HIST = pd.read_csv(BASE / "dataset_final_historis_prediksi_cerme.csv")

for c in PROFILE.columns:
    if c != "desa":
        PROFILE[c] = pd.to_numeric(PROFILE[c], errors="coerce")
HIST["tahun"] = pd.to_numeric(HIST["tahun"], errors="coerce").astype("Int64")
HIST["pendapatan_ribu_rupiah"] = pd.to_numeric(
    HIST["pendapatan_ribu_rupiah"], errors="coerce"
)

app = FastAPI(
    title="CERME ANALYTICS API",
    version="1.0.0",
    description="API analitik ekonomi desa Kecamatan Cerme",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://cerme-analytics.vercel.app",
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Content-Type"],
)


def records(df):
    clean = df.astype(object).where(pd.notna(df), None)
    return clean.to_dict(orient="records")

def ratios():
    d = PROFILE.copy()
    total = d["total_pendapatan_ribu_rupiah"].replace(0, np.nan)
    d["porsi_pad"] = d["pades_ribu_rupiah"] / total * 100
    d["porsi_transfer"] = d["transfer_ribu_rupiah"] / total * 100
    d["porsi_modal"] = d["belanja_modal"] / total * 100
    return d

@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "villages": int(PROFILE["desa"].nunique()),
        "historical_rows": len(HIST),
    }

@app.get("/api/overview")
def overview():
    h = HIST[HIST.tahun == 2024]
    vals = h.pendapatan_ribu_rupiah.dropna()
    return {
        "village_count": int(PROFILE.desa.nunique()),
        "historical_rows": len(HIST),
        "mean_2024": float(vals.mean()) if len(vals) else None,
        "total_2024": float(vals.sum()) if len(vals) else None,
        "coverage_2024": int(vals.size),
        "villages": int(PROFILE.desa.nunique()),
    }

@app.get("/api/historical")
def historical(year_from: int = 2021, year_to: int = 2025, villages: str | None = None):
    d = HIST[HIST.tahun.between(year_from, year_to)].copy()
    if villages:
        wanted = set(villages.split(","))
        d = d[d.desa.isin(wanted)]
    return records(d.sort_values(["tahun", "desa"]))

@app.get("/api/profile")
def profile():
    return records(PROFILE.sort_values("desa"))

@app.get("/api/ranking")
def ranking(year: int = 2024):
    d = (
        HIST[HIST.tahun == year]
        .dropna(subset=["pendapatan_ribu_rupiah"])
        .sort_values("pendapatan_ribu_rupiah", ascending=False)
        .copy()
    )
    d.insert(0, "peringkat", range(1, len(d) + 1))
    return records(d)

@app.get("/api/cluster")
def cluster(k: int = 3):
    features = [
        "jumlah_penduduk",
        "luas_wilayah_km2",
        "total_pendapatan_ribu_rupiah",
        "belanja_modal",
    ]
    d = PROFILE[["desa"] + features].dropna().copy()
    if len(d) < 3:
        return {"k": 0, "silhouette": None, "villages": [], "centroids": []}
    k = max(2, min(int(k), len(d) - 1))
    x = StandardScaler().fit_transform(d[features])
    model = KMeans(n_clusters=k, random_state=42, n_init=10)
    d["cluster"] = model.fit_predict(x).astype(int) + 1
    score = float(silhouette_score(x, d.cluster)) if d.cluster.nunique() > 1 else None
    return {
        "k": k,
        "silhouette": score,
        "villages": records(d.sort_values(["cluster", "desa"])),
        "centroids": records(d.groupby("cluster")[features].mean().reset_index()),
    }

@app.get("/api/insights")


@app.get("/api/insights")
def insights():
    d = ratios()

    # Bersihkan nilai NaN dan infinity agar aman untuk JSON
    d = d.replace([np.inf, -np.inf], np.nan)

    transfer_valid = d.dropna(subset=["porsi_transfer"])
    pad_valid = d.dropna(subset=["porsi_pad"])

    t = (
        transfer_valid.loc[transfer_valid["porsi_transfer"].idxmax()]
        if not transfer_valid.empty else None
    )
    p = (
        pad_valid.loc[pad_valid["porsi_pad"].idxmin()]
        if not pad_valid.empty else None
    )

    recommendations = []

    for _, r in d.iterrows():
        items = []

        if pd.notna(r["porsi_pad"]) and r["porsi_pad"] < 15:
            items.append(
                "Perkuat unit usaha desa dan optimalkan aset yang sudah produktif."
            )

        if pd.notna(r["porsi_transfer"]) and r["porsi_transfer"] >= 80:
            items.append(
                "Susun strategi diversifikasi pendapatan agar sumber ekonomi lebih beragam."
            )

        if pd.notna(r["porsi_modal"]) and r["porsi_modal"] >= 50:
            items.append(
                "Evaluasi manfaat dan pemeliharaan aset dari belanja modal."
            )

        if not items:
            items.append(
                "Pertahankan pengelolaan pendapatan dan evaluasi potensi usaha desa secara berkala."
            )

        recommendations.append({
            "desa": str(r["desa"]),
            "porsi_pad": float(r["porsi_pad"]) if pd.notna(r["porsi_pad"]) else None,
            "porsi_transfer": float(r["porsi_transfer"]) if pd.notna(r["porsi_transfer"]) else None,
            "porsi_modal": float(r["porsi_modal"]) if pd.notna(r["porsi_modal"]) else None,
            "rekomendasi": items,
        })

    return {
        "transfer_high": {
            "desa": str(t["desa"]),
            "value": float(t["porsi_transfer"])
        } if t is not None else None,

        "pad_low": {
            "desa": str(p["desa"]),
            "value": float(p["porsi_pad"])
        } if p is not None else None,

        "recommendations": recommendations,
    }

@app.get("/api/village/{name}")
def village(name: str):
    p = PROFILE[PROFILE.desa == name]
    if p.empty:
        return {"error": "Desa tidak ditemukan"}
    h = HIST[HIST.desa == name].sort_values("tahun")
    r = ratios()
    rr = r[r.desa == name].iloc[0]
    return {
        "profile": records(p)[0],
        "history": records(h),
        "ratios": {
            "pad": float(rr.porsi_pad) if pd.notna(rr.porsi_pad) else None,
            "transfer": float(rr.porsi_transfer) if pd.notna(rr.porsi_transfer) else None,
            "modal": float(rr.porsi_modal) if pd.notna(rr.porsi_modal) else None,
        },
    }

@app.get("/api/export.csv")
def export_csv(kind: str = Query("profile", pattern="^(profile|historical)$")):
    d = PROFILE if kind == "profile" else HIST
    buf = BytesIO(d.to_csv(index=False).encode("utf-8-sig"))
    return StreamingResponse(
        buf,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=cerme_{kind}.csv"},
    )
