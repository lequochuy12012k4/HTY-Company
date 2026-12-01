import axiosClient from "./axiosClient";
import type { PaginatedResponse } from "../types/common";
import type { DepartmentItem, DivisionItem, User, UserRole } from "../types/auth";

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
  getDepartments: () =>
    axiosClient.get<PaginatedResponse<DepartmentItem>>("/departments", { params: { page_size: 100 } }),
  createDepartment: (data: { name: string; description?: string }) =>
    axiosClient.post<DepartmentItem>("/departments", data),
  deleteDepartment: (id: string) => axiosClient.delete(`/departments/${id}`),
  createDivision: (data: { department: string; name: string }) =>
    axiosClient.post<DivisionItem>("/divisions", data),
  deleteDivision: (id: string) => axiosClient.delete(`/divisions/${id}`),
};