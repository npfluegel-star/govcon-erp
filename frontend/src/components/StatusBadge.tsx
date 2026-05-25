const COLORS: Record<string, string> = {
  ACTIVE: "badge-green",
  POSTED: "badge-green",
  CERTIFIED: "badge-green",
  COMPLETED: "badge-green",
  RECONCILED: "badge-green",
  APPROVED: "badge-blue",
  SUBMITTED: "badge-blue",
  PENDING_APPROVAL: "badge-blue",
  PROCESSING: "badge-blue",
  DRAFT: "badge-gray",
  OPEN: "badge-gray",
  PENDING: "badge-gray",
  PROSPECT: "badge-gray",
  PRE_CONTRACT: "badge-yellow",
  REJECTED: "badge-red",
  CLOSED: "badge-red",
  LOCKED: "badge-red",
  TERMINATED: "badge-red",
  FAILED: "badge-red",
  MISSING: "badge-red",
};

export default function StatusBadge({ status }: { status: string }) {
  return <span className={COLORS[status] || "badge-gray"}>{status.replace(/_/g, " ")}</span>;
}
