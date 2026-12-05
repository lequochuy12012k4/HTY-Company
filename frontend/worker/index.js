export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // Chuyển tiếp mọi request /api/v1v1/* sang Backend trên Render
    if (url.pathname === "/api/v1v1" || url.pathname.startsWith("/api/v1v1/")) {
      const targetUrl = new URL(url.pathname + url.search, env.BACKEND_ORIGIN);

      const headers = new Headers(request.headers);
      headers.delete("host");
      headers.set("X-Forwarded-Host", url.host);
      headers.set("X-Forwarded-Proto", "https");

      const clientIp = request.headers.get("CF-Connecting-IP");
      if (clientIp) {
        headers.set("X-Forwarded-For", clientIp);
      }

      return fetch(targetUrl.toString(), {
        method: request.method,
        headers,
        body:
          request.method === "GET" || request.method === "HEAD"
            ? undefined
            : request.body,
        redirect: "manual",
      });
    }

    // Các request khác trả về giao diện React SPA
    return env.ASSETS.fetch(request);
  },
};