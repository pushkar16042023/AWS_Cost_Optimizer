import {
  LayoutDashboard,
  Lightbulb,
  Server,
  UserCircle2,
  Cloud,
} from "lucide-react";

const menuItems = [
  { id: "overview", title: "Overview", icon: LayoutDashboard },
  { id: "recommendations", title: "Recommendations", icon: Lightbulb },
  { id: "resources", title: "AWS Resources", icon: Server },
];

export default function Sidebar({
  activeSection,
  onNavigate,
  accountId,
  recommendationCount = 0,
  resourceCount = 0,
}) {
  const badgeFor = (id) => {
    if (id === "recommendations" && recommendationCount > 0) return recommendationCount;
    if (id === "resources" && resourceCount > 0) return resourceCount;
    return null;
  };

  return (
    <div className="w-72 bg-white border-r border-slate-200 flex flex-col justify-between shrink-0">
      <div>
        <div className="px-6 pt-7 pb-5">
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-lg bg-violet-600 flex items-center justify-center">
              <Cloud className="text-white" size={22} />
            </div>
            <div>
              <h1 className="text-slate-800 font-bold text-xl">CloudSavvy</h1>
              <p className="text-slate-400 text-xs">AWS Cost Intelligence</p>
            </div>
          </div>
        </div>

        <div className="px-3 mt-4">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeSection === item.id;
            const badge = badgeFor(item.id);

            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onNavigate(item.id)}
                className={`w-full flex items-center justify-between gap-3 rounded-lg px-3 py-3 transition-all mb-1 text-sm ${
                  isActive
                    ? "bg-violet-600 text-white"
                    : "text-slate-600 hover:bg-slate-100"
                }`}
              >
                <div className="flex items-center gap-3">
                  <Icon size={18} />
                  <span className="font-medium">{item.title}</span>
                </div>
                {badge !== null && (
                  <span
                    className={`text-xs font-semibold px-1.5 py-0.5 rounded-full ${
                      isActive
                        ? "bg-white/20 text-white"
                        : "bg-slate-200 text-slate-600"
                    }`}
                  >
                    {badge}
                  </span>
                )}
              </button>
            );
          })}
        </div>
      </div>

      <div className="p-4 border-t border-slate-100">
        <div className="rounded-lg border border-slate-200 p-4">
          <p className="text-xs text-slate-400 uppercase tracking-wide">AWS Account</p>
          <p className="text-slate-700 font-medium text-sm mt-1">Connected</p>
          <p className="text-slate-500 text-xs font-mono mt-0.5">{accountId || "—"}</p>
          <p className="text-emerald-600 text-xs mt-1">eu-north-1</p>
        </div>

        <div className="flex items-center gap-2.5 mt-4 px-1">
          <UserCircle2 size={32} className="text-slate-400" />
          <div>
            <p className="text-slate-700 text-sm font-medium">Pushkar</p>
            <p className="text-slate-400 text-xs">Administrator</p>
          </div>
        </div>
      </div>
    </div>
  );
}