import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import { useDarkMode } from "../hooks/useDarkMode";

const navItems = [
  { to: "/dashboard", label: "Dashboard", icon: "▦" },
  { to: "/contracts", label: "Contracts", icon: "📋" },
  { to: "/timekeeping", label: "Timekeeping", icon: "⏱" },
  { to: "/accounts", label: "Chart of Accounts", icon: "📊" },
  { to: "/ledger", label: "General Ledger", icon: "📒" },
  { to: "/labor", label: "Labor Distribution", icon: "👥" },
  { to: "/indirect-rates", label: "Indirect Rates", icon: "%" },
  { to: "/compliance", label: "SF 1408 Compliance", icon: "✓" },
  { to: "/reports", label: "Reports", icon: "📈" },
];

export default function Layout() {
  const { user, logout } = useAuth();
  const { dark, toggle } = useDarkMode();
  const navigate = useNavigate();

  return (
    <div className="flex h-screen bg-gray-50 dark:bg-gray-950">
      {/* Sidebar */}
      <aside className="w-64 flex-shrink-0 flex flex-col bg-white dark:bg-gray-900 border-r border-gray-200 dark:border-gray-800">
        {/* Brand */}
        <div className="px-6 py-5 border-b border-gray-200 dark:border-gray-800">
          <div className="text-brand-600 font-bold text-lg tracking-tight">GovCon ERP</div>
          <div className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">DCAA-Compliant</div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-3 py-4 space-y-0.5 overflow-y-auto">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-brand-50 dark:bg-brand-900/30 text-brand-700 dark:text-brand-400"
                    : "text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 hover:text-gray-900 dark:hover:text-gray-100"
                }`
              }
            >
              <span className="text-base">{item.icon}</span>
              {item.label}
            </NavLink>
          ))}
        </nav>

        {/* User bar */}
        <div className="px-4 py-4 border-t border-gray-200 dark:border-gray-800">
          <div className="flex items-center justify-between">
            <div className="min-w-0">
              <p className="text-sm font-medium text-gray-900 dark:text-gray-100 truncate">
                {user?.first_name} {user?.last_name}
              </p>
              <p className="text-xs text-gray-500 dark:text-gray-400 truncate">{user?.role}</p>
            </div>
            <div className="flex items-center gap-2 flex-shrink-0">
              <button onClick={toggle} className="p-1.5 rounded-md text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors" title="Toggle theme">
                {dark ? "☀" : "◑"}
              </button>
              <button onClick={logout} className="p-1.5 rounded-md text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors" title="Sign out">
                ↩
              </button>
            </div>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-y-auto">
        <Outlet />
      </main>
    </div>
  );
}
