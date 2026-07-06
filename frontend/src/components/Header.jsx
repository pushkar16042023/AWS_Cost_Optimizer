import { RefreshCw, CircleUserRound } from "lucide-react";

const SECTION_TITLES = {
  overview: "Overview",
  recommendations: "Recommendations",
  resources: "AWS Resources",
};

const SECTION_SUBTITLES = {
  overview: "Cost summary, trends, and utilization",
  recommendations: "Cost optimization opportunities",
  resources: "All discovered AWS resources",
};

export default function Header({ activeSection = "overview", onRefresh, loading, lastUpdated }) {
  const formattedTime = lastUpdated
    ? lastUpdated.toLocaleString()
    : "Not yet synced";

  return (
    <div className="h-[72px] border-b border-slate-200 bg-white flex items-center justify-between px-8 shrink-0">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          {SECTION_TITLES[activeSection] ?? "Dashboard"}
        </h1>
        <p className="text-slate-400 text-sm mt-0.5">
          {SECTION_SUBTITLES[activeSection]} · Last updated {formattedTime}
        </p>
      </div>

      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onRefresh}
          disabled={loading}
          className="bg-slate-800 hover:bg-slate-900 disabled:opacity-50 transition px-4 h-9 rounded-lg text-white text-sm font-medium flex items-center gap-2"
        >
          <RefreshCw size={15} className={loading ? "animate-spin" : ""} />
          {loading ? "Refreshing..." : "Refresh Data"}
        </button>

        <CircleUserRound size={32} className="text-slate-400" />
      </div>
    </div>
  );
}