import type {
  Analysis,
  AuthResponse,
  Catalog,
  Dashboard,
  Mark,
  MarkIn,
  Student,
  StudentSummary,
  StudyPlan,
  Summary,
} from "../types";

const TOKEN_KEY = "academic_token";

export const getToken = (): string | null => localStorage.getItem(TOKEN_KEY);
export const setToken = (token: string): void => localStorage.setItem(TOKEN_KEY, token);
export const clearToken = (): void => localStorage.removeItem(TOKEN_KEY);

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getToken();
  const res = await fetch(path, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...init.headers,
    },
  });
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body: unknown = await res.json();
      if (body && typeof body === "object" && "detail" in body) {
        const d = (body as { detail: unknown }).detail;
        detail = typeof d === "string" ? d : JSON.stringify(d);
      }
    } catch {
      /* keep default message */
    }
    if (res.status === 401) clearToken();
    throw new ApiError(res.status, detail);
  }
  return (await res.json()) as T;
}

const post = <T>(path: string, body: unknown): Promise<T> =>
  request<T>(path, { method: "POST", body: JSON.stringify(body) });

export const api = {
  signup: (email: string, password: string) =>
    post<AuthResponse>("/api/auth/signup", { email, password }),
  login: (email: string, password: string) =>
    post<AuthResponse>("/api/auth/login", { email, password }),
  me: () => request<{ email: string; is_admin: boolean }>("/api/auth/me"),
  catalog: () => request<Catalog>("/api/catalog"),
  students: () => request<StudentSummary[]>("/api/students"),
  student: (sid: number) => request<Student>(`/api/student/${sid}`),
  createStudent: (body: {
    name: string;
    university: string;
    branch: string;
    semester: number;
    target_pct: number;
    subjects: { name: string; topics: string[] }[];
  }) => post<Student>("/api/student", body),
  dashboard: (sid: number) => request<Dashboard>(`/api/student/${sid}/dashboard`),
  summary: (sid: number) => request<Summary>(`/api/student/${sid}/summary`),
  analysis: (sid: number) => request<Analysis>(`/api/student/${sid}/analysis`),
  plan: (sid: number, hours = 14) =>
    request<StudyPlan>(`/api/student/${sid}/plan?hours=${hours}`),
  marks: (sid: number) => request<Mark[]>(`/api/student/${sid}/marks`),
  addMark: (body: MarkIn) => post<{ ok: boolean }>("/api/marks", body),
};
