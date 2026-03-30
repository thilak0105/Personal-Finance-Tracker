import { useAuth } from "../context/AuthContext";

const Topbar = ({ title, subtitle }) => {
  const { user, logout } = useAuth();

  return (
    <header className="flex flex-col gap-4 rounded-3xl border border-white/10 bg-slate-900/70 px-6 py-5 shadow-glow sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h2 className="font-display text-2xl text-white">{title}</h2>
        <p className="text-sm text-slate-400">{subtitle}</p>
      </div>
      <div className="flex flex-col gap-3 sm:items-end">
        <p className="text-sm text-slate-300">{user?.name || user?.email}</p>
        <button
          type="button"
          onClick={logout}
          className="rounded-full border border-white/10 px-4 py-2 text-xs uppercase tracking-[0.2em] text-slate-300 transition hover:border-white/30 hover:text-white"
        >
          Sign out
        </button>
      </div>
    </header>
  );
};

export default Topbar;
