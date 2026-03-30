import { formatCurrency } from "../utils/format";

const StatCard = ({ label, value, tone = "teal" }) => {
  const toneMap = {
    teal: "border-teal/40 text-teal",
    sun: "border-sun/40 text-sun",
    coral: "border-coral/40 text-coral",
  };

  return (
    <div className={`rounded-2xl border bg-slate-900/60 p-4 shadow-glow ${toneMap[tone]}`}>
      <p className="text-xs uppercase tracking-[0.2em] text-slate-400">{label}</p>
      <p className="mt-2 font-display text-2xl font-semibold text-white">
        {formatCurrency(value)}
      </p>
    </div>
  );
};

export default StatCard;
