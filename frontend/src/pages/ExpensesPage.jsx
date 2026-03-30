import { useEffect, useState } from "react";
import Topbar from "../components/Topbar";
import {
  createCategory,
  createExpense,
  deleteExpense,
  fetchCategories,
  fetchExpenses,
} from "../api/financeApi";
import { formatCurrency, formatDate } from "../utils/format";

const ExpensesPage = () => {
  const [categories, setCategories] = useState([]);
  const [expenses, setExpenses] = useState([]);
  const [form, setForm] = useState({ amount: "", category_id: "", note: "", spent_at: "" });
  const [newCategory, setNewCategory] = useState("");

  const load = () => {
    fetchCategories("expense").then(setCategories).catch(() => {});
    fetchExpenses().then(setExpenses).catch(() => {});
  };

  useEffect(() => {
    load();
  }, []);

  const handleChange = (event) => {
    setForm((prev) => ({ ...prev, [event.target.name]: event.target.value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    await createExpense({
      ...form,
      amount: Number(form.amount),
      category_id: form.category_id || null,
    });
    setForm({ amount: "", category_id: "", note: "", spent_at: "" });
    load();
  };

  const handleAddCategory = async () => {
    if (!newCategory.trim()) return;
    await createCategory({ name: newCategory.trim(), kind: "expense" });
    setNewCategory("");
    load();
  };

  const handleDelete = async (id) => {
    await deleteExpense(id);
    load();
  };

  return (
    <div className="flex flex-col gap-6">
      <Topbar title="Expenses" subtitle="Track every outgoing rupee with clarity." />

      <section className="grid gap-6 lg:grid-cols-[1.1fr_1fr]">
        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-glow">
          <h3 className="font-display text-lg text-white">Add expense</h3>
          <form className="mt-4 grid gap-4" onSubmit={handleSubmit}>
            <input
              name="amount"
              type="number"
              step="0.01"
              required
              placeholder="Amount"
              value={form.amount}
              onChange={handleChange}
              className="rounded-2xl border border-white/10 bg-slate-950/60 px-4 py-3 text-sm text-white focus:border-coral focus:outline-none"
            />
            <select
              name="category_id"
              value={form.category_id}
              onChange={handleChange}
              className="rounded-2xl border border-white/10 bg-slate-950/60 px-4 py-3 text-sm text-white focus:border-coral focus:outline-none"
            >
              <option value="">Select category</option>
              {categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
            <input
              name="note"
              type="text"
              placeholder="Note"
              value={form.note}
              onChange={handleChange}
              className="rounded-2xl border border-white/10 bg-slate-950/60 px-4 py-3 text-sm text-white focus:border-coral focus:outline-none"
            />
            <input
              name="spent_at"
              type="date"
              value={form.spent_at}
              onChange={handleChange}
              className="rounded-2xl border border-white/10 bg-slate-950/60 px-4 py-3 text-sm text-white focus:border-coral focus:outline-none"
            />
            <button className="rounded-2xl bg-coral px-4 py-3 text-sm font-semibold text-slate-950" type="submit">
              Save expense
            </button>
          </form>
        </div>

        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-glow">
          <h3 className="font-display text-lg text-white">Add category</h3>
          <div className="mt-4 flex gap-3">
            <input
              value={newCategory}
              onChange={(event) => setNewCategory(event.target.value)}
              placeholder="Category name"
              className="w-full rounded-2xl border border-white/10 bg-slate-950/60 px-4 py-3 text-sm text-white focus:border-teal focus:outline-none"
            />
            <button
              type="button"
              onClick={handleAddCategory}
              className="rounded-2xl border border-teal/40 px-4 py-3 text-sm text-teal"
            >
              Add
            </button>
          </div>
          <div className="mt-4 flex flex-wrap gap-2">
            {categories.map((category) => (
              <span key={category.id} className="rounded-full border border-white/10 px-3 py-1 text-xs text-slate-300">
                {category.name}
              </span>
            ))}
          </div>
        </div>
      </section>

      <section className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-glow">
        <h3 className="font-display text-lg text-white">Expense ledger</h3>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="text-xs uppercase tracking-[0.2em] text-slate-500">
              <tr>
                <th className="py-3">Category</th>
                <th>Date</th>
                <th>Note</th>
                <th className="text-right">Amount</th>
                <th></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5 text-slate-200">
              {expenses.map((expense) => (
                <tr key={expense.id}>
                  <td className="py-3">{expense.category_name || "Uncategorized"}</td>
                  <td>{formatDate(expense.spent_at)}</td>
                  <td className="text-slate-400">{expense.note || "-"}</td>
                  <td className="text-right text-coral">-{formatCurrency(expense.amount)}</td>
                  <td className="text-right">
                    <button
                      type="button"
                      onClick={() => handleDelete(expense.id)}
                      className="text-xs uppercase tracking-[0.2em] text-slate-400 hover:text-white"
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
              {expenses.length === 0 && (
                <tr>
                  <td colSpan="5" className="py-6 text-center text-slate-500">
                    No expenses yet.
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

export default ExpensesPage;
