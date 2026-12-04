import { BrowserRouter, Routes, Route, Navigate } from "react-router";
import { AuthProvider, useAuth } from "./context/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import MainLayout from "./components/layout/MainLayout";
import LandingPage from "./pages/LandingPage";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import PublicSharePage from "./pages/PublicSharePage";
import DocumentsPage from "./pages/DocumentsPage";
import DocumentDetailPage from "./pages/DocumentDetailPage";
import FavoritesPage from "./pages/FavoritesPage";
import CategoriesTagsPage from "./pages/CategoriesTagsPage";
import AuthorsPage from "./pages/AuthorsPage";
import UsersPage from "./pages/UsersPage";
import ProfilePage from "./pages/ProfilePage";
import AdminAnalyticsPage from "./pages/AdminAnalyticsPage";
import AuditLogsPage from "./pages/AuditLogsPage";
import { ThemeProvider } from "./context/ThemeContext";

function HomeRoute() {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-[#111827] flex items-center justify-center text-sm text-gray-300">
        Đang tải...
      </div>
    );
  }

  if (!user) {
    return <LandingPage />;
  }

  return (
    <MainLayout>
      <DocumentsPage />
    </MainLayout>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/share/:token" element={<PublicSharePage />} />

            <Route path="/" element={<HomeRoute />} />
            <Route path="/documents/:id" element={<ProtectedRoute><MainLayout><DocumentDetailPage /></MainLayout></ProtectedRoute>} />
            <Route path="/favorites" element={<ProtectedRoute><MainLayout><FavoritesPage /></MainLayout></ProtectedRoute>} />
            <Route path="/categories" element={<ProtectedRoute><MainLayout><CategoriesTagsPage /></MainLayout></ProtectedRoute>} />
            <Route path="/authors" element={<ProtectedRoute><MainLayout><AuthorsPage /></MainLayout></ProtectedRoute>} />
            <Route path="/profile" element={<ProtectedRoute><MainLayout><ProfilePage /></MainLayout></ProtectedRoute>} />

            <Route
              path="/users"
              element={
                <ProtectedRoute allowedRoles={["ADMIN", "MANAGER"]}>
                  <MainLayout><UsersPage /></MainLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/analytics"
              element={
                <ProtectedRoute allowedRoles={["ADMIN"]}>
                  <MainLayout><AdminAnalyticsPage /></MainLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/audit-logs"
              element={
                <ProtectedRoute allowedRoles={["ADMIN"]}>
                  <MainLayout><AuditLogsPage /></MainLayout>
                </ProtectedRoute>
              }
            />

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}