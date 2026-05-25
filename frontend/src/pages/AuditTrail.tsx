import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { complianceApi } from "../services/api";

export default function AuditTrail() {
  const [tableFilter, setTableFilter] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["audit-trail", tableFilter],
    queryFn: () => complianceApi.auditTrail({ table_name: tableFilter || undefined, limit: 200 }).then(r => r.data),
  });

  const TABLES = ["timesheets", "timesheet_entries", "journal_entries", "journal_entry_lines", "contracts", "employees", "chart_of_accounts", "payroll_imports"];

  const ACTION_COLORS: Record<string, string> = {
    INSERT: "badge-green",
    UPDATE: "badge-yellow",
    DELETE: "badge-red",
    VIEW_SENSITIVE: "badge-blue",
  };

  return (
    <div className="p-8">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">Immutable Audit Trail</h1>
        <p className="text-gray-500 dark:text-gray-400 mt-1">
          Append-only log per DFARS 252.242-7006 — database trigger prevents any modification
        </p>
      </div>

      <div className="flex gap-3 mb-6">
        <select
          className="input w-auto"
          value={tableFilter}
          onChange={e => setTableFilter(e.target.value)}
        >
          <option value="">All tables</option>
          {TABLES.map(t => <option key={t} value={t}>{t}</option>)}
        </select>
      </div>

      <div className="card overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50 dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
            <tr>
              <th className="table-header">When</th>
              <th className="table-header">Action</th>
              <th className="table-header">Table</th>
              <th className="table-header">Changed By</th>
              <th className="table-header">Summary</th>
              <th className="table-header">IP</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
            {isLoading && (
              <tr><td colSpan={6} className="table-cell text-center text-gray-400 py-10">Loading...</td></tr>
            )}
            {data?.map((log: {
              id: string; changed_at: string; action: string; table_name: string;
              changed_by: string; change_summary?: string; ip_address?: string;
            }) => (
              <tr key={log.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50">
                <td className="table-cell text-xs text-gray-500 whitespace-nowrap">
                  {new Date(log.changed_at).toLocaleString()}
                </td>
                <td className="table-cell">
                  <span className={`badge ${ACTION_COLORS[log.action] || "badge-gray"}`}>{log.action}</span>
                </td>
                <td className="table-cell text-xs font-mono text-gray-600 dark:text-gray-400">{log.table_name}</td>
                <td className="table-cell text-xs font-mono text-gray-500">{log.changed_by.slice(0, 8)}…</td>
                <td className="table-cell text-xs text-gray-600 dark:text-gray-400 max-w-xs truncate">
                  {log.change_summary ?? "—"}
                </td>
                <td className="table-cell text-xs text-gray-500">{log.ip_address ?? "—"}</td>
              </tr>
            ))}
            {data?.length === 0 && !isLoading && (
              <tr><td colSpan={6} className="table-cell text-center text-gray-400 py-10">No audit records found</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
