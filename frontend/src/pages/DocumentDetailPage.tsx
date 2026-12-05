import { useEffect, useState, type FormEvent } from "react";
import { useNavigate, useParams } from "react-router";
import type { AxiosError } from "axios";
import {
  ArrowLeft,
  Copy,
  Download,
  Eye,
  Heart,
  Link2,
  MessageSquare,
  Send,
  Share2,
  Trash2,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { authApi } from "../api/authApi";
import { documentApi } from "../api/documentApi";
import { collaborationApi } from "../api/collaborationApi";
import axiosClient from "../api/axiosClient";
import type { User } from "../types/auth";
import type { PaginatedResponse } from "../types/common";
import type { DocumentItem, DocumentVisibility, SharePermission } from "../types/document";
import type { DocumentComment, DocumentShare, PublicShareLink } from "../types/collaboration";
import DocumentPreviewModal from "../components/documents/DocumentPreviewModal";

export default function DocumentDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();

  const [doc, setDoc] = useState<DocumentItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [previewOpen, setPreviewOpen] = useState(false);

  // Edit form (OWNER / EDITOR)
  const [editTitle, setEditTitle] = useState("");
  const [editDesc, setEditDesc] = useState("");
  const [editVisibility, setEditVisibility] = useState<DocumentVisibility>("PUBLIC");
  const [savingEdit, setSavingEdit] = useState(false);

  // Shares & Public links (OWNER only)
  const [shares, setShares] = useState<DocumentShare[]>([]);
  const [publicLinks, setPublicLinks] = useState<PublicShareLink[]>([]);
  const [departments, setDepartments] = useState<string[]>([]);
  const [companyUsers, setCompanyUsers] = useState<User[]>([]);
  const [shareType, setShareType] = useState<"dept" | "user">("dept");
  const [targetDept, setTargetDept] = useState("");
  const [targetEmail, setTargetEmail] = useState("");
  const [sharePerm, setSharePerm] = useState<SharePermission>("VIEWER");

  // Public link form
  const [linkExpires, setLinkExpires] = useState("");
  const [linkPassword, setLinkPassword] = useState("");
  const [linkMaxDl, setLinkMaxDl] = useState("");

  // Comments
  const [comments, setComments] = useState<DocumentComment[]>([]);
  const [commentText, setCommentText] = useState("");
  const [replyTo, setReplyTo] = useState<DocumentComment | null>(null);
  const [notice, setNotice] = useState("");

  const loadAll = async () => {
    if (!id) return;
    setLoading(true);
    try {
      const [docRes, commRes, optRes] = await Promise.all([
        documentApi.getById(id),
        collaborationApi.getComments(id),
        authApi.getUserOptions(),
      ]);
      const d = docRes.data;
      setDoc(d);
      setEditTitle(d.title);
      setEditDesc(d.description);
      setEditVisibility(d.visibility);
      setComments(commRes.data.results);
      setDepartments(optRes.data.departments);

      if (d.my_permission === "OWNER") {
        const [shareRes, linkRes] = await Promise.all([
          collaborationApi.getShares(id),
          collaborationApi.getPublicLinks(id),
        ]);
        setShares(shareRes.data);
        setPublicLinks(linkRes.data);
        if (user?.role === "ADMIN" || user?.role === "MANAGER") {
          axiosClient
            .get<PaginatedResponse<User>>("/users", { params: { page_size: 100 } })
            .then((r) => setCompanyUsers(r.data.results))
            .catch(() => {});
        }
      }
    } catch {
      navigate("/");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAll();
  }, [id]);

  if (loading || !doc) {
    return <div className="p-8 text-center text-sm text-gray-400">Đang tải thông tin tài liệu...</div>;
  }

  const canEdit = doc.my_permission === "OWNER" || doc.my_permission === "EDITOR";
  const isOwner = doc.my_permission === "OWNER";

  const handleSaveEdit = async (e: FormEvent) => {
    e.preventDefault();
    setSavingEdit(true);
    try {
      const fd = new FormData();
      fd.append("title", editTitle);
      fd.append("description", editDesc);
<<<<<<< HEAD
      fd.append("version", String(doc.version));
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
      if (isOwner) {
        fd.append("visibility", editVisibility);
      }
      const res = await documentApi.update(doc.id, fd);
      setDoc(res.data);
      setNotice("Đã cập nhật tài liệu.");
<<<<<<< HEAD
    } catch (err) {
  const axiosErr = err as AxiosError<{ detail?: string }>;
  if (axiosErr.response?.status === 409) {
    alert(axiosErr.response.data?.detail || "Tài liệu vừa có người khác cập nhật, trang sẽ tải lại.");
    void loadAll();
  }
}finally {
=======
    } finally {
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
      setSavingEdit(false);
    }
  };

  const handleDeleteDoc = async () => {
    if (!window.confirm(`Xóa vĩnh viễn tài liệu "${doc.title}"?`)) return;
    await documentApi.remove(doc.id);
    navigate("/");
  };

  const handleDownload = async () => {
    const res = await documentApi.downloadBlob(doc.id, false);
    const url = URL.createObjectURL(res.data);
    const a = document.createElement("a");
    a.href = url;
    a.download = doc.file_name || `${doc.title}.${doc.file_type}`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleAddShare = async (e: FormEvent) => {
    e.preventDefault();
    try {
      const payload =
        shareType === "dept"
          ? { shared_with_department: targetDept, permission: sharePerm }
          : { shared_with_email: targetEmail.trim(), permission: sharePerm };

      await collaborationApi.createShare(doc.id, payload);
      const res = await collaborationApi.getShares(doc.id);
      setShares(res.data);
      setTargetDept("");
      setTargetEmail("");
      setNotice("Đã thêm quyền chia sẻ.");
    } catch (err) {
      const axiosErr = err as AxiosError<{
        shared_with_email?: string[];
        non_field_errors?: string[];
        detail?: string;
      }>;
      alert(
        axiosErr.response?.data?.shared_with_email?.[0] ||
          axiosErr.response?.data?.non_field_errors?.[0] ||
          axiosErr.response?.data?.detail ||
          "Không thể chia sẻ."
      );
    }
  };

  const handleCreatePublicLink = async (e: FormEvent) => {
    e.preventDefault();
    if (!linkExpires) return;
    const isoExpires = new Date(linkExpires).toISOString();
    await collaborationApi.createPublicLink(doc.id, {
      expires_at: isoExpires,
      password: linkPassword || undefined,
      max_downloads: linkMaxDl ? Number(linkMaxDl) : null,
    });
    const res = await collaborationApi.getPublicLinks(doc.id);
<<<<<<< HEAD
    crypto.randomUUID()
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    setPublicLinks(res.data);
    setLinkPassword("");
    setLinkMaxDl("");
    setNotice("Đã tạo link chia sẻ công khai.");
  };

  const handlePostComment = async (e: FormEvent) => {
    e.preventDefault();
    if (!commentText.trim()) return;
    await collaborationApi.createComment(doc.id, commentText, replyTo?.id || null);
    const res = await collaborationApi.getComments(doc.id);
<<<<<<< HEAD
    crypto.randomUUID()
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    setComments(res.data.results);
    setCommentText("");
    setReplyTo(null);
  };

  const copyFrontendShareUrl = (token: string) => {
    const fullUrl = `${window.location.origin}/share/${token}`;
    void navigator.clipboard.writeText(fullUrl);
    setNotice("Đã sao chép đường dẫn chia sẻ!");
  };

  const filteredShares = shares.filter((s) =>
    shareType === "dept" ? Boolean(s.shared_with_department) : Boolean(s.shared_with_user)
  );

  const inputClass =
    "w-full rounded-md border border-gray-600 bg-[#374151] px-3 py-2 text-sm text-gray-100 focus:border-blue-500 focus:outline-none";

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      {/* Header Actions */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          onClick={() => navigate("/")}
          className="flex items-center gap-1.5 text-sm text-gray-300 hover:text-white"
        >
          <ArrowLeft size={16} /> Quay lại danh sách
        </button>

        <div className="flex items-center gap-2">
          <button
            onClick={async () => {
              const r = await documentApi.toggleFavorite(doc.id);
              setDoc({ ...doc, is_favorited: r.data.is_favorited });
            }}
            className={`flex items-center gap-1.5 rounded-md border border-gray-700 px-3 py-1.5 text-xs font-semibold ${
              doc.is_favorited
                ? "bg-rose-500/15 text-rose-400 border-rose-500/40"
                : "bg-[#1f2937] text-gray-300"
            }`}
          >
            <Heart size={14} fill={doc.is_favorited ? "currentColor" : "none"} /> Yêu thích
          </button>
          <button
            onClick={() => setPreviewOpen(true)}
            className="flex items-center gap-1.5 rounded-md bg-gray-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-gray-600"
          >
            <Eye size={14} /> Xem trước
          </button>
          <button
            onClick={() => void handleDownload()}
            className="flex items-center gap-1.5 rounded-md bg-blue-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-blue-500"
          >
            <Download size={14} /> Tải về
          </button>
          {isOwner && (
            <button
              onClick={() => void handleDeleteDoc()}
              className="flex items-center gap-1.5 rounded-md bg-rose-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-rose-500"
            >
              <Trash2 size={14} /> Xóa
            </button>
          )}
        </div>
      </div>

      {notice && (
        <div className="rounded-md border border-emerald-500/40 bg-emerald-500/10 px-4 py-2 text-xs text-emerald-300">
          {notice}
        </div>
      )}

      {/* Thông tin & Chỉnh sửa */}
      <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-6">
        <div className="mb-4 flex items-center justify-between">
          <h1 className="text-xl font-bold text-white">{doc.title}</h1>
          <span className="rounded-full bg-blue-600/20 px-3 py-1 text-xs font-semibold text-blue-400">
            Quyền của bạn: {doc.my_permission}
          </span>
        </div>

        <form onSubmit={handleSaveEdit} className="space-y-3">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div>
              <label className="mb-1 block text-xs font-semibold text-gray-300">Tiêu đề</label>
              <input
                value={editTitle}
                onChange={(e) => setEditTitle(e.target.value)}
                disabled={!canEdit}
                className={inputClass}
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-gray-300">Chế độ hiển thị</label>
              <select
                value={editVisibility}
                onChange={(e) => setEditVisibility(e.target.value as DocumentVisibility)}
                disabled={!isOwner}
                className={inputClass}
              >
                <option value="PUBLIC">Công khai nội bộ</option>
                <option value="DEPARTMENT">Nội bộ phòng</option>
                <option value="PRIVATE">Riêng tư</option>
              </select>
            </div>
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-gray-300">Mô tả</label>
            <textarea
              rows={2}
              value={editDesc}
              onChange={(e) => setEditDesc(e.target.value)}
              disabled={!canEdit}
              className={inputClass}
            />
          </div>
          {canEdit && (
            <button
              type="submit"
              disabled={savingEdit}
              className="rounded-md bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-500 disabled:opacity-50"
            >
              {savingEdit ? "Đang lưu..." : "Lưu thay đổi"}
            </button>
          )}
        </form>
      </div>

      {/* Chia sẻ nội bộ & Link công khai (Chỉ Owner) */}
      {isOwner && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Chia sẻ nội bộ */}
          <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-5 space-y-4">
            <h2 className="flex items-center gap-2 text-sm font-bold text-white">
              <Share2 size={16} className="text-blue-400" /> Chia sẻ nội bộ (Viewer / Editor)
            </h2>

            <form onSubmit={handleAddShare} className="space-y-2.5">
              <div className="flex gap-2 text-xs">
                <button
                  type="button"
                  onClick={() => setShareType("dept")}
                  className={`rounded px-3 py-1 font-semibold ${
                    shareType === "dept" ? "bg-blue-600 text-white" : "bg-gray-700 text-gray-300"
                  }`}
                >
                  Theo Phòng
                </button>
                <button
                  type="button"
                  onClick={() => setShareType("user")}
                  className={`rounded px-3 py-1 font-semibold ${
                    shareType === "user" ? "bg-blue-600 text-white" : "bg-gray-700 text-gray-300"
                  }`}
                >
                  Theo Người dùng
                </button>
              </div>

              <div className="flex gap-2">
                {shareType === "dept" ? (
                  <select
                    value={targetDept}
                    onChange={(e) => setTargetDept(e.target.value)}
                    className={inputClass}
                    required
                  >
                    <option value="">Chọn phòng ban</option>
                    {departments.map((d) => (
                      <option key={d} value={d}>
                        {d}
                      </option>
                    ))}
                  </select>
                ) : (
                  <>
                    <input
                      type="email"
                      list="company-user-emails"
                      value={targetEmail}
                      onChange={(e) => setTargetEmail(e.target.value)}
                      placeholder="Nhập email người nhận (vd: an@gmail.com)"
                      className={inputClass}
                      required
                    />
                    {companyUsers.length > 0 && (
                      <datalist id="company-user-emails">
                        {companyUsers.map((u) => (
                          <option key={u.id} value={u.email}>
                            {u.fullName} (@{u.username})
                          </option>
                        ))}
                      </datalist>
                    )}
                  </>
                )}

                <select
                  value={sharePerm}
                  onChange={(e) => setSharePerm(e.target.value as SharePermission)}
                  className="rounded-md border border-gray-600 bg-[#374151] px-2.5 py-2 text-xs text-gray-100"
                >
                  <option value="VIEWER">Viewer</option>
                  <option value="EDITOR">Editor</option>
                </select>

                <button
                  type="submit"
                  className="rounded-md bg-blue-600 px-3 py-2 text-xs font-semibold text-white hover:bg-blue-500 shrink-0"
                >
                  Thêm
                </button>
              </div>
            </form>

            <div className="divide-y divide-gray-800 text-xs">
              {filteredShares.length === 0 ? (
                <p className="text-gray-400">
                  {shareType === "dept"
                    ? "Chưa chia sẻ cho phòng ban nào."
                    : "Chưa chia sẻ cho người dùng nào."}
                </p>
              ) : (
                filteredShares.map((s) => (
                  <div key={s.id} className="flex items-center justify-between py-2">
                    <div>
                      <p className="font-semibold text-gray-200">
                        {shareType === "dept"
                          ? `Phòng: ${s.shared_with_department}`
                          : `Email: ${s.shared_with_user_email}`}
                      </p>
                      <p className="text-gray-400">Quyền: {s.permission}</p>
                    </div>
                    <button
                      onClick={async () => {
                        await collaborationApi.deleteShare(doc.id, s.id);
                        setShares((prev) => prev.filter((x) => x.id !== s.id));
                      }}
                      className="text-rose-400 hover:underline"
                    >
                      Thu hồi
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Link chia sẻ công khai */}
          <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-5 space-y-4">
            <h2 className="flex items-center gap-2 text-sm font-bold text-white">
              <Link2 size={16} className="text-emerald-400" /> Link chia sẻ công khai
            </h2>

            <form onSubmit={handleCreatePublicLink} className="space-y-2.5">
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="mb-1 block text-[11px] text-gray-400">Hết hạn lúc</label>
                  <input
                    type="datetime-local"
                    value={linkExpires}
                    onChange={(e) => setLinkExpires(e.target.value)}
                    className={inputClass}
                    required
                  />
                </div>
                <div>
                  <label className="mb-1 block text-[11px] text-gray-400">Giới hạn lượt tải</label>
                  <input
                    type="number"
                    min={1}
                    placeholder="Không giới hạn"
                    value={linkMaxDl}
                    onChange={(e) => setLinkMaxDl(e.target.value)}
                    className={inputClass}
                  />
                </div>
              </div>
              <div className="flex gap-2">
                <input
                  type="password"
                  placeholder="Mật khẩu bảo vệ link (tùy chọn)"
                  value={linkPassword}
                  onChange={(e) => setLinkPassword(e.target.value)}
                  className={inputClass}
                />
                <button
                  type="submit"
                  className="rounded-md bg-emerald-600 px-3 py-2 text-xs font-semibold text-white hover:bg-emerald-500 shrink-0"
                >
                  Tạo link
                </button>
              </div>
            </form>

            <div className="divide-y divide-gray-800 text-xs">
              {publicLinks.length === 0 ? (
                <p className="text-gray-400">Chưa có link chia sẻ công khai nào.</p>
              ) : (
                publicLinks.map((link) => {
                  const canDeleteLink = link.created_by === user?.id || isOwner;
                  return (
                    <div key={link.id} className="flex items-center justify-between py-2.5 gap-2">
                      <div className="min-w-0">
                        <p className="truncate font-mono text-gray-200">/share/{link.token}</p>
                        <p className="text-gray-400">
                          Tải: {link.download_count}
                          {link.max_downloads ? `/${link.max_downloads}` : ""}
                          {link.has_password ? " • Có mật khẩu" : ""}
                          {!link.is_active ? " • Đã khóa" : " • Đang hoạt động"}
                        </p>
                      </div>
                      <div className="flex items-center gap-2.5 shrink-0">
                        {link.is_active && (
                          <button
                            onClick={() => copyFrontendShareUrl(link.token)}
                            className="text-blue-400 hover:underline flex items-center gap-1"
                          >
                            <Copy size={12} /> Copy
                          </button>
                        )}
                        <button
                          onClick={async () => {
                            const res = await collaborationApi.togglePublicLink(
                              doc.id,
                              link.id,
                              !link.is_active
                            );
                            setPublicLinks((prev) =>
                              prev.map((l) => (l.id === link.id ? res.data : l))
                            );
                          }}
                          className={
                            link.is_active
                              ? "text-amber-400 hover:underline"
                              : "text-emerald-400 hover:underline"
                          }
                        >
                          {link.is_active ? "Khóa" : "Mở khóa"}
                        </button>
                        {canDeleteLink && (
                          <button
                            onClick={async () => {
                              if (!window.confirm("Xóa vĩnh viễn link chia sẻ này?")) return;
                              await collaborationApi.deletePublicLink(doc.id, link.id);
                              setPublicLinks((prev) => prev.filter((l) => l.id !== link.id));
                            }}
                            className="text-rose-400 hover:underline"
                          >
                            Xóa
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </div>
        </div>
      )}

      {/* Bình luận */}
      <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-6 space-y-4">
        <h2 className="flex items-center gap-2 text-sm font-bold text-white">
          <MessageSquare size={16} className="text-blue-400" /> Thảo luận & Bình luận
        </h2>

        <form onSubmit={handlePostComment} className="space-y-2">
          {replyTo && (
            <div className="flex items-center justify-between rounded bg-gray-800 px-3 py-1.5 text-xs text-blue-300">
              <span>Đang trả lời {replyTo.fullName}</span>
              <button
                type="button"
                onClick={() => setReplyTo(null)}
                className="text-gray-400 hover:text-white"
              >
                Hủy
              </button>
            </div>
          )}
          <div className="flex gap-2">
            <input
              value={commentText}
              onChange={(e) => setCommentText(e.target.value)}
              placeholder="Viết bình luận về tài liệu này..."
              className={inputClass}
            />
            <button
              type="submit"
              className="flex items-center gap-1 rounded-md bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-500 shrink-0"
            >
              <Send size={14} /> Gửi
            </button>
          </div>
        </form>

        <div className="space-y-3">
          {comments.length === 0 ? (
            <p className="text-xs text-gray-400">Chưa có bình luận nào.</p>
          ) : (
            comments.map((c) => (
              <div key={c.id} className="rounded-lg border border-gray-800 bg-[#111827]/60 p-3.5 text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-gray-200">
                    {c.fullName} (@{c.username})
                  </span>
                  <div className="flex gap-3">
                    <button onClick={() => setReplyTo(c)} className="text-blue-400 hover:underline">
                      Trả lời
                    </button>
                    {(c.user === user?.id || isOwner) && (
                      <button
                        onClick={async () => {
                          await collaborationApi.deleteComment(doc.id, c.id);
                          const res = await collaborationApi.getComments(doc.id);
                          setComments(res.data.results);
                        }}
                        className="text-rose-400 hover:underline"
                      >
                        Xóa
                      </button>
                    )}
                  </div>
                </div>
                <p className="mt-1.5 text-gray-300">{c.content}</p>

                {c.replies.length > 0 && (
                  <div className="mt-3 space-y-2 border-l-2 border-gray-700 pl-3">
                    {c.replies.map((r) => (
                      <div key={r.id}>
                        <span className="font-semibold text-gray-200">{r.fullName}: </span>
                        <span className="text-gray-300">{r.content}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      </div>

      {previewOpen && <DocumentPreviewModal doc={doc} onClose={() => setPreviewOpen(false)} />}
    </div>
  );
}