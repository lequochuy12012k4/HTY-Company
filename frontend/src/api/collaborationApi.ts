import axiosClient from "./axiosClient";
import type { PaginatedResponse } from "../types/common";
import type { SharePermission } from "../types/document";
import type {
  DocumentComment,
  DocumentShare,
  PublicShareLink,
  PublicShareMetadata,
} from "../types/collaboration";

export const collaborationApi = {
  // Chia sẻ nội bộ
  getShares: (docId: string) =>
    axiosClient.get<DocumentShare[]>(`/documents/${docId}/shares`),
  createShare: (
  docId: string,
  data: {
    shared_with_user?: string;
    shared_with_email?: string;
    shared_with_department?: string;
    permission: SharePermission;
  }
) => axiosClient.post<DocumentShare>(`/documents/${docId}/shares`, data),
  updateShare: (docId: string, shareId: string, permission: SharePermission) =>
    axiosClient.patch<DocumentShare>(`/documents/${docId}/shares/${shareId}`, { permission }),
  deleteShare: (docId: string, shareId: string) =>
    axiosClient.delete(`/documents/${docId}/shares/${shareId}`),

  // Bình luận
  getComments: (docId: string, page = 1) =>
    axiosClient.get<PaginatedResponse<DocumentComment>>(`/documents/${docId}/comments`, {
      params: { page, page_size: 20 },
    }),
<<<<<<< HEAD
  createComment: (docId: string, content: string, parent: string | null = null, idempotencyKey?: string) =>
  axiosClient.post<DocumentComment>(
    `/documents/${docId}/comments`,
    { content, parent },
    { headers: idempotencyKey ? { "Idempotency-Key": idempotencyKey } : {} }
  ),
=======
  createComment: (docId: string, content: string, parent: string | null = null) =>
    axiosClient.post<DocumentComment>(`/documents/${docId}/comments`, { content, parent }),
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
  deleteComment: (docId: string, commentId: string) =>
    axiosClient.delete(`/documents/${docId}/comments/${commentId}`),

  // Link công khai
  getPublicLinks: (docId: string) =>
    axiosClient.get<PublicShareLink[]>(`/documents/${docId}/public-links`),
  createPublicLink: (
<<<<<<< HEAD
  docId: string,
  data: { expires_at: string; password?: string; max_downloads?: number | null },
  idempotencyKey?: string
) =>
  axiosClient.post<PublicShareLink>(
    `/documents/${docId}/public-links`,
    data,
    { headers: idempotencyKey ? { "Idempotency-Key": idempotencyKey } : {} }
  ),
=======
    docId: string,
    data: { expires_at: string; password?: string; max_downloads?: number | null }
  ) => axiosClient.post<PublicShareLink>(`/documents/${docId}/public-links`, data),
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
  togglePublicLink: (docId: string, linkId: string, is_active: boolean) =>
    axiosClient.patch<PublicShareLink>(`/documents/${docId}/public-links/${linkId}`, { is_active }),
  deletePublicLink: (docId: string, linkId: string) =>
    axiosClient.delete(`/documents/${docId}/public-links/${linkId}`),

  // Endpoint cho người ngoài (AllowAny)
  getPublicMetadata: (token: string) =>
    axiosClient.get<PublicShareMetadata>(`/public/share/${token}`),
  downloadPublic: (token: string, password = "") =>
    axiosClient.post<Blob>(`/public/share/${token}`, { password }, { responseType: "blob" }),
};