import { RefreshCw, CheckCircle2, Clock3, Cloud } from "lucide-react";

function formatRelativeTime(date) {
  if (!date) return "Not yet synced";

  const seconds = Math.floor((Date.now() - date.getTime()) / 1000);
  if (seconds < 60) return "Just now";
  if (seconds < 3600) return `${Math.floor(seconds / 60)} minutes ago`;
  if (seconds < 86400) return `${Math.floor(seconds / 3600)} hours ago`;
  return date.toLocaleString();
}

export default function SyncStatus({
  lastUpdated,
  resourceCount = 0,
  recommendationCount = 0,
  onRefresh,
  loading = false,
}) {
  const inventoryDone = resourceCount > 0;
  const recommendationsDone = recommendationCount > 0;

  const steps = [
    {
      label: "Inventory",
      done: inventoryDone,
      detail: inventoryDone ? `${resourceCount} resources` : "Pending",
    },
    {
      label: "CloudWatch",
      done: true,
      detail: "Metrics stub",
    },
    {
      label: "Pricing",
      done: inventoryDone,
      detail: inventoryDone ? "Calculated" : "Pending",
    },
    {
      label: "Recommendations",
      done: recommendationsDone,
      detail: recommendationsDone ? `${recommendationCount} generated` : "Pending",
    },
  ];

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
      <div className="flex justify-between items-center">
        <div className="flex items-center gap-3">
          <div className="h-10 w-10 rounded-lg bg-slate-100 flex items-center justify-center">
            <Cloud className="text-slate-600" size={20} />
          </div>
          <div>
            <h2 className="text-slate-800 text-xl font-semibold">AWS Synchronization</h2>
            <p className="text-slate-500 text-sm">
              Last synced {formatRelativeTime(lastUpdated)}
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={onRefresh}
          disabled={loading}
          className="bg-violet-600 hover:bg-violet-700 disabled:opacity-50 transition px-5 py-2.5 rounded-lg text-white text-sm font-medium flex items-center gap-2"
        >
          <RefreshCw size={16} className={loading ? "animate-spin" : ""} />
          {loading ? "Syncing..." : "Sync AWS"}
        </button>
      </div>

      <div className="grid grid-cols-4 gap-4 mt-6">
        {steps.map((step) => (
          <div
            key={step.label}
            className="rounded-lg p-4 border border-slate-100 bg-slate-50/50"
          >
            {step.done ? (
              <CheckCircle2 className="text-emerald-500 mb-2" size={18} />
            ) : (
              <Clock3 className="text-slate-400 mb-2" size={18} />
            )}
            <p className="text-slate-700 font-medium text-sm">{step.label}</p>
            <p className="text-slate-400 text-xs mt-0.5">{step.detail}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
