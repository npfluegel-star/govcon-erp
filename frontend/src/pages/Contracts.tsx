import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { contractApi } from "../services/api";
import StatusBadge from "../components/StatusBadge";

export default function Contracts() {
  const { data: contracts, isLoading } = useQuery({
    queryKey: ["contracts"],
    queryFn: () => contractApi.list().then(r => r.data),
  });

  const fmt = (n: number | null) =>
    n != null ? new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n) : "—";

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">Contracts</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">Government contract registry and CLIN management</p>
        </div>
        <Link to="/contracts/new" className="btn-primary">+ New Contract</Link>
      </div>

      {isLoading ? (
        <div className="card p-8 text-center text-gray-400">Loading contracts...</div>
      ) : (
        <div className="card overflow-hidden">
          <table className="w-full">
            <thead className="bg-gray-50 dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
              <tr>
                <th className="table-header">Contract #</th>
                <th className="table-header">Title</th>
                <th className="table-header">Agency</th>
                <th className="table-header">Type</th>
                <th className="table-header">Status</th>
                <th className="table-header text-right">Funded</th>
                <th className="table-header text-right">Period</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
              {contracts?.map((c: {
                id: string; contract_number: string; contract_title?: string;
                awarding_agency?: string; contract_type: string; status: string;
                funded_amount?: number;
                period_of_performance_start?: string; period_of_performance_end?: string;
              }) => (
                <tr key={c.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors">
                  <td className="table-cell">
                    <Link to={`/contracts/${c.id}`} className="text-brand-600 hover:text-brand-700 font-medium">
                      {c.contract_number}
                    </Link>
                  </td>
                  <td className="table-cell text-gray-600 dark:text-gray-400 max-w-xs truncate">
                    {c.contract_title ?? "—"}
                  </td>
                  <td className="table-cell text-gray-600 dark:text-gray-400">{c.awarding_agency ?? "—"}</td>
                  <td className="table-cell">
                    <span className="badge badge-blue">{c.contract_type}</span>
                  </td>
                  <td className="table-cell"><StatusBadge status={c.status} /></td>
                  <td className="table-cell text-right font-mono text-sm">{fmt(c.funded_amount ?? null)}</td>
                  <td className="table-cell text-right text-sm text-gray-500">
                    {c.period_of_performance_end ?? "—"}
                  </td>
                </tr>
              ))}
              {(!contracts || contracts.length === 0) && (
                <tr>
                  <td colSpan={7} className="table-cell text-center text-gray-400 py-12">
                    No contracts yet. <Link to="/contracts/new" className="text-brand-600">Add your first contract →</Link>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
