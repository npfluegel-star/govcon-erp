import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { complianceApi } from "../services/api";
import ScoreGauge from "../components/ScoreGauge";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { Link } from "react-router-dom";

const CRITERION_LABELS: Record<number, string> = {
  1: "Direct/Indirect Segregation",
  2: "Direct Costs by Contract",
  3: "Indirect Allocation Method",
  4: "General Ledger Control",
  5: "Timekeeping System",
  6: "Labor Distribution",
  7: "Monthly Cost Posting",
  8: "Unallowable Cost Exclusion",
  9: "CLIN Identification",
  10: "Pre-Contract Segregation",
};

const SEVERITY_COLORS: Record<string, string> = {
  CRITICAL: "bg-red-100 dark:bg-red-900/30 border-red-200 dark:border-red-800 text-red-800 dark:text-red-300",
  HIGH: "bg-orange-50 dark:bg-orange-900/20 border-orange-200 dark:border-orange-800 text-orange-800 dark:text-orange-300",
  MEDIUM: "bg-yellow-50 dark:bg-yellow-900/20 border-yellow-200 dark:border-yellow-800 text-yellow-800 dark:text-yellow-300",
  LOW: "bg-blue-50 dark:bg-blue-900/20 border-blue-200 dark:border-blue-800 text-blue-800 dark:text-blue-300",
};

export default function Compliance() {
  const qc = useQueryClient();
  const { data: sf1408, isLoading } = useQuery({
    queryKey: ["sf1408"],
    queryFn: () => complianceApi.sf1408().then(r => r.data),
    refetchInterval: 30000,
  });

  const { data: history } = useQuery({
    queryKey: ["sf1408-history"],
    queryFn: () => complianceApi.history().then(r => r.data),
  });

  const snapshot = useMutation({
    mutationFn: () => complianceApi.saveSnapshot(),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["sf1408-history"] }),
  });

  const overallScore = sf1408?.overall_score ?? 0;
  const historyData = (history ?? [])
    .slice(0, 12)
    .reverse()
    .map((h: { snapshot_date: string; overall_score: number }) => ({
      date: h.snapshot_date,
      score: Math.round(Number(h.overall_score)),
    }));

  if (isLoading) return <div className="p-8 text-gray-400">Running SF 1408 assessment...</div>;

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">SF 1408 Compliance</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">Real-time accounting system adequacy assessment</p>
        </div>
        <div className="flex gap-3">
          <Link to="/compliance/audit-trail" className="btn-secondary">Audit Trail</Link>
          <button
            onClick={() => snapshot.mutate()}
            disabled={snapshot.isPending}
            className="btn-primary"
          >
            {snapshot.isPending ? "Saving..." : "Save Snapshot"}
          </button>
        </div>
      </div>

      {/* Overall score */}
      <div className="card p-8 mb-8 flex flex-col md:flex-row items-center gap-8">
        <div className="text-center">
          <ScoreGauge score={overallScore} size="lg" />
          <p className="text-sm text-gray-500 mt-2">Overall Score</p>
          <p className={`text-sm font-semibold mt-1 ${overallScore >= 80 ? "text-success-600" : overallScore >= 60 ? "text-warning-600" : "text-danger-600"}`}>
            {overallScore >= 80 ? "ADEQUATE" : overallScore >= 60 ? "MARGINAL" : "INADEQUATE"}
          </p>
        </div>
        {historyData.length > 1 && (
          <div className="flex-1">
            <p className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-3">Score History</p>
            <ResponsiveContainer width="100%" height={120}>
              <LineChart data={historyData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e9ecef" />
                <XAxis dataKey="date" tick={{ fontSize: 10 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 10 }} />
                <Tooltip />
                <Line type="monotone" dataKey="score" stroke="#4f6ef7" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      {/* Criteria grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
        {sf1408?.criteria.map((c: { criterion: number; score: number; passed: boolean; title: string; findings: Array<{ severity: string; description: string; remediation: string }> }) => (
          <div key={c.criterion} className={`card p-5 border-l-4 ${c.passed ? "border-l-success-600" : "border-l-danger-600"}`}>
            <div className="flex items-start justify-between mb-3">
              <div>
                <p className="text-xs font-semibold text-gray-500 dark:text-gray-400">CRITERION {c.criterion}</p>
                <p className="font-semibold text-gray-900 dark:text-gray-100 mt-0.5">{CRITERION_LABELS[c.criterion]}</p>
              </div>
              <div className="flex items-center gap-3 flex-shrink-0">
                <span className={`text-xl font-bold ${c.passed ? "text-success-600" : "text-danger-600"}`}>
                  {Math.round(c.score)}%
                </span>
                <span className={`text-lg ${c.passed ? "text-success-600" : "text-danger-600"}`}>
                  {c.passed ? "✓" : "✗"}
                </span>
              </div>
            </div>
            {/* Progress bar */}
            <div className="h-1.5 bg-gray-200 dark:bg-gray-700 rounded-full mb-3">
              <div
                className="h-1.5 rounded-full"
                style={{
                  width: `${c.score}%`,
                  backgroundColor: c.score >= 70 ? "#2f9e44" : c.score >= 50 ? "#f59f00" : "#e03131",
                }}
              />
            </div>
            {c.findings.map((f, i) => (
              <div key={i} className={`p-3 rounded-lg border text-xs mt-2 ${SEVERITY_COLORS[f.severity] || ""}`}>
                <p className="font-semibold mb-1">{f.severity}: {f.description}</p>
                <p className="opacity-80">→ {f.remediation}</p>
              </div>
            ))}
          </div>
        ))}
      </div>

      {/* All findings */}
      {sf1408?.findings?.length > 0 && (
        <div className="card p-6">
          <h3 className="font-semibold text-gray-900 dark:text-gray-100 mb-4">
            All Findings ({sf1408.findings.length})
          </h3>
          <div className="space-y-3">
            {["CRITICAL", "HIGH", "MEDIUM", "LOW"].map(severity =>
              sf1408.findings
                .filter((f: { severity: string }) => f.severity === severity)
                .map((f: { criterion: number; severity: string; description: string; remediation: string }, i: number) => (
                  <div key={`${severity}-${i}`} className={`p-4 rounded-lg border ${SEVERITY_COLORS[severity]}`}>
                    <div className="flex items-start justify-between gap-4">
                      <div>
                        <p className="text-xs font-bold uppercase tracking-wide opacity-70">{f.severity} · Criterion {f.criterion}</p>
                        <p className="font-medium mt-1">{f.description}</p>
                        <p className="text-sm opacity-80 mt-1">Remediation: {f.remediation}</p>
                      </div>
                    </div>
                  </div>
                ))
            )}
          </div>
        </div>
      )}
    </div>
  );
}
