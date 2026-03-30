import { NavLink } from "react-router-dom";

const navItems = [
  { label: "Dashboard", to: "/" },
  { label: "Expenses", to: "/expenses" },
  { label: "Income", to: "/income" },
  { label: "Budgets", to: "/budgets" },
  { label: "Reports", to: "/reports" },
];

const Sidebar = () => {
  return (
    <aside className="flex h-full w-full flex-col gap-6 rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-glow">
      <div>
        <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Expense Atlas</p>
        <h1 className="mt-2 font-display text-2xl text-white">Personal Finance</h1>
      </div>
      <nav className="flex flex-col gap-2">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `rounded-xl px-4 py-3 text-sm font-medium transition ${
                isActive
                  ? "bg-white/10 text-white"
                  : "text-slate-400 hover:bg-white/5 hover:text-white"
              }`
            }
          >
            {item.label}
          </NavLink>
        ))}
      </nav>
      <div className="mt-auto rounded-2xl border border-white/10 bg-slate-950/70 p-4 text-xs text-slate-400">
        Track cashflow, set budgets, and monitor category spend in one place.
      </div>
    </aside>
  );
};

export default Sidebar;
