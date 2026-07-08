import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";

export default function CostTrend({ dashboard, costHistory = [] }) {
  const current = dashboard?.current_monthly_cost ?? 0;
  const previous = costHistory.length
    ? costHistory[costHistory.length - 2]?.current_monthly_cost
    : null;

  const trendPct =
    previous && previous > 0
      ? (((current - previous) / previous) * 100).toFixed(1)
      : null;

  const data = costHistory.map((point) => ({
    label: point.label,
    cost: point.current_monthly_cost,
  }));

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h2 className="text-slate-800 text-xl font-semibold">Monthly Cost Trend</h2>
          <p className="text-slate-500 text-sm mt-1">
            Real cost snapshots captured from your database
          </p>
        </div>

        <div className="text-right">
          <p className="text-emerald-600 text-2xl font-bold">
            {trendPct === null ? "No history" : `${trendPct > 0 ? "+" : ""}${trendPct}%`}
          </p>
          <p className="text-slate-400 text-sm">
            {trendPct === null ? "waiting for another snapshot" : "vs previous snapshot"}
          </p>
        </div>
      </div>

      {data.length < 2 ? (
        <div className="h-[320px] flex items-center justify-center text-center text-slate-500">
          <div>
            <p className="font-medium">Not enough real history yet</p>
            <p className="text-sm mt-1">
              This chart now uses actual database snapshots only. Run the crawler again
              later to build a real trend line.
            </p>
          </div>
        </div>
      ) : (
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
      )}
    </div>
  );
}
