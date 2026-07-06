import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from "recharts";

const COLORS = ["#6366f1", "#10b981", "#f59e0b", "#64748b", "#8b5cf6", "#06b6d4"];

export default function CostBreakdown({ breakdown = [] }) {
  const data = breakdown.map((item) => ({
    name: item.name,
    value: item.value ?? 0,
    count: item.count ?? 0,
  }));

  const total = data.reduce((sum, item) => sum + item.value, 0);

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm h-full">
      <h2 className="text-slate-800 text-xl font-semibold">Cost Breakdown</h2>
      <p className="text-slate-500 text-sm mt-1">Spend by AWS Service</p>

      {data.length === 0 ? (
        <div className="h-72 mt-4 flex items-center justify-center text-slate-400 text-sm">
          No cost data yet
        </div>
      ) : (
        <>
          <div className="h-72 mt-4">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data}
                  innerRadius={70}
                  outerRadius={100}
                  dataKey="value"
                  nameKey="name"
                >
                  {data.map((entry, index) => (
                    <Cell key={entry.name} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  formatter={(value) => [`$${Number(value).toFixed(2)}`, "Cost"]}
                  contentStyle={{
                    background: "#ffffff",
                    border: "1px solid #e2e8f0",
                    borderRadius: "8px",
                    color: "#1e293b",
                    fontSize: "13px",
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>

          <div className="space-y-2.5">
            {data.map((item, index) => (
              <div key={item.name} className="flex justify-between items-center">
                <div className="flex items-center gap-2.5">
                  <div
                    className="h-2.5 w-2.5 rounded-full"
                    style={{ backgroundColor: COLORS[index % COLORS.length] }}
                  />
                  <p className="text-slate-600 text-sm">
                    {item.name}
                    <span className="text-slate-400 text-xs ml-1">({item.count})</span>
                  </p>
                </div>
                <p className="text-slate-800 font-medium text-sm">${item.value.toFixed(2)}</p>
              </div>
            ))}
            <div className="flex justify-between items-center pt-2 border-t border-slate-100">
              <p className="text-slate-500 text-sm">Total</p>
              <p className="text-slate-800 font-semibold">${total.toFixed(2)}</p>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
