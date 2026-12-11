import {
  AuditLog,
  BudgetLine,
  Campaign,
  DailyLog,
  FarmerOutreach,
  InventoryItem,
  NotificationItem,
  Partner,
  ProgramTargets,
  Role,
  School,
  SoilSample,
  Student,
} from '../types';

export const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/+$/, '');

export interface BackendUser {
  id: string;
  userId: string;
  name: string;
  email: string;
  role: Role;
  schoolId?: string | null;
  partnerId?: string | null;
  studentId?: string | null;
  title?: string | null;
  avatar?: string | null;
}

export interface BackendBootstrapPayload {
  schools: School[];
  partners: Partner[];
  students: Student[];
  dailyLogs: DailyLog[];
  soilSamples: SoilSample[];
  outreach: FarmerOutreach[];
  campaigns: Campaign[];
  budget: BudgetLine[];
  inventory: InventoryItem[];
  auditLogs: AuditLog[];
  notifications: NotificationItem[];
  targets: ProgramTargets;
}

const TOKEN_STORAGE_KEY = 'ark_auth_token';

export function getAuthToken(): string | null {
  try {
    return localStorage.getItem(TOKEN_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function setAuthToken(token: string | null): void {
  try {
    if (token) {
      localStorage.setItem(TOKEN_STORAGE_KEY, token);
    } else {
      localStorage.removeItem(TOKEN_STORAGE_KEY);
    }
  } catch {
    // Ignore storage errors
  }
}

async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getAuthToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body?.detail) detail = body.detail;
    } catch {
      // ignore json parse error
    }
    throw new Error(detail);
  }

  return (await res.json()) as T;
}

export const apiClient = {
  checkHealth: () =>
    apiRequest<{ status: string; database: string; usersSeeded: number; schoolsCount: number }>('/api/health'),

  getTestUsers: () => apiRequest<BackendUser[]>('/api/auth/test-users'),

  login: (payload: {
    identifier: string;
    password: string;
    role?: Role;
    schoolId?: string;
    studentId?: string;
    partnerId?: string;
  }) =>
    apiRequest<{ access_token: string; token_type: string; user: BackendUser }>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  bootstrap: () => apiRequest<BackendBootstrapPayload>('/api/bootstrap'),

  resetDatabase: () => apiRequest<{ success: boolean }>('/api/reset', { method: 'POST' }),

  saveSchool: (school: School) =>
    apiRequest<School>('/api/schools', { method: 'POST', body: JSON.stringify(school) }),

  savePartner: (partner: Partner) =>
    apiRequest<Partner>('/api/partners', { method: 'POST', body: JSON.stringify(partner) }),

  saveStudent: (student: Student) =>
    apiRequest<Student>('/api/students', { method: 'POST', body: JSON.stringify(student) }),

  issueCertificate: (studentId: string) =>
    apiRequest<{ success: boolean; message: string; student?: Student }>(`/api/students/${studentId}/certificate`, {
      method: 'POST',
    }),

  bulkIssueCertificates: (schoolId: string, actorName: string) =>
    apiRequest<{ count: number; message: string }>('/api/students/bulk-certificates', {
      method: 'POST',
      body: JSON.stringify({ schoolId, actorName }),
    }),

  saveDailyLog: (log: DailyLog) =>
    apiRequest<DailyLog>('/api/daily-logs', { method: 'POST', body: JSON.stringify(log) }),

  saveAttendance: (schoolId: string, dayNumber: number, attendanceMap: Record<string, 'present' | 'absent' | 'late'>) =>
    apiRequest('/api/daily-logs/attendance', {
      method: 'POST',
      body: JSON.stringify({ schoolId, dayNumber, attendanceMap }),
    }),

  saveSoilSample: (sample: SoilSample) =>
    apiRequest<SoilSample>('/api/soil-samples', { method: 'POST', body: JSON.stringify(sample) }),

  saveOutreach: (item: FarmerOutreach) =>
    apiRequest<FarmerOutreach>('/api/outreach', { method: 'POST', body: JSON.stringify(item) }),

  saveCampaign: (item: Campaign) =>
    apiRequest<Campaign>('/api/campaigns', { method: 'POST', body: JSON.stringify(item) }),

  saveBudgetLine: (line: BudgetLine) =>
    apiRequest<BudgetLine>('/api/budget', { method: 'POST', body: JSON.stringify(line) }),

  saveInventory: (item: InventoryItem) =>
    apiRequest<InventoryItem>('/api/inventory', { method: 'POST', body: JSON.stringify(item) }),

  saveTargets: (targets: ProgramTargets) =>
    apiRequest<ProgramTargets>('/api/targets', { method: 'PUT', body: JSON.stringify(targets) }),

  addAuditLog: (log: AuditLog) =>
    apiRequest<AuditLog>('/api/audit-logs', { method: 'POST', body: JSON.stringify(log) }),

  markNotificationRead: (id: string) =>
    apiRequest(`/api/notifications/${id}/read`, { method: 'POST' }),
};
