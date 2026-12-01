import axiosClient from "./axiosClient";
import type {
    LoginPayload,
    LoginResponse,
    RegisterPayload,
    User,
    UserOptionsResponse,
} from "../types/auth";

export const authApi = {
    register: (data: RegisterPayload) =>
        axiosClient.post<{ message: string; user: User }>("/auth/register", data),

    login: (data: LoginPayload) =>
        axiosClient.post<LoginResponse>("/auth/login", data),

    logout: (refreshToken: string) =>
        axiosClient.post<{ message: string }>("/auth/logout", { refreshToken }),

    getMe: () => axiosClient.get<User>("/auth/me"),

    getUserOptions: () => axiosClient.get<UserOptionsResponse>("/users/options"),
};