export type DocumentVisibility = "PUBLIC" | "DEPARTMENT" | "PRIVATE";
export type SharePermission = "VIEWER" | "EDITOR";
export type EffectivePermission = "OWNER" | "EDITOR" | "VIEWER";

export interface Author {
  id: string;
  name: string;
  email: string | null;
  department: string;
  bio: string;
  document_count: number;
  created_at: string;
}

export interface Category {
  id: string;
  name: string;
  slug: string;
  parent: string | null;
  parent_name?: string;
  description: string;
  document_count?: number;
}

export interface CategoryTreeNode {
  id: string;
  name: string;
  slug: string;
  description: string;
  parent: string | null;
  children: CategoryTreeNode[];
}

export interface Tag {
  id: string;
  name: string;
  slug: string;
  document_count?: number;
}

export interface DocumentHighlight {
  title?: string[];
  author_name?: string[];
  category_name?: string[];
  tags?: string[];
  description?: string[];
  content?: string[];
}

export interface DocumentItem {
  id: string;
  title: string;
  description: string;
  file_name: string;
  download_url: string;
  file_type: string;
  file_size: number;
  visibility: DocumentVisibility;
  visibility_display: string;
  my_permission: EffectivePermission;
  author: string | null;
  author_detail: Author | null;
  category: string | null;
  category_detail: { id: string; name: string; slug: string } | null;
  tags_detail: { id: string; name: string; slug: string }[];
  uploaded_by: string;
  uploaded_by_username: string;
  uploaded_by_department: string;
  is_favorited: boolean;
  created_at: string;
  updated_at: string;
  highlight?: DocumentHighlight;
<<<<<<< HEAD
  version: number;
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
}

export interface SavedSearch {
  id: string;
  name: string;
  query: string;
  filters: Record<string, string>;
  created_at: string;
}