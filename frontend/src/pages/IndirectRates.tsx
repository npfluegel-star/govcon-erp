import { useQuery } from "@tanstack/react-query";
import { rateApi } from "../services/api";

export default function IndirectRates() {
  const { data: pools } = useQuery({ queryKey: ["pools"], queryFn: () => rateApi.pools().then(r => r.data) });
  const { data: history } = useQuery({ queryKey: ["rate-history"], queryFn: () => rateApi.history().then(r => r.data) });
  const { data: fps } = useQuery({ queryKey: ["forward-pricing"], queryFn: () => rateApi.forwardPricing().then(r => r.data) });

  const fmtPct = (r: number) => `${(r * 100).toFixed(2)}%`;

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">Indirect Rate Pools</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            SF 1408 Criterion 3 — Formal indirect cost allocation method
          </p>
        </div>
        <button className="btn-primary">+ New Pool</button>
      </div>

      {/* Forward pricing schedule */}
      {fps?.forward_pricing_schedule?.length > 0 && (
        <div className="card p-6 mb-6">
          <h3 className="font-semibold text-gray-900 dark:text-gray-100 mb-4">Forward Pricing Schedule (for Bid Purposes)</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {fps.forward_pricing_schedule.map((s: {
              pool_id: string; pool_name: string; pool_type: string;
              rate?: number; rate_type?: string; as_of?: string;
            }) => (
              <div key={s.pool_id} className="p-4 rounded-lg bg-gray-50 dark:bg-gray-800">
                <p className="text-xs text-gray-500 dark:text-gray-400 font-medium uppercase">{s.pool_type}</p>
                <p className="font-semibold text-gray-900 dark:text-gray-100 mt-0.5">{s.pool_name}</p>
                <p className="text-2xl font-bold text-brand-600 mt-2">
                  {s.rate != null ? fmtPct(s.rate) : "—"}
                </p>
                <p className="text-xs text-gray-400 mt-1">{s.rate_type ?? "Not calculated"}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Pools */}
      <div className="card overflow-hidden mb-6">
        <div className="px-6 py-4 border-b border-gray-200 dark:border-gray-700">
          <h3 className="font-semibold">Configured Pools</h3>
        </div>
        <table className="w-full">
          <thead className="bg-gray-50 dark:bg-gray-800">
            <tr>
              <th className="table-header">Pool Name</th>
              <th className="table-header">Type</th>
              <th className="table-header">Fiscal Year</th>
              <th className="table-header">Allocation Base</th>
              <th className="table-header">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
            {pools?.map((p: { id: string; pool_name: string; pool_type: string; fiscal_year: number; allocation_base: string; is_active: boolean }) => (
              <tr key={p.id}>
                <td className="table-cell font-medium">{p.pool_name}</td>
                <td className="table-cell"><span className="badge badge-blue">{p.pool_type}</span></td>
                <td className="table-cell">{p.fiscal_year}</td>
                <td className="table-cell text-sm text-gray-600 dark:text-gray-400">{p.allocation_base.replace(/_/g, " ")}</td>
                <td className="table-cell">
                  <span className={p.is_active ? "badge-green badge" : "badge-gray badge"}>
                    {p.is_active ? "Active" : "Inactive"}
                  </span>
                </td>
              </tr>
            ))}
            {!pools?.length && (
              <tr><td colSpan={5} className="table-cell text-center text-gray-400 py-8">No pools configured</td></tr>
            )}
          </tbody>
        </table>
      </div>

      {/* Rate history */}
      <div className="card overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200 dark:border-gray-700 flex items-center justify-between">
          <h3 className="font-semibold">Rate Calculation History</h3>
          <button className="btn-primary text-xs">Calculate Rates</button>
        </div>
        <table className="w-full">
          <thead className="bg-gray-50 dark:bg-gray-800">
            <tr>
              <th className="table-header">Calculated At</th>
              <th className="table-header">Rate Type</th>
              <th className="table-header text-right">Pool Costs</th>
              <th className="table-header text-right">Base</th>
              <th className="table-header text-right">Rate</th>
              <th className="table-header text-right">Variance</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
            {history?.map((c: {
              id: string; calculated_at: string; rate_type: string;
              total_pool_costs: number; total_allocation_base: number;
              calculated_rate: number; variance_from_provisional?: number;
            }) => (
              <tr key={c.id}>
                <td className="table-cell text-sm">{new Date(c.calculated_at).toLocaleDateString()}</td>
                <td className="table-cell"><span className="badge badge-gray">{c.rate_type}</span></td>
                <td className="table-cell text-right font-mono text-sm">
                  ${Number(c.total_pool_costs).toLocaleString()}
                </td>
                <td className="table-cell text-right font-mono text-sm">
                  ${Number(c.total_allocation_base).toLocaleString()}
                </td>
                <td className="table-cell text-right font-bold text-brand-600">
                  {fmtPct(Number(c.calculated_rate))}
                </td>
                <td className="table-cell text-right text-sm">
                  {c.variance_from_provisional != null
                    ? <span className={Number(c.variance_from_provisional) > 0.05 ? "text-danger-600" : "text-gray-500"}>
                        {fmtPct(Number(c.variance_from_provisional))}
                      </span>
                    : "—"}
                </td>
              </tr>
            ))}
            {!history?.length && (
              <tr><td colSpan={6} className="table-cell text-center text-gray-400 py-8">No calculations yet</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
