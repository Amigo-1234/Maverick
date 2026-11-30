import { login, sessionCookie } from "@/lib/server/admin";
import { clientIp } from "@/lib/server/security";

/** Was the visitor on https? Behind a host's proxy (Render etc.) the app itself sees plain http. */
const isHttps = (request: Request) =>
  (request.headers.get("x-forwarded-proto")?.split(",")[0].trim() ?? new URL(request.url).protocol.replace(":", "")) === "https";

export async function POST(request: Request) {
  const form = await request.formData().catch(() => null);
  const email = String(form?.get("email") ?? "");
  const password = String(form?.get("password") ?? "");
  const result = await login(email, password, await clientIp(request));
  // Redirects are relative so the browser stays on the address the visitor used.
  // (request.url is the server's internal address on hosts like Render, e.g. localhost:10000.)
  if (!result.ok) {
    const q = new URLSearchParams({ error: result.error });
    if (email) q.set("email", email);
    return new Response(null, { status: 303, headers: { Location: `/admin/login?${q}` } });
  }
  const headers = new Headers({ Location: "/admin" });
  headers.append("Set-Cookie", sessionCookie(result.token, isHttps(request)));
  return new Response(null, { status: 303, headers });
}
