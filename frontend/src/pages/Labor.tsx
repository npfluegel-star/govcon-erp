import { useQuery } from "@tanstack/react-query";
import { payrollApi } from "../services/api";
import StatusBadge from "../components/StatusBadge";

export default function Labor() {
  const { data: imports } = useQuery({
    queryKey: ["payroll-imports"],
    queryFn: () => payrollApi.imports().then(r => r.data),
  });

  const fmt = (n: number) => new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n);

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">Labor Distribution</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            SF 1408 Criterion 6 — Distribute payroll costs to contracts and indirect pools
          </p>
        </div>
        <button className="btn-primary">Import Payroll</button>
      </div>

      <div className="card overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200 dark:border-gray-700">
          <h3 className="font-semibold">Payroll Imports</h3>
        </div>
        <table className="w-full">
          <thead className="bg-gray-50 dark:bg-gray-800">
            <tr>
              <th className="table-header">Import Date</th>
              <th className="table-header">Period</th>
              <th className="table-header">Source</th>
              <th className="table-header">Status</th>
              <th className="table-header text-right">Gross Payroll</th>
              <th className="table-header text-right">Employer Taxes</th>
              <th className="table-header text-right">Benefits</th>
              <th className="table-header">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
            {imports?.map((imp: {
              id: string; import_date: string; payroll_period_start: string;
              payroll_period_end: string; source: string; status: string;
              total_gross_payroll: number; total_employer_taxes: number; total_benefits: number;
            }) => (
              <tr key={imp.id}>
                <td className="table-cell">{imp.import_date}</td>
                <td className="table-cell text-sm text-gray-500">{imp.payroll_period_start} – {imp.payroll_period_end}</td>
                <td className="table-cell"><span className="badge badge-gray">{imp.source}</span></td>
                <td className="table-cell"><StatusBadge status={imp.status} /></td>
                <td className="table-cell text-right font-mono text-sm">{fmt(imp.total_gross_payroll)}</td>
                <td className="table-cell text-right font-mono text-sm">{fmt(imp.total_employer_taxes)}</td>
                <td className="table-cell text-right font-mono text-sm">{fmt(imp.total_benefits)}</td>
                <td className="table-cell">
                  <button className="text-xs text-brand-600 hover:text-brand-700 font-medium">Run Distribution</button>
                </td>
              </tr>
            ))}
            {!imports?.length && (
              <tr><td colSpan={8} className="table-cell text-center text-gray-400 py-10">No payroll imports yet</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
