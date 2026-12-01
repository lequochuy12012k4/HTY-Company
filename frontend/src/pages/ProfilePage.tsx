import { useEffect, useState, type FormEvent } from "react";
import type { AxiosError } from "axios";
import { BellRing, User as UserIcon } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { authApi } from "../api/authApi";
import { userApi } from "../api/userApi";
import { notificationApi } from "../api/notificationApi";
import type { FieldErrors } from "../types/common";
import type { NotificationPreference } from "../types/notification";

export default function ProfilePage() {
  const { user, setUser } = useAuth();
  const [departments, setDepartments] = useState<string[]>([]);
  const [divisions, setDivisions] = useState<string[]>([]);

  const [fullName, setFullName] = useState(user?.full_name || "");
  const [email, setEmail] = useState(user?.email || "");
  const [department, setDepartment] = useState(user?.department || "");
  const [division, setDivision] = useState(user?.division || "");
  const [password, setPassword] = useState("");
  const [errors, setErrors] = useState<FieldErrors>({});
  const [profileMsg, setProfileMsg] = useState("");

  const [prefs, setPrefs] = useState<NotificationPreference | null>(null);
  const [prefMsg, setPrefMsg] = useState("");

  useEffect(() => {
    authApi.getUserOptions().then((r) => {
      setDepartments(r.data.departments);
      setDivisions(r.data.divisions);
    });
    notificationApi.getPreferences().then((r) => setPrefs(r.data));
  }, []);

  const handleSaveProfile = async (e: FormEvent) => {
    e.preventDefault();
    setErrors({});
    setProfileMsg("");
    try {
      const payload: Record<string, string> = {
        full_name: fullName,
        email,
        department,
        division,
      };
      if (password) payload.password = password;

      const res = await userApi.updateMe(payload);
      setUser(res.data);
      localStorage.setItem("user", JSON.stringify(res.data));
      setPassword("");
      setProfileMsg("Đã cập nhật thông tin cá nhân.");
    } catch (err) {
      const axiosErr = err as AxiosError<FieldErrors>;
      if (axiosErr.response?.data) setErrors(axiosErr.response.data);
    }
  };

  const handleTogglePref = async (key: keyof NotificationPreference) => {
    if (!prefs) return;
    const updated = { ...prefs, [key]: !prefs[key] };
    setPrefs(updated);
    await notificationApi.updatePreferences({ [key]: updated[key] });
    setPrefMsg("Đã lưu cài đặt thông báo.");
    setTimeout(() => setPrefMsg(""), 2000);
  };

  const inputClass =
    "w-full rounded-md border border-gray-600 bg-[#374151] px-3 py-2 text-sm text-gray-100 focus:border-blue-500 focus:outline-none";

  return (
    <div className="mx-auto max-w-4xl grid grid-cols-1 lg:grid-cols-2 gap-6">
      {/* Hồ sơ cá nhân */}
      <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-6 space-y-4">
        <h2 className="flex items-center gap-2 text-base font-bold text-white">
          <UserIcon size={18} className="text-blue-400" /> Hồ sơ cá nhân
        </h2>
        {profileMsg && (
          <div className="rounded bg-emerald-500/15 border border-emerald-500/40 px-3 py-2 text-xs text-emerald-300">
            {profileMsg}
          </div>
        )}
        <form onSubmit={handleSaveProfile} className="space-y-3">
          <div>
            <label className="mb-1 block text-xs font-semibold text-gray-300">Họ và tên</label>
            <input value={fullName} onChange={(e) => setFullName(e.target.value)} className={inputClass} required />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-gray-300">Email</label>
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} className={inputClass} required />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="mb-1 block text-xs font-semibold text-gray-300">Phòng</label>
              <select value={department} onChange={(e) => setDepartment(e.target.value)} className={inputClass}>
                {departments.map((d) => <option key={d} value={d}>{d}</option>)}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-gray-300">Ban</label>
              <select value={division} onChange={(e) => setDivision(e.target.value)} className={inputClass}>
                {divisions.map((d) => <option key={d} value={d}>{d}</option>)}
              </select>
            </div>
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-gray-300">
              Đổi mật khẩu mới (bỏ trống nếu giữ nguyên)
            </label>
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} className={inputClass} />
            {Array.isArray(errors.password) &&
              errors.password.map((m, i) => <p key={i} className="mt-1 text-xs text-rose-400">• {m}</p>)}
          </div>
          <button type="submit" className="rounded-md bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-500">
            Lưu hồ sơ
          </button>
        </form>
      </div>

      {/* Cài đặt thông báo */}
      <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-6 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="flex items-center gap-2 text-base font-bold text-white">
            <BellRing size={18} className="text-amber-400" /> Cài đặt thông báo
          </h2>
          {prefMsg && <span className="text-xs text-emerald-400">{prefMsg}</span>}
        </div>

        {prefs && (
          <div className="space-y-3 text-sm">
            {[
              { key: "in_app_new_document", label: "Thông báo trên web khi có tài liệu mới cùng phòng" },
              { key: "in_app_shared", label: "Thông báo trên web khi được chia sẻ tài liệu" },
              { key: "in_app_comment", label: "Thông báo trên web khi có bình luận / trả lời" },
              { key: "email_shared", label: "Gửi Email khi được chia sẻ tài liệu" },
              { key: "email_comment", label: "Gửi Email khi có bình luận mới" },
            ].map((item) => {
              const k = item.key as keyof NotificationPreference;
              return (
                <label
                  key={item.key}
                  className="flex items-center justify-between rounded-lg border border-gray-800 bg-[#111827]/60 px-3.5 py-3 cursor-pointer"
                >
                  <span className="text-xs text-gray-200">{item.label}</span>
                  <input
                    type="checkbox"
                    checked={prefs[k]}
                    onChange={() => void handleTogglePref(k)}
                    className="h-4 w-4 accent-blue-600"
                  />
                </label>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}