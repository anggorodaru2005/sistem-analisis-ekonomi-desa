"use client";

import { Suspense } from "react";

import { useEffect, useMemo, useState } from "react";
import { useParams } from "next/navigation";
import {
  BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Legend
} from "recharts";

const API = `${(process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "")}/api`;

const titles: Record<string, string> = {
  ranking: "Ranking Desa",
  historis: "Data Historis",
  profil: "Profil Desa",
  clustering: "Clustering Desa",
  insight: "Insight & Rekomendasi",
  ai: "AI Economic Analyst",
  data: "Data & Export",
};

const rupiah = (value: number | null | undefined) =>
  value == null
    ? "-"
    : new Intl.NumberFormat("id-ID", {
        style: "currency",
        currency: "IDR",
        maximumFractionDigits: 0,
      }).format(value * 1000);

const number = (value: number | null | undefined) =>
  value == null ? "-" : new Intl.NumberFormat("id-ID").format(value);

const percent = (value: number | null | undefined) =>
  value == null ? "-" : `${value.toFixed(1)}%`;

type Row = Record<string, any>;

function SectionContent() {
  const params = useParams();
  const section = String(params.section || "");
  const title = titles[section] || "Halaman tidak ditemukan";

  const [data, setData] = useState<Row[]>([]);
  const [detail, setDetail] = useState<Row | null>(null);
  const [selectedVillage, setSelectedVillage] = useState("");
  const [year, setYear] = useState(2024);
  const [clusterK, setClusterK] = useState(3);
  const [clusterData, setClusterData] = useState<Row | null>(null);
  const [insight, setInsight] = useState<Row | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function getJSON(path: string) {
    const response = await fetch(`${API}${path}`);
    if (!response.ok) throw new Error(`API gagal (${response.status})`);
    return response.json();
  } 

useEffect(() => {
let active = true;

async function load() {
setLoading(true);
setError("");

try {
if (section === "ranking") {
const result = await getJSON(`/ranking?year=${year}`);
if (active) setData(result);
} else if (section === "historis") {
const result = await getJSON("/historical?year_from=2021&year_to=2025");
if (active) setData(result);
} else if (section === "profil" || section === "data") {
const result = await getJSON("/profile");
if (active) {
setData(result);
if (section === "profil" && result.length) {
setSelectedVillage((old: string) => old || result[0].desa);
}
}
} else if (section === "clustering") {
const result = await getJSON(`/cluster?k=${clusterK}`);
if (active) setClusterData(result);
} else if (section === "insight" || section === "ai") {
const result = await getJSON("/insights");
if (active) setInsight(result);
}
} catch (err) {
if (active) setError(
err instanceof Error ? err.message : "Gagal mengambil data."
);
} finally {
if (active) setLoading(false);
}
} 


load();
return () => { active = false; };
}, [section, year, clusterK]);

useEffect(() => {
  if (section !== "profil" || !selectedVillage) return;

  let active = true;

    getJSON(`/village/${encodeURIComponent(selectedVillage)}`)
      .then(result => {
        if (active) setDetail(result);
      })
      .catch(() => {
        if (active) setDetail(null);
      });

    return () => { active = false; };
  }, [section, selectedVillage]);

  const rankingData = useMemo(
    () => [...data].sort(
      (a, b) => (b.pendapatan_ribu_rupiah || 0) -
                (a.pendapatan_ribu_rupiah || 0)
    ),
    [data]
  );

  const historicalChart = useMemo(() => {
    const years = [2021, 2022, 2023, 2024, 2025];

    return years.map(tahun => {
      const rows = data.filter(row => Number(row.tahun) === tahun);
      const total = rows.reduce(
        (sum, row) => sum + (row.pendapatan_ribu_rupiah || 0), 0
      );

      return {
        tahun: String(tahun),
        pendapatan: total,
        jumlahDesa: rows.filter(
          row => row.pendapatan_ribu_rupiah != null
        ).length,
      };
    });
  }, [data]);

  const card = "rounded-2xl border border-slate-800 bg-slate-900 p-5";
  const heading = "text-lg font-bold text-white";
  const muted = "text-sm text-slate-400";

  if (!titles[section]) {
    return <main className="min-h-screen bg-slate-950 p-8 text-white">
      Halaman tidak ditemukan.
    </main>;
  }

  return (
    <main className="min-h-screen bg-slate-950 p-6 text-slate-100 md:p-9">
      <div className="mx-auto max-w-7xl space-y-7">

        <header className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.25em] text-cyan-400">
              CERME ANALYTICS / ANALYTICS MODULE
            </p>
            <h1 className="mt-2 text-3xl font-bold">{title}</h1>
            <p className={`mt-2 ${muted}`}>
              Analisis ekonomi desa Kecamatan Cerme, Kabupaten Gresik.
            </p>
          </div>
          <div className="rounded-xl border border-slate-700 bg-slate-900 px-4 py-3 text-sm text-cyan-300">
            Data terhubung ke FastAPI
          </div>
        </header>

        {loading && (
          <div className={card}>Memuat data analisis...</div>
        )}

        {error && (
          <div className="rounded-xl border border-red-800 bg-red-950 p-5 text-red-300">
            Gagal mengambil data: {error}
            <p className="mt-2 text-sm">
              Periksa koneksi backend dan NEXT_PUBLIC_API_URL di Vercel.
            </p>
          </div>
        )}

        {!loading && !error && section === "ranking" && (
          <>
            
	      <div className={card}>
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div>
                  <h2 className={heading}>Peringkat Pendapatan Desa</h2>
                  <p className={muted}>Urutan berdasarkan pendapatan tertinggi.</p>
                </div>
                <select
                  value={year}
                  onChange={e => setYear(Number(e.target.value))}
                  className="rounded-lg border border-slate-700 bg-slate-800 p-3"
                >
                  {[2021, 2022, 2023, 2024, 2025].map(y =>
                    <option key={y} value={y}>Tahun {y}</option>
                  )}
                </select>
              </div>
              <div className="mt-6 grid gap-4 md:grid-cols-2">
                <div className="rounded-xl bg-slate-800 p-4">
                  <p className={muted}>Jumlah desa tersedia</p>
                  <p className="mt-2 text-3xl font-bold text-cyan-400">{data.length}</p>
                </div>
                <div className="rounded-xl bg-slate-800 p-4">
                  <p className={muted}>Total pendapatan</p>
                  <p className="mt-2 text-2xl font-bold text-emerald-400">
                    {rupiah(data.reduce((s, r) => s + (r.pendapatan_ribu_rupiah || 0), 0))}
                  </p>
                </div>
              </div>
            </div>

            <div className={card}>
              <h2 className={heading}>Grafik Ranking Desa</h2>
              <div className="mt-5 h-[650px]">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={rankingData} layout="vertical" margin={{ left: 15, right: 30 }}>
                    <CartesianGrid stroke="#334155" strokeDasharray="3 3" />
                    <XAxis type="number" stroke="#94a3b8" tickFormatter={v => `${v / 1000000} M`} />
                    <YAxis type="category" dataKey="desa" width={115} interval={0} stroke="#94a3b8" tick={{ fontSize: 11 }} />
                    <Tooltip formatter={v => rupiah(Number(v))} />
                    <Bar dataKey="pendapatan_ribu_rupiah" name="Pendapatan" fill="#06b6d4" radius={[0, 5, 5, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className={card}>
              <h2 className={heading}>Tabel Peringkat</h2>
              <div className="mt-4 overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="text-cyan-300">
                    <tr>
                      <th className="p-3">Peringkat</th>
                      <th className="p-3">Desa</th>
                      <th className="p-3">Tahun</th>
                      <th className="p-3 text-right">Pendapatan</th>
                    </tr>
                  </thead>
                  <tbody>
                    {rankingData.map((r, i) => (
                      <tr key={r.desa} className="border-t border-slate-800">
                        <td className="p-3">{i + 1}</td>
                        <td className="p-3 font-semibold">{r.desa}</td>
                        <td className="p-3">{r.tahun}</td>
                        <td className="p-3 text-right">{rupiah(r.pendapatan_ribu_rupiah)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}

        {!loading && !error && section === "historis" && (
          <>
            <div className={card}>
              <h2 className={heading}>Tren Pendapatan 2021–2025</h2>
              <p className={muted}>Akumulasi pendapatan desa per tahun berdasarkan dataset historis.</p>
              <div className="mt-6 h-[420px]">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={historicalChart}>
                    <CartesianGrid stroke="#334155" strokeDasharray="3 3" />
                    <XAxis dataKey="tahun" stroke="#94a3b8" />
                    <YAxis stroke="#94a3b8" tickFormatter={v => `${v / 1000000} M`} />
                    <Tooltip formatter={v => rupiah(Number(v))} />
                    <Line type="monotone" dataKey="pendapatan" name="Total pendapatan" stroke="#22d3ee" strokeWidth={3} dot={{ r: 5 }} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
            <div className={card}>
              <h2 className={heading}>Ringkasan Historis</h2>
              <div className="mt-4 overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="text-cyan-300">
                    <tr><th className="p-3 text-left">Tahun</th><th className="p-3 text-right">Desa tersedia</th><th className="p-3 text-right">Total pendapatan</th></tr>
                  </thead>
                  <tbody>
                    {historicalChart.map(r => (
                      <tr key={r.tahun} className="border-t border-slate-800">
                        <td className="p-3">{r.tahun}</td>
                        <td className="p-3 text-right">{r.jumlahDesa}</td>
                        <td className="p-3 text-right">{rupiah(r.pendapatan)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}

        {!loading && !error && section === "profil" && (
          <>
            <div className={card}>
              <h2 className={heading}>Pilih Desa</h2>
              <select
                value={selectedVillage}
                onChange={e => setSelectedVillage(e.target.value)}
                className="mt-4 w-full rounded-lg border border-slate-700 bg-slate-800 p-3 md:w-96"
              >
{Array.from(new Set(data.map(r => r.desa))).map(desa => (
  <option key={desa} value={desa}>
    {desa}
  </option>
))}

              </select>
            </div>

            {detail && (
              <>
                <div className={card}>
                  <h2 className={heading}>Profil {selectedVillage}</h2>
                  <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                    {Object.entries(detail.profile || {})
                      .filter(([key]) => key !== "desa")
                      .map(([key, value]) => (
                        <div key={key} className="rounded-xl bg-slate-800 p-4">
                          <p className="text-xs text-slate-400">{key.replaceAll("_", " ")}</p>
                          <p className="mt-2 break-words font-semibold text-white">
                            {value == null ? "-" : typeof value === "number" ? number(value) : String(value)}
                          </p>
                        </div>
                      ))}
                  </div>
                </div>
                <div className={card}>
                  <h2 className={heading}>Komposisi Pendapatan & Belanja</h2>
                  <div className="mt-5 grid gap-4 md:grid-cols-3">
                    <div className="rounded-xl bg-slate-800 p-5">
                      <p className={muted}>Porsi PAD</p>
                      <p className="mt-2 text-2xl font-bold text-cyan-400">{percent(detail.ratios?.pad)}</p>
                    </div>
                    <div className="rounded-xl bg-slate-800 p-5">
                      <p className={muted}>Porsi Transfer</p>
                      <p className="mt-2 text-2xl font-bold text-emerald-400">{percent(detail.ratios?.transfer)}</p>
                    </div>
                    <div className="rounded-xl bg-slate-800 p-5">
                      <p className={muted}>Porsi Belanja Modal</p>
                      <p className="mt-2 text-2xl font-bold text-amber-400">{percent(detail.ratios?.modal)}</p>
                    </div>
                  </div>
                </div>
                <div className={card}>
                  <h2 className={heading}>Riwayat Pendapatan Desa</h2>
                  <div className="mt-5 h-[350px]">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={detail.history || []}>
                        <CartesianGrid stroke="#334155" strokeDasharray="3 3" />
                        <XAxis dataKey="tahun" stroke="#94a3b8" />
                        <YAxis stroke="#94a3b8" tickFormatter={v => `${v / 1000000} M`} />
                        <Tooltip formatter={v => rupiah(Number(v))} />
                        <Line dataKey="pendapatan_ribu_rupiah" name="Pendapatan" stroke="#22d3ee" strokeWidth={3} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              </>
            )}
          </>
        )}

        {!loading && !error && section === "clustering" && (
          <>
            <div className={card}>
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div>
                  <h2 className={heading}>Pengelompokan Karakteristik Desa</h2>
                  <p className={muted}>K-Means berdasarkan penduduk, luas wilayah, pendapatan, dan belanja modal.</p>
                </div>
                <select value={clusterK} onChange={e => setClusterK(Number(e.target.value))}
                  className="rounded-lg border border-slate-700 bg-slate-800 p-3">
                  {[2, 3, 4, 5].map(k => <option key={k} value={k}>{k} Cluster</option>)}
                </select>
              </div>
              <div className="mt-5 grid gap-4 md:grid-cols-2">
                <div className="rounded-xl bg-slate-800 p-5">
                  <p className={muted}>Jumlah cluster</p>
                  <p className="mt-2 text-3xl font-bold text-cyan-400">{clusterData?.k ?? "-"}</p>
                </div>
                <div className="rounded-xl bg-slate-800 p-5">
                  <p className={muted}>Silhouette score</p>
                  <p className="mt-2 text-3xl font-bold text-emerald-400">
                    {clusterData?.silhouette == null ? "-" : clusterData.silhouette.toFixed(3)}
                  </p>
                </div>
              </div>
            </div>
            <div className={card}>
              <h2 className={heading}>Sebaran Desa per Cluster</h2>
              <div className="mt-5 h-[480px]">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={clusterData?.villages || []}>
                    <CartesianGrid stroke="#334155" strokeDasharray="3 3" />
                    <XAxis dataKey="desa" stroke="#94a3b8" angle={-35} textAnchor="end" height={100} interval={0} />
                    <YAxis stroke="#94a3b8" />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="cluster" name="Nomor cluster" fill="#06b6d4" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <div className="mt-4 overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="text-cyan-300"><tr><th className="p-3 text-left">Desa</th><th className="p-3">Cluster</th><th className="p-3 text-right">Penduduk</th><th className="p-3 text-right">Pendapatan</th></tr></thead>
                  <tbody>
                    {(clusterData?.villages || []).map((r: Row) => (
                      <tr key={r.desa} className="border-t border-slate-800">
                        <td className="p-3">{r.desa}</td>
                        <td className="p-3 text-center"><span className="rounded-lg bg-cyan-950 px-3 py-1 text-cyan-300">{r.cluster}</span></td>
                        <td className="p-3 text-right">{number(r.jumlah_penduduk)}</td>
                        <td className="p-3 text-right">{rupiah(r.total_pendapatan_ribu_rupiah)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}

        {!loading && !error && (section === "insight" || section === "ai") && insight && (
          <> 
	    {section === "ai" && (
  <div className="rounded-2xl border border-cyan-800 bg-gradient-to-br from-slate-900 to-cyan-950 p-6">
    <h2 className="text-2xl font-bold text-cyan-300">
      CERME AI ECONOMIC ANALYST
    </h2>
    <p className="mt-3 text-sm text-slate-300">
      Desa {insight.transfer_high?.desa || "-"} memiliki porsi
      pendapatan transfer tertinggi sebesar{" "}
      {percent(insight.transfer_high?.value)}.
      Desa {insight.pad_low?.desa || "-"} memiliki porsi PAD
      terendah sebesar {percent(insight.pad_low?.value)}.
    </p>
    <p className="mt-4 text-xs text-cyan-200">
      Mode analisis otomatis berbasis indikator ekonomi.
    </p>
  </div>
)}
            <div className="grid gap-4 md:grid-cols-2">
              <div className={card}>
                <p className={muted}>Ketergantungan transfer tertinggi</p>
                <h2 className="mt-3 text-2xl font-bold text-cyan-400">{insight.transfer_high?.desa || "-"}</h2>
                <p className="mt-2 text-slate-300">{percent(insight.transfer_high?.value)}</p>
              </div>
              <div className={card}>
                <p className={muted}>Porsi PAD terendah</p>
                <h2 className="mt-3 text-2xl font-bold text-amber-400">{insight.pad_low?.desa || "-"}</h2>
                <p className="mt-2 text-slate-300">{percent(insight.pad_low?.value)}</p>
              </div>
            </div>
            <div className={card}>
              <h2 className={heading}>Rekomendasi Strategis per Desa</h2>
              <div className="mt-5 space-y-4">
                {(insight.recommendations || []).map((r: Row) => (
                  <div key={r.desa} className="rounded-xl border border-slate-800 bg-slate-800/60 p-5">
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      <h3 className="font-bold text-cyan-300">{r.desa}</h3>
                      <div className="flex gap-3 text-xs text-slate-400">
                        <span>PAD {percent(r.porsi_pad)}</span>
                        <span>Transfer {percent(r.porsi_transfer)}</span>
                      </div>
                    </div>
                    <ul className="mt-3 list-inside list-disc space-y-2 text-sm text-slate-300">
                      {(r.rekomendasi || []).map((item: string, i: number) => <li key={i}>{item}</li>)}
                    </ul>
                  </div>
                ))}
              </div>
            </div>
          </>
        )}

        {!loading && !error && section === "data" && (
          <>
            <div className={card}>
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div>
                  <h2 className={heading}>Dataset Ekonomi Desa</h2>
                  <p className={muted}>{data.length} baris data profil desa.</p>
                </div>
                <a href={`${API}/export.csv?kind=profile`}
                  className="rounded-xl bg-cyan-500 px-5 py-3 font-semibold text-slate-950 hover:bg-cyan-400">
                  Unduh CSV Profil
                </a>
                <a href={`${API}/export.csv?kind=historical`}
                  className="rounded-xl border border-cyan-500 px-5 py-3 font-semibold text-cyan-300 hover:bg-slate-800">
                  Unduh CSV Historis
                </a>
              </div>
            </div>
            <div className={`${card} overflow-x-auto`}>
              <table className="w-full min-w-[900px] text-sm">
                <thead className="bg-slate-800 text-cyan-300">
                  <tr>
                    {Object.keys(data[0] || {}).map(key => (
                      <th key={key} className="p-3 text-left">{key.replaceAll("_", " ")}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.map((r, i) => (
                    <tr key={r.desa || i} className="border-t border-slate-800 hover:bg-slate-800/60">
                      {Object.keys(data[0] || {}).map(key => (
                        <td key={key} className="p-3">
                          {r[key] == null ? "-" : typeof r[key] === "number" ? number(r[key]) : String(r[key])}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}

        <footer className="border-t border-slate-800 pt-5 text-center text-xs text-slate-500">
          CERME ANALYTICS PRO · Analisis Ekonomi Desa Kecamatan Cerme
        </footer>
      </div>
    </main>
  );
}

export default function SectionPage() {
  return (
    <Suspense fallback={<div className="p-6">Memuat halaman...</div>}>
      <SectionContent />
    </Suspense>
  );
}
