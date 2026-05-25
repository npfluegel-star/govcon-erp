import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { ledgerApi } from "../services/api";
import StatusBadge from "../components/StatusBadge";

export default function LedgerPeriods() {
  const qc = useQueryClient();
  const { data: periods, isLoading } = useQuery({
    queryKey: ["periods"],
    queryFn: () => ledgerApi.periods().then(r => r.data),
  });

  const close = useMutation({
    mutationFn: (id: string) => ledgerApi.closePeriod(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["periods"] }),
  });

  const reopen = useMutation({
    mutationFn: (id: string) => ledgerApi.reopenPeriod(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["periods"] }),
  });

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">Accounting Periods</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            SF 1408 Criterion 7 — Monthly period closes required
          </p>
        </div>
        <button className="btn-primary">+ New Period</button>
      </div>

      <div className="card overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50 dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
            <tr>
              <th className="table-header">Period</th>
              <th className="table-header">Fiscal Year</th>
              <th className="table-header">Dates</th>
              <th className="table-header">Status</th>
              <th className="table-header">Closed</th>
              <th className="table-header">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
            {isLoading && <tr><td colSpan={6} className="table-cell text-center text-gray-400 py-8">Loading...</td></tr>}
            {periods?.map((p: {
              id: string; period_name: string; fiscal_year: number;
              start_date: string; end_date: string; status: string;
              closed_at?: string;
            }) => (
              <tr key={p.id}>
                <td className="table-cell font-medium">{p.period_name}</td>
                <td className="table-cell">{p.fiscal_year}</td>
                <td className="table-cell text-sm text-gray-500">{p.start_date} – {p.end_date}</td>
                <td className="table-cell"><StatusBadge status={p.status} /></td>
                <td className="table-cell text-sm text-gray-500">
                  {p.closed_at ? new Date(p.closed_at).toLocaleDateString() : "—"}
                </td>
                <td className="table-cell">
                  {p.status === "OPEN" && (
                    <button
                      onClick={() => close.mutate(p.id)}
                      className="text-xs text-danger-600 hover:text-danger-700 font-medium"
                    >
                      Close Period
                    </button>
                  )}
                  {p.status === "CLOSED" && (
                    <button
                      onClick={() => reopen.mutate(p.id)}
                      className="text-xs text-brand-600 hover:text-brand-700 font-medium"
                    >
                      Reopen
                    </button>
                  )}
                  {p.status === "LOCKED" && (
                    <span className="text-xs text-gray-400">Locked</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
