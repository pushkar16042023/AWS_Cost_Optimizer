import { DollarSign, TrendingDown, PiggyBank, Server } from "lucide-react";

export default function KPISection({ dashboard, stats }) {
  if (!dashboard) return null;

  const currentCost = dashboard.current_monthly_cost ?? 0;
  const savings = dashboard.monthly_savings ?? 0;
  const optimizedCost = dashboard.optimized_monthly_cost ?? 0;
  const resourceCount = dashboard.resource_count ?? 0;
  const savingsPct =
    currentCost > 0 ? ((savings / currentCost) * 100).toFixed(1) : "0.0";

  const cards = [
    {
      title: "Current Monthly Cost",
      value: `$${currentCost.toFixed(2)}`,
      subtitle: `Across ${resourceCount} resources`,
      icon: DollarSign,
      accent: "text-slate-600",
      accentBg: "bg-slate-100",
      barColor: "bg-slate-400",
      progress: 100,
    },
    {
      title: "Potential Savings",
      value: `$${savings.toFixed(2)}`,
      subtitle: `${savingsPct}% reduction`,
      icon: PiggyBank,
      accent: "text-emerald-600",
      accentBg: "bg-emerald-50",
      barColor: "bg-emerald-500",
      progress: Math.min(Number(savingsPct), 100),
    },
    {
      title: "Optimized Monthly Cost",
      value: `$${optimizedCost.toFixed(2)}`,
      subtitle: "After recommendations",
      icon: TrendingDown,
      accent: "text-violet-600",
      accentBg: "bg-violet-50",
      barColor: "bg-violet-400",
      progress: currentCost > 0 ? Math.min((optimizedCost / currentCost) * 100, 100) : 0,
    },
    {
      title: "Recommendations",
      value: String(stats?.total_recommendations ?? dashboard.recommendation_count ?? 0),
      subtitle: `$${(stats?.total_annual_savings ?? dashboard.annual_savings ?? 0).toFixed(2)}/yr potential`,
      icon: Server,
      accent: "text-orange-500",
      accentBg: "bg-orange-50",
      barColor: "bg-orange-400",
      progress: Math.min((stats?.total_recommendations ?? 0) * 10, 100),
    },
  ];

  return (
    <div className="grid grid-cols-4 gap-6">
      {cards.map((card) => {
        const Icon = card.icon;

        return (
          <div
            key={card.title}
            className="bg-white rounded-2xl border border-slate-200 p-6 hover:shadow-md hover:-translate-y-0.5 transition-all duration-200"
          >
            <div className="flex justify-between items-center">
              <div>
                <p className="text-slate-500 text-sm font-medium">{card.title}</p>
                <h2 className="text-3xl font-bold text-slate-800 mt-2">{card.value}</h2>
                <p className="text-slate-400 text-sm mt-2">{card.subtitle}</p>
              </div>
              <div
                className={`h-12 w-12 rounded-xl flex items-center justify-center ${card.accentBg} ${card.accent}`}
              >
                <Icon size={24} />
              </div>
            </div>

            <div className="mt-5">
              <div className="w-full h-1.5 rounded-full bg-slate-100">
                <div
                  className={`h-1.5 rounded-full ${card.barColor}`}
                  style={{ width: `${card.progress}%` }}
                />
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}