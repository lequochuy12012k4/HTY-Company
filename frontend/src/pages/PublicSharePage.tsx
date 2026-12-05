import { useEffect, useState, type FormEvent } from "react";
import { useParams } from "react-router";
import type { AxiosError } from "axios";
import { Download, FileText, Lock } from "lucide-react";
import { collaborationApi } from "../api/v1collaborationApi";
import type { PublicShareMetadata } from "../types/collaboration";

export default function PublicSharePage() {
  const { token } = useParams<{ token: string }>();
  const [meta, setMeta] = useState<PublicShareMetadata | null>(null);
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [downloading, setDownloading] = useState(false);

  useEffect(() => {
    if (!token) return;
    collaborationApi
      .getPublicMetadata(token)
      .then((res) => setMeta(res.data))
      .catch((err: AxiosError<{ detail?: string }>) => {
        setError(err.response?.data?.detail || "Link chia sẻ không hợp lệ hoặc đã hết hạn.");
      })
      .finally(() => setLoading(false));
  }, [token]);

  const handleDownload = async (e: FormEvent) => {
    e.preventDefault();
    if (!token || !meta) return;
    setError("");
    setDownloading(true);
    try {
      const res = await collaborationApi.downloadPublic(token, password);
      const url = URL.createObjectURL(res.data);
      const a = document.createElement("a");
      a.href = url;
      a.download = meta.file_name || "document";
      a.click();
      URL.revokeObjectURL(url);
      // Cập nhật lại lượt tải còn lại
      const refreshed = await collaborationApi.getPublicMetadata(token);
      setMeta(refreshed.data);
    } catch (err) {
      const axiosErr = err as AxiosError<{ detail?: string }>;
      setError(axiosErr.response?.data?.detail || "Mật khẩu không đúng hoặc link đã hết lượt tải.");
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#111827] flex flex-col items-center justify-center px-4">
      <h1 className="mb-5 text-2xl font-bold text-gray-200">HTY Company Share</h1>
      <div className="w-full max-w-md rounded-xl bg-[#1f2937] p-7 shadow-2xl border border-gray-800">
        {loading ? (
          <p className="text-center text-sm text-gray-400">Đang kiểm tra liên kết...</p>
        ) : !meta ? (
          <p className="text-center text-sm text-rose-400">{error}</p>
        ) : (
          <form onSubmit={handleDownload} className="space-y-4">
            <div className="flex items-start gap-3">
              <div className="rounded-lg bg-blue-600/20 p-2.5 text-blue-400">
                <FileText size={24} />
              </div>
              <div>
                <h2 className="text-base font-bold text-white">{meta.document_title}</h2>
                <p className="text-xs text-gray-400">
                  {meta.file_name} • {meta.file_type.toUpperCase()}
                </p>
              </div>
            </div>

            {meta.description && <p className="text-xs text-gray-300">{meta.description}</p>}

            <div className="rounded-md bg-[#111827] p-3 text-xs text-gray-400 space-y-1">
              <p>Hết hạn: {new Date(meta.expires_at).toLocaleString("vi-VN")}</p>
              {meta.remaining_downloads !== null && (
                <p>Lượt tải còn lại: <span className="text-white font-semibold">{meta.remaining_downloads}</span></p>
              )}
            </div>

            {meta.requires_password && (
              <div>
                <label className="mb-1.5 flex items-center gap-1.5 text-xs font-semibold text-gray-300">
                  <Lock size={13} /> Nhập mật khẩu để tải
                </label>
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full rounded-md border border-gray-600 bg-[#374151] px-3 py-2 text-sm text-white"
                  required
                />
              </div>
            )}

            {error && <p className="text-xs text-rose-400">{error}</p>}

            <button
              type="submit"
              disabled={downloading}
              className="flex w-full items-center justify-center gap-2 rounded-md bg-blue-600 py-2.5 text-sm font-semibold text-white hover:bg-blue-500 disabled:opacity-50"
            >
              <Download size={16} /> {downloading ? "Đang tải..." : "Tải tài liệu xuống"}
            </button>
          </form>
        )}
      </div>
    </div>
  );
}