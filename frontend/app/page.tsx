"use client";

import { useEffect, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  CartesianGrid
} from "recharts";

const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type Item = {
  desa: string;
  pendapatan_ribu_rupiah: number;
  tahun: number;
};

export default function Home() {
  const [year, setYear] = useState(2024);
  const [data, setData] = useState<Item[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    setLoading(true);
    fetch(`${API}/api/historical?year_from=${year}&year_to=${year}`)
      .then(r => {
        if (!r.ok) throw new Error("API error");
        return r.json();
      })
      .then(rows => {
        setData(rows);
        setError("");
      })
      .catch(() => setError("Gagal mengambil data dari FastAPI."))
      .finally(() => setLoading(false));
  }, [year]);

  const chartData = data
    .filter(x => x.pendapatan_ribu_rupiah != null)
    .sort((a, b) => b.pendapatan_ribu_rupiah - a.pendapatan_ribu_rupiah)
    .slice(0, 25)
    .map(x => ({
      desa: x.desa,
      pendapatan: x.pendapatan_ribu_rupiah
    }));

  const total = data.reduce(
    (sum, x) => sum + (x.pendapatan_ribu_rupiah || 0), 0
  );

  const format = (v: number) =>
    "Rp " + new Intl.NumberFormat("id-ID", {
      maximumFractionDigits: 0
    }).format(v * 1000);

  return (
    <main className="min-h-screen bg-slate-100">
      <header className="bg-slate-950 px-6 py-8 text-white">
        <div className="mx-auto max-w-6xl">
          <p className="text-sm tracking-widest text-cyan-400">
            SISTEM INFORMASI EKONOMI DESA
          </p>
          <h1 className="mt-2 text-3xl font-bold">CERME ANALYTICS</h1>
          <p className="mt-2 text-slate-300">
            Dashboard Analisis Ekonomi Desa Kecamatan Cerme, Gresik
          </p>
        </div>
      </header>

      <section className="mx-auto max-w-6xl space-y-6 px-6 py-8">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <h2 className="text-xl font-bold text-slate-800">
            Analisis Pendapatan Desa
          </h2>
          <select
            value={year}
            onChange={e => setYear(Number(e.target.value))}
            className="rounded-lg border border-slate-300 bg-white px-4 py-3"
          >
            {[2021, 2022, 2023, 2024, 2025].map(y => (
              <option key={y} value={y}>Tahun {y}</option>
            ))}
          </select>
        </div>

        <div className="grid gap-5 sm:grid-cols-2">
          <div className="rounded-2xl bg-white p-6 shadow-sm">
            <p className="text-sm text-slate-500">Jumlah Data Desa</p>
            <p className="mt-2 text-3xl font-bold text-blue-700">
              {data.length}
            </p>
          </div>
          <div className="rounded-2xl bg-white p-6 shadow-sm">
            <p className="text-sm text-slate-500">Total Pendapatan</p>
            <p className="mt-2 text-2xl font-bold text-emerald-700">
              {format(total)}
            </p>
          </div>
        </div>

        <div className="rounded-2xl bg-white p-6 shadow-sm">
          <h3 className="mb-2 text-lg font-bold text-slate-800">
            25 Desa dengan Pendapatan Tertinggi
          </h3>
          <p className="mb-6 text-sm text-slate-500">
            Perbandingan pendapatan tahun {year}
          </p>

          {loading && <p>Memuat data...</p>}
          {error && <p className="text-red-600">{error}</p>}

          {!loading && !error && (
            <div className="h-[900px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={chartData}
                  layout="vertical"
                  margin={{ left: 15, right: 25 }}
                >
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" tickFormatter={v => `${v / 1000} jt`} />
                  <YAxis
                    type="category"
                    dataKey="desa"
                    width={130}
		                interval={0}
                    tick={{ fontSize: 12 }}
                  />
                  <Tooltip formatter={value => format(Number(value))} />
                  <Bar dataKey="pendapatan" fill="#2563eb" radius={[0, 5, 5, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <footer className="py-5 text-center text-sm text-slate-500">
          CERME ANALYTICS · Data terhubung ke FastAPI
        </footer>
      </section>
    </main>
  );
}
