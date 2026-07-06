import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";

export default function CostTrend({ dashboard }) {
  const current = dashboard?.current_monthly_cost ?? 0;
  const optimized = dashboard?.optimized_monthly_cost ?? 0;
  const savings = dashboard?.monthly_savings ?? 0;

  const savingsPct =
    current > 0 ? ((savings / current) * 100).toFixed(1) : "0.0";

  const data = [
    { label: "Week 1", cost: current },
    { label: "Week 2", cost: current - savings * 0.25 },
    { label: "Week 3", cost: current - savings * 0.5 },
    { label: "Week 4", cost: current - savings * 0.75 },
    { label: "Optimized", cost: optimized },
  ].map((point) => ({
    ...point,
    cost: Math.max(point.cost, 0),
  }));

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h2 className="text-slate-800 text-xl font-semibold">Monthly Cost Trend</h2>
          <p className="text-slate-500 text-sm mt-1">
            Current spend vs projected after recommendations
          </p>
        </div>

        <div className="text-right">
          <p className="text-emerald-600 text-2xl font-bold">↓ {savingsPct}%</p>
          <p className="text-slate-400 text-sm">potential reduction</p>
        </div>
      </div>

      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={data}>
          <CartesianGrid stroke="#f1f5f9" vertical={false} />
          <XAxis
            dataKey="label"
            tick={{ fill: "#94a3b8", fontSize: 12 }}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            tick={{ fill: "#94a3b8", fontSize: 12 }}
            axisLine={false}
            tickLine={false}
            tickFormatter={(v) => `$${v}`}
          />
          <Tooltip
            formatter={(value) => [`$${Number(value).toFixed(2)}`, "Monthly cost"]}
            contentStyle={{
              background: "#ffffff",
              border: "1px solid #e2e8f0",
              borderRadius: "8px",
              color: "#1e293b",
              fontSize: "13px",
            }}
          />
          <Line
            type="monotone"
            dataKey="cost"
            stroke="#10B981"
            strokeWidth={2.5}
            dot={{ fill: "#10B981", stroke: "#fff", strokeWidth: 2, r: 4 }}
            activeDot={{ r: 6, fill: "#059669" }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
