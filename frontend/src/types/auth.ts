export type UserRole = "STAFF" | "MANAGER" | "ADMIN";

export interface User {
  id: string; // UUID
  username: string;
  fullName: string;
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
  turnstileToken?: string;
}

export interface LoginPayload {
  username: string;
  password: string;
  turnstileToken?: string;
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

export interface DivisionItem {
  id: string;
  department: string;
  department_name: string;
  name: string;
  created_at: string;
}

export interface DepartmentItem {
  id: string;
  name: string;
  description: string;
  divisions: DivisionItem[];
  created_at: string;
}