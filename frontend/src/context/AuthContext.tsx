import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { authApi } from "../api/v1authApi";
import { tokenStore } from "../api/v1tokenStore";
import type { User } from "../types/auth";

interface AuthContextValue {
  user: User | null;
  setUser: (user: User | null) => void;
  loading: boolean;
  login: (username: string, password: string, turnstileToken?: string) => Promise<User>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

// Gộp chung 1 request refresh khi F5 để tránh React StrictMode gọi 2 lần làm hỏng Refresh Token Rotation
let initialRefreshPromise: Promise<string> | null = null;

function getOrRefreshAccessToken(): Promise<string> {
  const existing = tokenStore.get();
  if (existing) {
    return Promise.resolve(existing);
  }
  if (!initialRefreshPromise) {
    initialRefreshPromise = authApi
      .refreshToken()
      .then((res) => {
        tokenStore.set(res.data.accessToken);
        return res.data.accessToken;
      })
      .finally(() => {
        initialRefreshPromise = null;
      });
  }
  return initialRefreshPromise;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    let cancelled = false;

    const initAuth = async () => {
      const hasSession = localStorage.getItem("hasSession");
      if (!hasSession) {
        if (!cancelled) setLoading(false);
        return;
      }

      try {
        await getOrRefreshAccessToken();
        const meRes = await authApi.getMe();
        if (!cancelled) {
          setUser(meRes.data);
        }
      } catch {
        tokenStore.clear();
        localStorage.removeItem("hasSession");
        if (!cancelled) {
          setUser(null);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    void initAuth();
    return () => {
      cancelled = true;
    };
  }, []);

  const login = async (username: string, password: string, turnstileToken?: string): Promise<User> => {
    const res = await authApi.login({ username, password, turnstileToken });
    const { accessToken, user: userData } = res.data;

    tokenStore.set(accessToken);
    localStorage.setItem("hasSession", "1");

    // Dọn dẹp các key cũ (nếu trước đây từng lưu ở localStorage)
    localStorage.removeItem("accessToken");
    localStorage.removeItem("refreshToken");
    localStorage.removeItem("user");

    setUser(userData);
    return userData;
  };

  const logout = async (): Promise<void> => {
    try {
      await authApi.logout();
    } catch {
      // Vẫn dọn dẹp phiên ở client nếu token đã hết hạn
    } finally {
      initialRefreshPromise = null;
      tokenStore.clear();
      localStorage.removeItem("hasSession");
      localStorage.removeItem("accessToken");
      localStorage.removeItem("refreshToken");
      localStorage.removeItem("user");
      setUser(null);
    }
  };

  return (
    <AuthContext.Provider value={{ user, setUser, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth phải được sử dụng bên trong AuthProvider");
  }
  return ctx;
}