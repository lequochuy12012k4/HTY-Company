import { useEffect, useRef, useState, type ChangeEvent, type FormEvent } from "react";
import { Link, useNavigate } from "react-router";
import type { AxiosError } from "axios";
import type { TurnstileInstance } from "@marsidev/react-turnstile";
import { AlertTriangle, Eye, EyeOff } from "lucide-react";
import { authApi } from "../api/v1authApi";
import type { RegisterPayload } from "../types/auth";
import type { FieldErrors } from "../types/common";
import ThemeSwitcher from "../components/ThemeSwitcher";
import TurnstileWidget from "../components/TurnstileWidget";

const hasTurnstile = Boolean(import.meta.env.VITE_TURNSTILE_SITE_KEY);

export default function RegisterPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState<RegisterPayload>({
    username: "",
    fullName: "",
    email: "",
    department: "",
    division: "",
    password: "",
  });
  const [confirmPassword, setConfirmPassword] = useState("");
  const [departments, setDepartments] = useState<string[]>([]);
  const [departmentDivisions, setDepartmentDivisions] = useState<Record<string, string[]>>({});
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [errors, setErrors] = useState<FieldErrors>({});
  const [cooldown, setCooldown] = useState(0);
  const [submitting, setSubmitting] = useState(false);

  const turnstileRef = useRef<TurnstileInstance | null>(null);
  const [turnstileToken, setTurnstileToken] = useState("");

  useEffect(() => {
    authApi
      .getUserOptions()
      .then((res) => {
        setDepartments(res.data.departments);
        setDepartmentDivisions(res.data.department_divisions || {});
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (cooldown <= 0) return;
    const timer = setInterval(() => {
      setCooldown((prev) => (prev <= 1 ? 0 : prev - 1));
    }, 1000);
    return () => clearInterval(timer);
  }, [cooldown]);

  const availableDivisions = form.department
    ? departmentDivisions[form.department] || []
    : [];

  const handleChange = (e: ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    setForm((prev) => ({
      ...prev,
      [name]: value,
      ...(name === "department" ? { division: "" } : {}),
    }));
    setErrors((prev) => {
      const next = { ...prev };
      delete next[name];
      if (name === "department") delete next.division;
      delete next.general;
      delete next.detail;
      return next;
    });
  };

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (cooldown > 0) return;

    setErrors({});
    if (form.password !== confirmPassword) {
      setErrors({ confirm_password: "Xác nhận mật khẩu không khớp." });
      return;
    }

    if (hasTurnstile && !turnstileToken) {
      setErrors({ general: "Vui lòng xác nhận bạn không phải là robot." });
      return;
    }

    setSubmitting(true);
    try {
      await authApi.register({
        ...form,
        turnstileToken: turnstileToken || undefined,
      });
      navigate("/login", { state: { registered: true } });
    } catch (err) {
      const axiosErr = err as AxiosError<FieldErrors & { detail?: string; retry_after?: number }>;
      if (axiosErr.response?.status === 429) {
        const wait = Number(axiosErr.response.data?.retry_after) || 300;
        setCooldown(wait);
        setErrors({
          general:
            axiosErr.response.data?.detail ||
            `Bạn đã gửi yêu cầu đăng ký quá nhiều lần. Vui lòng thử lại sau ${wait} giây.`,
        });
      } else {
        const data = axiosErr.response?.data;
        if (data && typeof data === "object") {
          setErrors(data);
        } else {
          setErrors({ general: "Đăng ký thất bại, vui lòng thử lại." });
        }
      }
      // Token Turnstile chỉ dùng 1 lần nên phải reset khi có lỗi
      turnstileRef.current?.reset();
      setTurnstileToken("");
    } finally {
      setSubmitting(false);
    }
  };

  const renderFieldError = (field: string) => {
    const err = errors[field];
    if (!err) return null;
    const messages = Array.isArray(err) ? err : [err];
    return (
      <div className="mt-1 space-y-0.5 text-xs text-rose-500 dark:text-rose-400">
        {messages.map((msg, i) => (
          <p key={i}>• {msg}</p>
        ))}
      </div>
    );
  };

  const generalBanner = errors.general || errors.detail || errors.non_field_errors;

  const inputClass =
    "w-full rounded-[5px] border border-gray-300 bg-gray-50 px-3 py-2 text-sm text-gray-900 placeholder-gray-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 disabled:cursor-not-allowed disabled:opacity-60 dark:border-gray-600 dark:bg-[#374151] dark:text-gray-100";

  return (
    <div className="relative min-h-screen bg-gray-100 dark:bg-[#111827] flex flex-col items-center justify-center px-4 py-8 transition-colors">
      <div className="fixed top-4 right-4">
        <ThemeSwitcher />
      </div>

      <Link
        to="/"
        className="mb-5 flex items-center gap-3 text-[32px] leading-tight font-bold text-gray-800 transition hover:text-blue-600 dark:text-gray-200 dark:hover:text-white"
      >
        <img
          src="/icon.png"
          alt="HTY Company"
          className="h-10 w-10 rounded-lg object-cover shrink-0"
        />
        <span>HTY Company</span>
      </Link>

      <div className="w-full max-w-[440px] rounded-lg border border-gray-200 bg-white px-8 py-7 shadow-xl dark:border-gray-800 dark:bg-[#1f2937] dark:shadow-2xl">
        <h2 className="mb-5 text-center text-lg font-bold text-gray-900 dark:text-gray-100">
          Đăng ký
        </h2>

        {cooldown > 0 ? (
          <div className="mb-4 flex items-start gap-2 rounded-md border border-amber-500/40 bg-amber-500/10 px-3 py-2.5 text-xs text-amber-700 dark:text-amber-300">
            <AlertTriangle size={16} className="mt-0.5 shrink-0" />
            <span>
              Bạn đăng ký quá nhiều lần! Vui lòng thử lại sau <strong>{cooldown} giây</strong>.
            </span>
          </div>
        ) : (
          generalBanner && (
            <div className="mb-4 rounded-md border border-rose-500/40 bg-rose-500/10 px-3 py-2 text-xs text-rose-600 dark:text-rose-300">
              {Array.isArray(generalBanner) ? generalBanner.join(" ") : String(generalBanner)}
            </div>
          )
        )}

        <form onSubmit={handleSubmit} className="space-y-3.5">
          <div>
            <label className="mb-1.5 block text-xs font-bold text-gray-700 dark:text-gray-300">
              Tên người dùng
            </label>
            <input
              type="text"
              name="username"
              value={form.username}
              onChange={handleChange}
              placeholder="Tên người dùng"
              className={inputClass}
              required
            />
            {renderFieldError("username")}
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-bold text-gray-700 dark:text-gray-300">
              Họ và tên
            </label>
            <input
              type="text"
              name="fullName"
              value={form.fullName}
              onChange={handleChange}
              placeholder="Họ và tên"
              className={inputClass}
              required
            />
            {renderFieldError("fullName")}
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-bold text-gray-700 dark:text-gray-300">
              Email
            </label>
            <input
              type="email"
              name="email"
              value={form.email}
              onChange={handleChange}
              placeholder="Email"
              className={inputClass}
              required
            />
            {renderFieldError("email")}
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-bold text-gray-700 dark:text-gray-300">
              Phòng
            </label>
            <select
              name="department"
              value={form.department}
              onChange={handleChange}
              className={`${inputClass} ${!form.department ? "text-gray-400" : ""}`}
              required
            >
              <option value="">Chọn phòng</option>
              {departments.map((dept) => (
                <option key={dept} value={dept} className="text-gray-900 dark:text-gray-100">
                  {dept}
                </option>
              ))}
            </select>
            {renderFieldError("department")}
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-bold text-gray-700 dark:text-gray-300">
              Ban
            </label>
            <select
              name="division"
              value={form.division}
              onChange={handleChange}
              disabled={!form.department}
              className={`${inputClass} ${!form.division ? "text-gray-400" : ""}`}
              required
            >
              <option value="">
                {form.department ? "Chọn ban" : "Vui lòng chọn phòng trước"}
              </option>
              {availableDivisions.map((div) => (
                <option key={div} value={div} className="text-gray-900 dark:text-gray-100">
                  {div}
                </option>
              ))}
            </select>
            {renderFieldError("division")}
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-bold text-gray-700 dark:text-gray-300">
              Mật khẩu
            </label>
            <div className="relative">
              <input
                type={showPassword ? "text" : "password"}
                name="password"
                value={form.password}
                onChange={handleChange}
                placeholder="*******************"
                className={`${inputClass} pr-10`}
                required
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 dark:hover:text-gray-200"
              >
                {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
              </button>
            </div>
            {renderFieldError("password")}
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-bold text-gray-700 dark:text-gray-300">
              Xác nhận mật khẩu
            </label>
            <div className="relative">
              <input
                type={showConfirmPassword ? "text" : "password"}
                value={confirmPassword}
                onChange={(e) => {
                  setConfirmPassword(e.target.value);
                  setErrors((prev) => {
                    const next = { ...prev };
                    delete next.confirm_password;
                    return next;
                  });
                }}
                placeholder="*******************"
                className={`${inputClass} pr-10`}
                required
              />
              <button
                type="button"
                onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 dark:hover:text-gray-200"
              >
                {showConfirmPassword ? <EyeOff size={16} /> : <Eye size={16} />}
              </button>
            </div>
            {renderFieldError("confirm_password")}
          </div>

          <TurnstileWidget
            ref={turnstileRef}
            onVerify={(token) => setTurnstileToken(token)}
            onExpireOrError={() => setTurnstileToken("")}
          />

          <div className="pt-2">
            <button
              type="submit"
              disabled={submitting || cooldown > 0 || (hasTurnstile && !turnstileToken)}
              className="rounded-[5px] bg-[#2563eb] px-4 py-2 text-xs font-bold text-white transition hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {cooldown > 0
                ? `Thử lại sau (${cooldown}s)`
                : submitting
                ? "Đang xử lý..."
                : "Đăng ký"}
            </button>
          </div>
        </form>

        <p className="mt-6 text-center text-xs text-gray-500 dark:text-gray-400">
          Đã có tài khoản?{" "}
          <Link to="/login" className="font-semibold text-blue-600 hover:underline dark:text-blue-500">
            Đăng nhập
          </Link>
        </p>
      </div>
    </div>
  );
}