import { useEffect, useRef, useState, type ReactNode } from "react";
import { Link, NavLink, useNavigate } from "react-router";
import {
  BarChart3,
  Bell,
  CheckCheck,
  FileText,
  FolderTree,
  Heart,
  History,
  LogOut,
  Menu,
  ShieldAlert,
  UserCheck,
  Users,
  X,
} from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { notificationApi } from "../../api/v1notificationApi";
import type { NotificationItem } from "../../types/notification";
import ThemeSwitcher from "../ThemeSwitcher";

export default function MainLayout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);
  const [notifOpen, setNotifOpen] = useState(false);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const notifRef = useRef<HTMLDivElement>(null);

  const fetchUnread = async () => {
    try {
      const res = await notificationApi.getUnreadCount();
      setUnreadCount(res.data.unread_count);
    } catch (err) {
      console.error("Lỗi lấy thông báo:", err);
    }
  };

  useEffect(() => {
    void fetchUnread();
    const timer = setInterval(() => void fetchUnread(), 5000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (notifRef.current && !notifRef.current.contains(e.target as Node)) {
        setNotifOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const toggleNotif = async () => {
    const next = !notifOpen;
    setNotifOpen(next);
    if (next) {
      try {
        const res = await notificationApi.list(1, false);
        setNotifications(res.data.results);
      } catch (err) {
        console.error("Lỗi tải danh sách thông báo:", err);
      }
    }
  };

  const handleMarkRead = async (item: NotificationItem) => {
    if (!item.is_read) {
      await notificationApi.markRead(item.id);
      setNotifications((prev) =>
        prev.map((n) => (n.id === item.id ? { ...n, is_read: true } : n))
      );
      setUnreadCount((c) => Math.max(0, c - 1));
    }
    setNotifOpen(false);
    if (item.document) {
      navigate(`/documents/${item.document}`);
    }
  };

  const handleMarkAllRead = async () => {
    await notificationApi.markAllRead();
    setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
    setUnreadCount(0);
  };

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition ${
      isActive
        ? "bg-blue-600/15 text-blue-600 border border-blue-500/30 dark:bg-blue-600/20 dark:text-blue-400"
        : "text-gray-700 hover:bg-gray-100 hover:text-gray-900 dark:text-gray-300 dark:hover:bg-gray-800 dark:hover:text-white"
    }`;

  return (
    <div className="min-h-screen bg-gray-100 text-gray-900 dark:bg-[#111827] dark:text-gray-100 flex transition-colors">
      {/* Overlay cho mobile khi mở Sidebar */}
      {sidebarOpen && (
        <div
          onClick={() => setSidebarOpen(false)}
          className="fixed inset-0 z-30 bg-black/50 lg:hidden"
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 w-64 transform border-r border-gray-200 bg-white dark:border-gray-800 dark:bg-[#1f2937] transition-transform lg:static lg:translate-x-0 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex h-16 items-center justify-between border-b border-gray-200 dark:border-gray-800 px-5">
          <Link to="/" className="flex items-center gap-2.5">
            <img
              src="/icon.png"
              alt="HTY Company"
              className="h-8 w-8 rounded-md object-cover shrink-0"
            />
            <span className="text-lg font-bold tracking-tight text-gray-900 dark:text-white">
              HTY Company
            </span>
          </Link>
          <button
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden text-gray-500 hover:text-gray-900 dark:text-gray-400 dark:hover:text-white"
          >
            <X size={20} />
          </button>
        </div>

        <nav className="flex flex-col justify-between h-[calc(100vh-4rem)] p-4">
          <div className="space-y-1.5">
            <NavLink to="/" end className={navLinkClass}>
              <FileText size={18} /> Tài liệu nội bộ
            </NavLink>
            <NavLink to="/favorites" className={navLinkClass}>
              <Heart size={18} /> Tài liệu yêu thích
            </NavLink>
            <NavLink to="/categories" className={navLinkClass}>
              <FolderTree size={18} /> Danh mục & Thẻ
            </NavLink>
            <NavLink to="/authors" className={navLinkClass}>
              <UserCheck size={18} /> Tác giả
            </NavLink>

            {(user?.role === "ADMIN" || user?.role === "MANAGER") && (
              <NavLink to="/users" className={navLinkClass}>
                <Users size={18} /> Quản lý nhân sự
              </NavLink>
            )}

            {user?.role === "ADMIN" && (
              <>
                <div className="pt-3 pb-1 px-3 text-[11px] font-bold uppercase tracking-wider text-gray-400 dark:text-gray-500">
                  Quản trị viên
                </div>
                <NavLink to="/admin/analytics" className={navLinkClass}>
                  <BarChart3 size={18} /> Thống kê Analytics
                </NavLink>
                <NavLink to="/admin/audit-logs" className={navLinkClass}>
                  <ShieldAlert size={18} /> Nhật ký Audit Log
                </NavLink>
              </>
            )}
          </div>

          <div className="border-t border-gray-200 dark:border-gray-800 pt-4 space-y-2">
            <NavLink to="/profile" className={navLinkClass}>
              <History size={18} /> Hồ sơ & Cài đặt
            </NavLink>
            <button
              onClick={() => void logout()}
              className="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium text-rose-600 hover:bg-rose-50 dark:text-rose-400 dark:hover:bg-rose-500/10"
            >
              <LogOut size={18} /> Đăng xuất
            </button>
          </div>
        </nav>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Topbar */}
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-gray-200 bg-white/95 dark:border-gray-800 dark:bg-[#1f2937]/95 backdrop-blur px-4 lg:px-6">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(true)}
              className="rounded-md p-2 text-gray-500 hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-800 lg:hidden"
            >
              <Menu size={20} />
            </button>

            {/* Phòng, Ban và Chức vụ nằm bên trái */}
            <div className="hidden md:flex items-center gap-2 text-sm text-gray-500 dark:text-gray-400">
              <span>
                Phòng:{" "}
                <span className="font-semibold text-gray-800 dark:text-gray-200">
                  {user?.department || "Chưa cập nhật"}
                </span>
              </span>
              <span>•</span>
              <span>
                Ban:{" "}
                <span className="font-semibold text-gray-800 dark:text-gray-200">
                  {user?.division || "Chưa cập nhật"}
                </span>
              </span>
              <span>•</span>
              <span>
                Chức vụ:{" "}
                <span className="rounded-full bg-blue-600/15 px-2.5 py-0.5 text-xs font-semibold text-blue-600 dark:bg-blue-600/20 dark:text-blue-400">
                  {user?.role_display}
                </span>
              </span>
            </div>
          </div>

          <div className="flex items-center gap-3 sm:gap-4">
            {/* Đổi giao diện Sáng / Tối / Thiết bị */}
            <ThemeSwitcher compact />

            {/* Notification Bell */}
            <div ref={notifRef} className="relative">
              <button
                onClick={() => void toggleNotif()}
                className="relative rounded-full p-2 text-gray-600 hover:bg-gray-100 hover:text-gray-900 dark:text-gray-300 dark:hover:bg-gray-800 dark:hover:text-white"
              >
                <Bell size={20} />
                {unreadCount > 0 && (
                  <span className="absolute -right-0.5 -top-0.5 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-rose-600 px-1 text-[10px] font-bold text-white">
                    {unreadCount > 9 ? "9+" : unreadCount}
                  </span>
                )}
              </button>

              {notifOpen && (
                <div className="absolute right-0 mt-2 w-80 sm:w-96 rounded-xl border border-gray-200 bg-white shadow-2xl overflow-hidden z-50 dark:border-gray-700 dark:bg-[#1f2937]">
                  <div className="flex items-center justify-between border-b border-gray-200 dark:border-gray-700 px-4 py-3">
                    <span className="text-sm font-bold text-gray-900 dark:text-white">Thông báo</span>
                    <button
                      onClick={() => void handleMarkAllRead()}
                      className="flex items-center gap-1 text-xs text-blue-600 hover:underline dark:text-blue-400"
                    >
                      <CheckCheck size={14} /> Đọc tất cả
                    </button>
                  </div>
                  <div className="max-h-80 overflow-y-auto divide-y divide-gray-100 dark:divide-gray-800">
                    {notifications.length === 0 ? (
                      <p className="p-4 text-center text-xs text-gray-500 dark:text-gray-400">
                        Chưa có thông báo nào.
                      </p>
                    ) : (
                      notifications.map((n) => (
                        <button
                          key={n.id}
                          onClick={() => void handleMarkRead(n)}
                          className={`w-full text-left px-4 py-3 transition hover:bg-gray-50 dark:hover:bg-gray-800/70 ${
                            n.is_read ? "opacity-65" : "bg-blue-50/70 dark:bg-blue-600/5"
                          }`}
                        >
                          <div className="flex items-start justify-between gap-2">
                            <p className="text-xs font-semibold text-gray-900 dark:text-gray-100">
                              {n.title}
                            </p>
                            {!n.is_read && (
                              <span className="mt-1 h-2 w-2 rounded-full bg-blue-500 shrink-0" />
                            )}
                          </div>
                          <p className="mt-0.5 text-xs text-gray-600 dark:text-gray-400 line-clamp-2">
                            {n.message}
                          </p>
                        </button>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* User Badge (bên phải hiển thị Họ tên + @username) */}
            <div className="flex items-center gap-2.5 border-l border-gray-200 dark:border-gray-700 pl-3 sm:pl-4">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-blue-600 text-xs font-bold text-white">
                {(user?.fullName || user?.username || "U").charAt(0).toUpperCase()}
              </div>
              <div className="hidden sm:block text-left leading-tight">
                <p className="text-xs font-semibold text-gray-900 dark:text-gray-100">
                  {user?.fullName || user?.username}
                </p>
                <p className="text-[11px] text-gray-500 dark:text-gray-400">
                  @{user?.username}
                </p>
              </div>
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-6 overflow-x-hidden">{children}</main>
      </div>
    </div>
  );
}