import { useState, type FormEvent } from "react";
import type { AxiosError } from "axios";
import { X } from "lucide-react";
import { documentApi } from "../../api/documentApi";
import type { Author, Category, DocumentVisibility, Tag } from "../../types/document";

interface Props {
  open: boolean;
  onClose: () => void;
  onSuccess: () => void;
  authors: Author[];
  categories: Category[];
  tags: Tag[];
}

export default function UploadDocumentModal({ open, onClose, onSuccess, authors, categories, tags }: Props) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [authorId, setAuthorId] = useState("");
  const [categoryId, setCategoryId] = useState("");
  const [selectedTags, setSelectedTags] = useState<string[]>([]);
  const [visibility, setVisibility] = useState<DocumentVisibility>("PUBLIC");
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [idemKey, setIdemKey] = useState(() => crypto.randomUUID())

  if (!open) return null;

  const toggleTag = (id: string) => {
    setSelectedTags((prev) => (prev.includes(id) ? prev.filter((t) => t !== id) : [...prev, id]));
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!file) {
      setError("Vui lòng chọn file tài liệu.");
      return;
    }
    setSubmitting(true);
    setError("");
    try {
      const fd = new FormData();
      fd.append("title", title);
      fd.append("description", description);
      fd.append("visibility", visibility);
      if (authorId) fd.append("author", authorId);
      if (categoryId) fd.append("category", categoryId);
      selectedTags.forEach((tid) => fd.append("tags", tid));
      fd.append("file", file);

      await documentApi.create(fd,idemKey);
      onSuccess();
      onClose();
    } catch (err) {
      const axiosErr = err as AxiosError<{ file?: string[]; detail?: string }>;
      setError(axiosErr.response?.data?.file?.[0] || axiosErr.response?.data?.detail || "Tải lên thất bại.");
    } finally {
      setSubmitting(false);
    }
  };

  const inputClass =
    "w-full rounded-md border border-gray-600 bg-[#374151] px-3 py-2 text-sm text-gray-100 focus:border-blue-500 focus:outline-none";

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
      <div className="w-full max-w-lg rounded-xl border border-gray-700 bg-[#1f2937] p-6 shadow-2xl">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-lg font-bold text-white">Tải lên tài liệu mới</h3>
          <button onClick={onClose} className="text-gray-400 hover:text-white"><X size={20} /></button>
        </div>

        {error && (
          <div className="mb-3 rounded-md border border-rose-500/40 bg-rose-500/10 px-3 py-2 text-xs text-rose-300">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-3.5">
          <div>
            <label className="mb-1 block text-xs font-semibold text-gray-300">Tiêu đề tài liệu</label>
            <input value={title} onChange={(e) => setTitle(e.target.value)} className={inputClass} required />
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold text-gray-300">Mô tả</label>
            <textarea rows={2} value={description} onChange={(e) => setDescription(e.target.value)} className={inputClass} />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="mb-1 block text-xs font-semibold text-gray-300">Tác giả</label>
              <select value={authorId} onChange={(e) => setAuthorId(e.target.value)} className={inputClass}>
                <option value="">-- Không chọn --</option>
                {authors.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-gray-300">Danh mục</label>
              <select value={categoryId} onChange={(e) => setCategoryId(e.target.value)} className={inputClass}>
                <option value="">-- Không chọn --</option>
                {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold text-gray-300">Quyền hiển thị</label>
            <select
              value={visibility}
              onChange={(e) => setVisibility(e.target.value as DocumentVisibility)}
              className={inputClass}
            >
              <option value="PUBLIC">Công khai nội bộ công ty</option>
              <option value="DEPARTMENT">Chỉ nội bộ phòng</option>
              <option value="PRIVATE">Riêng tư (chỉ người được chia sẻ)</option>
            </select>
          </div>

          {tags.length > 0 && (
            <div>
              <label className="mb-1 block text-xs font-semibold text-gray-300">Thẻ (Tags)</label>
              <div className="flex flex-wrap gap-1.5">
                {tags.map((t) => {
                  const active = selectedTags.includes(t.id);
                  return (
                    <button
                      type="button"
                      key={t.id}
                      onClick={() => toggleTag(t.id)}
                      className={`rounded-full px-2.5 py-1 text-xs font-medium transition ${
                        active ? "bg-blue-600 text-white" : "bg-gray-700 text-gray-300 hover:bg-gray-600"
                      }`}
                    >
                      #{t.name}
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          <div>
            <label className="mb-1 block text-xs font-semibold text-gray-300">
              File (.pdf, .docx, .xlsx, .txt, .md, .csv — tối đa 20MB)
            </label>
            <input
              type="file"
              accept=".pdf,.docx,.xlsx,.txt,.md,.csv"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="block w-full text-xs text-gray-300 file:mr-3 file:rounded-md file:border-0 file:bg-blue-600 file:px-3 file:py-1.5 file:text-xs file:font-semibold file:text-white hover:file:bg-blue-500"
              required
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={onClose} className="rounded-md bg-gray-700 px-4 py-2 text-xs font-semibold text-gray-200">
              Hủy
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="rounded-md bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-500 disabled:opacity-50"
            >
              {submitting ? "Đang tải lên..." : "Tải lên"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}