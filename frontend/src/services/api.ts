import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  async (error) => {
    if (error.response?.status === 401) {
      const refresh = localStorage.getItem("refresh_token");
      if (refresh) {
        try {
          const res = await axios.post(
            `${import.meta.env.VITE_API_URL || "http://localhost:8000"}/auth/refresh`,
            { refresh_token: refresh }
          );
          localStorage.setItem("access_token", res.data.access_token);
          localStorage.setItem("refresh_token", res.data.refresh_token);
          error.config.headers.Authorization = `Bearer ${res.data.access_token}`;
          return api.request(error.config);
        } catch {
          localStorage.clear();
          window.location.href = "/login";
        }
      } else {
        localStorage.clear();
        window.location.href = "/login";
      }
    }
    return Promise.reject(error);
  }
);

export default api;

// ── Auth ──────────────────────────────────────────────────────────────────────
export const authApi = {
  login: (email: string, password: string) => {
    const form = new FormData();
    form.append("username", email);
    form.append("password", password);
    return api.post("/auth/token", form, { headers: { "Content-Type": "application/x-www-form-urlencoded" } });
  },
  me: () => api.get("/auth/me"),
  logout: () => api.post("/auth/logout"),
};

// ── Organizations ──────────────────────────────────────────────────────────
export const orgApi = {
  list: () => api.get("/organizations/"),
  get: (id: string) => api.get(`/organizations/${id}`),
  create: (data: unknown) => api.post("/organizations/", data),
  update: (id: string, data: unknown) => api.patch(`/organizations/${id}`, data),
};

// ── Contracts ─────────────────────────────────────────────────────────────────
export const contractApi = {
  list: (status?: string) => api.get("/contracts/", { params: { status } }),
  get: (id: string) => api.get(`/contracts/${id}`),
  create: (data: unknown) => api.post("/contracts/", data),
  update: (id: string, data: unknown) => api.patch(`/contracts/${id}`, data),
  costSummary: (id: string) => api.get(`/contracts/${id}/cost-summary`),
  burnRate: (id: string) => api.get(`/contracts/${id}/burn-rate`),
  clins: (id: string) => api.get(`/contracts/${id}/clins`),
  createClin: (id: string, data: unknown) => api.post(`/contracts/${id}/clins`, data),
  activate: (id: string) => api.post(`/contracts/${id}/activate`),
};

// ── Timesheets ────────────────────────────────────────────────────────────────
export const timesheetApi = {
  list: (params?: Record<string, unknown>) => api.get("/timesheets/", { params }),
  get: (id: string) => api.get(`/timesheets/${id}`),
  create: (data: unknown) => api.post("/timesheets/", data),
  addEntry: (id: string, data: unknown) => api.post(`/timesheets/${id}/entries`, data),
  submit: (id: string) => api.post(`/timesheets/${id}/submit`),
  approve: (id: string) => api.post(`/timesheets/${id}/approve`),
  reject: (id: string, reason: string) => api.post(`/timesheets/${id}/reject`, { reason }),
  certify: (id: string, sig: string) => api.post(`/timesheets/${id}/certify`, { certification_signature: sig }),
  missing: () => api.get("/timesheets/missing"),
};

// ── Accounts ──────────────────────────────────────────────────────────────────
export const accountApi = {
  list: (params?: Record<string, unknown>) => api.get("/accounts/", { params }),
  summary: () => api.get("/accounts/summary"),
  get: (id: string) => api.get(`/accounts/${id}`),
  create: (data: unknown) => api.post("/accounts/", data),
  update: (id: string, data: unknown) => api.patch(`/accounts/${id}`, data),
};

// ── Journal Entries ───────────────────────────────────────────────────────────
export const ledgerApi = {
  list: (params?: Record<string, unknown>) => api.get("/journal-entries/", { params }),
  get: (id: string) => api.get(`/journal-entries/${id}`),
  create: (data: unknown) => api.post("/journal-entries/", data),
  submitForApproval: (id: string) => api.post(`/journal-entries/${id}/submit-for-approval`),
  approve: (id: string) => api.post(`/journal-entries/${id}/approve`),
  post: (id: string) => api.post(`/journal-entries/${id}/post`),
  trialBalance: (periodId: string) => api.get("/journal-entries/trial-balance", { params: { period_id: periodId } }),
  periods: () => api.get("/accounting-periods/"),
  createPeriod: (data: unknown) => api.post("/accounting-periods/", data),
  closePeriod: (id: string) => api.post(`/accounting-periods/${id}/close`),
  reopenPeriod: (id: string) => api.post(`/accounting-periods/${id}/reopen`),
};

// ── Payroll / Labor Distribution ──────────────────────────────────────────────
export const payrollApi = {
  imports: () => api.get("/payroll/imports"),
  import: (data: unknown) => api.post("/payroll/import", data),
  runDistribution: (importId: string, periodId: string) =>
    api.post(`/payroll/imports/${importId}/run-distribution`, null, { params: { period_id: periodId } }),
};

// ── Indirect Rates ────────────────────────────────────────────────────────────
export const rateApi = {
  pools: () => api.get("/indirect-rates/pools"),
  createPool: (data: unknown) => api.post("/indirect-rates/pools", data),
  calculate: (data: unknown) => api.post("/indirect-rates/calculate", data),
  history: (params?: Record<string, unknown>) => api.get("/indirect-rates/history", { params }),
  forwardPricing: () => api.get("/indirect-rates/forward-pricing-schedule"),
};

// ── Compliance ────────────────────────────────────────────────────────────────
export const complianceApi = {
  sf1408: () => api.get("/compliance/sf1408"),
  saveSnapshot: () => api.post("/compliance/sf1408/snapshot"),
  history: () => api.get("/compliance/sf1408/history"),
  auditTrail: (params?: Record<string, unknown>) => api.get("/compliance/audit-trail", { params }),
  far31Codes: () => api.get("/compliance/far31/codes"),
  scanTransactions: () => api.get("/compliance/far31/scan-transactions"),
};

// ── Reports ───────────────────────────────────────────────────────────────────
export const reportApi = {
  contractCostSummary: (format = "json") => api.get("/reports/contract-cost-summary", { params: { format }, responseType: format === "csv" ? "blob" : "json" }),
  indirectRateSchedule: (format = "json") => api.get("/reports/indirect-rate-schedule", { params: { format } }),
  unallowableCosts: (format = "json") => api.get("/reports/unallowable-cost-register", { params: { format } }),
  precontractCosts: (format = "json") => api.get("/reports/precontract-costs", { params: { format } }),
  trialBalance: (periodId: string, format = "json") => api.get("/reports/trial-balance", { params: { period_id: periodId, format } }),
  timesheetCompliance: (format = "json") => api.get("/reports/timesheet-compliance", { params: { format } }),
};

export const employeeApi = {
  list: () => api.get("/employees/"),
  get: (id: string) => api.get(`/employees/${id}`),
  create: (data: unknown) => api.post("/employees/", data),
  update: (id: string, data: unknown) => api.patch(`/employees/${id}`, data),
};

export const userApi = {
  list: () => api.get("/users/"),
  me: () => api.get("/users/me"),
  create: (data: unknown) => api.post("/users/", data),
  update: (id: string, data: unknown) => api.patch(`/users/${id}`, data),
  updateRole: (id: string, role: string) => api.patch(`/users/${id}/role`, { role }),
};
