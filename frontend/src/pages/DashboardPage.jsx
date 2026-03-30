import { useEffect, useState } from "react";
import Topbar from "../components/Topbar";
import StatCard from "../components/StatCard";
import { fetchExpenses, fetchIncomes, fetchSummary } from "../api/financeApi";
import { formatCurrency, formatDate, getMonthYearLabel } from "../utils/format";

const DashboardPage = () => {
  const [summary, setSummary] = useState(null);
  const [expenses, setExpenses] = useState([]);
  const [incomes, setIncomes] = useState([]);

  useEffect(() => {
    fetchSummary().then(setSummary).catch(() => {});
    fetchExpenses().then((rows) => setExpenses(rows.slice(0, 5))).catch(() => {});
    fetchIncomes().then((rows) => setIncomes(rows.slice(0, 5))).catch(() => {});
  }, []);

  const totals = summary?.totals || { total_expense: 0, total_income: 0 };
  const net = Number(totals.total_income || 0) - Number(totals.total_expense || 0);

  return (
    <div className="flex flex-col gap-6">
      <Topbar
        title="Dashboard"
        subtitle={`Snapshot for ${summary ? getMonthYearLabel(summary.month, summary.year) : "this month"}.`}
      />

      <section className="grid gap-4 md:grid-cols-3">
        <StatCard label="Income" value={totals.total_income} tone="teal" />
        <StatCard label="Expenses" value={totals.total_expense} tone="coral" />
        <StatCard label="Net" value={net} tone="sun" />
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-glow">
          <h3 className="font-display text-lg text-white">Recent expenses</h3>
          <div className="mt-4 flex flex-col gap-3">
            {expenses.length === 0 && <p className="text-sm text-slate-500">No expenses yet.</p>}
            {expenses.map((expense) => (
              <div key={expense.id} className="flex items-center justify-between border-b border-white/5 pb-3">
                <div>
                  <p className="text-sm text-white">{expense.category_name || "Uncategorized"}</p>
                  <p className="text-xs text-slate-400">{formatDate(expense.spent_at)}</p>
                </div>
                <p className="text-sm text-coral">-{formatCurrency(expense.amount)}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-glow">
          <h3 className="font-display text-lg text-white">Recent income</h3>
          <div className="mt-4 flex flex-col gap-3">
            {incomes.length === 0 && <p className="text-sm text-slate-500">No income yet.</p>}
            {incomes.map((income) => (
              <div key={income.id} className="flex items-center justify-between border-b border-white/5 pb-3">
                <div>
                  <p className="text-sm text-white">{income.category_name || "General"}</p>
                  <p className="text-xs text-slate-400">{formatDate(income.received_at)}</p>
                </div>
                <p className="text-sm text-teal">+{formatCurrency(income.amount)}</p>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
};

export default DashboardPage;
