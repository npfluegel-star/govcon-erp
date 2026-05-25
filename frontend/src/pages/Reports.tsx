import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { reportApi, ledgerApi } from "../services/api";

function downloadCsv(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export default function Reports() {
  const [selectedPeriod, setSelectedPeriod] = useState("");

  const { data: periods } = useQuery({ queryKey: ["periods"], queryFn: () => ledgerApi.periods().then(r => r.data) });
  const { data: contractCosts } = useQuery({
    queryKey: ["report-contract-costs"],
    queryFn: () => reportApi.contractCostSummary("json").then(r => r.data),
  });
  const { data: tsCompliance } = useQuery({
    queryKey: ["report-ts-compliance"],
    queryFn: () => reportApi.timesheetCompliance("json").then(r => r.data),
  });
  const { data: unallowable } = useQuery({
    queryKey: ["report-unallowable"],
    queryFn: () => reportApi.unallowableCosts("json").then(r => r.data),
  });

  const exportCsv = async (fn: () => Promise<{ data: Blob }>, filename: string) => {
    const res = await fn();
    downloadCsv(res.data, filename);
  };

  const fmt = (n: number) => new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n);

  return (
    <div className="p-8">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">Reports</h1>
        <p className="text-gray-500 dark:text-gray-400 mt-1">All reports available in JSON and CSV format</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        {/* Contract Cost Summary */}
        <div className="card p-5">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold text-gray-900 dark:text-gray-100">Contract Cost Summary</h3>
            <button
              onClick={() => exportCsv(() => reportApi.contractCostSummary("csv") as never, "contract_costs.csv")}
              className="text-xs text-brand-600 hover:text-brand-700"
            >
              Export CSV
            </button>
          </div>
          <p className="text-xs text-gray-500 mb-3">Total costs incurred by contract (excludes unallowable)</p>
          {contractCosts?.map((c: { contract_number: string; total_incurred: number; funded_amount: number }) => (
            <div key={c.contract_number} className="flex justify-between text-sm py-1 border-b border-gray-100 dark:border-gray-800 last:border-0">
              <span className="font-mono text-gray-700 dark:text-gray-300">{c.contract_number}</span>
              <span className="font-medium">{fmt(c.total_incurred)}</span>
            </div>
          ))}
          {!contractCosts?.length && <p className="text-sm text-gray-400">No data</p>}
        </div>

        {/* Timesheet Compliance */}
        <div className="card p-5">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold text-gray-900 dark:text-gray-100">Timesheet Compliance</h3>
            <button
              onClick={() => exportCsv(() => reportApi.timesheetCompliance("csv") as never, "ts_compliance.csv")}
              className="text-xs text-brand-600 hover:text-brand-700"
            >
              Export CSV
            </button>
          </div>
          {tsCompliance && (
            <>
              <div className={`text-3xl font-bold mb-2 ${
                tsCompliance.compliance_rate_pct >= 90 ? "text-success-600"
                : tsCompliance.compliance_rate_pct >= 70 ? "text-warning-600"
                : "text-danger-600"
              }`}>
                {tsCompliance.compliance_rate_pct}%
              </div>
              <p className="text-xs text-gray-500 mb-3">Certified this week</p>
              <div className="space-y-1 text-sm">
                <div className="flex justify-between"><span className="text-gray-500">Certified</span><span className="font-medium text-success-600">{tsCompliance.certified}</span></div>
                <div className="flex justify-between"><span className="text-gray-500">Pending</span><span className="font-medium text-warning-600">{tsCompliance.submitted_or_approved}</span></div>
                <div className="flex justify-between"><span className="text-gray-500">Missing</span><span className="font-medium text-danger-600">{tsCompliance.missing_or_draft}</span></div>
              </div>
            </>
          )}
        </div>

        {/* Unallowable Costs */}
        <div className="card p-5">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold text-gray-900 dark:text-gray-100">Unallowable Cost Register</h3>
            <button
              onClick={() => exportCsv(() => reportApi.unallowableCosts("csv") as never, "unallowable.csv")}
              className="text-xs text-brand-600 hover:text-brand-700"
            >
              Export CSV
            </button>
          </div>
          <p className="text-xs text-gray-500 mb-3">FAR 31 unallowable — never billed (SF 1408 Criterion 8)</p>
          {unallowable?.slice(0, 5).map((u: { entry_number: string; account_name: string; amount: number }, i: number) => (
            <div key={i} className="flex justify-between text-sm py-1 border-b border-gray-100 dark:border-gray-800 last:border-0">
              <span className="text-gray-600 dark:text-gray-400 truncate max-w-[150px]">{u.account_name}</span>
              <span className="font-medium text-danger-600">{fmt(u.amount)}</span>
            </div>
          ))}
          {!unallowable?.length && <p className="text-sm text-gray-400">No unallowable costs posted</p>}
        </div>
      </div>

      {/* Trial Balance */}
      <div className="card p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-gray-900 dark:text-gray-100">Trial Balance</h3>
          <div className="flex gap-3">
            <select
              className="input w-auto text-sm"
              value={selectedPeriod}
              onChange={e => setSelectedPeriod(e.target.value)}
            >
              <option value="">Select period...</option>
              {periods?.map((p: { id: string; period_name: string }) => (
                <option key={p.id} value={p.id}>{p.period_name}</option>
              ))}
            </select>
            {selectedPeriod && (
              <button
                onClick={() => exportCsv(
                  () => reportApi.trialBalance(selectedPeriod, "csv") as never,
                  "trial_balance.csv"
                )}
                className="btn-secondary text-xs"
              >
                Export CSV
              </button>
            )}
          </div>
        </div>
        {!selectedPeriod && (
          <p className="text-sm text-gray-400 text-center py-8">Select an accounting period to view the trial balance</p>
        )}
        {selectedPeriod && (
          <TrialBalanceTable periodId={selectedPeriod} />
        )}
      </div>
    </div>
  );
}

