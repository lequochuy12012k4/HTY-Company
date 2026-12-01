import axiosClient from "./axiosClient";
import type { PaginatedResponse } from "../types/common";
import type { NotificationItem, NotificationPreference } from "../types/notification";

export const notificationApi = {
  list: (page = 1, unread_only = false) =>
    axiosClient.get<PaginatedResponse<NotificationItem>>("/notifications", {
      params: { page, page_size: 10, unread_only },
    }),

  getUnreadCount: () =>
    axiosClient.get<{ unread_count: number }>("/notifications/unread-count"),

  markRead: (id: string) => axiosClient.post(`/notifications/${id}/read`),

  markAllRead: () => axiosClient.post("/notifications/read-all"),

  getPreferences: () =>
    axiosClient.get<NotificationPreference>("/notifications/preferences"),

  updatePreferences: (data: Partial<NotificationPreference>) =>
    axiosClient.patch<NotificationPreference>("/notifications/preferences", data),
};