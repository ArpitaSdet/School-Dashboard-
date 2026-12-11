import React, { createContext, useContext, useState, useEffect } from 'react';
import { Role, UserProfile, School } from '../types';
import { storageService } from '../services/storageService';
import { apiClient, setAuthToken } from '../services/apiClient';
import { getInitialsAvatar } from '../utils/avatarUtils';

interface LoginOptions {
  schoolId?: string;
  partnerId?: string;
  studentId?: string;
  email?: string;
  name?: string;
  userId?: string;
  title?: string;
}

interface AuthContextType {
  isAuthenticated: boolean;
  currentRole: Role;
  currentUser: UserProfile;
  activeSchoolId: string;
  activePartnerId: string;
  activeStudentId: string;
  language: 'en' | 'hi';
  toggleLanguage: () => void;
  login: (role: Role, options?: LoginOptions) => void;
  loginWithCredentials: (
    identifier: string,
    password: string,
    role: Role,
    options?: LoginOptions
  ) => Promise<void>;
  logout: () => void;
  switchRole: (role: Role, schoolId?: string, studentId?: string, partnerId?: string) => void;
  setActiveSchoolId: (id: string) => void;
  schools: School[];
  refreshData: () => void;
}

const DEFAULT_USERS: Record<Role, UserProfile> = {
  arkashine: {
    id: 'USR-ARK-01',
    userId: 'ARK-001',
    name: 'Dr. Sudha R. Karbari',
    email: 'sudha@arkashine.com',
    role: 'arkashine',
    title: 'Co-Founder & CEO',
    avatar: getInitialsAvatar('Dr. Sudha R. Karbari')
  },
  partner: {
    id: 'USR-PTR-01',
    userId: 'PTR-001',
    name: 'Dr. Sunita Deshmukh',
    email: 'partner@jkyog.org',
    role: 'partner',
    partnerId: 'PARTNER-01',
    title: 'State Lead, JKYOG Enabling Partner',
    avatar: getInitialsAvatar('Dr. Sunita Deshmukh')
  },
  principal: {
    id: 'USR-PRN-01',
    userId: 'PRN-001',
    name: 'Fr. Thomas Matthew',
    email: 'principal@stxaviersbaramati.edu.in',
    role: 'principal',
    schoolId: 'SCH-01',
    title: "Principal, St. Xavier's Model School",
    avatar: getInitialsAvatar('Fr. Thomas Matthew')
  },
  faculty: {
    id: 'USR-FAC-01',
    userId: 'FAC-001',
    name: 'Dr. Anjali Patil',
    email: 'anjali.patil@stxaviersbaramati.edu.in',
    role: 'faculty',
    schoolId: 'SCH-01',
    title: 'Senior Faculty & Innovation Coordinator',
    avatar: getInitialsAvatar('Dr. Anjali Patil')
  },
  student: {
    id: 'USR-STU-01',
    userId: 'STU-001',
    name: 'Ananya Sharma',
    email: 'ananya.sharma@student.arkashine.org',
    role: 'student',
    schoolId: 'SCH-01',
    studentId: 'SCH-01-STU-01',
    title: 'Class X-A • Group 1 Lead (Soil Explorers)',
    avatar: getInitialsAvatar('Ananya Sharma')
  }
};

const AuthContext = createContext<AuthContextType | undefined>(undefined);

