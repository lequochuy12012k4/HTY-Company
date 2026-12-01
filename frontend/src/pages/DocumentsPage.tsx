import { useEffect, useState, type FormEvent } from "react";
import { Link } from "react-router";
import DOMPurify from "dompurify";
import {
  Download,
  Eye,
  FileSpreadsheet,
  Filter,
  Heart,
  Package,
  Plus,
  Search,
  Trash2,
} from "lucide-react";
import { documentApi, type DocumentSearchParams } from "../api/documentApi";
import type { Author, Category, DocumentItem, Tag } from "../types/document";
import type { PaginationMeta } from "../types/common";
import DocumentPreviewModal from "../components/documents/DocumentPreviewModal";
import UploadDocumentModal from "../components/documents/UploadDocumentModal";

export default function DocumentsPage() {
  const [docs, setDocs] = useState<DocumentItem[]>([]);
  const [pagination, setPagination] = useState<PaginationMeta | null>(null);
  const [loading, setLoading] = useState(true);

  // Filter & Search state
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState<"smart" | "phrase" | "wildcard">("smart");
  const [fileType, setFileType] = useState("");
  const [categoryId, setCategoryId] = useState("");
  const [sortBy, setSortBy] = useState<"relevance" | "newest" | "oldest" | "largest" | "smallest">("newest");
  const [createdFrom, setCreatedFrom] = useState("");
  const [createdTo, setCreatedTo] = useState("");
  const [showFilters, setShowFilters] = useState(false);
  const [history, setHistory] = useState<string[]>([]);

  // Metadata
  const [authors, setAuthors] = useState<Author[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [tags, setTags] = useState<Tag[]>([]);

  // Selection & Modals
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [previewDoc, setPreviewDoc] = useState<DocumentItem | null>(null);
  const [uploadOpen, setUploadOpen] = useState(false);

  const loadMetadata = async () => {
    try {
      const [aRes, cRes, tRes, hRes] = await Promise.all([
        documentApi.getAuthors(),
        documentApi.getCategories(),
        documentApi.getTags(),
        documentApi.getSearchHistory(),
      ]);
      setAuthors(aRes.data.results);
      setCategories(cRes.data.results);
      setTags(tRes.data.results);
      setHistory(hRes.data.history);
    } catch {
      // ignore
    }
  };

  const fetchDocuments = async (page = 1) => {
    setLoading(true);
    try {
      const hasSearchOrFilter = query || fileType || categoryId || createdFrom || createdTo;
      if (hasSearchOrFilter) {
        const params: DocumentSearchParams = {
          q: query,
          mode,
          file_type: fileType || undefined,
          category_id: categoryId || undefined,
          created_from: createdFrom || undefined,
          created_to: createdTo || undefined,
          sort_by: sortBy,
          page,
          page_size: 10,
        };
        const res = await documentApi.search(params);
        setDocs(res.data.results);
        setPagination(res.data.pagination);
        if (query) void documentApi.getSearchHistory().then((r) => setHistory(r.data.history));
      } else {
        const res = await documentApi.list(page, 10);
        setDocs(res.data.results);
        setPagination(res.data.pagination);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadMetadata();
    void fetchDocuments(1);
  }, []);

  const handleSearchSubmit = (e: FormEvent) => {
    e.preventDefault();
    void fetchDocuments(1);
  };

  const toggleSelect = (id: string) => {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const handleToggleFavorite = async (id: string) => {
    const res = await documentApi.toggleFavorite(id);
    setDocs((prev) => prev.map((d) => (d.id === id ? { ...d, is_favorited: res.data.is_favorited } : d)));
  };

  const handleDownloadOne = async (doc: DocumentItem) => {
    const res = await documentApi.downloadBlob(doc.id, false);
    const url = URL.createObjectURL(res.data);
    const a = document.createElement("a");
    a.href = url;
    a.download = doc.file_name || `${doc.title}.${doc.file_type}`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleBulkZip = async () => {
    if (!selectedIds.length) return;
    const res = await documentApi.bulkDownloadZip(selectedIds);
    const url = URL.createObjectURL(res.data);
    const a = document.createElement("a");
    a.href = url;
    a.download = "hty_documents.zip";
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleBulkDelete = async () => {
    if (!selectedIds.length || !window.confirm(`Xóa ${selectedIds.length} tài liệu đã chọn?`)) return;
    await documentApi.bulkDelete(selectedIds);
    setSelectedIds([]);
    void fetchDocuments(pagination?.current_page || 1);
  };

  const handleExportExcel = async () => {
    const res = await documentApi.exportMetadata("xlsx", selectedIds.length ? selectedIds : undefined);
    const url = URL.createObjectURL(res.data);
    const a = document.createElement("a");
    a.href = url;
    a.download = "documents_export.xlsx";
    a.click();
    URL.revokeObjectURL(url);
  };

  const formatBytes = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  };

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white">Tài liệu nội bộ</h1>
          <p className="text-xs text-gray-400">Tìm kiếm toàn văn Elasticsearch, chia sẻ & quản lý tập trung</p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => void handleExportExcel()}
            className="flex items-center gap-1.5 rounded-md border border-gray-700 bg-[#1f2937] px-3 py-2 text-xs font-semibold text-gray-200 hover:bg-gray-800"
          >
            <FileSpreadsheet size={15} className="text-emerald-400" /> Xuất Excel
          </button>
          <button
            onClick={() => setUploadOpen(true)}
            className="flex items-center gap-1.5 rounded-md bg-blue-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-blue-500"
          >
            <Plus size={15} /> Tải tài liệu
          </button>
        </div>
      </div>

      {/* Search & Filters */}
      <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-4 space-y-3">
        <form onSubmit={handleSearchSubmit} className="flex flex-wrap gap-2">
          <div className="relative flex-1 min-w-[220px]">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder='Tìm tiêu đề, nội dung PDF/DOCX, tác giả... (bọc "..." để tìm chính xác)'
              className="w-full rounded-md border border-gray-600 bg-[#374151] py-2 pl-9 pr-3 text-sm text-gray-100 placeholder-gray-400 focus:border-blue-500 focus:outline-none"
            />
          </div>
          <button
            type="button"
            onClick={() => setShowFilters(!showFilters)}
            className="flex items-center gap-1.5 rounded-md border border-gray-600 bg-[#374151] px-3 py-2 text-xs font-semibold text-gray-200 hover:bg-gray-600"
          >
            <Filter size={14} /> Bộ lọc
          </button>
          <button
            type="submit"
            className="rounded-md bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-500"
          >
            Tìm kiếm
          </button>
        </form>

        {/* Search History chips */}
        {history.length > 0 && (
          <div className="flex flex-wrap items-center gap-1.5 text-xs">
            <span className="text-gray-400">Gần đây:</span>
            {history.slice(0, 6).map((h) => (
              <button
                key={h}
                onClick={() => {
                  setQuery(h);
                  void fetchDocuments(1);
                }}
                className="rounded-full bg-gray-800 px-2.5 py-0.5 text-gray-300 hover:bg-gray-700"
              >
                {h}
              </button>
            ))}
          </div>
        )}

        {/* Advanced Filter Panel */}
        {showFilters && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 pt-2 border-t border-gray-700">
            <select
              value={mode}
              onChange={(e) => setMode(e.target.value as "smart" | "phrase" | "wildcard")}
              className="rounded-md border border-gray-600 bg-[#374151] px-2.5 py-2 text-xs text-gray-100"
            >
              <option value="smart">Tìm thông minh (Fuzzy)</option>
              <option value="phrase">Cụm từ chính xác</option>
              <option value="wildcard">Ký tự đại diện (*)</option>
            </select>

            <select
              value={categoryId}
              onChange={(e) => setCategoryId(e.target.value)}
              className="rounded-md border border-gray-600 bg-[#374151] px-2.5 py-2 text-xs text-gray-100"
            >
              <option value="">Tất cả danh mục</option>
              {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>

            <select
              value={fileType}
              onChange={(e) => setFileType(e.target.value)}
              className="rounded-md border border-gray-600 bg-[#374151] px-2.5 py-2 text-xs text-gray-100"
            >
              <option value="">Mọi định dạng</option>
              <option value="pdf">PDF</option>
              <option value="docx">DOCX</option>
              <option value="xlsx">XLSX</option>
              <option value="txt,md,csv">TXT / MD / CSV</option>
            </select>

            <input
              type="date"
              value={createdFrom}
              onChange={(e) => setCreatedFrom(e.target.value)}
              className="rounded-md border border-gray-600 bg-[#374151] px-2.5 py-2 text-xs text-gray-100"
            />
            <input
              type="date"
              value={createdTo}
              onChange={(e) => setCreatedTo(e.target.value)}
              className="rounded-md border border-gray-600 bg-[#374151] px-2.5 py-2 text-xs text-gray-100"
            />
          </div>
        )}
      </div>

      {/* Bulk Action Bar */}
      {selectedIds.length > 0 && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-blue-500/40 bg-blue-600/15 px-4 py-2.5 text-xs">
          <span className="font-semibold text-blue-300">Đã chọn {selectedIds.length} tài liệu</span>
          <div className="flex items-center gap-2">
            <button
              onClick={() => void handleBulkZip()}
              className="flex items-center gap-1 rounded bg-blue-600 px-3 py-1.5 font-semibold text-white hover:bg-blue-500"
            >
              <Package size={14} /> Tải ZIP
            </button>
            <button
              onClick={() => void handleBulkDelete()}
              className="flex items-center gap-1 rounded bg-rose-600 px-3 py-1.5 font-semibold text-white hover:bg-rose-500"
            >
              <Trash2 size={14} /> Xóa hàng loạt
            </button>
          </div>
        </div>
      )}

      {/* Documents Table */}
      <div className="overflow-x-auto rounded-xl border border-gray-800 bg-[#1f2937]">
        <table className="min-w-full divide-y divide-gray-800 text-sm">
          <thead className="bg-gray-800/70 text-xs uppercase text-gray-400">
            <tr>
              <th className="p-3 w-10">
                <input
                  type="checkbox"
                  checked={docs.length > 0 && selectedIds.length === docs.length}
                  onChange={(e) => setSelectedIds(e.target.checked ? docs.map((d) => d.id) : [])}
                />
              </th>
              <th className="p-3 text-left">Tài liệu</th>
              <th className="p-3 text-left">Danh mục / Thẻ</th>
              <th className="p-3 text-left">Loại / Dung lượng</th>
              <th className="p-3 text-left">Người tải</th>
              <th className="p-3 text-right">Thao tác</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-800">
            {loading ? (
              <tr><td colSpan={6} className="p-6 text-center text-xs text-gray-400">Đang tải...</td></tr>
            ) : docs.length === 0 ? (
              <tr><td colSpan={6} className="p-6 text-center text-xs text-gray-400">Không tìm thấy tài liệu nào.</td></tr>
            ) : (
              docs.map((doc) => {
                const snippet = doc.highlight?.content?.[0] || doc.highlight?.description?.[0];
                return (
                  <tr key={doc.id} className="hover:bg-gray-800/40">
                    <td className="p-3">
                      <input
                        type="checkbox"
                        checked={selectedIds.includes(doc.id)}
                        onChange={() => toggleSelect(doc.id)}
                      />
                    </td>
                    <td className="p-3">
                      <Link to={`/documents/${doc.id}`} className="font-semibold text-gray-100 hover:text-blue-400">
                        {doc.title}
                      </Link>
                      <p className="text-xs text-gray-400">{doc.author_detail?.name || "Chưa gán tác giả"}</p>
                      {snippet && (
                        <p
                          className="mt-1 text-xs text-gray-300 [&_em]:bg-amber-500/30 [&_em]:text-amber-200 [&_em]:not-italic [&_em]:px-0.5 [&_em]:rounded"
                          dangerouslySetInnerHTML={{
                            __html: DOMPurify.sanitize(snippet, { ALLOWED_TAGS: ["em"] }),
                          }}
                        />
                      )}
                    </td>
                    <td className="p-3 text-xs">
                      {doc.category_detail && (
                        <span className="inline-block rounded bg-gray-700 px-2 py-0.5 text-gray-200">
                          {doc.category_detail.name}
                        </span>
                      )}
                      <div className="mt-1 flex flex-wrap gap-1">
                        {doc.tags_detail.map((t) => (
                          <span key={t.id} className="text-[11px] text-blue-400">#{t.name}</span>
                        ))}
                      </div>
                    </td>
                    <td className="p-3 text-xs text-gray-300">
                      <span className="uppercase font-semibold">{doc.file_type}</span> • {formatBytes(doc.file_size)}
                    </td>
                    <td className="p-3 text-xs text-gray-400">
                      <p className="text-gray-200">{doc.uploaded_by_username}</p>
                      <p>{doc.visibility_display}</p>
                    </td>
                    <td className="p-3 text-right">
                      <div className="inline-flex items-center gap-1.5">
                        <button
                          onClick={() => void handleToggleFavorite(doc.id)}
                          className={`rounded p-1.5 hover:bg-gray-700 ${
                            doc.is_favorited ? "text-rose-500" : "text-gray-400"
                          }`}
                          title="Yêu thích"
                        >
                          <Heart size={16} fill={doc.is_favorited ? "currentColor" : "none"} />
                        </button>
                        <button
                          onClick={() => setPreviewDoc(doc)}
                          className="rounded p-1.5 text-gray-300 hover:bg-gray-700 hover:text-white"
                          title="Xem trước"
                        >
                          <Eye size={16} />
                        </button>
                        <button
                          onClick={() => void handleDownloadOne(doc)}
                          className="rounded p-1.5 text-gray-300 hover:bg-gray-700 hover:text-white"
                          title="Tải xuống"
                        >
                          <Download size={16} />
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {pagination && pagination.total_pages > 1 && (
        <div className="flex items-center justify-between text-xs text-gray-400">
          <span>
            Trang {pagination.current_page} / {pagination.total_pages} (Tổng {pagination.total_items} tài liệu)
          </span>
          <div className="flex gap-2">
            <button
              disabled={!pagination.has_previous}
              onClick={() => void fetchDocuments(pagination.current_page - 1)}
              className="rounded bg-gray-800 px-3 py-1.5 text-gray-200 disabled:opacity-40"
            >
              Trước
            </button>
            <button
              disabled={!pagination.has_next}
              onClick={() => void fetchDocuments(pagination.current_page + 1)}
              className="rounded bg-gray-800 px-3 py-1.5 text-gray-200 disabled:opacity-40"
            >
              Sau
            </button>
          </div>
        </div>
      )}

      <DocumentPreviewModal doc={previewDoc} onClose={() => setPreviewDoc(null)} />
      <UploadDocumentModal
        open={uploadOpen}
        onClose={() => setUploadOpen(false)}
        onSuccess={() => void fetchDocuments(1)}
        authors={authors}
        categories={categories}
        tags={tags}
      />
    </div>
  );
}