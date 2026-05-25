import { Routes, Route, Navigate } from "react-router-dom";
import { AuthContext, useAuthState } from "./hooks/useAuth";
import Layout from "./components/Layout";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Contracts from "./pages/Contracts";
import ContractDetail from "./pages/ContractDetail";
import Timekeeping from "./pages/Timekeeping";
import Accounts from "./pages/Accounts";
import Ledger from "./pages/Ledger";
import LedgerPeriods from "./pages/LedgerPeriods";
import Labor from "./pages/Labor";
import IndirectRates from "./pages/IndirectRates";
import Compliance from "./pages/Compliance";
import AuditTrail from "./pages/AuditTrail";
import Reports from "./pages/Reports";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const token = localStorage.getItem("access_token");
  if (!token) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export default function App() {
  const auth = useAuthState();

  return (
    <AuthContext.Provider value={auth}>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Layout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<Dashboard />} />
          <Route path="contracts" element={<Contracts />} />
          <Route path="contracts/:id" element={<ContractDetail />} />
          <Route path="timekeeping" element={<Timekeeping />} />
          <Route path="accounts" element={<Accounts />} />
          <Route path="ledger" element={<Ledger />} />
          <Route path="ledger/periods" element={<LedgerPeriods />} />
          <Route path="labor" element={<Labor />} />
          <Route path="indirect-rates" element={<IndirectRates />} />
          <Route path="compliance" element={<Compliance />} />
          <Route path="compliance/audit-trail" element={<AuditTrail />} />
          <Route path="reports" element={<Reports />} />
        </Route>
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </AuthContext.Provider>
  );
}
