import axiosClient from "./axiosClient";
import type { PaginatedResponse } from "../types/common";
import type {
  Author,
  Category,
  CategoryTreeNode,
  DocumentItem,
  SavedSearch,
  SharePermission,
  Tag,
} from "../types/document";

export interface DocumentSearchParams {
  q?: string;
  mode?: "smart" | "phrase" | "wildcard";
  file_type?: string;
  author_id?: string;
  department?: string;
  category_id?: string;
  tag_ids?: string;
  created_from?: string;
  created_to?: string;
  sort_by?: "relevance" | "newest" | "oldest" | "largest" | "smallest";
  page?: number;
  page_size?: number;
}

export const documentApi = {
  list: (page = 1, page_size = 10) =>
    axiosClient.get<PaginatedResponse<DocumentItem>>("/documents", { params: { page, page_size } }),

  search: (params: DocumentSearchParams) =>
    axiosClient.get<PaginatedResponse<DocumentItem>>("/documents/search", { params }),

<<<<<<< HEAD
  create: (formData: FormData, idempotencyKey?: string) =>
  axiosClient.post<DocumentItem>("/documents", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
      ...(idempotencyKey ? { "Idempotency-Key": idempotencyKey } : {}),
    },
  }),
=======
  create: (formData: FormData) =>
    axiosClient.post<DocumentItem>("/documents", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9

  update: (id: string, formData: FormData) =>
    axiosClient.patch<DocumentItem>(`/documents/${id}`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),

  remove: (id: string) => axiosClient.delete(`/documents/${id}`),

  toggleFavorite: (id: string) =>
    axiosClient.post<{ is_favorited: boolean; message: string }>(`/documents/${id}/favorite`),

  downloadBlob: (id: string, inline = false) =>
    axiosClient.get<Blob>(`/documents/${id}/download`, {
      params: { inline },
      responseType: "blob",
    }),

  // Bulk Operations & Export
  bulkDelete: (document_ids: string[]) =>
    axiosClient.post<{ message: string; count: number }>("/documents/bulk/delete", { document_ids }),

  bulkMove: (document_ids: string[], category_id: string | null) =>
    axiosClient.post<{ message: string; count: number }>("/documents/bulk/move", {
      document_ids,
      category_id,
    }),

  bulkTag: (document_ids: string[], tag_ids: string[], mode: "add" | "replace" = "add") =>
    axiosClient.post<{ message: string; count: number }>("/documents/bulk/tag", {
      document_ids,
      tag_ids,
      mode,
    }),

  bulkShare: (
  document_ids: string[],
  payload: {
    shared_with_user?: string;
    shared_with_email?: string;
    shared_with_department?: string;
    permission: SharePermission;
  }
) => axiosClient.post("/documents/bulk/share", { document_ids, ...payload }),
  bulkDownloadZip: (document_ids: string[]) =>
    axiosClient.post<Blob>("/documents/bulk/download", { document_ids }, { responseType: "blob" }),

  exportMetadata: (format: "xlsx" | "csv" = "xlsx", ids?: string[]) =>
    axiosClient.get<Blob>("/documents/export", {
      params: { format, ids: ids?.length ? ids.join(",") : undefined },
      responseType: "blob",
    }),

  // Metadata & Search History
  getAuthors: (page = 1, page_size = 100) =>
    axiosClient.get<PaginatedResponse<Author>>("/authors", {
      params: { page, page_size },
    }),
  getCategoriesTree: () => axiosClient.get<CategoryTreeNode[]>("/categories/tree"),
  getCategories: () => axiosClient.get<PaginatedResponse<Category>>("/categories", { params: { page_size: 100 } }),
  getTags: () => axiosClient.get<PaginatedResponse<Tag>>("/tags", { params: { page_size: 100 } }),
  getSearchHistory: () => axiosClient.get<{ history: string[] }>("/search/history"),
  clearSearchHistory: () => axiosClient.delete("/search/history"),
  getSavedSearches: () => axiosClient.get<PaginatedResponse<SavedSearch>>("/saved-searches"),
  createSavedSearch: (data: { name: string; query: string; filters: Record<string, string> }) =>
    axiosClient.post<SavedSearch>("/saved-searches", data),
  deleteSavedSearch: (id: string) => axiosClient.delete(`/saved-searches/${id}`),
  getById: (id: string) => axiosClient.get<DocumentItem>(`/documents/${id}`),
  getFavorites: (page = 1, page_size = 10) =>
    axiosClient.get<PaginatedResponse<DocumentItem>>("/favorites", { params: { page, page_size } }),

  createCategory: (data: { name: string; parent?: string | null; description?: string }) =>
    axiosClient.post<Category>("/categories", data),
  deleteCategory: (id: string) => axiosClient.delete(`/categories/${id}`),

  createTag: (data: { name: string }) => axiosClient.post<Tag>("/tags", data),
  deleteTag: (id: string) => axiosClient.delete(`/tags/${id}`),

  searchAuthors: (q: string, department?: string, page = 1, page_size = 10) =>
    axiosClient.get<PaginatedResponse<Author>>("/authors/search", {
      params: { q, department: department || undefined, page, page_size },
    }),
  createAuthor: (data: { name: string; email?: string; department?: string; bio?: string }) =>
    axiosClient.post<Author>("/authors", data),
  deleteAuthor: (id: string) => axiosClient.delete(`/authors/${id}`),
};