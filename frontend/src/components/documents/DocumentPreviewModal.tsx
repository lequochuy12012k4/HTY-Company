import { useEffect, useRef, useState } from "react";
import { renderAsync } from "docx-preview";
import * as XLSX from "xlsx";
import { Download, Loader2, X } from "lucide-react";
import { documentApi } from "../../api/v1documentApi";
import type { DocumentItem } from "../../types/document";

interface Props {
  doc: DocumentItem | null;
  onClose: () => void;
}

export default function DocumentPreviewModal({ doc, onClose }: Props) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [pdfUrl, setPdfUrl] = useState<string | null>(null);
  const [textContent, setTextContent] = useState<string | null>(null);
  const [excelRows, setExcelRows] = useState<string[][] | null>(null);
  const docxContainerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!doc) return;
    let objectUrl: string | null = null;

    const loadPreview = async () => {
      setLoading(true);
      setError("");
      setPdfUrl(null);
      setTextContent(null);
      setExcelRows(null);

      try {
        const res = await documentApi.downloadBlob(doc.id, true);
        const blob = res.data;
        const ext = doc.file_type.toLowerCase();

        if (ext === "pdf") {
          const pdfBlob = new Blob([blob], { type: "application/pdf" });
          objectUrl = URL.createObjectURL(pdfBlob);
          setPdfUrl(objectUrl);
        } else if (ext === "docx") {
          setLoading(false);
          // Đợi DOM mount ref xong rồi render docx
          setTimeout(() => {
            if (docxContainerRef.current) {
              docxContainerRef.current.innerHTML = "";
              void renderAsync(blob, docxContainerRef.current);
            }
          }, 50);
          return;
        } else if (ext === "xlsx") {
          const buf = await blob.arrayBuffer();
          const wb = XLSX.read(buf, { type: "array" });
          const sheet = wb.Sheets[wb.SheetNames[0]];
          const rows = XLSX.utils.sheet_to_json<string[]>(sheet, { header: 1 });
          setExcelRows(rows.slice(0, 200));
        } else if (["txt", "md", "csv"].includes(ext)) {
          const txt = await blob.text();
          setTextContent(txt);
        } else {
          setError("Định dạng file này chưa hỗ trợ xem trước, vui lòng tải về.");
        }
      } catch {
        setError("Không thể tải nội dung xem trước tài liệu.");
      } finally {
        setLoading(false);
      }
    };

    void loadPreview();
    return () => {
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [doc]);

  if (!doc) return null;

  const handleDownload = async () => {
    const res = await documentApi.downloadBlob(doc.id, false);
    const url = URL.createObjectURL(res.data);
    const a = document.createElement("a");
    a.href = url;
    a.download = doc.file_name || `${doc.title}.${doc.file_type}`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4">
      <div className="flex h-[88vh] w-full max-w-5xl flex-col rounded-xl border border-gray-700 bg-[#1f2937] shadow-2xl">
        <div className="flex items-center justify-between border-b border-gray-700 px-5 py-3.5">
          <div>
            <h3 className="text-base font-bold text-white">{doc.title}</h3>
            <p className="text-xs text-gray-400">
              {doc.file_name} • {doc.file_type.toUpperCase()}
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => void handleDownload()}
              className="flex items-center gap-1.5 rounded-md bg-blue-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-blue-500"
            >
              <Download size={14} /> Tải xuống
            </button>
            <button onClick={onClose} className="rounded-md p-1.5 text-gray-400 hover:bg-gray-800 hover:text-white">
              <X size={20} />
            </button>
          </div>
        </div>

        <div className="flex-1 overflow-auto bg-[#111827] p-4">
          {loading && (
            <div className="flex h-full items-center justify-center gap-2 text-gray-400">
              <Loader2 className="animate-spin" size={20} /> Đang tải tài liệu...
            </div>
          )}

          {error && (
            <div className="flex h-full items-center justify-center text-sm text-rose-400">{error}</div>
          )}

          {!loading && pdfUrl && (
            <iframe src={pdfUrl} title={doc.title} className="h-full w-full rounded-lg border border-gray-800" />
          )}

          {doc.file_type.toLowerCase() === "docx" && !error && (
            <div ref={docxContainerRef} className="mx-auto max-w-4xl rounded-lg bg-white text-black p-4 shadow" />
          )}

          {excelRows && (
            <div className="overflow-auto rounded-lg border border-gray-700 bg-[#1f2937]">
              <table className="min-w-full divide-y divide-gray-700 text-xs">
                <tbody>
                  {excelRows.map((row, idx) => (
                    <tr key={idx} className={idx === 0 ? "bg-gray-800 font-bold text-white" : "border-t border-gray-800"}>
                      {row.map((cell, cIdx) => (
                        <td key={cIdx} className="px-3 py-2 whitespace-nowrap text-gray-200">
                          {cell ?? ""}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {textContent !== null && (
            <pre className="whitespace-pre-wrap rounded-lg border border-gray-800 bg-[#1f2937] p-4 text-xs text-gray-200 font-mono">
              {textContent}
            </pre>
          )}
        </div>
      </div>
    </div>
  );
}