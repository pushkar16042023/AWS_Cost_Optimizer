import { Server, Database, HardDrive, Zap, Globe } from "lucide-react";

function getIcon(type) {
  switch (type) {
    case "EC2":
      return <Server size={18} className="text-slate-500" />;
    case "RDS":
      return <Database size={18} className="text-slate-500" />;
    case "S3":
    case "EBS":
      return <HardDrive size={18} className="text-slate-500" />;
    case "Lambda":
      return <Zap size={18} className="text-slate-500" />;
    case "ElasticIP":
      return <Globe size={18} className="text-slate-500" />;
    default:
      return <Server size={18} className="text-slate-400" />;
  }
}

function getStatus(resource) {
  const cpu = resource.cpu_utilization;
  const type = resource.resource_type;

  if (type === "EBS" && (!cpu || cpu === 0)) return "Unused";
  if (type === "EC2" && cpu > 0 && cpu < 10) return "Underutilized";
  if (cpu > 0) return "Active";
  return "Healthy";
}

function statusStyle(status) {
  switch (status) {
    case "Unused":
      return "bg-red-50 text-red-600";
    case "Underutilized":
      return "bg-amber-50 text-amber-600";
    case "Active":
      return "bg-indigo-50 text-indigo-600";
    default:
      return "bg-emerald-50 text-emerald-600";
  }
}

export default function ResourceTable({ resources = [] }) {
  return (
    <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm">
      <div className="mb-6">
        <h2 className="text-slate-800 text-xl font-semibold">AWS Resources</h2>
        <p className="text-slate-500 text-sm">
          {resources.length > 0
            ? `${resources.length} resources discovered during latest scan`
            : "No resources found — run python main.py to crawl your AWS account"}
        </p>
      </div>

      {resources.length === 0 ? (
        <div className="text-center py-12 text-slate-400 border border-dashed border-slate-200 rounded-lg">
          <p>No AWS resources in database.</p>
          <p className="text-sm mt-2">
            Run <code className="text-slate-600 bg-slate-100 px-1.5 py-0.5 rounded text-xs">python main.py</code> to sync from AWS
          </p>
        </div>
      ) : (
        <div className="overflow-x-auto rounded-lg border border-slate-200">
          <table className="w-full">
            <thead>
              <tr className="text-slate-500 text-xs uppercase tracking-wide bg-slate-50 border-b border-slate-200">
                <th className="text-left py-3 px-4 font-medium">Resource</th>
                <th className="text-left py-3 px-4 font-medium">Name</th>
                <th className="text-left py-3 px-4 font-medium">Type</th>
                <th className="text-left py-3 px-4 font-medium">Monthly Cost</th>
                <th className="text-left py-3 px-4 font-medium">CPU</th>
                <th className="text-left py-3 px-4 font-medium">Storage (GB)</th>
                <th className="text-left py-3 px-4 font-medium">Discovered</th>
                <th className="text-left py-3 px-4 font-medium">Status</th>
              </tr>
            </thead>
            <tbody>
              {resources.map((item) => {
                const status = getStatus(item);

                return (
                  <tr
                    key={item.id}
                    className="border-b border-slate-100 hover:bg-slate-50 transition"
                  >
                    <td className="py-3.5 px-4">
                      <div className="flex items-center gap-3">
                        {getIcon(item.resource_type)}
                        <span className="text-slate-800 text-sm font-mono max-w-[200px] truncate">
                          {item.resource_id}
                        </span>
                      </div>
                    </td>
                    <td className="py-3.5 px-4 text-slate-600 text-sm">
                      {item.resource_name || "—"}
                    </td>
                    <td className="py-3.5 px-4">
                      <span className="text-slate-600 text-sm">{item.resource_type}</span>
                    </td>
                    <td className="py-3.5 px-4 text-slate-800 font-medium whitespace-nowrap text-sm">
                      ${(item.current_monthly_cost ?? 0).toFixed(2)}
                    </td>
                    <td className="py-3.5 px-4 text-slate-600 text-sm">
                      {item.cpu_utilization ? `${item.cpu_utilization}%` : "—"}
                    </td>
                    <td className="py-3.5 px-4 text-slate-600 text-sm">
                      {item.storage_gb ? item.storage_gb : "—"}
                    </td>
                    <td className="py-3.5 px-4 text-slate-500 text-sm whitespace-nowrap">
                      {item.created_at
                        ? new Date(item.created_at).toLocaleDateString()
                        : "—"}
                    </td>
                    <td className="py-3.5 px-4">
                      <span
                        className={`px-2.5 py-0.5 rounded-md text-xs font-medium ${statusStyle(status)}`}
                      >
                        {status}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
