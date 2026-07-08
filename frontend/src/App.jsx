import { useState, useEffect, useCallback } from "react";
import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import KPISection from "./components/KPISection";
import CostTrend from "./components/costTrend";
import CostBreakdown from "./components/costbreakdown";
import RecommendationList from "./components/recommendationlist";
import ResourceHealth from "./components/resourcehealth";
import ResourceTable from "./components/resourcetable";
import SyncStatus from "./components/syncstatus";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function App() {
  const [activeSection, setActiveSection] = useState("overview");
  const [dashboard, setDashboard] = useState(null);
  const [breakdown, setBreakdown] = useState([]);
  const [costHistory, setCostHistory] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [resources, setResources] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [lastUpdated, setLastUpdated] = useState(null);

  const fetchData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);

      const [dashboardRes, breakdownRes, historyRes, recsRes, resourcesRes, statsRes] =
        await Promise.all([
          fetch(`${API_URL}/api/dashboard`),
          fetch(`${API_URL}/api/dashboard/breakdown`),
          fetch(`${API_URL}/api/dashboard/cost-history?limit=30`),
          fetch(`${API_URL}/api/dashboard/top-recommendations?limit=50`),
          fetch(`${API_URL}/api/resources?limit=50`),
          fetch(`${API_URL}/api/stats/savings`),
        ]);

      if (!dashboardRes.ok || !breakdownRes.ok) {
        throw new Error("Failed to fetch data from API. Is the backend running?");
      }

      const [dashboardData, breakdownData, historyData, recsData, resourcesData, statsData] =
        await Promise.all([
          dashboardRes.json(),
          breakdownRes.json(),
          historyRes.json(),
          recsRes.json(),
          resourcesRes.json(),
          statsRes.json(),
        ]);

      setDashboard(dashboardData);
      setBreakdown(breakdownData);
      setCostHistory(historyData);
      setRecommendations(recsData);
      setResources(resourcesData);
      setStats(statsData);
      setLastUpdated(new Date());
    } catch (err) {
      setError(err.message);
      console.error("Error fetching data:", err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const accountId = resources[0]?.account_id ?? null;
  const recommendationCount =
    stats?.total_recommendations ?? dashboard?.recommendation_count ?? 0;
  const resourceCount = dashboard?.resource_count ?? 0;

  if (loading && !dashboard) {
    return (
      <div className="flex h-screen bg-zinc-100 items-center justify-center">
        <div className="text-center">
          <div className="h-10 w-10 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-slate-500 mt-4">Loading CloudSavvy...</p>
        </div>
      </div>
    );
  }

  if (error && !dashboard) {
    return (
      <div className="flex h-screen bg-zinc-100 items-center justify-center">
        <div className="text-center max-w-md bg-white rounded-2xl border border-slate-200 p-8 shadow-sm">
          <p className="text-red-500 text-lg font-semibold">Failed to load dashboard</p>
          <p className="text-slate-500 mt-2">{error}</p>
          <button
            type="button"
            onClick={fetchData}
            className="mt-6 bg-violet-600 hover:bg-violet-700 px-6 py-3 rounded-xl text-white"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-zinc-100">
      <Sidebar
        activeSection={activeSection}
        onNavigate={setActiveSection}
        accountId={accountId}
        recommendationCount={recommendationCount}
        resourceCount={resourceCount}
      />

      <div className="flex-1 flex flex-col min-w-0 overflow-hidden bg-zinc-50">
        <Header
          activeSection={activeSection}
          onRefresh={fetchData}
          loading={loading}
          lastUpdated={lastUpdated}
        />

        <main className="flex-1 overflow-y-auto p-8 space-y-8">
          {activeSection === "overview" && (
            <>
              <SyncStatus
                lastUpdated={lastUpdated}
                resourceCount={resourceCount}
                recommendationCount={recommendationCount}
                onRefresh={fetchData}
                loading={loading}
              />

              <KPISection dashboard={dashboard} stats={stats} />

              <div className="grid grid-cols-3 gap-8">
                <div className="col-span-2">
                  <CostTrend dashboard={dashboard} costHistory={costHistory} />
                </div>
                <CostBreakdown breakdown={breakdown} />
              </div>

              <ResourceHealth resources={resources} stats={stats} />
            </>
          )}

          {activeSection === "recommendations" && (
            <RecommendationList recommendations={recommendations} />
          )}

          {activeSection === "resources" && (
            <ResourceTable resources={resources} />
          )}
        </main>
      </div>
    </div>
  );
}
