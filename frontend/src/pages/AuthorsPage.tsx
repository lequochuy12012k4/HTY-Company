import { useEffect, useState, type FormEvent } from "react";
import { Plus, Search, Trash2 } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { documentApi } from "../api/v1documentApi";
import type { Author } from "../types/document";
import type { PaginationMeta } from "../types/common";

export default function AuthorsPage() {
  const { user } = useAuth();
  const canManage = user?.role === "ADMIN" || user?.role === "MANAGER";

  const [authors, setAuthors] = useState<Author[]>([]);
  const [pagination, setPagination] = useState<PaginationMeta | null>(null);
  const [loading, setLoading] = useState(true);
  const [pageSize, setPageSize] = useState(10);

  const [searchQ, setSearchQ] = useState("");
  const [activeQuery, setActiveQuery] = useState("");

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [department, setDepartment] = useState("");

  const loadAuthors = async (page = 1, q = activeQuery, size = pageSize) => {
    setLoading(true);
    try {
      const res = q.trim()
        ? await documentApi.searchAuthors(q.trim(), undefined, page, size)
        : await documentApi.getAuthors(page, size);
      setAuthors(res.data.results);
      setPagination(res.data.pagination);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAuthors(1, "", pageSize);
  }, []);

  const handleSearch = (e: FormEvent) => {
    e.preventDefault();
    const trimmed = searchQ.trim();
    setActiveQuery(trimmed);
    void loadAuthors(1, trimmed, pageSize);
  };

  const handleResetSearch = () => {
    setSearchQ("");
    setActiveQuery("");
    void loadAuthors(1, "", pageSize);
  };

  const handleCreate = async (e: FormEvent) => {
    e.preventDefault();
    await documentApi.createAuthor({ name, email: email || undefined, department });
    setName("");
    setEmail("");
    setDepartment("");
    void loadAuthors(1, activeQuery, pageSize);
  };

  const handleDelete = async (author: Author) => {
    if (!window.confirm(`Xóa tác giả "${author.name}"?`)) return;
    await documentApi.deleteAuthor(author.id);
    const currentPage = pagination?.current_page || 1;
    const nextPage = authors.length === 1 && currentPage > 1 ? currentPage - 1 : currentPage;
    void loadAuthors(nextPage, activeQuery, pageSize);
  };

  const inputClass =
    "w-full rounded-md border border-gray-600 bg-[#374151] px-3 py-2 text-sm text-gray-100 focus:border-blue-500 focus:outline-none";

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-xl font-bold text-white">Quản lý Tác giả</h1>

        <div className="flex items-center gap-2 text-xs text-gray-400">
          <span>Hiển thị:</span>
          <select
            value={pageSize}
            onChange={(e) => {
              const newSize = Number(e.target.value);
              setPageSize(newSize);
              void loadAuthors(1, activeQuery, newSize);
            }}
            className="rounded-md border border-gray-700 bg-[#1f2937] px-2.5 py-1.5 text-gray-100"
          >
            <option value={5}>5 / trang</option>
            <option value={10}>10 / trang</option>
            <option value={20}>20 / trang</option>
            <option value={50}>50 / trang</option>
          </select>
        </div>
      </div>

      {/* Tìm kiếm Elasticsearch */}
      <form onSubmit={handleSearch} className="flex flex-wrap gap-2 max-w-lg">
        <div className="relative flex-1 min-w-[220px]">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            value={searchQ}
            onChange={(e) => setSearchQ(e.target.value)}
            placeholder="Tìm tác giả qua Elasticsearch..."
            className="w-full rounded-md border border-gray-600 bg-[#374151] py-2 pl-9 pr-3 text-sm text-white focus:border-blue-500 focus:outline-none"
          />
        </div>
        <button type="submit" className="rounded-md bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-500">
          Tìm
        </button>
        {activeQuery && (
          <button
            type="button"
            onClick={handleResetSearch}
            className="rounded-md border border-gray-600 bg-gray-800 px-3 py-2 text-xs font-semibold text-gray-300 hover:bg-gray-700"
          >
            Xóa lọc
          </button>
        )}
      </form>

      {/* Form thêm mới (Admin / Trưởng phòng) */}
      {canManage && (
        <form onSubmit={handleCreate} className="grid grid-cols-1 md:grid-cols-4 gap-3 rounded-xl border border-gray-800 bg-[#1f2937] p-4">
          <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Tên tác giả *" className={inputClass} required />
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email" className={inputClass} />
          <input value={department} onChange={(e) => setDepartment(e.target.value)} placeholder="Phòng ban" className={inputClass} />
          <button type="submit" className="flex items-center justify-center gap-1 rounded-md bg-blue-600 py-2 text-xs font-semibold text-white hover:bg-blue-500">
            <Plus size={14} /> Thêm tác giả
          </button>
        </form>
      )}

      {/* Bảng danh sách */}
      <div className="overflow-x-auto rounded-xl border border-gray-800 bg-[#1f2937]">
        <table className="min-w-full divide-y divide-gray-800 text-sm">
          <thead className="bg-gray-800/70 text-xs uppercase text-gray-400">
            <tr>
              <th className="p-3 text-left">Họ tên</th>
              <th className="p-3 text-left">Email</th>
              <th className="p-3 text-left">Phòng ban</th>
              <th className="p-3 text-left">Số tài liệu</th>
              {canManage && <th className="p-3 text-right">Xóa</th>}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-800">
            {loading ? (
              <tr>
                <td colSpan={canManage ? 5 : 4} className="p-6 text-center text-xs text-gray-400">
                  Đang tải...
                </td>
              </tr>
            ) : authors.length === 0 ? (
              <tr>
                <td colSpan={canManage ? 5 : 4} className="p-6 text-center text-xs text-gray-400">
                  Không có tác giả nào.
                </td>
              </tr>
            ) : (
              authors.map((a) => (
                <tr key={a.id} className="hover:bg-gray-800/40">
                  <td className="p-3 font-semibold text-gray-100">{a.name}</td>
                  <td className="p-3 text-xs text-gray-400">{a.email || "-"}</td>
                  <td className="p-3 text-xs text-gray-300">{a.department || "-"}</td>
                  <td className="p-3 text-xs text-blue-400">{a.document_count}</td>
                  {canManage && (
                    <td className="p-3 text-right">
                      <button
                        onClick={() => void handleDelete(a)}
                        className="text-rose-400 hover:text-rose-300"
                      >
                        <Trash2 size={15} />
                      </button>
                    </td>
                  )}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Thanh phân trang */}
      {pagination && pagination.total_items > 0 && (
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-gray-400">
          <span>
            Trang <strong className="text-gray-200">{pagination.current_page}</strong> /{" "}
            <strong className="text-gray-200">{pagination.total_pages}</strong> (Tổng{" "}
            <strong className="text-gray-200">{pagination.total_items}</strong> tác giả)
          </span>

          {pagination.total_pages > 1 && (
            <div className="flex items-center gap-2">
              <button
                disabled={!pagination.has_previous}
                onClick={() => void loadAuthors(pagination.current_page - 1)}
                className="rounded bg-gray-800 px-3 py-1.5 text-gray-200 hover:bg-gray-700 disabled:opacity-40"
              >
                Trước
              </button>
              <button
                disabled={!pagination.has_next}
                onClick={() => void loadAuthors(pagination.current_page + 1)}
                className="rounded bg-gray-800 px-3 py-1.5 text-gray-200 hover:bg-gray-700 disabled:opacity-40"
              >
                Sau
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}