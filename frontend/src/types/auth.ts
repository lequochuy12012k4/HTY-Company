export type UserRole = "STAFF" | "MANAGER" | "ADMIN";

export interface User {
  id: string; // UUID
  username: string;
  full_name: string;
  email: string;
  department: string;
  division: string;
  role: UserRole;
  role_display: string;
  is_active: boolean;
  date_joined: string;
}

export interface RegisterPayload {
  username: string;
  fullName: string;
  email: string;
  department: string;
  division: string;
  password: string;
}

export interface LoginPayload {
  username: string;
  password: string;
}

export interface AuthTokensResponse {
  accessToken: string;
  refreshToken: string;
}

export interface LoginResponse extends AuthTokensResponse {
  user: User;
}

export interface RoleOption {
  value: UserRole;
  label: string;
}

export interface UserOptionsResponse {
  departments: string[];
  divisions: string[];
  department_divisions: Record<string, string[]>;
  roles: RoleOption[];
}