import axiosClient from "./axiosClient";
import type { PaginatedResponse } from "../types/common";
import type { User, UserRole } from "../types/auth";

export interface UserQueryParams {
  search?: string;
  role?: UserRole | "";
  department?: string;
  division?: string;
  page?: number;
  page_size?: number;
}

export interface UserPayload {
  username: string;
  full_name: string;
  email: string;
  department: string;
  division: string;
  role?: UserRole;
  password?: string;
  is_active?: boolean;
}

export const userApi = {
  list: (params: UserQueryParams) =>
    axiosClient.get<PaginatedResponse<User>>("/users", { params }),

  create: (data: UserPayload) => axiosClient.post<User>("/users", data),

  update: (id: string, data: Partial<UserPayload>) =>
    axiosClient.patch<User>(`/users/${id}`, data),

  remove: (id: string) => axiosClient.delete(`/users/${id}`),

  updateMe: (data: Partial<UserPayload>) =>
    axiosClient.patch<User>("/users/me", data),
};