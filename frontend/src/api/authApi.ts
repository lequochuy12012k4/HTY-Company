import axiosClient from "./axiosClient";
import type {
  LoginPayload,
  RegisterPayload,
  User,
  UserOptionsResponse,
} from "../types/auth";

export const authApi = {
  register: (data: RegisterPayload) =>
    axiosClient.post<{ message: string; user: User }>("/auth/register", data),

  login: (data: LoginPayload) =>
    axiosClient.post<{ accessToken: string; user: User }>("/auth/login", data),

  refreshToken: () =>
    axiosClient.post<{ accessToken: string }>("/auth/refresh_token", {}),

  logout: () =>
    axiosClient.post<{ message: string }>("/auth/logout", {}),

  getMe: () => axiosClient.get<User>("/auth/me"),

  getUserOptions: () => axiosClient.get<UserOptionsResponse>("/users/options"),
};