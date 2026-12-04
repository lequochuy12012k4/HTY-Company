import axiosClient from "./axiosClient";
import type { PaginatedResponse } from "../types/common";
import type { AuditLogItem, DashboardAnalyticsResponse } from "../types/admin";

export interface AuditQueryParams {
  action?: string;
  resource_type?: string;
  username?: string;
  ip_address?: string;
  created_from?: string;
  created_to?: string;
  page?: number;
  page_size?: number;
}

export const adminApi = {
  getAnalytics: (days = 30) =>
    axiosClient.get<DashboardAnalyticsResponse>("/admin/analytics", { params: { days } }),

  getAuditLogs: (params: AuditQueryParams) =>
    axiosClient.get<PaginatedResponse<AuditLogItem>>("/audit-logs", { params }),
};