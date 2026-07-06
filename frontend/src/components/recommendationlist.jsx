import { Server, Database, HardDrive, Zap, Globe } from "lucide-react";

function getIcon(type) {
  const t = (type || "").toLowerCase();
  if (t.includes("ec2")) return <Server size={18} className="text-slate-500" />;
  if (t.includes("rds")) return <Database size={18} className="text-slate-500" />;
  if (t.includes("s3") || t.includes("ebs") || t.includes("glacier"))
    return <HardDrive size={18} className="text-slate-500" />;
  if (t.includes("lambda")) return <Zap size={18} className="text-slate-500" />;
  if (t.includes("elastic") || t.includes("ip"))
    return <Globe size={18} className="text-slate-500" />;
  return <Server size={18} className="text-slate-400" />;
}

function formatType(type) {
  return (type || "unknown").replace(/_/g, " ").toUpperCase();
}

function riskStyle(level) {
  switch ((level || "").toUpperCase()) {
    case "HIGH":
      return "bg-red-50 text-red-600";
    case "MEDIUM":
      return "bg-amber-50 text-amber-600";
    case "LOW":
      return "bg-emerald-50 text-emerald-600";
    default:
      return "bg-slate-100 text-slate-600";
  }
}

export default function RecommendationList({ recommendations = [] }) {
  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
      <div className="mb-6">
        <h2 className="text-xl font-semibold text-slate-800">Top Recommendations</h2>
        <p className="text-slate-500 text-sm">
          {recommendations.length > 0
            ? `${recommendations.length} cost optimization opportunities from your AWS account`
            : "No recommendations yet — run the crawler and recommendation engine"}
        </p>
      </div>

      {recommendations.length === 0 ? (
        <div className="text-center py-12 text-slate-400 border border-dashed border-slate-200 rounded-lg">
          <p>No recommendations found.</p>
          <p className="text-sm mt-2">
            Run <code className="text-slate-600 bg-slate-100 px-1.5 py-0.5 rounded text-xs">python main.py</code> then{" "}
            <code className="text-slate-600 bg-slate-100 px-1.5 py-0.5 rounded text-xs">python -m app.main</code>
          </p>
        </div>
      ) : (
        <div className="overflow-x-auto rounded-lg border border-slate-200">
          <table className="w-full">
            <thead>
              <tr className="text-slate-500 text-xs uppercase tracking-wide bg-slate-50 border-b border-slate-200">
                <th className="text-left py-3 px-4 font-medium">Type</th>
                <th className="text-left py-3 px-4 font-medium">Resource</th>
                <th className="text-left py-3 px-4 font-medium">Description</th>
                <th className="text-left py-3 px-4 font-medium">Current Cost</th>
                <th className="text-left py-3 px-4 font-medium">Optimized Cost</th>
                <th className="text-left py-3 px-4 font-medium">Monthly Savings</th>
                <th className="text-left py-3 px-4 font-medium">Risk</th>
              </tr>
            </thead>
            <tbody>
              {recommendations.map((rec) => (
                <tr
                  key={rec.id}
                  className="border-b border-slate-100 hover:bg-slate-50 transition"
                >
                  <td className="py-3.5 px-4">
                    <div className="flex items-center gap-2">
                      {getIcon(rec.recommendation_type)}
                      <span className="text-slate-800 text-sm font-medium whitespace-nowrap">
                        {formatType(rec.recommendation_type)}
                      </span>
                    </div>
                  </td>
                  <td className="py-3.5 px-4">
                    <span className="text-slate-600 text-sm font-mono max-w-[180px] truncate block">
                      {rec.resource_id}
                    </span>
                  </td>
                  <td className="py-3.5 px-4">
                    <span className="text-slate-500 text-sm">{rec.description}</span>
                  </td>
                  <td className="py-3.5 px-4 text-slate-800 font-medium whitespace-nowrap text-sm">
                    ${(rec.current_monthly_cost ?? 0).toFixed(2)}
                  </td>
                  <td className="py-3.5 px-4 text-slate-600 whitespace-nowrap text-sm">
                    ${(rec.optimized_monthly_cost ?? 0).toFixed(2)}
                  </td>
                  <td className="py-3.5 px-4 text-emerald-600 font-semibold whitespace-nowrap text-sm">
                    ${(rec.monthly_savings ?? 0).toFixed(2)}
                  </td>
                  <td className="py-3.5 px-4">
                    <span
                      className={`px-2.5 py-0.5 rounded-md text-xs font-medium ${riskStyle(rec.risk_level)}`}
                    >
                      {rec.risk_level || "—"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
