import { useEffect, useState, type FormEvent } from "react";
import { FolderTree, Plus, Tag as TagIcon, Trash2 } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { documentApi } from "../api/v1documentApi";
import type { Category, CategoryTreeNode, Tag } from "../types/document";

export default function CategoriesTagsPage() {
  const { user } = useAuth();
  const canManage = user?.role === "ADMIN" || user?.role === "MANAGER";

  const [tree, setTree] = useState<CategoryTreeNode[]>([]);
  const [flatCats, setFlatCats] = useState<Category[]>([]);
  const [tags, setTags] = useState<Tag[]>([]);

  const [catName, setCatName] = useState("");
  const [parentId, setParentId] = useState("");
  const [tagName, setTagName] = useState("");

  const loadAll = async () => {
    const [treeRes, flatRes, tagRes] = await Promise.all([
      documentApi.getCategoriesTree(),
      documentApi.getCategories(),
      documentApi.getTags(),
    ]);
    setTree(treeRes.data);
    setFlatCats(flatRes.data.results);
    setTags(tagRes.data.results);
  };

  useEffect(() => {
    void loadAll();
  }, []);

  const handleAddCategory = async (e: FormEvent) => {
    e.preventDefault();
    await documentApi.createCategory({ name: catName, parent: parentId || null });
    setCatName("");
    setParentId("");
    void loadAll();
  };

  const handleAddTag = async (e: FormEvent) => {
    e.preventDefault();
    await documentApi.createTag({ name: tagName });
    setTagName("");
    void loadAll();
  };

  const renderTree = (nodes: CategoryTreeNode[], depth = 0) =>
    nodes.map((node) => (
      <div key={node.id} style={{ paddingLeft: `${depth * 18}px` }} className="py-1.5">
        <div className="flex items-center justify-between rounded-md bg-[#111827]/70 px-3 py-2 text-sm">
          <span className="font-medium text-gray-200">📁 {node.name}</span>
          {canManage && (
            <button
              onClick={async () => {
                if (!window.confirm(`Xóa danh mục "${node.name}"?`)) return;
                await documentApi.deleteCategory(node.id);
                void loadAll();
              }}
              className="text-rose-400 hover:text-rose-300"
            >
              <Trash2 size={14} />
            </button>
          )}
        </div>
        {node.children.length > 0 && renderTree(node.children, depth + 1)}
      </div>
    ));

  const inputClass =
    "w-full rounded-md border border-gray-600 bg-[#374151] px-3 py-2 text-sm text-gray-100";

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      {/* Nested Categories */}
      <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-5 space-y-4">
        <h2 className="flex items-center gap-2 text-base font-bold text-white">
          <FolderTree size={18} className="text-blue-400" /> Danh mục phân cấp
        </h2>
        {canManage && (
          <form onSubmit={handleAddCategory} className="space-y-2">
            <input
              value={catName}
              onChange={(e) => setCatName(e.target.value)}
              placeholder="Tên danh mục mới..."
              className={inputClass}
              required
            />
            <div className="flex gap-2">
              <select value={parentId} onChange={(e) => setParentId(e.target.value)} className={inputClass}>
                <option value="">-- Danh mục gốc --</option>
                {flatCats.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
              <button type="submit" className="flex items-center gap-1 rounded-md bg-blue-600 px-4 py-2 text-xs font-semibold text-white shrink-0">
                <Plus size={14} /> Thêm
              </button>
            </div>
          </form>
        )}
        <div>{tree.length === 0 ? <p className="text-xs text-gray-400">Chưa có danh mục.</p> : renderTree(tree)}</div>
      </div>

      {/* Tags */}
      <div className="rounded-xl border border-gray-800 bg-[#1f2937] p-5 space-y-4">
        <h2 className="flex items-center gap-2 text-base font-bold text-white">
          <TagIcon size={18} className="text-emerald-400" /> Thẻ phân loại (Tags)
        </h2>
        {canManage && (
          <form onSubmit={handleAddTag} className="flex gap-2">
            <input
              value={tagName}
              onChange={(e) => setTagName(e.target.value)}
              placeholder="Tên tag (VD: ISO-2026)..."
              className={inputClass}
              required
            />
            <button type="submit" className="flex items-center gap-1 rounded-md bg-emerald-600 px-4 py-2 text-xs font-semibold text-white shrink-0">
              <Plus size={14} /> Thêm
            </button>
          </form>
        )}
        <div className="flex flex-wrap gap-2">
          {tags.map((t) => (
            <div key={t.id} className="flex items-center gap-2 rounded-full border border-gray-700 bg-[#111827] px-3 py-1.5 text-xs text-gray-200">
              <span>#{t.name} ({t.document_count ?? 0})</span>
              {canManage && (
                <button
                  onClick={async () => {
                    await documentApi.deleteTag(t.id);
                    void loadAll();
                  }}
                  className="text-rose-400 hover:text-rose-300"
                >
                  ×
                </button>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}