const getInitialRole = (): Role => {
  if (typeof window !== 'undefined') {
    const hashPath = window.location?.hash ? window.location.hash.replace(/^#/, '') : '';
    const path = hashPath || window.location?.pathname || '';
    if (path.startsWith('/partner')) return 'partner';
    if (path.startsWith('/principal')) return 'principal';
    if (path.startsWith('/faculty')) return 'faculty';
    if (path.startsWith('/student')) return 'student';
    if (path.startsWith('/arkashine')) return 'arkashine';
  }
  return 'arkashine';
};

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [isAuthenticated, setIsAuthenticated] = useState<boolean>(() => {
    if (typeof window !== 'undefined') {
      const session = localStorage.getItem('ark_auth_session');
      if (session) {
        try {
          const parsed = JSON.parse(session);
          return Boolean(parsed.isAuthenticated);
        } catch {
          return false;
        }
      }
    }
    return false;
  });

  const [currentRole, setCurrentRole] = useState<Role>(() => {
    if (typeof window !== 'undefined') {
      const session = localStorage.getItem('ark_auth_session');
      if (session) {
        try {
          const parsed = JSON.parse(session);
          if (parsed.role) return parsed.role;
        } catch {}
      }
    }
    return getInitialRole();
  });

  const [activeSchoolId, setActiveSchoolId] = useState<string>(() => {
    if (typeof window !== 'undefined') {
      const session = localStorage.getItem('ark_auth_session');
      if (session) {
        try {
          const parsed = JSON.parse(session);
          if (parsed.schoolId) return parsed.schoolId;
        } catch {}
      }
    }
    return 'SCH-01';
  });

  const [activePartnerId, setActivePartnerId] = useState<string>(() => {
    if (typeof window !== 'undefined') {
      const session = localStorage.getItem('ark_auth_session');
      if (session) {
        try {
          const parsed = JSON.parse(session);
          if (parsed.partnerId) return parsed.partnerId;
        } catch {}
      }
    }
    return 'PARTNER-01';
  });

  const [activeStudentId, setActiveStudentId] = useState<string>(() => {
    if (typeof window !== 'undefined') {
      const session = localStorage.getItem('ark_auth_session');
      if (session) {
        try {
          const parsed = JSON.parse(session);
          if (parsed.studentId) return parsed.studentId;
        } catch {}
      }
    }
    return 'SCH-01-STU-01';
  });

  const [language, setLanguage] = useState<'en' | 'hi'>(() => {
    if (typeof window !== 'undefined') {
      const saved = localStorage.getItem('ark_sil_language');
      if (saved === 'hi' || saved === 'en') return saved;
    }
    return 'en';
  });

  const [schools, setSchools] = useState<School[]>([]);
  const [sessionUserOverrides, setSessionUserOverrides] = useState<{ userId?: string; name?: string; email?: string; title?: string }>(() => {
    if (typeof window !== 'undefined') {
      const session = localStorage.getItem('ark_auth_session');
      if (session) {
        try {
          const parsed = JSON.parse(session);
          return {
            userId: parsed.userId,
            name: parsed.name,
            email: parsed.email,
            title: parsed.title
          };
        } catch {}
      }
    }
    return {};
  });

  const refreshData = () => {
    setSchools(storageService.getSchools());
  };

  useEffect(() => {
    storageService.init();
    refreshData();
    storageService.hydrateFromBackend().then((ok) => {
      if (ok) refreshData();
    });
  }, []);

  const login = (role: Role, options?: LoginOptions) => {
    setIsAuthenticated(true);
    setCurrentRole(role);
    const newSchoolId = options?.schoolId || activeSchoolId;
    const newPartnerId = options?.partnerId || activePartnerId;
    const newStudentId = options?.studentId || activeStudentId;
    const overrides = {
      userId: options?.userId || DEFAULT_USERS[role].userId,
      name: options?.name || DEFAULT_USERS[role].name,
      email: options?.email || DEFAULT_USERS[role].email,
      title: options?.title || DEFAULT_USERS[role].title
    };
    setSessionUserOverrides(overrides);

    if (options?.schoolId) setActiveSchoolId(options.schoolId);
    if (options?.partnerId) setActivePartnerId(options.partnerId);
    if (options?.studentId) setActiveStudentId(options.studentId);

    if (typeof window !== 'undefined') {
      localStorage.setItem('ark_auth_session', JSON.stringify({
        isAuthenticated: true,
        role,
        schoolId: newSchoolId,
        partnerId: newPartnerId,
        studentId: newStudentId,
        ...overrides
      }));
    }
  };

  const loginWithCredentials = async (
    identifier: string,
    password: string,
    role: Role,
    options?: LoginOptions
  ) => {
    const res = await apiClient.login({
      identifier,
      password,
      role,
      schoolId: options?.schoolId,
      studentId: options?.studentId,
      partnerId: options?.partnerId
    });
    setAuthToken(res.access_token);
    await storageService.hydrateFromBackend();
    refreshData();
    login(res.user.role, {
      userId: res.user.userId,
      name: res.user.name,
      email: res.user.email,
      title: res.user.title || undefined,
      schoolId: options?.schoolId || res.user.schoolId || undefined,
      partnerId: options?.partnerId || res.user.partnerId || undefined,
      studentId: options?.studentId || res.user.studentId || undefined
    });
  };

  const logout = () => {
    setIsAuthenticated(false);
    setAuthToken(null);
    setSessionUserOverrides({});
    if (typeof window !== 'undefined') {
      localStorage.removeItem('ark_auth_session');
    }
  };

  const switchRole = (role: Role, schoolId?: string, studentId?: string, partnerId?: string) => {
    setIsAuthenticated(true);
    setCurrentRole(role);
    const newSchoolId = schoolId || activeSchoolId;
    const newPartnerId = partnerId || activePartnerId;
    const newStudentId = studentId || activeStudentId;

    if (schoolId) setActiveSchoolId(schoolId);
    if (studentId) setActiveStudentId(studentId);
    if (partnerId) setActivePartnerId(partnerId);

    if (typeof window !== 'undefined') {
      localStorage.setItem('ark_auth_session', JSON.stringify({
        isAuthenticated: true,
        role,
        schoolId: newSchoolId,
        partnerId: newPartnerId,
        studentId: newStudentId
      }));
    }
  };

  const toggleLanguage = () => {
    setLanguage(prev => {
      const next = prev === 'en' ? 'hi' : 'en';
      if (typeof window !== 'undefined') {
        localStorage.setItem('ark_sil_language', next);
      }
      return next;
    });
  };

  const currentUser: UserProfile = {
    ...DEFAULT_USERS[currentRole],
    userId: sessionUserOverrides.userId || DEFAULT_USERS[currentRole].userId,
    name: sessionUserOverrides.name || DEFAULT_USERS[currentRole].name,
    email: sessionUserOverrides.email || DEFAULT_USERS[currentRole].email,
    title: sessionUserOverrides.title || DEFAULT_USERS[currentRole].title,
    schoolId: activeSchoolId,
    partnerId: activePartnerId,
    studentId: activeStudentId
  };

  return (
    <AuthContext.Provider
      value={{
        isAuthenticated,
        currentRole,
        currentUser,
        activeSchoolId,
        activePartnerId,
        activeStudentId,
        language,
        toggleLanguage,
        login,
        loginWithCredentials,
        logout,
        switchRole,
        setActiveSchoolId,
        schools,
        refreshData
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
