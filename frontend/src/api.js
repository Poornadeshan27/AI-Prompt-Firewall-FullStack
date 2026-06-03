/**
 * Prompt Firewall — Backend API Client
 * ======================================
 * In development, Vite proxies /api → http://localhost:8000
 * so no CORS issues locally.
 *
 * In production, set VITE_API_URL in your .env:
 *   VITE_API_URL=https://your-api.onrender.com
 */

const API_BASE = import.meta.env.VITE_API_URL ?? "";

export async function scanPrompt(prompt) {
  const res = await fetch(`${API_BASE}/api/v1/scan`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? `HTTP ${res.status}`);
  }
  return res.json();
}

export async function getScans(limit = 50) {
  const res = await fetch(`${API_BASE}/api/v1/scans?limit=${limit}`);
  return res.json();
}

export async function getStats() {
  const res = await fetch(`${API_BASE}/api/v1/stats`);
  return res.json();
}
