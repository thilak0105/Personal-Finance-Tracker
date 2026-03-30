import { useEffect, useState } from "react";
import { Bar, Doughnut } from "react-chartjs-2";
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend,
  CategoryScale,
  LinearScale,
  BarElement,
} from "chart.js";
import Topbar from "../components/Topbar";
import { fetchSummary } from "../api/financeApi";
import { formatCurrency, getMonthYearLabel } from "../utils/format";

ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement);

const ReportsPage = () => {
  const today = new Date();
  const [month, setMonth] = useState(today.getMonth() + 1);
  const [year, setYear] = useState(today.getFullYear());
  const [summary, setSummary] = useState(null);

  useEffect(() => {
    fetchSummary({ month, year }).then(setSummary).catch(() => {});
  }, [month, year]);

  const byCategory = summary?.by_category || [];
  const budgetRows = summary?.budget_vs_actual || [];

  const categoryChart = {
    labels: byCategory.map((row) => row.category),
    datasets: [
      {
        label: "Spend",
        data: byCategory.map((row) => row.total),
        backgroundColor: ["#ff8a5b", "#f8b84b", "#1ce1c7", "#58a6ff", "#a3e635"],
        borderWidth: 0,
      },
    ],
  };

  const budgetChart = {
    labels: budgetRows.map((row) => row.category),
    datasets: [
      {
        label: "Budget",
        data: budgetRows.map((row) => row.budget),
        backgroundColor: "rgba(248, 184, 75, 0.6)",
      },
      {
        label: "Actual",
        data: budgetRows.map((row) => row.actual),
        backgroundColor: "rgba(255, 138, 91, 0.7)",
      },
    ],
  };

  return (
    <div className="flex flex-col gap-6">
      <Topbar title="Reports" subtitle="Visualize categories and budget impact." />

      <section className="grid gap-6 lg:grid-cols-[1.1fr_1fr]">
        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-glow">
          <h3 className="font-display text-lg text-white">Filter period</h3>
          <div className="mt-4 grid gap-4">
            <div>
              <label className="text-xs uppercase tracking-[0.2em] text-slate-500">Month</label>
              <input
                type="number"
                min="1"
                max="12"
                value={month}
                onChange={(event) => setMonth(Number(event.target.value))}
                className="mt-2 w-full rounded-2xl border border-white/10 bg-slate-950/60 px-4 py-3 text-sm text-white focus:border-teal focus:outline-none"
              />
            </div>
            <div>
              <label className="text-xs uppercase tracking-[0.2em] text-slate-500">Year</label>
              <input
                type="number"
                value={year}
                onChange={(event) => setYear(Number(event.target.value))}
                className="mt-2 w-full rounded-2xl border border-white/10 bg-slate-950/60 px-4 py-3 text-sm text-white focus:border-teal focus:outline-none"
              />
            </div>
            <p className="text-sm text-slate-400">Viewing {getMonthYearLabel(month, year)}</p>
          </div>
        </div>

        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-glow">
          <h3 className="font-display text-lg text-white">Monthly snapshot</h3>
          <div className="mt-4 space-y-3 text-sm text-slate-300">
            <p>Income: {formatCurrency(summary?.totals?.total_income)}</p>
            <p>Expenses: {formatCurrency(summary?.totals?.total_expense)}</p>
            <p>
              Net: {formatCurrency(
                (summary?.totals?.total_income || 0) - (summary?.totals?.total_expense || 0)
              )}
            </p>
          </div>
        </div>
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-glow">
          <h3 className="font-display text-lg text-white">Spend by category</h3>
          <div className="mt-6">
            {byCategory.length ? <Doughnut data={categoryChart} /> : <p className="text-sm text-slate-500">No data yet.</p>}
          </div>
        </div>

        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-glow">
          <h3 className="font-display text-lg text-white">Budget vs actual</h3>
          <div className="mt-6">
            {budgetRows.length ? (
              <Bar data={budgetChart} options={{ responsive: true, plugins: { legend: { labels: { color: "#cbd5f5" } } }, scales: { x: { ticks: { color: "#94a3b8" } }, y: { ticks: { color: "#94a3b8" } } } }} />
            ) : (
              <p className="text-sm text-slate-500">No budgets set for this month.</p>
            )}
          </div>
        </div>
      </section>
    </div>
  );
};

export default ReportsPage;
