import { useEffect, useState } from "react";
import { Link } from "react-router";
import { Download, Eye, Heart } from "lucide-react";
import { documentApi } from "../api/v1documentApi";
import type { DocumentItem } from "../types/document";
import DocumentPreviewModal from "../components/documents/DocumentPreviewModal";

export default function FavoritesPage() {
  const [docs, setDocs] = useState<DocumentItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [previewDoc, setPreviewDoc] = useState<DocumentItem | null>(null);

  const loadFavorites = async () => {
    setLoading(true);
    try {
      const res = await documentApi.getFavorites(1, 50);
      setDocs(res.data.results);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadFavorites();
  }, []);

  const handleUnfavorite = async (id: string) => {
    await documentApi.toggleFavorite(id);
    setDocs((prev) => prev.filter((d) => d.id !== id));
  };

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-bold text-white">Tài liệu yêu thích</h1>
      {loading ? (
        <p className="text-sm text-gray-400">Đang tải...</p>
      ) : docs.length === 0 ? (
        <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-8 text-center text-sm text-gray-400">
          Bạn chưa đánh dấu yêu thích tài liệu nào.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {docs.map((doc) => (
            <div key={doc.id} className="rounded-xl border border-gray-800 bg-[#1f2937] p-4 flex flex-col justify-between gap-3">
              <div>
                <Link to={`/documents/${doc.id}`} className="font-semibold text-white hover:text-blue-400">
                  {doc.title}
                </Link>
                <p className="mt-1 text-xs text-gray-400 line-clamp-2">{doc.description || "Không có mô tả"}</p>
              </div>
              <div className="flex items-center justify-between border-t border-gray-800 pt-3">
                <span className="text-xs uppercase font-semibold text-blue-400">{doc.file_type}</span>
                <div className="flex gap-2">
                  <button onClick={() => void handleUnfavorite(doc.id)} className="text-rose-500 hover:bg-gray-800 p-1 rounded">
                    <Heart size={16} fill="currentColor" />
                  </button>
                  <button onClick={() => setPreviewDoc(doc)} className="text-gray-300 hover:bg-gray-800 p-1 rounded">
                    <Eye size={16} />
                  </button>
                  <button
                    onClick={async () => {
                      const res = await documentApi.downloadBlob(doc.id, false);
                      const url = URL.createObjectURL(res.data);
                      const a = document.createElement("a");
                      a.href = url;
                      a.download = doc.file_name;
                      a.click();
                      URL.revokeObjectURL(url);
                    }}
                    className="text-gray-300 hover:bg-gray-800 p-1 rounded"
                  >
                    <Download size={16} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
      <DocumentPreviewModal doc={previewDoc} onClose={() => setPreviewDoc(null)} />
    </div>
  );
}