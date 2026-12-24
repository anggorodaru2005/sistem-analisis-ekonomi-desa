
"use client";

import Link from "next/link";

const menus = [
  { name: "Overview", path: "/" },
  { name: "Ranking Desa", path: "/ranking" },
  { name: "Data Historis", path: "/historis" },
  { name: "Profil Desa", path: "/profil" },
  { name: "Clustering", path: "/clustering" },
  { name: "Insight", path: "/insight" },
  { name: "AI Economic Analyst", path: "/ai" },
  { name: "Data", path: "/data" },
];

export default function Sidebar() {
  return (
    <aside className="w-64 min-h-screen bg-slate-950 text-white p-6">
      <h1 className="text-xl font-bold text-cyan-400 mb-2">
        CERME ANALYTICS
      </h1>
      <p className="text-xs text-slate-400 mb-10">
        Village Intelligence Platform
      </p>

      <nav className="space-y-2">
        {menus.map((menu) => (
          <Link
            key={menu.path}
            href={menu.path}
            className="block rounded-lg px-4 py-3 text-sm text-slate-300 hover:bg-slate-800 hover:text-cyan-400"
          >
            {menu.name}
          </Link>
        ))}
      </nav>
    </aside>
  );
}
