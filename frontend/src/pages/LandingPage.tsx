import { Link, useNavigate } from "react-router";
import ThemeSwitcher from "../components/ThemeSwitcher";

export default function LandingPage() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-gray-100 text-gray-900 dark:bg-[#111827] dark:text-gray-100 flex flex-col transition-colors">
      {/* Header */}
      <header className="border-b border-gray-200 bg-white dark:border-gray-800 dark:bg-[#1f2937]">
        <div className="container mx-auto flex h-16 items-center justify-between gap-2 px-4 sm:px-6">
          <Link
            to="/"
            className="flex items-center gap-2 text-lg sm:text-2xl font-bold tracking-tight whitespace-nowrap text-gray-900 dark:text-white"
          >
            <img
              src="/icon.png"
              alt="HTY Company"
              className="h-8 w-8 sm:h-9 sm:w-9 rounded-md object-cover shrink-0"
            />
            <span>HTY Company</span>
          </Link>
          <div className="flex items-center gap-2.5 sm:gap-4 shrink-0">
            <ThemeSwitcher compact />
            <Link
              to="/login"
              className="text-sm sm:text-base font-medium whitespace-nowrap text-gray-600 transition hover:text-gray-900 dark:text-gray-300 dark:hover:text-white"
            >
              Đăng nhập
            </Link>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1">
        <div className="container mx-auto px-6 py-10">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-7">
            {/* Card 1: Đăng nhập */}
            <div
              onClick={() => navigate("/login")}
              className="cursor-pointer overflow-hidden rounded-xl border border-gray-200 bg-white shadow-lg transition hover:-translate-y-0.5 dark:border-gray-800 dark:bg-[#1f2937] dark:shadow-xl"
            >
              <div className="flex aspect-square flex-col items-center justify-center bg-[#09234e] text-white select-none">
                <span className="font-serif text-7xl xl:text-[84px] font-bold leading-none tracking-wider">
                  HTY
                </span>
                <span className="mt-2 text-3xl xl:text-[34px] font-semibold tracking-[0.24em]">
                  COMP
                </span>
              </div>
              <div className="px-5 py-4 text-base font-medium text-gray-800 dark:text-gray-200">
                Hãy{" "}
                <Link
                  to="/login"
                  onClick={(e) => e.stopPropagation()}
                  className="font-bold text-blue-600 hover:underline dark:text-blue-500"
                >
                  đăng nhập
                </Link>{" "}
                để xem tài liệu.
              </div>
            </div>

            {/* Card 2: Đăng ký */}
            <div
              onClick={() => navigate("/register")}
              className="cursor-pointer overflow-hidden rounded-xl border border-gray-200 bg-white shadow-lg transition hover:-translate-y-0.5 dark:border-gray-800 dark:bg-[#10274c] dark:shadow-xl"
            >
              <div className="flex aspect-square flex-col items-center justify-center border-b border-gray-200 bg-white text-[#0f2242] select-none dark:border-0">
                <span className="font-serif text-7xl xl:text-[84px] font-bold leading-none tracking-wider">
                  HTY
                </span>
                <span className="mt-2 text-3xl xl:text-[34px] font-semibold tracking-[0.24em]">
                  COMP
                </span>
              </div>
              <div className="px-5 py-4 text-base font-medium text-gray-800 dark:text-gray-200">
                Hãy{" "}
                <Link
                  to="/register"
                  onClick={(e) => e.stopPropagation()}
                  className="font-bold text-blue-600 hover:underline dark:text-blue-500"
                >
                  đăng ký
                </Link>{" "}
                nếu chưa có tài khoản
              </div>
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-200 bg-white py-8 px-4 text-center dark:border-gray-800 dark:bg-[#1f2937]">
        <p className="text-lg font-bold text-gray-900 dark:text-white">HTY Company</p>
        <p className="mt-2 text-sm text-gray-600 dark:text-gray-400">
          96A Đ. Trần Phú, P. Mộ Lao, Hà Đông, Hà Nội, Việt Nam
        </p>
        <p className="mt-1 text-sm text-gray-600 dark:text-gray-400">
          htycompany@gmail.com | 0931910JQK
        </p>

        <div className="mt-3 flex flex-wrap items-center justify-center gap-3 text-sm text-gray-700 dark:text-gray-300">
          <a href="#privacy" onClick={(e) => e.preventDefault()} className="hover:underline">
            Chính sách bảo mật
          </a>
          <span className="text-gray-400 dark:text-gray-600">|</span>
          <a href="#terms" onClick={(e) => e.preventDefault()} className="hover:underline">
            Điều khoản dịch vụ
          </a>
          <span className="text-gray-400 dark:text-gray-600">|</span>
          <a
            href="https://maps.google.com/?q=96A+Trần+Phú,+Mộ+Lao,+Hà+Đông,+Hà+Nội"
            target="_blank"
            rel="noreferrer"
            className="hover:underline"
          >
            Google Map
          </a>
        </div>

        <p className="mt-3 text-xs text-gray-500">
          © 2025 HTY Company. All rights reserved.
        </p>
      </footer>
    </div>
  );
}