function TrialBalanceTable({ periodId }: { periodId: string }) {
  const { data } = useQuery({
    queryKey: ["trial-balance", periodId],
    queryFn: () => reportApi.trialBalance(periodId).then(r => r.data),
  });

  const fmt = (n: number) => new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(n);

  return (
    <table className="w-full">
      <thead>
        <tr className="text-left border-b border-gray-200 dark:border-gray-700">
          <th className="table-header">Account</th>
          <th className="table-header">Name</th>
          <th className="table-header">Type</th>
          <th className="table-header text-right">Debits</th>
          <th className="table-header text-right">Credits</th>
          <th className="table-header text-right">Balance</th>
        </tr>
      </thead>
      <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
        {data?.accounts?.map((a: { account_number: string; account_name: string; account_type: string; total_debits: number; total_credits: number; balance: number }) => (
          <tr key={a.account_number}>
            <td className="table-cell font-mono text-sm">{a.account_number}</td>
            <td className="table-cell">{a.account_name}</td>
            <td className="table-cell text-xs text-gray-500">{a.account_type}</td>
            <td className="table-cell text-right font-mono text-sm">{fmt(a.total_debits)}</td>
            <td className="table-cell text-right font-mono text-sm">{fmt(a.total_credits)}</td>
            <td className={`table-cell text-right font-mono text-sm font-medium ${a.balance < 0 ? "text-danger-600" : ""}`}>
              {fmt(a.balance)}
            </td>
          </tr>
        ))}
        {data?.accounts?.length === 0 && (
          <tr><td colSpan={6} className="table-cell text-center text-gray-400 py-8">No posted entries in this period</td></tr>
        )}
      </tbody>
      {data && (
        <tfoot className="bg-gray-50 dark:bg-gray-800 border-t-2 border-gray-300 dark:border-gray-600">
          <tr>
            <td colSpan={3} className="table-cell font-bold">
              {data.balanced ? "✓ Balanced" : "✗ Out of Balance"}
            </td>
            <td className="table-cell text-right font-bold font-mono">{fmt(data.total_debits)}</td>
            <td className="table-cell text-right font-bold font-mono">{fmt(data.total_credits)}</td>
            <td className="table-cell text-right font-bold font-mono">
              {fmt(data.total_debits - data.total_credits)}
            </td>
          </tr>
        </tfoot>
      )}
    </table>
  );
}
