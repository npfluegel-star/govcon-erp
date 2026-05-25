import { useQuery } from "@tanstack/react-query";
import { accountApi } from "../services/api";

const COST_TYPE_COLORS: Record<string, string> = {
  DIRECT: "badge-green",
  INDIRECT: "badge-blue",
  UNALLOWABLE: "badge-red",
  GENERAL: "badge-gray",
};

const POOL_COLORS: Record<string, string> = {
  FRINGE: "badge-yellow",
  OVERHEAD: "badge-blue",
  GA: "badge-gray",
};

export default function Accounts() {
  const { data: accounts, isLoading } = useQuery({
    queryKey: ["accounts"],
    queryFn: () => accountApi.list({ active_only: true }).then(r => r.data),
  });

  const grouped = (accounts ?? []).reduce((acc: Record<string, typeof accounts>, a: {
    account_number: string; account_name: string; cost_type: string;
    account_type: string; indirect_pool_assignment?: string;
    is_active: boolean; description?: string;
  }) => {
    const series = a.account_number[0];
    if (!acc[series]) acc[series] = [];
    acc[series].push(a);
    return acc;
  }, {});

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">Chart of Accounts</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            SF 1408 Criterion 1 — Direct, indirect, and unallowable cost segregation
          </p>
        </div>
        <button className="btn-primary">+ Add Account</button>
      </div>

      {isLoading && <div className="card p-8 text-center text-gray-400">Loading accounts...</div>}

      {Object.entries(grouped).sort().map(([series, accts]: [string, unknown]) => {
        const list = accts as Array<{
          id: string; account_number: string; account_name: string; cost_type: string;
          account_type: string; indirect_pool_assignment?: string; description?: string;
        }>;
        const firstAccount = list[0];
        const seriesLabel = {
          "1": "Assets", "2": "Liabilities", "3": "Equity",
          "4": "Revenue", "5": "Direct Costs", "6": "Fringe Pool",
          "7": "Overhead Pool", "8": "G&A Pool", "9": "Unallowable Costs",
        }[series] || series;

        return (
          <div key={series} className="card overflow-hidden mb-4">
            <div className="px-6 py-3 bg-gray-50 dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 flex items-center gap-3">
              <span className="font-bold text-gray-700 dark:text-gray-300">{series}xxx</span>
              <span className="text-sm text-gray-500">{seriesLabel}</span>
              {firstAccount && <span className={`badge ${COST_TYPE_COLORS[firstAccount.cost_type]}`}>{firstAccount.cost_type}</span>}
            </div>
            <table className="w-full">
              <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                {list.map((acc) => (
                  <tr key={acc.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50">
                    <td className="table-cell font-mono text-sm w-24">{acc.account_number}</td>
                    <td className="table-cell font-medium">{acc.account_name}</td>
                    <td className="table-cell">
                      <span className={`badge ${COST_TYPE_COLORS[acc.cost_type]}`}>{acc.cost_type}</span>
                    </td>
                    <td className="table-cell">
                      {acc.indirect_pool_assignment && (
                        <span className={`badge ${POOL_COLORS[acc.indirect_pool_assignment]}`}>{acc.indirect_pool_assignment}</span>
                      )}
                    </td>
                    <td className="table-cell text-xs text-gray-400 max-w-md truncate">{acc.description}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        );
      })}
    </div>
  );
}
