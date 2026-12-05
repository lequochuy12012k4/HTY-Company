import { useEffect, useState, type FormEvent } from "react";
import type { AxiosError } from "axios";
import { Building2, Edit2, Plus, Search, Trash2, X } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { authApi } from "../api/v1authApi";
import { userApi, type UserPayload } from "../api/v1userApi";
import type { DepartmentItem, RoleOption, User, UserRole } from "../types/auth";
import type { FieldErrors, PaginationMeta } from "../types/common";
import { Eye, EyeOff } from "lucide-react";

export default function UsersPage() {
    const { user: currentUser } = useAuth();
    const isAdmin = currentUser?.role === "ADMIN";
    const isManager = currentUser?.role === "MANAGER";

    const [users, setUsers] = useState<User[]>([]);
    const [pagination, setPagination] = useState<PaginationMeta | null>(null);
    const [loading, setLoading] = useState(true);

    const [departments, setDepartments] = useState<string[]>([]);
    const [departmentDivisions, setDepartmentDivisions] = useState<Record<string, string[]>>({});
    const [roles, setRoles] = useState<RoleOption[]>([]);

    // Filters
    const [search, setSearch] = useState("");
    const [roleFilter, setRoleFilter] = useState<UserRole | "">("");
    const [deptFilter, setDeptFilter] = useState("");

    // Modal User Create/Edit
    const [modalOpen, setModalOpen] = useState(false);
    const [editingUser, setEditingUser] = useState<User | null>(null);
    const [form, setForm] = useState<UserPayload>({
        username: "",
        fullName: "",
        email: "",
        department: "",
        division: "",
        role: "STAFF",
        password: "",
        is_active: true,
    });
    const [errors, setErrors] = useState<FieldErrors>({});
    const [submitting, setSubmitting] = useState(false);

    // Modal Quản lý Phòng / Ban (Admin & Trưởng phòng)
    const [deptModalOpen, setDeptModalOpen] = useState(false);
    const [deptList, setDeptList] = useState<DepartmentItem[]>([]);
    const [newDeptName, setNewDeptName] = useState("");
    const [selectedDeptId, setSelectedDeptId] = useState("");
    const [newDivName, setNewDivName] = useState("");
    const [deptError, setDeptError] = useState("");
    const [showPassword, setShowPassword] = useState(false);
    const loadOptions = async () => {
        const res = await authApi.getUserOptions();
        setDepartments(res.data.departments);
        setDepartmentDivisions(res.data.department_divisions || {});
        setRoles(res.data.roles);
    };

    const loadDepartmentItems = async () => {
        const res = await userApi.getDepartments();
        const list = res.data.results;
        setDeptList(list);

        if (isManager && currentUser?.department) {
            const ownDept = list.find((d) => d.name === currentUser.department);
            setSelectedDeptId(ownDept ? ownDept.id : "");
        } else if (!selectedDeptId || !list.some((d) => d.id === selectedDeptId)) {
            setSelectedDeptId(list[0]?.id || "");
        }
    };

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
        void loadOptions();
        void fetchUsers(1);
    }, []);

    const openDeptModal = () => {
        setDeptError("");
        void loadDepartmentItems();
        setDeptModalOpen(true);
    };

    const handleCreateDept = async (e: FormEvent) => {
        e.preventDefault();
        setDeptError("");
        try {
            const created = await userApi.createDepartment({ name: newDeptName.trim() });
            setNewDeptName("");
            setSelectedDeptId(created.data.id);
            await Promise.all([loadDepartmentItems(), loadOptions()]);
        } catch (err) {
            const axiosErr = err as AxiosError<{ name?: string[] }>;
            setDeptError(axiosErr.response?.data?.name?.[0] || "Không thể tạo phòng ban.");
        }
    };

    const handleCreateDiv = async (e: FormEvent) => {
        e.preventDefault();
        if (!selectedDeptId) return;
        setDeptError("");
        try {
            await userApi.createDivision({ department: selectedDeptId, name: newDivName.trim() });
            setNewDivName("");
            await Promise.all([loadDepartmentItems(), loadOptions()]);
        } catch {
            setDeptError("Ban này đã tồn tại trong phòng hoặc dữ liệu không hợp lệ.");
        }
    };

    const openCreateModal = () => {
        const firstDept = departments[0] || "";
        const firstDiv = (departmentDivisions[firstDept] || [])[0] || "";
        setEditingUser(null);
        setForm({
            username: "",
            fullName: "",
            email: "",
            department: firstDept,
            division: firstDiv,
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
            fullName: u.fullName,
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
                if (!isAdmin) {
                    delete payload.role;
                    delete payload.department;
                }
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
        if (!window.confirm(`Xóa tài khoản "${u.fullName || u.username}" (${u.username})?`)) return;
        try {
            await userApi.remove(u.id);
            void fetchUsers(pagination?.current_page || 1);
        } catch (err) {
            const axiosErr = err as AxiosError<{ detail?: string }>;
            alert(axiosErr.response?.data?.detail || "Không thể xóa người dùng.");
        }
    };

    const canEditRow = (u: User) =>
        isAdmin || (isManager && u.role === "STAFF" && u.department === currentUser?.department);

    const availableDivisions = form.department
        ? departmentDivisions[form.department] || []
        : [];

    const renderErr = (field: string) => {
        const val = errors[field];
        if (!val) return null;
        const msgs = Array.isArray(val) ? val : [val];
        return msgs.map((m, i) => (
            <p key={i} className="mt-1 text-xs text-rose-500 dark:text-rose-400">
                • {m}
            </p>
        ));
    };

    const inputClass =
        "w-full rounded-md border border-gray-300 bg-gray-50 px-3 py-2 text-sm text-gray-900 focus:border-blue-500 focus:outline-none disabled:cursor-not-allowed disabled:opacity-60 dark:border-gray-600 dark:bg-[#374151] dark:text-gray-100";

    return (
        <div className="space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                    <h1 className="text-xl font-bold text-gray-900 dark:text-white">Quản lý nhân sự</h1>
                    <p className="text-xs text-gray-500 dark:text-gray-400">
                        {isAdmin
                            ? "Quản lý toàn bộ tài khoản & cơ cấu Phòng / Ban công ty"
                            : `Chỉnh sửa nhân viên & quản lý Ban thuộc phòng ${currentUser?.department}`}
                    </p>
                </div>

                <div className="flex items-center gap-2">
                    {(isAdmin || (isManager && Boolean(currentUser?.department))) && (
                        <button
                            onClick={openDeptModal}
                            className="flex items-center gap-1.5 rounded-md border border-gray-300 bg-white px-3.5 py-2 text-xs font-semibold text-gray-700 hover:bg-gray-50 dark:border-gray-700 dark:bg-[#1f2937] dark:text-gray-200 dark:hover:bg-gray-800"
                        >
                            <Building2 size={15} className="text-blue-500" />
                            {isAdmin ? "Quản lý Phòng / Ban" : "Quản lý Ban"}
                        </button>
                    )}
                    {isAdmin && (
                        <button
                            onClick={openCreateModal}
                            className="flex items-center gap-1.5 rounded-md bg-blue-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-blue-500"
                        >
                            <Plus size={15} /> Thêm nhân sự
                        </button>
                    )}
                </div>
            </div>

            {/* Filters */}
            <form
                onSubmit={(e) => {
                    e.preventDefault();
                    void fetchUsers(1);
                }}
                className={`grid grid-cols-1 ${isAdmin ? "sm:grid-cols-4" : "sm:grid-cols-3"} gap-3 rounded-xl border border-gray-200 bg-white p-4 dark:border-gray-800 dark:bg-[#1f2937]`}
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
                    {roles.map((r) => (
                        <option key={r.value} value={r.value}>
                            {r.label}
                        </option>
                    ))}
                </select>
                {isAdmin && (
                    <select
                        value={deptFilter}
                        onChange={(e) => setDeptFilter(e.target.value)}
                        className={inputClass}
                    >
                        <option value="">Tất cả phòng</option>
                        {departments.map((d) => (
                            <option key={d} value={d}>
                                {d}
                            </option>
                        ))}
                    </select>
                )}
                <button
                    type="submit"
                    className="rounded-md bg-blue-600 py-2 text-xs font-semibold text-white hover:bg-blue-500"
                >
                    Lọc danh sách
                </button>
            </form>

            {/* Table */}
            <div className="overflow-x-auto rounded-xl border border-gray-200 bg-white dark:border-gray-800 dark:bg-[#1f2937]">
                <table className="min-w-full divide-y divide-gray-200 dark:divide-gray-800 text-sm">
                    <thead className="bg-gray-50 text-xs uppercase text-gray-500 dark:bg-gray-800/70 dark:text-gray-400">
                        <tr>
                            <th className="p-3 text-left">Họ và tên</th>
                            <th className="p-3 text-left">Email</th>
                            <th className="p-3 text-left">Phòng / Ban</th>
                            <th className="p-3 text-left">Vai trò</th>
                            <th className="p-3 text-left">Trạng thái</th>
                            <th className="p-3 text-right">Thao tác</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200 dark:divide-gray-800">
                        {loading ? (
                            <tr>
                                <td colSpan={6} className="p-6 text-center text-xs text-gray-500 dark:text-gray-400">
                                    Đang tải...
                                </td>
                            </tr>
                        ) : users.length === 0 ? (
                            <tr>
                                <td colSpan={6} className="p-6 text-center text-xs text-gray-500 dark:text-gray-400">
                                    Không tìm thấy nhân sự nào.
                                </td>
                            </tr>
                        ) : (
                            users.map((u) => (
                                <tr key={u.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/40">
                                    <td className="p-3">
                                        <p className="font-semibold text-gray-900 dark:text-white">
                                            {u.fullName || u.username}
                                        </p>
                                        <p className="text-xs text-gray-500 dark:text-gray-400">@{u.username}</p>
                                    </td>
                                    <td className="p-3 text-xs text-gray-700 dark:text-gray-300">{u.email}</td>
                                    <td className="p-3 text-xs text-gray-700 dark:text-gray-300">
                                        {u.department || "-"} / {u.division || "-"}
                                    </td>
                                    <td className="p-3">
                                        <span
                                            className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${u.role === "ADMIN"
                                                    ? "bg-rose-500/15 text-rose-600 dark:text-rose-300"
                                                    : u.role === "MANAGER"
                                                        ? "bg-amber-500/15 text-amber-600 dark:text-amber-300"
                                                        : "bg-blue-500/15 text-blue-600 dark:text-blue-300"
                                                }`}
                                        >
                                            {u.role_display}
                                        </span>
                                    </td>
                                    <td className="p-3 text-xs">
                                        {u.is_active ? (
                                            <span className="text-emerald-600 dark:text-emerald-400 font-medium">
                                                Hoạt động
                                            </span>
                                        ) : (
                                            <span className="text-rose-600 dark:text-rose-400 font-medium">
                                                Đã khóa
                                            </span>
                                        )}
                                    </td>
                                    <td className="p-3 text-right space-x-2">
                                        {canEditRow(u) && (
                                            <button
                                                onClick={() => openEditModal(u)}
                                                className="text-blue-600 hover:text-blue-500 dark:text-blue-400 p-1"
                                                title="Chỉnh sửa"
                                            >
                                                <Edit2 size={15} />
                                            </button>
                                        )}
                                        {isAdmin && u.id !== currentUser?.id && (
                                            <button
                                                onClick={() => void handleDelete(u)}
                                                className="text-rose-600 hover:text-rose-500 dark:text-rose-400 p-1"
                                                title="Xóa"
                                            >
                                                <Trash2 size={15} />
                                            </button>
                                        )}
                                    </td>
                                </tr>
                            ))
                        )}
                    </tbody>
                </table>
            </div>

            {/* Pagination */}
            {pagination && pagination.total_pages > 1 && (
                <div className="flex justify-between text-xs text-gray-500 dark:text-gray-400">
                    <span>
                        Trang {pagination.current_page} / {pagination.total_pages} (Tổng {pagination.total_items} nhân sự)
                    </span>
                    <div className="flex gap-2">
                        <button
                            disabled={!pagination.has_previous}
                            onClick={() => void fetchUsers(pagination.current_page - 1)}
                            className="rounded bg-gray-200 px-3 py-1 text-gray-800 disabled:opacity-40 dark:bg-gray-800 dark:text-gray-200"
                        >
                            Trước
                        </button>
                        <button
                            disabled={!pagination.has_next}
                            onClick={() => void fetchUsers(pagination.current_page + 1)}
                            className="rounded bg-gray-200 px-3 py-1 text-gray-800 disabled:opacity-40 dark:bg-gray-800 dark:text-gray-200"
                        >
                            Sau
                        </button>
                    </div>
                </div>
            )}

            {/* Modal Create/Edit User */}
            {modalOpen && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
                    <div className="w-full max-w-md rounded-xl border border-gray-200 bg-white p-6 shadow-2xl dark:border-gray-700 dark:bg-[#1f2937]">
                        <div className="mb-4 flex items-center justify-between">
                            <h3 className="text-base font-bold text-gray-900 dark:text-white">
                                {editingUser ? "Cập nhật nhân sự" : "Thêm nhân sự mới"}
                            </h3>
                            <button
                                onClick={() => setModalOpen(false)}
                                className="text-gray-400 hover:text-gray-700 dark:hover:text-white"
                            >
                                <X size={18} />
                            </button>
                        </div>
                        <form onSubmit={handleSubmit} className="space-y-3">
                            <div>
                                <label className="mb-1 block text-xs font-semibold text-gray-700 dark:text-gray-300">
                                    Tên người dùng
                                </label>
                                <input
                                    value={form.username}
                                    onChange={(e) => setForm({ ...form, username: e.target.value })}
                                    className={inputClass}
                                    required
                                />
                                {renderErr("username")}
                            </div>
                            <div>
                                <label className="mb-1 block text-xs font-semibold text-gray-700 dark:text-gray-300">
                                    Họ và tên
                                </label>
                                <input
                                    value={form.fullName}
                                    onChange={(e) => setForm({ ...form, fullName: e.target.value })}
                                    className={inputClass}
                                    required
                                />
                                {renderErr("fullName")}
                            </div>
                            <div>
                                <label className="mb-1 block text-xs font-semibold text-gray-700 dark:text-gray-300">
                                    Email
                                </label>
                                <input
                                    type="email"
                                    value={form.email}
                                    onChange={(e) => setForm({ ...form, email: e.target.value })}
                                    className={inputClass}
                                    required
                                />
                                {renderErr("email")}
                            </div>
                            <div className="grid grid-cols-2 gap-2">
                                <div>
                                    <label className="mb-1 block text-xs font-semibold text-gray-700 dark:text-gray-300">
                                        Phòng
                                    </label>
                                    <select
                                        value={form.department}
                                        disabled={!isAdmin}
                                        onChange={(e) => setForm({ ...form, department: e.target.value, division: "" })}
                                        className={inputClass}
                                    >
                                        <option value="">Chọn phòng</option>
                                        {departments.map((d) => (
                                            <option key={d} value={d}>
                                                {d}
                                            </option>
                                        ))}
                                    </select>
                                    {renderErr("department")}
                                </div>
                                <div>
                                    <label className="mb-1 block text-xs font-semibold text-gray-700 dark:text-gray-300">
                                        Ban
                                    </label>
                                    <select
                                        value={form.division}
                                        disabled={!form.department}
                                        onChange={(e) => setForm({ ...form, division: e.target.value })}
                                        className={inputClass}
                                    >
                                        <option value="">Chọn ban</option>
                                        {availableDivisions.map((d) => (
                                            <option key={d} value={d}>
                                                {d}
                                            </option>
                                        ))}
                                    </select>
                                    {renderErr("division")}
                                </div>
                            </div>
                            <div className="grid grid-cols-2 gap-2">
                                <div>
                                    <label className="mb-1 block text-xs font-semibold text-gray-700 dark:text-gray-300">
                                        Vai trò
                                    </label>
                                    <select
                                        value={form.role}
                                        disabled={!isAdmin}
                                        onChange={(e) => setForm({ ...form, role: e.target.value as UserRole })}
                                        className={inputClass}
                                    >
                                        {roles.map((r) => (
                                            <option key={r.value} value={r.value}>
                                                {r.label}
                                            </option>
                                        ))}
                                    </select>
                                    {renderErr("role")}
                                </div>
                                <div className="flex items-end pb-2">
                                    <label className="flex items-center gap-2 text-xs text-gray-700 dark:text-gray-200 cursor-pointer">
                                        <input
                                            type="checkbox"
                                            checked={form.is_active}
                                            disabled={editingUser?.id === currentUser?.id}
                                            onChange={(e) => setForm({ ...form, is_active: e.target.checked })}
                                        />
                                        Đang hoạt động
                                    </label>
                                </div>
                            </div>
                            <div>
                <label className="mb-1 block text-xs font-semibold text-gray-700 dark:text-gray-300">
                  Mật khẩu {editingUser && "(bỏ trống nếu không đổi)"}
                </label>
                <div className="relative">
                  <input
                    type={showPassword ? "text" : "password"}
                    value={form.password || ""}
                    onChange={(e) => {
                      setForm({ ...form, password: e.target.value });
                      setErrors((prev) => {
                        const next = { ...prev };
                        delete next.password;
                        return next;
                      });
                    }}
                    placeholder="8-16 ký tự (VD: Huy@2026)"
                    className={`${inputClass} pr-10`}
                    required={!editingUser}
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 dark:hover:text-gray-200"
                  >
                    {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
                <p className="mt-1 text-[11px] text-gray-500 dark:text-gray-400">
                  8-16 ký tự, không trùng username, gồm chữ hoa, chữ thường, số & ký hiệu.
                </p>
                {renderErr("password")}
              </div>
                            <div className="flex justify-end gap-2 pt-2">
                                <button
                                    type="button"
                                    onClick={() => setModalOpen(false)}
                                    className="rounded-md bg-gray-200 px-4 py-2 text-xs font-semibold text-gray-800 dark:bg-gray-700 dark:text-gray-200"
                                >
                                    Hủy
                                </button>
                                <button
                                    type="submit"
                                    disabled={submitting}
                                    className="rounded-md bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-500"
                                >
                                    {submitting ? "Đang lưu..." : "Lưu lại"}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            {/* Modal Quản lý Phòng / Ban (Admin & Trưởng phòng) */}
            {deptModalOpen && (isAdmin || isManager) && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
                    <div
                        className={`w-full ${isAdmin ? "max-w-2xl" : "max-w-md"
                            } rounded-xl border border-gray-200 bg-white p-6 shadow-2xl dark:border-gray-700 dark:bg-[#1f2937] space-y-4`}
                    >
                        <div className="flex items-center justify-between">
                            <h3 className="text-base font-bold text-gray-900 dark:text-white">
                                {isAdmin ? "Quản lý Phòng & Ban" : `Quản lý Ban (${currentUser?.department})`}
                            </h3>
                            <button
                                onClick={() => setDeptModalOpen(false)}
                                className="text-gray-400 hover:text-gray-700 dark:hover:text-white"
                            >
                                <X size={18} />
                            </button>
                        </div>

                        {deptError && <p className="text-xs text-rose-500">{deptError}</p>}

                        <div className={`grid grid-cols-1 ${isAdmin ? "md:grid-cols-2" : ""} gap-4`}>
                            {/* Cột Phòng: Chỉ Admin */}
                            {isAdmin && (
                                <div className="space-y-3 rounded-lg border border-gray-200 p-3 dark:border-gray-700">
                                    <p className="text-xs font-bold uppercase text-gray-500 dark:text-gray-400">
                                        Danh sách Phòng
                                    </p>
                                    <form onSubmit={handleCreateDept} className="flex gap-2">
                                        <input
                                            value={newDeptName}
                                            onChange={(e) => setNewDeptName(e.target.value)}
                                            placeholder="Tên phòng mới..."
                                            className={inputClass}
                                            required
                                        />
                                        <button
                                            type="submit"
                                            className="rounded-md bg-blue-600 px-3 text-xs font-semibold text-white shrink-0"
                                        >
                                            Thêm
                                        </button>
                                    </form>
                                    <div className="max-h-56 overflow-y-auto divide-y divide-gray-200 dark:divide-gray-800 text-xs">
                                        {deptList.map((d) => (
                                            <div
                                                key={d.id}
                                                onClick={() => setSelectedDeptId(d.id)}
                                                className={`flex items-center justify-between py-2 px-2 rounded cursor-pointer ${selectedDeptId === d.id
                                                        ? "bg-blue-50 text-blue-700 dark:bg-blue-600/20 dark:text-blue-300"
                                                        : "text-gray-700 dark:text-gray-300"
                                                    }`}
                                            >
                                                <span className="font-medium">
                                                    {d.name} ({d.divisions.length} ban)
                                                </span>
                                                <button
                                                    type="button"
                                                    onClick={async (e) => {
                                                        e.stopPropagation();
                                                        if (!window.confirm(`Xóa phòng "${d.name}"?`)) return;
                                                        await userApi.deleteDepartment(d.id);
                                                        await Promise.all([loadDepartmentItems(), loadOptions()]);
                                                    }}
                                                    className="text-rose-500 hover:underline"
                                                >
                                                    Xóa
                                                </button>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {/* Cột Ban: Admin & Trưởng phòng */}
                            <div className="space-y-3 rounded-lg border border-gray-200 p-3 dark:border-gray-700">
                                <p className="text-xs font-bold uppercase text-gray-500 dark:text-gray-400">
                                    Ban thuộc: {deptList.find((d) => d.id === selectedDeptId)?.name || currentUser?.department || "..."}
                                </p>
                                {!selectedDeptId ? (
                                    <p className="text-xs text-amber-500">
                                        Phòng "{currentUser?.department}" chưa được tạo trong danh mục Phòng, vui lòng liên hệ Admin.
                                    </p>
                                ) : (
                                    <>
                                        <form onSubmit={handleCreateDiv} className="flex gap-2">
                                            <input
                                                value={newDivName}
                                                onChange={(e) => setNewDivName(e.target.value)}
                                                placeholder="Tên ban mới..."
                                                className={inputClass}
                                                required
                                            />
                                            <button
                                                type="submit"
                                                className="rounded-md bg-emerald-600 px-3 text-xs font-semibold text-white shrink-0"
                                            >
                                                Thêm
                                            </button>
                                        </form>
                                        <div className="max-h-56 overflow-y-auto divide-y divide-gray-200 dark:divide-gray-800 text-xs">
                                            {(deptList.find((d) => d.id === selectedDeptId)?.divisions || []).map((div) => (
                                                <div
                                                    key={div.id}
                                                    className="flex items-center justify-between py-2 px-2 text-gray-700 dark:text-gray-300"
                                                >
                                                    <span>{div.name}</span>
                                                    <button
                                                        type="button"
                                                        onClick={async () => {
                                                            await userApi.deleteDivision(div.id);
                                                            await Promise.all([loadDepartmentItems(), loadOptions()]);
                                                        }}
                                                        className="text-rose-500 hover:underline"
                                                    >
                                                        Xóa
                                                    </button>
                                                </div>
                                            ))}
                                        </div>
                                    </>
                                )}
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}