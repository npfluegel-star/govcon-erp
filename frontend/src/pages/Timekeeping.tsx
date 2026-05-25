import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { timesheetApi } from "../services/api";
import StatusBadge from "../components/StatusBadge";

function getMonday(d: Date) {
  const day = d.getDay();
  const diff = d.getDate() - day + (day === 0 ? -6 : 1);
  return new Date(d.setDate(diff));
}

export default function Timekeeping() {
  const currentWeek = getMonday(new Date()).toISOString().split("T")[0];

  const { data: timesheets } = useQuery({
    queryKey: ["timesheets", currentWeek],
    queryFn: () => timesheetApi.list({ week_start: currentWeek }).then(r => r.data),
  });

  const { data: missing } = useQuery({
    queryKey: ["missing-timesheets"],
    queryFn: () => timesheetApi.missing().then(r => r.data),
  });

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">Timekeeping</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">Weekly timesheet management — week of {currentWeek}</p>
        </div>
        <Link to="/timekeeping/my-timesheet" className="btn-primary">My Timesheet</Link>
      </div>

      {/* Missing timesheets alert */}
      {missing && missing.length > 0 && (
        <div className="mb-6 p-4 rounded-lg bg-danger-100 dark:bg-red-900/20 border border-danger-200 dark:border-red-800">
          <p className="font-semibold text-danger-700 dark:text-red-400 text-sm">
            ⚠ {missing.length} Employee{missing.length > 1 ? "s" : ""} Without Completed Timesheets This Week
          </p>
          <p className="text-xs text-danger-600 dark:text-red-400 mt-1">
            DCAA requires contemporaneous time recording. Missing timesheets are a top audit finding.
          </p>
          <div className="mt-3 flex flex-wrap gap-2">
            {missing.slice(0, 6).map((e: { employee_id: string; name: string; timesheet_status: string }) => (
              <span key={e.employee_id} className="badge badge-red">{e.name}</span>
            ))}
            {missing.length > 6 && <span className="badge badge-red">+{missing.length - 6} more</span>}
          </div>
        </div>
      )}

      {/* Timesheet grid */}
      <div className="card overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200 dark:border-gray-700">
          <h3 className="font-semibold text-gray-900 dark:text-gray-100">Current Week Timesheets</h3>
        </div>
        <table className="w-full">
          <thead className="bg-gray-50 dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
            <tr>
              <th className="table-header">Employee</th>
              <th className="table-header">Week Start</th>
              <th className="table-header">Status</th>
              <th className="table-header text-right">Total Hours</th>
              <th className="table-header">Submitted</th>
              <th className="table-header">Certified</th>
              <th className="table-header">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
            {timesheets?.map((ts: {
              id: string; employee_id: string; week_start_date: string;
              status: string; total_hours: number;
              submitted_at?: string; employee_certified_at?: string;
            }) => (
              <tr key={ts.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors">
                <td className="table-cell text-gray-500">{ts.employee_id.slice(0, 8)}…</td>
                <td className="table-cell">{ts.week_start_date}</td>
                <td className="table-cell"><StatusBadge status={ts.status} /></td>
                <td className="table-cell text-right font-mono">{ts.total_hours}h</td>
                <td className="table-cell text-xs text-gray-500">
                  {ts.submitted_at ? new Date(ts.submitted_at).toLocaleDateString() : "—"}
                </td>
                <td className="table-cell text-xs text-gray-500">
                  {ts.employee_certified_at ? new Date(ts.employee_certified_at).toLocaleDateString() : "—"}
                </td>
                <td className="table-cell">
                  <Link to={`/timekeeping/${ts.id}`} className="text-xs text-brand-600 hover:text-brand-700">
                    View
                  </Link>
                </td>
              </tr>
            ))}
            {(!timesheets || timesheets.length === 0) && (
              <tr>
                <td colSpan={7} className="table-cell text-center text-gray-400 py-10">
                  No timesheets found for this week.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
