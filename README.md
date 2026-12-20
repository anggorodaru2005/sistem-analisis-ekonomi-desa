# CERME ANALYTICS — Streamlit + FastAPI

Dashboard analitik ekonomi desa Kecamatan Cerme, Kabupaten Gresik. Frontend menggunakan Streamlit, backend menggunakan FastAPI, dan dataset CSV asli berada di `backend/data/`.

## Struktur folder

```text
CERME_ANALYTICS_STREAMLIT/
├── app.py
├── requirements.txt
├── README.md
└── backend/
    ├── main.py
    └── data/
        ├── dataset_final_cerme.csv
        └── dataset_final_historis_prediksi_cerme.csv
```

## Fitur dashboard

- Overview KPI dan grafik tren pendapatan.
- Analisis interaktif berdasarkan tahun dan desa.
- Perbandingan indikator antar desa.
- Ranking pendapatan desa per tahun.
- Clustering K-Means dan silhouette score.
- Insight dan rekomendasi berbasis rasio.
- Detail profil dan riwayat masing-masing desa.
- Ekspor dataset CSV.
- Halaman data dan metodologi.

## Menjalankan di Windows

Pastikan Python 3.10 atau lebih baru sudah terpasang.

### 1. Buka terminal pertama — jalankan FastAPI

Masuk ke folder proyek:

```bat
cd CERME_ANALYTICS_STREAMLIT
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
cd backend
uvicorn main:app --reload
```

FastAPI aktif di:
- API: http://127.0.0.1:8000
- Dokumentasi API: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/api/health

Biarkan terminal pertama tetap berjalan.

### 2. Buka terminal kedua — jalankan Streamlit

Dari folder utama proyek:

```bat
cd CERME_ANALYTICS_STREAMLIT
.venv\Scripts\activate
streamlit run app.py
```

Streamlit biasanya terbuka di:
- http://localhost:8501

Biarkan kedua terminal tetap berjalan selama dashboard digunakan.

## Konfigurasi alamat API

Default Streamlit menggunakan `http://127.0.0.1:8000/api`.

Jika FastAPI berjalan di alamat lain, atur environment variable sebelum menjalankan Streamlit:

```bat
set CERME_API_URL=http://127.0.0.1:8000/api
streamlit run app.py
```

## Catatan

- Kolom pendapatan pada dataset menggunakan satuan ribu rupiah.
- Data 2025 ditampilkan mengikuti isi dataset sumber; jangan menganggapnya sebagai prediksi tervalidasi tanpa pengujian tambahan.
- Peta batas administratif desa belum disertakan karena dataset yang tersedia tidak memuat koordinat atau geometri batas desa.
- Ekspor yang tersedia pada versi ini adalah CSV.
