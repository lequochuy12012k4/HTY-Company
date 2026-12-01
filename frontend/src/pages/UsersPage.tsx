import { useEffect, useState, type FormEvent } from "react";
import type { AxiosError } from "axios";
import { Edit2, Plus, Search, Trash2, X } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { authApi } from "../api/authApi";
import { userApi, type UserPayload } from "../api/userApi";
import type { RoleOption, User, UserRole } from "../types/auth";
import type { FieldErrors, PaginationMeta } from "../types/common";

export default function UsersPage() {
  const { user: currentUser } = useAuth();
  const isAdmin = currentUser?.role === "ADMIN";

  const [users, setUsers] = useState<User[]>([]);
  const [pagination, setPagination] = useState<PaginationMeta | null>(null);
  const [loading, setLoading] = useState(true);

  const [departments, setDepartments] = useState<string[]>([]);
  const [divisions, setDivisions] = useState<string[]>([]);
  const [roles, setRoles] = useState<RoleOption[]>([]);

  // Filters
  const [search, setSearch] = useState("");
  const [roleFilter, setRoleFilter] = useState<UserRole | "">("");
  const [deptFilter, setDeptFilter] = useState("");

  // Modal state
  const [modalOpen, setModalOpen] = useState(false);
  const [editingUser, setEditingUser] = useState<User | null>(null);
  const [form, setForm] = useState<UserPayload>({
    username: "",
    full_name: "",
    email: "",
    department: "",
    division: "",
    role: "STAFF",
    password: "",
    is_active: true,
  });
  const [errors, setErrors] = useState<FieldErrors>({});
  const [submitting, setSubmitting] = useState(false);

  const fetchUsers = async (page = 1) => {
    setLoading(true);
    try {
      const res = await userApi.list({
        search: search || undefined,
        role: roleFilter || undefined,
        department: deptFilter || undefined,
        page,
        page_size: 10,
      });
      setUsers(res.data.results);
      setPagination(res.data.pagination);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    authApi.getUserOptions().then((res) => {
      setDepartments(res.data.departments);
      setDivisions(res.data.divisions);
      setRoles(res.data.roles);
    });
    void fetchUsers(1);
  }, []);

  const openCreateModal = () => {
    setEditingUser(null);
    setForm({
      username: "",
      full_name: "",
      email: "",
      department: departments[0] || "",
      division: divisions[0] || "",
      role: "STAFF",
      password: "",
      is_active: true,
    });
    setErrors({});
    setModalOpen(true);
  };

  const openEditModal = (u: User) => {
    setEditingUser(u);
    setForm({
      username: u.username,
      full_name: u.full_name,
      email: u.email,
      department: u.department,
      division: u.division,
      role: u.role,
      password: "",
      is_active: u.is_active,
    });
    setErrors({});
    setModalOpen(true);
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setErrors({});
    try {
      if (editingUser) {
        const payload: Partial<UserPayload> = { ...form };
        if (!payload.password) delete payload.password;
        await userApi.update(editingUser.id, payload);
      } else {
        await userApi.create(form);
      }
      setModalOpen(false);
      void fetchUsers(pagination?.current_page || 1);
    } catch (err) {
      const axiosErr = err as AxiosError<FieldErrors>;
      if (axiosErr.response?.data) setErrors(axiosErr.response.data);
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (u: User) => {
    if (!window.confirm(`Xóa tài khoản "${u.full_name}" (${u.username})?`)) return;
    try {
      await userApi.remove(u.id);
      void fetchUsers(pagination?.current_page || 1);
    } catch (err) {
      const axiosErr = err as AxiosError<{ detail?: string }>;
      alert(axiosErr.response?.data?.detail || "Không thể xóa người dùng.");
    }
  };

  const renderErr = (field: string) => {
    const val = errors[field];
    if (!val) return null;
    const msgs = Array.isArray(val) ? val : [val];
    return msgs.map((m, i) => <p key={i} className="mt-1 text-xs text-rose-400">• {m}</p>);
  };

  const inputClass =
    "w-full rounded-md border border-gray-600 bg-[#374151] px-3 py-2 text-sm text-gray-100 focus:border-blue-500 focus:outline-none";

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white">Quản lý nhân sự</h1>
          <p className="text-xs text-gray-400">
            {isAdmin ? "Quản lý toàn bộ tài khoản công ty" : `Nhân sự thuộc phòng ${currentUser?.department}`}
          </p>
        </div>
        {isAdmin && (
          <button
            onClick={openCreateModal}
            className="flex items-center gap-1.5 rounded-md bg-blue-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-blue-500"
          >
            <Plus size={15} /> Thêm nhân sự
          </button>
        )}
      </div>

      {/* Filters */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void fetchUsers(1);
        }}
        className="grid grid-cols-1 sm:grid-cols-4 gap-3 rounded-xl border border-gray-800 bg-[#1f2937] p-4"
      >
        <div className="relative">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Tìm tên, username, email..."
            className={`${inputClass} pl-9`}
          />
        </div>
        <select
          value={roleFilter}
          onChange={(e) => setRoleFilter(e.target.value as UserRole | "")}
          className={inputClass}
        >
          <option value="">Tất cả vai trò</option>
          {roles.map((r) => <option key={r.value} value={r.value}>{r.label}</option>)}
        </select>
        {isAdmin && (
          <select value={deptFilter} onChange={(e) => setDeptFilter(e.target.value)} className={inputClass}>
            <option value="">Tất cả phòng</option>
            {departments.map((d) => <option key={d} value={d}>{d}</option>)}
          </select>
        )}
        <button type="submit" className="rounded-md bg-blue-600 py-2 text-xs font-semibold text-white hover:bg-blue-500">
          Lọc danh sách
        </button>
      </form>

      {/* Table */}
      <div className="overflow-x-auto rounded-xl border border-gray-800 bg-[#1f2937]">
        <table className="min-w-full divide-y divide-gray-800 text-sm">
          <thead className="bg-gray-800/70 text-xs uppercase text-gray-400">
            <tr>
              <th className="p-3 text-left">Họ và tên</th>
              <th className="p-3 text-left">Email</th>
              <th className="p-3 text-left">Phòng / Ban</th>
              <th className="p-3 text-left">Vai trò</th>
              <th className="p-3 text-left">Trạng thái</th>
              {isAdmin && <th className="p-3 text-right">Thao tác</th>}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-800">
            {loading ? (
              <tr><td colSpan={6} className="p-6 text-center text-xs text-gray-400">Đang tải...</td></tr>
            ) : users.map((u) => (
              <tr key={u.id} className="hover:bg-gray-800/40">
                <td className="p-3">
                  <p className="font-semibold text-white">{u.full_name}</p>
                  <p className="text-xs text-gray-400">@{u.username}</p>
                </td>
                <td className="p-3 text-xs text-gray-300">{u.email}</td>
                <td className="p-3 text-xs text-gray-300">{u.department || "-"} / {u.division || "-"}</td>
                <td className="p-3">
                  <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                    u.role === "ADMIN" ? "bg-rose-500/20 text-rose-300" :
                    u.role === "MANAGER" ? "bg-amber-500/20 text-amber-300" : "bg-blue-500/20 text-blue-300"
                  }`}>
                    {u.role_display}
                  </span>
                </td>
                <td className="p-3 text-xs">
                  {u.is_active ? (
                    <span className="text-emerald-400">Hoạt động</span>
                  ) : (
                    <span className="text-rose-400">Đã khóa</span>
                  )}
                </td>
                {isAdmin && (
                  <td className="p-3 text-right space-x-2">
                    <button onClick={() => openEditModal(u)} className="text-blue-400 hover:text-blue-300 p-1">
                      <Edit2 size={15} />
                    </button>
                    {u.id !== currentUser?.id && (
                      <button onClick={() => void handleDelete(u)} className="text-rose-400 hover:text-rose-300 p-1">
                        <Trash2 size={15} />
                      </button>
                    )}
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {pagination && pagination.total_pages > 1 && (
        <div className="flex justify-between text-xs text-gray-400">
          <span>Trang {pagination.current_page} / {pagination.total_pages}</span>
          <div className="flex gap-2">
            <button disabled={!pagination.has_previous} onClick={() => void fetchUsers(pagination.current_page - 1)} className="rounded bg-gray-800 px-3 py-1 disabled:opacity-40">Trước</button>
            <button disabled={!pagination.has_next} onClick={() => void fetchUsers(pagination.current_page + 1)} className="rounded bg-gray-800 px-3 py-1 disabled:opacity-40">Sau</button>
          </div>
        </div>
      )}

      {/* Modal Create/Edit */}
      {modalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
          <div className="w-full max-w-md rounded-xl border border-gray-700 bg-[#1f2937] p-6 shadow-2xl">
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-base font-bold text-white">
                {editingUser ? "Cập nhật nhân sự" : "Thêm nhân sự mới"}
              </h3>
              <button onClick={() => setModalOpen(false)} className="text-gray-400 hover:text-white"><X size={18} /></button>
            </div>
            <form onSubmit={handleSubmit} className="space-y-3">
              <div>
                <label className="mb-1 block text-xs font-semibold text-gray-300">Tên người dùng</label>
                <input value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} className={inputClass} required />
                {renderErr("username")}
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-gray-300">Họ và tên</label>
                <input value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} className={inputClass} required />
                {renderErr("full_name")}
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-gray-300">Email</label>
                <input type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} className={inputClass} required />
                {renderErr("email")}
              </div>
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="mb-1 block text-xs font-semibold text-gray-300">Phòng</label>
                  <select value={form.department} onChange={(e) => setForm({ ...form, department: e.target.value })} className={inputClass}>
                    {departments.map((d) => <option key={d} value={d}>{d}</option>)}
                  </select>
                </div>
                <div>
                  <label className="mb-1 block text-xs font-semibold text-gray-300">Ban</label>
                  <select value={form.division} onChange={(e) => setForm({ ...form, division: e.target.value })} className={inputClass}>
                    {divisions.map((d) => <option key={d} value={d}>{d}</option>)}
                  </select>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="mb-1 block text-xs font-semibold text-gray-300">Vai trò</label>
                  <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value as UserRole })} className={inputClass}>
                    {roles.map((r) => <option key={r.value} value={r.value}>{r.label}</option>)}
                  </select>
                </div>
                <div className="flex items-end pb-2">
                  <label className="flex items-center gap-2 text-xs text-gray-200 cursor-pointer">
                    <input type="checkbox" checked={form.is_active} onChange={(e) => setForm({ ...form, is_active: e.target.checked })} />
                    Đang hoạt động
                  </label>
                </div>
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-gray-300">
                  Mật khẩu {editingUser && "(bỏ trống nếu không đổi)"}
                </label>
                <input
                  type="password"
                  value={form.password || ""}
                  onChange={(e) => setForm({ ...form, password: e.target.value })}
                  className={inputClass}
                  required={!editingUser}
                />
                {renderErr("password")}
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button type="button" onClick={() => setModalOpen(false)} className="rounded-md bg-gray-700 px-4 py-2 text-xs font-semibold">Hủy</button>
                <button type="submit" disabled={submitting} className="rounded-md bg-blue-600 px-4 py-2 text-xs font-semibold text-white">
                  {submitting ? "Đang lưu..." : "Lưu lại"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}