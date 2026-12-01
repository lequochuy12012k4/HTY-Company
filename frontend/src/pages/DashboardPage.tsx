import { useAuth } from "../context/AuthContext";

export default function DashboardPage() {
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen bg-[#151b26] p-8 text-slate-100">
      <div className="mx-auto max-w-3xl rounded-2xl border border-slate-700 bg-[#1e2634] p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-xl font-bold">Xin chào, {user?.full_name}</h1>
            <p className="text-sm text-slate-400">
              {user?.department} - {user?.division} | Vai trò:{" "}
              <span className="font-semibold text-blue-400">{user?.role_display}</span>
            </p>
          </div>
          <button
            onClick={() => void logout()}
            className="rounded-lg bg-rose-600 px-4 py-2 text-sm font-medium hover:bg-rose-500"
          >
            Đăng xuất
          </button>
        </div>
      </div>
    </div>
  );
}