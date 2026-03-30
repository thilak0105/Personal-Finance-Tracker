import { useEffect, useState } from "react";
import Topbar from "../components/Topbar";
import { deleteBudget, fetchBudgets, fetchCategories, upsertBudget } from "../api/financeApi";
import { formatCurrency, getMonthYearLabel } from "../utils/format";

const BudgetsPage = () => {
  const today = new Date();
  const [month, setMonth] = useState(today.getMonth() + 1);
  const [year, setYear] = useState(today.getFullYear());
  const [categories, setCategories] = useState([]);
  const [budgets, setBudgets] = useState([]);
  const [form, setForm] = useState({ category_id: "", amount: "" });

  const load = () => {
    fetchCategories("expense").then(setCategories).catch(() => {});
    fetchBudgets({ month, year }).then(setBudgets).catch(() => {});
  };

  useEffect(() => {
    load();
  }, [month, year]);

  const handleSubmit = async (event) => {
    event.preventDefault();
    await upsertBudget({
      category_id: form.category_id,
      month,
      year,
      amount: Number(form.amount),
    });
    setForm({ category_id: "", amount: "" });
    load();
  };

  const handleDelete = async (id) => {
    await deleteBudget(id);
    load();
  };

  return (
    <div className="flex flex-col gap-6">
      <Topbar title="Budgets" subtitle="Set monthly caps for each expense category." />

      <section className="grid gap-6 lg:grid-cols-[1.1fr_1fr]">
        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-glow">
          <h3 className="font-display text-lg text-white">Add budget</h3>
          <form className="mt-4 grid gap-4" onSubmit={handleSubmit}>
            <select
              value={form.category_id}
              onChange={(event) => setForm((prev) => ({ ...prev, category_id: event.target.value }))}
              className="rounded-2xl border border-white/10 bg-slate-950/60 px-4 py-3 text-sm text-white focus:border-sun focus:outline-none"
              required
            >
              <option value="">Select category</option>
              {categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
            <input
              type="number"
              step="0.01"
              required
              placeholder="Amount"
              value={form.amount}
              onChange={(event) => setForm((prev) => ({ ...prev, amount: event.target.value }))}
              className="rounded-2xl border border-white/10 bg-slate-950/60 px-4 py-3 text-sm text-white focus:border-sun focus:outline-none"
            />
            <button className="rounded-2xl bg-sun px-4 py-3 text-sm font-semibold text-slate-950" type="submit">
              Save budget
            </button>
          </form>
        </div>

        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-glow">
          <h3 className="font-display text-lg text-white">Budget period</h3>
          <div className="mt-4 grid gap-4">
            <div>
              <label className="text-xs uppercase tracking-[0.2em] text-slate-500">Month</label>
              <input
                type="number"
                min="1"
                max="12"
                value={month}
                onChange={(event) => setMonth(Number(event.target.value))}
                className="mt-2 w-full rounded-2xl border border-white/10 bg-slate-950/60 px-4 py-3 text-sm text-white focus:border-sun focus:outline-none"
              />
            </div>
            <div>
              <label className="text-xs uppercase tracking-[0.2em] text-slate-500">Year</label>
              <input
                type="number"
                value={year}
                onChange={(event) => setYear(Number(event.target.value))}
                className="mt-2 w-full rounded-2xl border border-white/10 bg-slate-950/60 px-4 py-3 text-sm text-white focus:border-sun focus:outline-none"
              />
            </div>
            <p className="text-sm text-slate-400">Viewing {getMonthYearLabel(month, year)}</p>
          </div>
        </div>
      </section>

      <section className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-glow">
        <h3 className="font-display text-lg text-white">Active budgets</h3>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="text-xs uppercase tracking-[0.2em] text-slate-500">
              <tr>
                <th className="py-3">Category</th>
                <th>Month</th>
                <th className="text-right">Amount</th>
                <th></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5 text-slate-200">
              {budgets.map((budget) => (
                <tr key={budget.id}>
                  <td className="py-3">{budget.category_name}</td>
                  <td>{getMonthYearLabel(budget.month, budget.year)}</td>
                  <td className="text-right text-sun">{formatCurrency(budget.amount)}</td>
                  <td className="text-right">
                    <button
                      type="button"
                      onClick={() => handleDelete(budget.id)}
                      className="text-xs uppercase tracking-[0.2em] text-slate-400 hover:text-white"
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
              {budgets.length === 0 && (
                <tr>
                  <td colSpan="4" className="py-6 text-center text-slate-500">
                    No budgets set yet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
};

export default BudgetsPage;
