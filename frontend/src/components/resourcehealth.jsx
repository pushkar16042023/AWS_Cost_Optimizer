const TYPE_COLORS = {
  EC2: "bg-indigo-500",
  RDS: "bg-emerald-500",
  Lambda: "bg-violet-500",
  S3: "bg-amber-500",
  EBS: "bg-slate-500",
  ElasticIP: "bg-cyan-500",
};

function buildUtilization(resources) {
  const byType = {};

  for (const resource of resources) {
    const type = resource.resource_type || "Other";
    if (!byType[type]) {
      byType[type] = { total: 0, count: 0 };
    }
    byType[type].total += Number(resource.cpu_utilization) || 0;
    byType[type].count += 1;
  }

  return Object.entries(byType).map(([name, { total, count }]) => ({
    name,
    usage: count > 0 ? Math.round(total / count) : 0,
    color: TYPE_COLORS[name] || "bg-slate-400",
  }));
}

export default function ResourceHealth({ resources = [], stats }) {
  const items = buildUtilization(resources);

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
      <h2 className="text-xl font-semibold text-slate-800">Resource Utilization</h2>
      <p className="text-slate-500 text-sm mb-6">Average CPU utilization by service</p>

      {items.length === 0 ? (
        <div className="text-slate-400 text-sm text-center py-8 border border-dashed border-slate-200 rounded-lg">
          No resource metrics yet
        </div>
      ) : (
        <div className="space-y-4">
          {items.map((item) => (
            <div key={item.name}>
              <div className="flex justify-between mb-1.5">
                <p className="text-slate-600 text-sm font-medium">{item.name}</p>
                <p className="text-slate-800 text-sm font-semibold">{item.usage}%</p>
              </div>
              <div className="h-2 bg-slate-100 rounded-full">
                <div
                  className={`h-2 rounded-full ${item.color}`}
                  style={{ width: `${Math.min(item.usage, 100)}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      )}

      {stats && (
        <div className="mt-6 pt-5 border-t border-slate-100 grid grid-cols-3 gap-3">
          <div className="text-center py-2">
            <p className="text-emerald-600 font-bold text-lg">{stats.low_risk_count ?? 0}</p>
            <p className="text-slate-400 text-xs mt-0.5">Low risk</p>
          </div>
          <div className="text-center py-2">
            <p className="text-amber-500 font-bold text-lg">{stats.medium_risk_count ?? 0}</p>
            <p className="text-slate-400 text-xs mt-0.5">Medium risk</p>
          </div>
          <div className="text-center py-2">
            <p className="text-red-500 font-bold text-lg">{stats.high_risk_count ?? 0}</p>
            <p className="text-slate-400 text-xs mt-0.5">High risk</p>
          </div>
        </div>
      )}
    </div>
  );
}
