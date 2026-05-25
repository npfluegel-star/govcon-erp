import { useQuery } from "@tanstack/react-query";
import { complianceApi, contractApi, timesheetApi, ledgerApi } from "../services/api";
import ScoreGauge from "../components/ScoreGauge";
import { Link } from "react-router-dom";

function MetricCard({ label, value, sub, color = "text-gray-900 dark:text-gray-100" }: {
  label: string; value: string | number; sub?: string; color?: string;
}) {
  return (
    <div className="card p-5">
      <p className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider mb-1">{label}</p>
      <p className={`text-2xl font-bold ${color}`}>{value}</p>
      {sub && <p className="text-xs text-gray-400 mt-1">{sub}</p>}
    </div>
  );
}

export default function Dashboard() {
  const { data: sf1408 } = useQuery({ queryKey: ["sf1408"], queryFn: () => complianceApi.sf1408().then(r => r.data) });
  const { data: contracts } = useQuery({ queryKey: ["contracts"], queryFn: () => contractApi.list().then(r => r.data) });
  const { data: missing } = useQuery({ queryKey: ["missing-timesheets"], queryFn: () => timesheetApi.missing().then(r => r.data) });
  const { data: periods } = useQuery({ queryKey: ["periods"], queryFn: () => ledgerApi.periods().then(r => r.data) });

  const activeContracts = contracts?.filter((c: { status: string }) => c.status === "ACTIVE") ?? [];
  const lastClosedPeriod = periods?.find((p: { status: string }) => p.status === "CLOSED");
  const overallScore = sf1408?.overall_score ?? 0;
  const criticalFindings = sf1408?.findings?.filter((f: { severity: string }) => f.severity === "CRITICAL") ?? [];

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">Dashboard</h1>
        <p className="text-gray-500 dark:text-gray-400 mt-1">SF 1408 compliance overview and key metrics</p>
      </div>

      {/* SF 1408 Readiness Hero */}
      <div className="card p-8 mb-8 flex flex-col md:flex-row items-center gap-8 border-2 border-brand-100 dark:border-brand-900">
        <div className="flex flex-col items-center">
          <ScoreGauge score={overallScore} size="lg" />
          <p className="text-sm font-semibold text-gray-600 dark:text-gray-400 mt-3">SF 1408 Readiness Score</p>
        </div>
        <div className="flex-1">
          <h2 className="text-xl font-bold text-gray-900 dark:text-gray-100 mb-4">Accounting System Adequacy</h2>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
            {sf1408?.criteria.map((c: { criterion: number; score: number; passed: boolean; title: string }) => (
              <div key={c.criterion} className="text-center">
                <div className={`text-lg font-bold ${c.passed ? "text-success-600" : "text-danger-600"}`}>
                  {c.passed ? "✓" : "✗"}
                </div>
                <div className="text-xs text-gray-500 dark:text-gray-400">C{c.criterion}</div>
                <div className={`text-xs font-medium ${c.passed ? "text-success-700" : "text-danger-700"}`}>
                  {Math.round(c.score)}%
                </div>
              </div>
            ))}
          </div>
          {criticalFindings.length > 0 && (
            <div className="mt-4 p-3 rounded-lg bg-danger-100 dark:bg-red-900/20 border border-danger-200 dark:border-red-800">
              <p className="text-sm font-semibold text-danger-700 dark:text-red-400">
                {criticalFindings.length} Critical Finding{criticalFindings.length > 1 ? "s" : ""} — Immediate Action Required
              </p>
              <p className="text-xs text-danger-600 dark:text-red-400 mt-1">{criticalFindings[0]?.description}</p>
            </div>
          )}
          <div className="mt-4">
            <Link to="/compliance" className="text-sm text-brand-600 hover:text-brand-700 font-medium">
              View full compliance report →
            </Link>
          </div>
        </div>
      </div>

      {/* Key metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <MetricCard
          label="Active Contracts"
          value={activeContracts.length}
          sub={`${contracts?.length ?? 0} total`}
        />
        <MetricCard
          label="Missing Timesheets"
          value={missing?.length ?? 0}
          sub="this week"
          color={missing?.length > 0 ? "text-danger-600" : "text-success-600"}
        />
        <MetricCard
          label="Last Period Close"
          value={lastClosedPeriod?.period_name ?? "—"}
          sub={lastClosedPeriod?.closed_at ? new Date(lastClosedPeriod.closed_at).toLocaleDateString() : "No closed periods"}
        />
        <MetricCard
          label="Compliance Score"
          value={`${Math.round(overallScore)}%`}
          color={overallScore >= 80 ? "text-success-600" : overallScore >= 60 ? "text-warning-600" : "text-danger-600"}
        />
      </div>

      {/* Quick links */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link to="/timekeeping" className="card p-5 hover:border-brand-300 dark:hover:border-brand-700 transition-colors">
          <div className="text-2xl mb-2">⏱</div>
          <h3 className="font-semibold text-gray-900 dark:text-gray-100">Timesheet Management</h3>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
            {missing?.length > 0 ? `${missing.length} employees need attention` : "All timesheets current"}
          </p>
        </Link>
        <Link to="/ledger" className="card p-5 hover:border-brand-300 dark:hover:border-brand-700 transition-colors">
          <div className="text-2xl mb-2">📒</div>
          <h3 className="font-semibold text-gray-900 dark:text-gray-100">General Ledger</h3>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">Post journal entries with full segregation of duties</p>
        </Link>
        <Link to="/compliance" className="card p-5 hover:border-brand-300 dark:hover:border-brand-700 transition-colors">
          <div className="text-2xl mb-2">✓</div>
          <h3 className="font-semibold text-gray-900 dark:text-gray-100">SF 1408 Assessment</h3>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">Live readiness scoring across all 10 criteria</p>
        </Link>
      </div>
    </div>
  );
}
