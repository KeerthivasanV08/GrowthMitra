/**
 * Central API client for the GrowthMitra Python FastAPI backend.
 *
 * When VITE_API_BASE_URL is configured (DATA_MODE === 'live'), all requests
 * target the live backend REST API (/api/v1) and errors propagate cleanly —
 * demo fixtures are NEVER silently substituted when a live request fails.
 */

export type DataMode = 'demo' | 'live';

const envBase = (import.meta as { env?: Record<string, string | undefined> }).env?.VITE_API_BASE_URL;
export const API_BASE_URL: string | null = envBase && envBase.trim().length > 0 ? envBase.trim().replace(/\/$/, '') : null;
export const DATA_MODE: DataMode = API_BASE_URL ? 'live' : 'demo';

const TOKEN_KEY = 'gm_access_token';

export const authTokenStorage = {
  get: (): string | null => (typeof window !== 'undefined' ? window.localStorage.getItem(TOKEN_KEY) : null),
  set: (token: string) => {
    if (typeof window !== 'undefined') window.localStorage.setItem(TOKEN_KEY, token);
  },
  clear: () => {
    if (typeof window !== 'undefined') window.localStorage.removeItem(TOKEN_KEY);
  },
};

export interface ApiEnvelope<T> {
  success: boolean;
  message: string;
  data: T;
  meta?: Record<string, unknown>;
  error?: {
    code?: string;
    details?: Record<string, unknown>;
  };
}

export class ApiError extends Error {
  status: number;
  code: string;
  details?: Record<string, unknown>;

  constructor(message: string, status = 0, code = 'API_ERROR', details?: Record<string, unknown>) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

export async function apiFetch<T>(path: string, init?: RequestInit, timeoutMs = 12000): Promise<T> {
  if (!API_BASE_URL) {
    throw new ApiError('Backend API is not configured (VITE_API_BASE_URL is not set).', 0, 'NO_API_BASE_URL');
  }

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  const token = authTokenStorage.get();

  try {
    const res = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      signal: controller.signal,
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...(init?.headers ?? {}),
      },
    });

    let parsed: ApiEnvelope<T> | null = null;
    const text = await res.text();
    if (text) {
      try {
        parsed = JSON.parse(text) as ApiEnvelope<T>;
      } catch {
        parsed = null;
      }
    }

    if (!res.ok || (parsed && parsed.success === false)) {
      const msg = parsed?.message || `Request failed with status ${res.status}`;
      const code = parsed?.error?.code || (res.status === 401 ? 'UNAUTHORIZED' : 'HTTP_ERROR');
      throw new ApiError(msg, res.status, code, parsed?.error?.details);
    }

    if (parsed && 'data' in parsed) {
      return parsed.data;
    }
    return parsed as unknown as T;
  } catch (err) {
    if (err instanceof ApiError) throw err;
    if (err instanceof DOMException && err.name === 'AbortError') {
      throw new ApiError('Request timed out while waiting for backend.', 408, 'TIMEOUT');
    }
    throw new ApiError(
      err instanceof Error ? err.message : 'Network error connecting to GrowthMitra backend.',
      0,
      'NETWORK_ERROR'
    );
  } finally {
    clearTimeout(timer);
  }
}

/** Simulated latency so demo mode behaves realistically in loading states. */
export const demoDelay = (ms = 250): Promise<void> => new Promise((r) => setTimeout(r, ms));
