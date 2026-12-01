export interface NotificationItem {
  id: string;
  type: "DOCUMENT_NEW" | "DOCUMENT_SHARED" | "COMMENT_ADDED" | "COMMENT_REPLY" | "SYSTEM";
  title: string;
  message: string;
  document: string | null;
  document_title: string | null;
  actor: string | null;
  actor_username: string | null;
  actor_full_name: string | null;
  is_read: boolean;
  created_at: string;
}

export interface NotificationPreference {
  in_app_new_document: boolean;
  in_app_shared: boolean;
  in_app_comment: boolean;
  email_shared: boolean;
  email_comment: boolean;
}