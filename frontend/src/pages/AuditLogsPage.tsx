import { useEffect, useState } from "react";
import { adminApi } from "../api/v1adminApi";
import type { AuditLogItem } from "../types/admin";
import type { PaginationMeta } from "../types/common";

export default function AuditLogsPage() {
  const [logs, setLogs] = useState<AuditLogItem[]>([]);
  const [pagination, setPagination] = useState<PaginationMeta | null>(null);
  const [loading, setLoading] = useState(true);

  const [action, setAction] = useState("");
  const [resourceType, setResourceType] = useState("");
  const [username, setUsername] = useState("");
  const [createdFrom, setCreatedFrom] = useState("");
  const [createdTo, setCreatedTo] = useState("");

  const fetchLogs = async (page = 1) => {
    setLoading(true);
    try {
      const res = await adminApi.getAuditLogs({
        action: action || undefined,
        resource_type: resourceType || undefined,
        username: username || undefined,
        created_from: createdFrom || undefined,
        created_to: createdTo || undefined,
        page,
        page_size: 15,
      });
      setLogs(res.data.results);
      setPagination(res.data.pagination);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void fetchLogs(1);
  }, []);

  const inputClass =
    "rounded-md border border-gray-600 bg-[#374151] px-2.5 py-2 text-xs text-gray-100";

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-bold text-white">Nhật ký hệ thống (Audit Logs)</h1>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          void fetchLogs(1);
        }}
        className="grid grid-cols-1 sm:grid-cols-3 lg:grid-cols-6 gap-2.5 rounded-xl border border-gray-800 bg-[#1f2937] p-4"
      >
        <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="Username..." className={inputClass} />
        <select value={action} onChange={(e) => setAction(e.target.value)} className={inputClass}>
          <option value="">Mọi hành động</option>
          {["REGISTER", "LOGIN", "LOGIN_FAILED", "LOGOUT", "CREATE", "UPDATE", "DELETE", "DOWNLOAD", "SHARE", "COMMENT", "FAVORITE"].map((a) => (
            <option key={a} value={a}>{a}</option>
          ))}
        </select>
        <select value={resourceType} onChange={(e) => setResourceType(e.target.value)} className={inputClass}>
          <option value="">Mọi đối tượng</option>
          {["Auth", "User", "Document", "DocumentBulk", "DocumentShare", "DocumentComment", "PublicShareLink", "Author", "Category", "Tag"].map((r) => (
            <option key={r} value={r}>{r}</option>
          ))}
        </select>
        <input type="date" value={createdFrom} onChange={(e) => setCreatedFrom(e.target.value)} className={inputClass} />
        <input type="date" value={createdTo} onChange={(e) => setCreatedTo(e.target.value)} className={inputClass} />
        <button type="submit" className="rounded-md bg-blue-600 py-2 text-xs font-semibold text-white hover:bg-blue-500">
          Lọc nhật ký
        </button>
      </form>

      <div className="overflow-x-auto rounded-xl border border-gray-800 bg-[#1f2937]">
        <table className="min-w-full divide-y divide-gray-800 text-xs">
          <thead className="bg-gray-800/70 uppercase text-gray-400">
            <tr>
              <th className="p-3 text-left">Thời gian</th>
              <th className="p-3 text-left">Người thực hiện</th>
              <th className="p-3 text-left">Hành động</th>
              <th className="p-3 text-left">Đối tượng</th>
              <th className="p-3 text-left">Chi tiết</th>
              <th className="p-3 text-left">IP</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-800">
            {loading ? (
              <tr><td colSpan={6} className="p-6 text-center text-gray-400">Đang tải...</td></tr>
            ) : logs.map((log) => (
              <tr key={log.id} className="hover:bg-gray-800/40">
                <td className="p-3 whitespace-nowrap text-gray-400">
                  {new Date(log.created_at).toLocaleString("vi-VN")}
                </td>
                <td className="p-3 font-semibold text-gray-200">{log.actor_username}</td>
                <td className="p-3">
                  <span className={`rounded px-2 py-0.5 font-semibold ${
                    log.action === "DELETE" || log.action === "LOGIN_FAILED"
                      ? "bg-rose-500/20 text-rose-300"
                      : "bg-blue-500/20 text-blue-300"
                  }`}>
                    {log.action}
                  </span>
                </td>
                <td className="p-3 text-gray-300">{log.resource_type}</td>
                <td className="p-3 max-w-xs truncate font-mono text-[11px] text-gray-400">
                  {JSON.stringify(log.details)}
                </td>
                <td className="p-3 text-gray-400">{log.ip_address || "-"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {pagination && pagination.total_pages > 1 && (
        <div className="flex justify-between text-xs text-gray-400">
          <span>Trang {pagination.current_page} / {pagination.total_pages} (Tổng {pagination.total_items})</span>
          <div className="flex gap-2">
            <button disabled={!pagination.has_previous} onClick={() => void fetchLogs(pagination.current_page - 1)} className="rounded bg-gray-800 px-3 py-1 disabled:opacity-40">Trước</button>
            <button disabled={!pagination.has_next} onClick={() => void fetchLogs(pagination.current_page + 1)} className="rounded bg-gray-800 px-3 py-1 disabled:opacity-40">Sau</button>
          </div>
        </div>
      )}
    </div>
  );
}