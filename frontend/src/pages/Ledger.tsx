import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ledgerApi } from "../services/api";
import StatusBadge from "../components/StatusBadge";

export default function Ledger() {
  const { data: entries, isLoading } = useQuery({
    queryKey: ["journal-entries"],
    queryFn: () => ledgerApi.list({ limit: 100 }).then(r => r.data),
  });

  const fmt = (n: number) => new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(n);

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">General Ledger</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            SF 1408 Criteria 4 &amp; 7 — Dual-entry control with segregation of duties
          </p>
        </div>
        <div className="flex gap-3">
          <Link to="/ledger/periods" className="btn-secondary">Periods</Link>
          <button className="btn-primary">+ New Entry</button>
        </div>
      </div>

      <div className="card overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50 dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
            <tr>
              <th className="table-header">Entry #</th>
              <th className="table-header">Date</th>
              <th className="table-header">Type</th>
              <th className="table-header">Description</th>
              <th className="table-header">Status</th>
              <th className="table-header">Created By</th>
              <th className="table-header">Approved By</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
            {isLoading && (
              <tr><td colSpan={7} className="table-cell text-center text-gray-400 py-10">Loading...</td></tr>
            )}
            {entries?.map((je: {
              id: string; entry_number: string; entry_date: string; entry_type: string;
              description: string; status: string; created_by: string; approved_by?: string;
            }) => (
              <tr key={je.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50">
                <td className="table-cell font-mono text-sm text-brand-600">{je.entry_number}</td>
                <td className="table-cell text-sm">{je.entry_date}</td>
                <td className="table-cell">
                  <span className="badge badge-gray text-xs">{je.entry_type}</span>
                </td>
                <td className="table-cell text-sm text-gray-600 dark:text-gray-400 max-w-xs truncate">{je.description}</td>
                <td className="table-cell"><StatusBadge status={je.status} /></td>
                <td className="table-cell text-xs font-mono text-gray-500">{je.created_by.slice(0, 8)}…</td>
                <td className="table-cell text-xs font-mono text-gray-500">
                  {je.approved_by ? `${je.approved_by.slice(0, 8)}…` : "—"}
                </td>
              </tr>
            ))}
            {(!entries || entries.length === 0) && !isLoading && (
              <tr><td colSpan={7} className="table-cell text-center text-gray-400 py-10">No journal entries yet.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
