import { useEffect, useRef, useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router";
import type { AxiosError } from "axios";
import type { TurnstileInstance } from "@marsidev/react-turnstile";
import { AlertTriangle, Eye, EyeOff } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import ThemeSwitcher from "../components/ThemeSwitcher";
import TurnstileWidget from "../components/TurnstileWidget";

interface LocationState {
  registered?: boolean;
}

const hasTurnstile = Boolean(import.meta.env.VITE_TURNSTILE_SITE_KEY);

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const state = location.state as LocationState | null;
  const justRegistered = state?.registered;

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [cooldown, setCooldown] = useState(0);
  const [forgotNotice, setForgotNotice] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const turnstileRef = useRef<TurnstileInstance | null>(null);
  const [turnstileToken, setTurnstileToken] = useState("");

  useEffect(() => {
    if (cooldown <= 0) return;
    const timer = setInterval(() => {
      setCooldown((prev) => (prev <= 1 ? 0 : prev - 1));
    }, 1000);
    return () => clearInterval(timer);
  }, [cooldown]);

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (cooldown > 0) return;

    if (hasTurnstile && !turnstileToken) {
      setError("Vui lòng xác nhận bạn không phải là robot.");
      return;
    }

    setError("");
    setForgotNotice(false);
    setSubmitting(true);
    try {
      await login(username, password, turnstileToken || undefined);
      navigate("/");
    } catch (err) {
      const axiosErr = err as AxiosError<{ detail?: string; retry_after?: number }>;
      if (axiosErr.response?.status === 429) {
        const wait = axiosErr.response.data?.retry_after || 60;
        setCooldown(wait);
        setError(
          axiosErr.response.data?.detail ||
            `Bạn đã thử đăng nhập quá nhiều lần. Vui lòng thử lại sau ${wait} giây.`
        );
      } else {
        setError(axiosErr.response?.data?.detail || "Đăng nhập thất bại.");
      }
      // Token Turnstile chỉ dùng 1 lần nên phải reset khi có lỗi để thử lại
      turnstileRef.current?.reset();
      setTurnstileToken("");
    } finally {
      setSubmitting(false);
    }
  };

  const inputClass =
    "w-full rounded-[5px] border border-gray-300 bg-gray-50 px-3 py-2 text-sm text-gray-900 placeholder-gray-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 dark:border-gray-600 dark:bg-[#374151] dark:text-gray-100";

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
          Đăng nhập
        </h2>

        {justRegistered && (
          <div className="mb-4 rounded-md border border-emerald-500/40 bg-emerald-500/10 px-3 py-2 text-xs text-emerald-700 dark:text-emerald-300">
            Đăng ký thành công! Vui lòng đăng nhập.
          </div>
        )}

        {cooldown > 0 ? (
          <div className="mb-4 flex items-start gap-2 rounded-md border border-amber-500/40 bg-amber-500/10 px-3 py-2.5 text-xs text-amber-700 dark:text-amber-300">
            <AlertTriangle size={16} className="mt-0.5 shrink-0" />
            <span>
              Bạn thao tác quá nhanh! Vui lòng thử lại sau <strong>{cooldown} giây</strong>.
            </span>
          </div>
        ) : (
          error && (
            <div className="mb-4 rounded-md border border-rose-500/40 bg-rose-500/10 px-3 py-2 text-xs text-rose-600 dark:text-rose-300">
              {error}
            </div>
          )
        )}

        {forgotNotice && (
          <div className="mb-4 rounded-md border border-blue-500/40 bg-blue-500/10 px-3 py-2 text-xs text-blue-700 dark:text-blue-300">
            Vui lòng liên hệ Admin hoặc Trưởng phòng để được hỗ trợ đặt lại mật khẩu.
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-3.5">
          <div>
            <label className="mb-1.5 block text-xs font-bold text-gray-700 dark:text-gray-300">
              Tên người dùng
            </label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Tên người dùng"
              className={inputClass}
              required
            />
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-bold text-gray-700 dark:text-gray-300">
              Mật khẩu
            </label>
            <div className="relative">
              <input
                type={showPassword ? "text" : "password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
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
          </div>

          <TurnstileWidget
            ref={turnstileRef}
            onVerify={(token) => setTurnstileToken(token)}
            onExpireOrError={() => setTurnstileToken("")}
          />

          <div className="flex items-center justify-between pt-2">
            <button
              type="submit"
              disabled={submitting || cooldown > 0 || (hasTurnstile && !turnstileToken)}
              className="rounded-[5px] bg-[#2563eb] px-4 py-2 text-xs font-bold text-white transition hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {cooldown > 0
                ? `Thử lại sau (${cooldown}s)`
                : submitting
                ? "Đang xử lý..."
                : "Đăng nhập"}
            </button>

            <button
              type="button"
              onClick={() => setForgotNotice(!forgotNotice)}
              className="text-xs font-semibold text-blue-600 hover:underline dark:text-blue-500"
            >
              Quên mật khẩu?
            </button>
          </div>
        </form>

        <p className="mt-6 text-center text-xs text-gray-500 dark:text-gray-400">
          Chưa có tài khoản?{" "}
          <Link to="/register" className="font-semibold text-blue-600 hover:underline dark:text-blue-500">
            Đăng ký
          </Link>
        </p>
      </div>
    </div>
  );
}