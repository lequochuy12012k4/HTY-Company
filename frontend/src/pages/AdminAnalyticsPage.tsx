import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Download, FileText, HardDrive, Users, Wifi } from "lucide-react";
import { adminApi } from "../api/v1adminApi";
import type { DashboardAnalyticsResponse } from "../types/admin";

const PIE_COLORS = ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"];

export default function AdminAnalyticsPage() {
  const [days, setDays] = useState(30);
  const [data, setData] = useState<DashboardAnalyticsResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    adminApi
      .getAnalytics(days)
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, [days]);

  const formatMB = (bytes: number) => `${(bytes / (1024 * 1024)).toFixed(2)} MB`;

  if (loading || !data) {
    return <p className="p-6 text-sm text-gray-400">Đang tải dữ liệu thống kê...</p>;
  }

  const { summary } = data;
  const statCards = [
    { label: "Tổng tài liệu", value: summary.total_documents, icon: FileText, color: "text-blue-400" },
    { label: "Tổng dung lượng", value: formatMB(summary.total_storage_bytes), icon: HardDrive, color: "text-emerald-400" },
    { label: "User hoạt động / Tổng", value: `${summary.active_users} / ${summary.total_users}`, icon: Users, color: "text-amber-400" },
    { label: "Phiên đang Online (Redis)", value: summary.online_users, icon: Wifi, color: "text-purple-400" },
    { label: "Tổng lượt tải", value: summary.total_downloads, icon: Download, color: "text-rose-400" },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-bold text-white">Thống kê hệ thống (Analytics)</h1>
        <select
          value={days}
          onChange={(e) => setDays(Number(e.target.value))}
          className="rounded-md border border-gray-700 bg-[#1f2937] px-3 py-1.5 text-xs text-gray-100"
        >
          <option value={7}>7 ngày qua</option>
          <option value={30}>30 ngày qua</option>
          <option value={90}>90 ngày qua</option>
        </select>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        {statCards.map((c) => {
          const Icon = c.icon;
          return (
            <div key={c.label} className="rounded-xl border border-gray-800 bg-[#1f2937] p-4">
              <div className="flex items-center justify-between">
                <span className="text-xs text-gray-400">{c.label}</span>
                <Icon size={18} className={c.color} />
              </div>
              <p className="mt-2 text-xl font-bold text-white">{c.value}</p>
            </div>
          );
        })}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-5">
          <h2 className="mb-4 text-sm font-bold text-white">Số tài liệu tải lên theo ngày</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.uploads_over_time}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis dataKey="date" stroke="#9ca3af" fontSize={11} />
                <YAxis stroke="#9ca3af" fontSize={11} allowDecimals={false} />
                <Tooltip contentStyle={{ backgroundColor: "#111827", borderColor: "#374151", fontSize: "12px" }} />
                <Bar dataKey="count" name="Số tài liệu" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-5">
          <h2 className="mb-4 text-sm font-bold text-white">Tỉ lệ theo loại file</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data.by_file_type}
                  dataKey="count"
                  nameKey="file_type"
                  cx="50%"
                  cy="50%"
                  outerRadius={90}
                  label
                >
                  {data.by_file_type.map((_, idx) => (
                    <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: "#111827", borderColor: "#374151", fontSize: "12px" }} />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Top Users & Top Departments */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-5">
          <h2 className="mb-3 text-sm font-bold text-white">Top nhân viên đóng góp tài liệu</h2>
          <div className="divide-y divide-gray-800 text-xs">
            {data.top_users.map((u) => (
              <div key={u.uploaded_by__id} className="flex items-center justify-between py-2.5">
                <div>
                  <p className="font-semibold text-gray-100">{u.uploaded_by__fullName}</p>
                  <p className="text-gray-400">@{u.uploaded_by__username} • {u.uploaded_by__department}</p>
                </div>
                <span className="font-bold text-blue-400">{u.upload_count} tài liệu</span>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-5">
          <h2 className="mb-3 text-sm font-bold text-white">Top phòng ban</h2>
          <div className="divide-y divide-gray-800 text-xs">
            {data.top_departments.map((d, idx) => (
              <div key={idx} className="flex items-center justify-between py-2.5">
                <span className="font-semibold text-gray-100">{d.uploaded_by__department || "Chưa gán phòng"}</span>
                <span className="font-bold text-emerald-400">
                  {d.upload_count} tài liệu ({formatMB(d.total_size || 0)})
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}