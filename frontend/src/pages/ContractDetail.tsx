import { useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { contractApi } from "../services/api";
import StatusBadge from "../components/StatusBadge";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

export default function ContractDetail() {
  const { id } = useParams<{ id: string }>();
  const { data: contract } = useQuery({ queryKey: ["contract", id], queryFn: () => contractApi.get(id!).then(r => r.data) });
  const { data: clins } = useQuery({ queryKey: ["clins", id], queryFn: () => contractApi.clins(id!).then(r => r.data) });
  const { data: costSummary } = useQuery({ queryKey: ["cost-summary", id], queryFn: () => contractApi.costSummary(id!).then(r => r.data) });
  const { data: burnRate } = useQuery({ queryKey: ["burn-rate", id], queryFn: () => contractApi.burnRate(id!).then(r => r.data) });

  const fmt = (n: number) => new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n);

  if (!contract) return <div className="p-8 text-gray-400">Loading...</div>;

  const burnPct = burnRate?.burn_percentage ?? 0;
  const burnColor = burnPct > 90 ? "#e03131" : burnPct > 75 ? "#f59f00" : "#2f9e44";

  return (
    <div className="p-8">
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-2">
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">{contract.contract_number}</h1>
          <StatusBadge status={contract.status} />
          <span className="badge badge-blue">{contract.contract_type}</span>
        </div>
        <p className="text-gray-500 dark:text-gray-400">{contract.contract_title}</p>
      </div>

      {/* Contract details */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        <div className="card p-6">
          <h3 className="font-semibold text-gray-900 dark:text-gray-100 mb-4">Contract Information</h3>
          <dl className="space-y-3">
            {[
              ["Awarding Agency", contract.awarding_agency],
              ["Contracting Officer", contract.contracting_officer_name],
              ["CO Email", contract.contracting_officer_email],
              ["POP Start", contract.period_of_performance_start],
              ["POP End", contract.period_of_performance_end],
            ].map(([k, v]) => (
              <div key={k} className="flex justify-between text-sm">
                <dt className="text-gray-500 dark:text-gray-400">{k}</dt>
                <dd className="font-medium text-gray-900 dark:text-gray-100">{v ?? "—"}</dd>
              </div>
            ))}
          </dl>
        </div>

        <div className="card p-6">
          <h3 className="font-semibold text-gray-900 dark:text-gray-100 mb-4">Financial Summary</h3>
          <dl className="space-y-3">
            {[
              ["Funded Amount", fmt(burnRate?.funded_amount ?? 0)],
              ["Ceiling Amount", fmt(burnRate?.ceiling_amount ?? 0)],
              ["Total Incurred", fmt(burnRate?.total_incurred ?? 0)],
              ["Remaining", fmt(burnRate?.remaining_funded ?? 0)],
            ].map(([k, v]) => (
              <div key={k} className="flex justify-between text-sm">
                <dt className="text-gray-500 dark:text-gray-400">{k}</dt>
                <dd className="font-medium text-gray-900 dark:text-gray-100">{v}</dd>
              </div>
            ))}
          </dl>
          {/* Burn rate bar */}
          <div className="mt-4">
            <div className="flex justify-between text-xs text-gray-500 mb-1">
              <span>Burn Rate</span>
              <span style={{ color: burnColor }}>{burnPct}%</span>
            </div>
            <div className="h-2 bg-gray-200 dark:bg-gray-700 rounded-full">
              <div className="h-2 rounded-full transition-all" style={{ width: `${Math.min(burnPct, 100)}%`, backgroundColor: burnColor }} />
            </div>
          </div>
        </div>
      </div>

      {/* Cost by account chart */}
      {costSummary?.by_account?.length > 0 && (
        <div className="card p-6 mb-6">
          <h3 className="font-semibold text-gray-900 dark:text-gray-100 mb-4">Cost by Account</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={costSummary.by_account}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e9ecef" />
              <XAxis dataKey="account_number" tick={{ fontSize: 11 }} />
              <YAxis tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} tick={{ fontSize: 11 }} />
              <Tooltip formatter={(v: number) => fmt(v)} />
              <Bar dataKey="amount" fill="#4f6ef7" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* CLINs */}
      {clins && clins.length > 0 && (
        <div className="card overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-200 dark:border-gray-700">
            <h3 className="font-semibold text-gray-900 dark:text-gray-100">Contract Line Items (CLINs)</h3>
          </div>
          <table className="w-full">
            <thead className="bg-gray-50 dark:bg-gray-800">
              <tr>
                <th className="table-header">CLIN #</th>
                <th className="table-header">Title</th>
                <th className="table-header">Type</th>
                <th className="table-header text-right">Funded</th>
                <th className="table-header text-right">Ceiling</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
              {clins.map((c: { id: string; clin_number: string; clin_title?: string; clin_type: string; funded_amount?: number; ceiling_amount?: number }) => (
                <tr key={c.id}>
                  <td className="table-cell font-medium">{c.clin_number}</td>
                  <td className="table-cell text-gray-600 dark:text-gray-400">{c.clin_title ?? "—"}</td>
                  <td className="table-cell"><span className="badge badge-blue">{c.clin_type}</span></td>
                  <td className="table-cell text-right font-mono text-sm">{fmt(c.funded_amount ?? 0)}</td>
                  <td className="table-cell text-right font-mono text-sm">{fmt(c.ceiling_amount ?? 0)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
