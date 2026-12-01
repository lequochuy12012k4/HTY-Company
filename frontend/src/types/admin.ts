export interface AnalyticsSummary {
  total_documents: number;
  total_storage_bytes: number;
  total_users: number;
  active_users: number;
  online_users: number;
  total_downloads: number;
}

export interface UploadTimelineItem {
  date: string;
  count: number;
  total_size: number;
}

export interface FileTypeStatItem {
  file_type: string;
  count: number;
  total_size: number;
}

export interface TopUserItem {
  uploaded_by__id: string;
  uploaded_by__username: string;
  uploaded_by__full_name: string;
  uploaded_by__department: string;
  upload_count: number;
  total_size: number;
}

export interface TopDepartmentItem {
  uploaded_by__department: string;
  upload_count: number;
  total_size: number;
}

export interface AuditSummaryItem {
  action: string;
  count: number;
}

export interface DashboardAnalyticsResponse {
  summary: AnalyticsSummary;
  uploads_over_time: UploadTimelineItem[];
  by_file_type: FileTypeStatItem[];
  top_users: TopUserItem[];
  top_departments: TopDepartmentItem[];
  audit_summary: AuditSummaryItem[];
}

export interface AuditLogItem {
  id: string;
  actor: string | null;
  actor_username: string;
  action: string;
  action_display: string;
  resource_type: string;
  resource_id: string;
  details: Record<string, unknown>;
  ip_address: string | null;
  user_agent: string;
  created_at: string;
}