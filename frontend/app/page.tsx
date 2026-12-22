
"use client";

import { useEffect, useMemo, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  CartesianGrid, LineChart, Line, PieChart, Pie, Cell
} from "recharts";

const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type Item = {
  desa: string;
  pendapatan_ribu_rupiah: number;
  tahun: number;
};

const COLORS = ["#2563eb", "#06b6d4", "#8b5cf6", "#10b981", "#f59e0b"];

const format = (v: number) =>
  "Rp " + new Intl.NumberFormat("id-ID", {
    maximumFractionDigits: 0
  }).format(v * 1000);

export default function Home() {
  const [year, setYear] = useState(2024);
  const [data, setData] = useState<Item[]>([]);
  const [history, setHistory] = useState<Item[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [activeTab, setActiveTab] = useState("overview");

  useEffect(() => {
    let alive = true;
    setLoading(true);

    Promise.all([
      fetch(`${API}/api/historical?year_from=${year}&year_to=${year}`)
        .then(r => {
          if (!r.ok) throw new Error("Gagal mengambil data tahun terpilih");
          return r.json();
        }),
      fetch(`${API}/api/historical?year_from=2021&year_to=2025`)
        .then(r => {
          if (!r.ok) throw new Error("Gagal mengambil data historis");
          return r.json();
        })
    ])
      .then(([rows, allRows]) => {
        if (!alive) return;
        setData(rows);
        setHistory(allRows);
        setError("");
      })
      .catch(e => {
        if (alive) setError(e.message || "Gagal mengambil data dari FastAPI.");
      })
      .finally(() => {
        if (alive) setLoading(false);
      });

    return () => { alive = false; };
  }, [year]);

  const chartData = useMemo(() =>
    [...data]
      .filter(x => x.pendapatan_ribu_rupiah != null)
      .sort((a, b) => b.pendapatan_ribu_rupiah - a.pendapatan_ribu_rupiah)
      .slice(0, 25),
    [data]
  );

  const total = chartData.reduce(
    (sum, x) => sum + (x.pendapatan_ribu_rupiah || 0), 0
  );

  const average = chartData.length ? total / chartData.length : 0;

  const filtered = chartData.filter(x =>
    x.desa.toLowerCase().includes(search.toLowerCase())
  );

  const trend = useMemo(() => {
    const grouped = new Map<number, number>();
    history.forEach(x => {
      grouped.set(
        x.tahun,
        (grouped.get(x.tahun) || 0) + (x.pendapatan_ribu_rupiah || 0)
      );
    });
    return Array.from(grouped, ([tahun, pendapatan]) => ({
      tahun: String(tahun),
      pendapatan: pendapatan * 1000
    })).sort((a, b) => Number(a.tahun) - Number(b.tahun));
  }, [history]);

  const topFive = chartData.slice(0, 5).map(x => ({
    name: x.desa,
    value: x.pendapatan_ribu_rupiah
  }));

  const downloadCSV = () => {
    const rows = [
      ["Desa", "Tahun", "Pendapatan (Ribu Rupiah)"],
      ...chartData.map(x => [x.desa, x.tahun, x.pendapatan_ribu_rupiah])
    ];
    const csv = rows.map(row =>
      row.map(value => `"${String(value).replace(/"/g, '""')}"`).join(",")
    ).join("\n");
    const blob = new Blob(["\uFEFF" + csv], {
      type: "text/csv;charset=utf-8;"
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `cerme-analytics-${year}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const cardClass = "rounded-2xl border border-slate-200 bg-white p-5 shadow-sm";
  const tabClass = (tab: string) =>
    `rounded-xl px-4 py-2.5 text-sm font-semibold transition ${
      activeTab === tab
        ? "bg-blue-600 text-white shadow"
        : "bg-white text-slate-600 hover:bg-slate-100"
    }`;

  return (
    <main className="min-h-screen bg-slate-50 text-slate-800">
      <header className="bg-slate-950 text-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-5 px-6 py-8">
          <div>
            <p className="text-xs font-bold tracking-[0.25em] text-cyan-400">
              SISTEM INFORMASI EKONOMI DESA
            </p>
            <h1 className="mt-2 text-3xl font-extrabold tracking-tight">
              CERME <span className="text-cyan-400">ANALYTICS</span>
            </h1>
            <p className="mt-2 text-sm text-slate-300">
              Intelligent Village Economic Intelligence Platform
            </p>
            <p className="mt-1 text-xs text-slate-400">
              Kecamatan Cerme · Kabupaten Gresik · Jawa Timur
            </p>
          </div>
          <div className="rounded-2xl border border-slate-700 bg-slate-900 px-5 py-3">
            <p className="text-xs text-slate-400">PERIODE ANALISIS</p>
            <select
              value={year}
              onChange={e => setYear(Number(e.target.value))}
              className="mt-1 bg-transparent text-lg font-bold text-white outline-none"
            >
              {[2021, 2022, 2023, 2024, 2025].map(y =>
                <option className="text-slate-900" key={y} value={y}>{y}</option>
              )}
            </select>
          </div>
        </div>
      </header>

      <section className="mx-auto max-w-7xl space-y-7 px-5 py-8">
        {loading && (
          <div className="rounded-2xl bg-white p-10 text-center text-slate-500 shadow-sm">
            Memuat data analitik...
          </div>
        )}

        {error && (
          <div className="rounded-2xl border border-red-200 bg-red-50 p-5 text-red-700">
            {error}
          </div>
        )}

        {!loading && !error && (
          <>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-2xl font-bold">Executive Dashboard</h2>
                <p className="mt-1 text-sm text-slate-500">
                  Ringkasan kondisi ekonomi desa tahun {year}
                </p>
              </div>
              <button
                onClick={downloadCSV}
                className="rounded-xl bg-slate-900 px-5 py-3 text-sm font-semibold text-white shadow hover:bg-blue-700"
              >
                ↓ Export CSV
              </button>
            </div>

            <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
              <div className={cardClass}>
                <p className="text-sm text-slate-500">Desa Terdata</p>
                <p className="mt-3 text-3xl font-extrabold text-blue-700">{data.length}</p>
                <p className="mt-2 text-xs text-slate-400">Jumlah baris data tahun {year}</p>
              </div>
              <div className={cardClass}>
                <p className="text-sm text-slate-500">Total Pendapatan</p>
                <p className="mt-3 text-2xl font-extrabold text-emerald-700">{format(total)}</p>
                <p className="mt-2 text-xs text-slate-400">Akumulasi data tersedia</p>
              </div>
              <div className={cardClass}>
                <p className="text-sm text-slate-500">Rata-rata Pendapatan</p>
                <p className="mt-3 text-2xl font-extrabold text-violet-700">{format(average)}</p>
                <p className="mt-2 text-xs text-slate-400">Desa dengan data pendapatan</p>
              </div>
              <div className={cardClass}>
                <p className="text-sm text-slate-500">Desa dalam Grafik</p>
                <p className="mt-3 text-3xl font-extrabold text-cyan-700">{chartData.length}</p>
                <p className="mt-2 text-xs text-slate-400">Desa yang memiliki nilai pendapatan</p>
              </div>
            </div>

            <nav className="flex flex-wrap gap-2">
              <button className={tabClass("overview")} onClick={() => setActiveTab("overview")}>Overview</button>
              <button className={tabClass("ranking")} onClick={() => setActiveTab("ranking")}>Ranking Desa</button>
              <button className={tabClass("trend")} onClick={() => setActiveTab("trend")}>Tren Historis</button>
            </nav>

            {activeTab === "overview" && (
              <div className="grid gap-6 xl:grid-cols-3">
                <div className={`${cardClass} xl:col-span-2`}>
                  <h3 className="text-lg font-bold">Peringkat Pendapatan 25 Desa</h3>
                  <p className="mb-5 mt-1 text-sm text-slate-500">Perbandingan pendapatan tahun {year}</p>
                  <div style={{ height: 850, width: "100%" }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={chartData} layout="vertical" margin={{ left: 12, right: 25 }}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis type="number" tickFormatter={v => `${v / 1000000} M`} />
                        <YAxis type="category" dataKey="desa" width={115} interval={0} tick={{ fontSize: 11 }} />
                        <Tooltip formatter={v => format(Number(v))} />
                        <Bar dataKey="pendapatan_ribu_rupiah" name="Pendapatan" fill="#2563eb" radius={[0, 5, 5, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                <div className={cardClass}>
                  <h3 className="text-lg font-bold">Top 5 Desa</h3>
                  <p className="mb-5 mt-1 text-sm text-slate-500">Pendapatan tertinggi</p>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie data={topFive} dataKey="value" nameKey="name" innerRadius={55} outerRadius={90} paddingAngle={4}>
                          {topFive.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                        </Pie>
                        <Tooltip formatter={v => format(Number(v))} />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="mt-4 space-y-3">
                    {topFive.map((x, i) => (
                      <div key={x.name} className="flex items-center justify-between gap-2 text-sm">
                        <span className="flex items-center gap-2">
                          <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: COLORS[i] }} />
                          {i + 1}. {x.name}
                        </span>
                        <span className="font-semibold">{format(x.value)}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {activeTab === "ranking" && (
              <div className={cardClass}>
                <div className="flex flex-wrap items-center justify-between gap-4">
                  <div>
                    <h3 className="text-lg font-bold">Ranking Pendapatan Desa</h3>
                    <p className="text-sm text-slate-500">Urutan dari tertinggi ke terendah</p>
                  </div>
                  <input
                    value={search}
                    onChange={e => setSearch(e.target.value)}
                    placeholder="Cari nama desa..."
                    className="rounded-xl border border-slate-300 px-4 py-3 text-sm outline-none focus:border-blue-500"
                  />
                </div>
                <div className="mt-5 overflow-x-auto">
                  <table className="w-full text-left text-sm">
                    <thead className="bg-slate-100 text-xs uppercase text-slate-500">
                      <tr>
                        <th className="p-3">Peringkat</th>
                        <th className="p-3">Nama Desa</th>
                        <th className="p-3 text-right">Pendapatan</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filtered.map((x, i) => (
                        <tr key={x.desa} className="border-b border-slate-100 hover:bg-blue-50">
                          <td className="p-3 font-bold text-blue-700">#{i + 1}</td>
                          <td className="p-3 font-semibold">{x.desa}</td>
                          <td className="p-3 text-right font-semibold">{format(x.pendapatan_ribu_rupiah)}</td>
                        </tr>
                      ))}
                      {filtered.length === 0 && (
                        <tr><td colSpan={3} className="p-6 text-center text-slate-500">Desa tidak ditemukan.</td></tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {activeTab === "trend" && (
              <div className={cardClass}>
                <h3 className="text-lg font-bold">Tren Pendapatan Historis</h3>
                <p className="mb-6 mt-1 text-sm text-slate-500">Akumulasi pendapatan seluruh desa tahun 2021–2025</p>
                {trend.length > 0 ? (
                  <div className="h-[420px]">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={trend}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="tahun" />
                        <YAxis tickFormatter={v => `${v / 1000000000} M`} />
                        <Tooltip formatter={v => "Rp " + new Intl.NumberFormat("id-ID").format(Number(v))} />
                        <Line type="monotone" dataKey="pendapatan" name="Total pendapatan" stroke="#2563eb" strokeWidth={4} activeDot={{ r: 7 }} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <p className="py-10 text-center text-slate-500">Data historis belum tersedia.</p>
                )}
              </div>
            )}
          </>
        )}

        <footer className="border-t border-slate-200 py-6 text-center text-xs text-slate-400">
          CERME ANALYTICS PRO · Sistem Analisis Ekonomi Desa · Data terhubung ke FastAPI
        </footer>
      </section>
    </main>
  );
}
