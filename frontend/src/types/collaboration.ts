import type { SharePermission } from "./document";

export interface DocumentShare {
  id: string;
  document: string;
  shared_with_user: string | null;
  shared_with_username: string | null;
  shared_with_full_name: string | null;
  shared_with_user_email: string | null; // <-- Thêm dòng này
  shared_with_department: string;
  permission: SharePermission;
  granted_by: string;
  granted_by_username: string;
  created_at: string;
  updated_at: string;
}

export interface DocumentComment {
  id: string;
  document: string;
  user: string;
  username: string;
  full_name: string;
  parent: string | null;
  content: string;
  replies: DocumentComment[];
  created_at: string;
  updated_at: string;
}

export interface PublicShareLink {
  id: string;
  document: string;
  token: string;
  share_url: string;
  has_password: boolean;
  expires_at: string;
  max_downloads: number | null;
  download_count: number;
  is_active: boolean;
  created_by: string;
  created_by_username: string;
  created_at: string;
}

export interface PublicShareMetadata {
  document_title: string;
  description: string;
  file_name: string;
  file_type: string;
  file_size: number;
  requires_password: boolean;
  expires_at: string;
  remaining_downloads: number | null;
}