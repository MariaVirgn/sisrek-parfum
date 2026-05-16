import React, { useEffect, useState } from "react";
import { apiFetch } from "../../utils/api";

function AdminEvaluation() {
  const [summary, setSummary] = useState({ map: 0, mean_ndcg: 0, total_users: 0 });
  const [details, setDetails] = useState([]);
  const [perfumeNames, setPerfumeNames] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [renderError, setRenderError] = useState(null);

  useEffect(() => {
    try {
      apiFetch("/api/admin/perfumes")
        .then((perfumes) => {
          const names = {};
          perfumes?.forEach(p => names[p.id] = p.perfume);
          setPerfumeNames(names);
        })
        .catch(() => setPerfumeNames({}));

      apiFetch("/api/admin/evaluation")
        .then((result) => {
          const details = result?.details || [];
          setDetails(details);
          const validDetails = details.filter(d => d?.ap !== null && d?.ndcg !== null);
          const map = validDetails.length > 0 ? validDetails.reduce((sum, d) => sum + d.ap, 0) / validDetails.length : 0;
          const mean_ndcg = validDetails.length > 0 ? validDetails.reduce((sum, d) => sum + d.ndcg, 0) / validDetails.length : 0;
          setSummary({ map, mean_ndcg, total_users: validDetails.length });
        })
        .catch((err) => {
          setError(err.message || "Failed to load evaluation data");
        })
        .finally(() => setLoading(false));
    } catch (err) {
      setRenderError(err.message);
      setLoading(false);
    }
  }, []);

  const scoreBadge = (score) => {
    if (score > 0.7) return "bg-emerald-100 text-emerald-800 rounded-full px-3 py-1";
    if (score < 0.4) return "bg-rose-100 text-rose-800 rounded-full px-3 py-1";
    return "bg-amber-100 text-amber-800 rounded-full px-3 py-1";
  };

  const renderStatusDots = (relevansi) => {
    if (!Array.isArray(relevansi)) return null;
    return relevansi.slice(0, 7).map((rel, idx) => (
      <span
        key={idx}
        className={`inline-block w-3 h-3 rounded-full mr-1 ${
          rel === 1 ? "bg-emerald-500" : "bg-slate-300"
        }`}
        title={rel === 1 ? "Relevant" : "Not Relevant"}
      />
    ));
  };

  if (renderError) return <div className="p-6 text-rose-600">Render Error: {renderError}</div>;

  return (
    <main className="p-6 col-span-4 w-full h-screen overflow-auto bg-slate-50">
      <div className="flex flex-col gap-4 mb-6">
        <h1 className="text-3xl font-bold text-slate-900">Algoritma Evaluation Dashboard</h1>
        <p className="text-sm text-slate-600">Menampilkan MAP dan Mean NDCG untuk semua user berdasarkan data wishlist.</p>
      </div>

      <div className="grid grid-cols-2 gap-4 mb-8">
        <div className="rounded-3xl bg-white p-6 shadow-sm border border-slate-200">
          <p className="text-sm uppercase tracking-[0.2em] text-slate-400">MAP</p>
          <p className="mt-4 text-5xl font-bold text-slate-900">{summary.map.toFixed(3)}</p>
          <p className="text-xs text-slate-500 mt-2">Berdasarkan {summary.total_users} user.</p>
        </div>
        <div className="rounded-3xl bg-white p-6 shadow-sm border border-slate-200">
          <p className="text-sm uppercase tracking-[0.2em] text-slate-400">Mean NDCG</p>
          <p className="mt-4 text-5xl font-bold text-slate-900">{summary.mean_ndcg.toFixed(3)}</p>
          <p className="text-xs text-slate-500 mt-2">Berdasarkan {summary.total_users} user.</p>
        </div>
      </div>

      <div className="rounded-3xl bg-white shadow-sm border border-slate-200 overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 bg-slate-50">
          <h2 className="text-xl font-semibold text-slate-900">Detail Per User</h2>
        </div>

        {loading ? (
          <div className="p-6 text-slate-600">Loading evaluation data...</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-6 py-4 text-left text-xs font-semibold uppercase text-slate-500">User</th>
                  <th className="px-6 py-4 text-left text-xs font-semibold uppercase text-slate-500">Wishlist</th>
                  <th className="px-6 py-4 text-left text-xs font-semibold uppercase text-slate-500">Visual Top 7</th>
                  <th className="px-6 py-4 text-left text-xs font-semibold uppercase text-slate-500">AP</th>
                  <th className="px-6 py-4 text-left text-xs font-semibold uppercase text-slate-500">NDCG</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 bg-white">
                {details?.map((row, index) => (
                  <tr key={index} className="hover:bg-slate-50 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-slate-900">
                      {row.user_name}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-600">
                      {/* ID disembunyikan, hanya muncul nama parfum saat di-hover */}
                      <div className="flex flex-col" title={row?.valid_ids?.map(id => perfumeNames[id] || `ID ${id}`).join(', ')}>
                        <span className="font-semibold">{row?.valid_ids?.length || 0} Parfum</span>
                        {row?.missing_ids > 0 && <span className="text-[10px] text-amber-600">{row.missing_ids} missing id</span>}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center">{renderStatusDots(row?.relevansi || [])}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-bold">
                       <span className={scoreBadge(row.ap)}>{row?.ap?.toFixed(3) || "0.000"}</span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-bold">
                       <span className={scoreBadge(row.ndcg)}>{row?.ndcg?.toFixed(3) || "0.000"}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </main>
  );
}

export default AdminEvaluation;