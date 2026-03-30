import api from "./client";

export const registerUser = (payload) => api.post("/auth/register", payload).then((res) => res.data);
export const loginUser = (payload) => api.post("/auth/login", payload).then((res) => res.data);
export const fetchMe = () => api.get("/me").then((res) => res.data);

export const fetchCategories = (kind) =>
  api.get("/categories", { params: kind ? { kind } : {} }).then((res) => res.data);
export const createCategory = (payload) => api.post("/categories", payload).then((res) => res.data);

export const fetchExpenses = (params = {}) =>
  api.get("/expenses", { params }).then((res) => res.data);
export const createExpense = (payload) => api.post("/expenses", payload).then((res) => res.data);
export const updateExpense = (id, payload) =>
  api.put(`/expenses/${id}`, payload).then((res) => res.data);
export const deleteExpense = (id) => api.delete(`/expenses/${id}`).then((res) => res.data);

export const fetchIncomes = (params = {}) =>
  api.get("/incomes", { params }).then((res) => res.data);
export const createIncome = (payload) => api.post("/incomes", payload).then((res) => res.data);
export const updateIncome = (id, payload) =>
  api.put(`/incomes/${id}`, payload).then((res) => res.data);
export const deleteIncome = (id) => api.delete(`/incomes/${id}`).then((res) => res.data);

export const fetchBudgets = (params = {}) =>
  api.get("/budgets", { params }).then((res) => res.data);
export const upsertBudget = (payload) => api.post("/budgets", payload).then((res) => res.data);
export const deleteBudget = (id) => api.delete(`/budgets/${id}`).then((res) => res.data);

export const fetchSummary = (params = {}) =>
  api.get("/reports/summary", { params }).then((res) => res.data);
