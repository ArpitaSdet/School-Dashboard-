import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  ShieldCheck,
  School as SchoolIcon,
  GraduationCap,
  Microscope,
  Lock,
  ArrowRight,
  KeyRound,
  Sprout,
  Users,
  MapPin,
  Building2,
  Database,
} from 'lucide-react';
import { Role } from '../../types';
import { useAuth } from '../../context/AuthContext';
import { ROLE_DEFAULT_ROUTES } from '../../components/routing/RoleRouteGuard';
import { storageService } from '../../services/storageService';
import { apiClient } from '../../services/apiClient';

interface PortalConfig {
  role: Role;
  name: string;
  badge: string;
  tagline: string;
  icon: React.ComponentType<{ className?: string }>;
  defaultUserId: string;
  defaultEmail: string;
  defaultPass: string;
  accentBg: string;
  requiresSchool?: boolean;
  requiresStudent?: boolean;
}

const PORTALS: PortalConfig[] = [
  {
    role: 'arkashine',
    name: 'Admin Central Command',
    badge: 'Super Admin Portal',
    tagline: 'Multi-school oversight, program heatmap, ESG metrics & compliance',
    icon: Building2,
    defaultUserId: 'ARK-001',
    defaultEmail: 'sudha@arkashine.com',
    defaultPass: 'admin123',
    accentBg: 'bg-purple-50 text-purple-900 border-purple-200',
  },
  {
    role: 'partner',
    name: 'JKYOG Enabling Partner Portal',
    badge: 'Cluster Command',
    tagline: 'Assigned schools setup, merit student selection, SoiLENZ sensor deployment',
    icon: Sprout,
    defaultUserId: 'PTR-001',
    defaultEmail: 'partner@jkyog.org',
    defaultPass: 'partner123',
    accentBg: 'bg-teal-50 text-teal-900 border-teal-200',
  },
  {
    role: 'principal',
    name: 'School Principal Portal',
    badge: 'Institutional Executive',
    tagline: 'Daily log reviews, 70% attendance certificate gating & student risk monitoring',
    icon: SchoolIcon,
    defaultUserId: 'PRN-001',
    defaultEmail: 'principal@stxaviersbaramati.edu.in',
    defaultPass: 'principal123',
    accentBg: 'bg-sky-50 text-sky-900 border-sky-200',
    requiresSchool: true,
  },
  {
    role: 'faculty',
    name: 'Faculty Coordinator Portal',
    badge: 'Lab & Curriculum Lead',
    tagline: '28-day curriculum delivery, daily attendance, SoiLENZ sample tickets & outreach',
    icon: Microscope,
    defaultUserId: 'FAC-001',
    defaultEmail: 'anjali.patil@stxaviersbaramati.edu.in',
    defaultPass: 'faculty123',
    accentBg: 'bg-emerald-50 text-emerald-900 border-emerald-200',
    requiresSchool: true,
  },
  {
    role: 'student',
    name: 'Student Portal',
    badge: 'Young Soil Scientist Sandbox',
    tagline: '8-Step Soil Journey, 6 explainer videos, virtual soil lab, Soil Quiz & certificate',
    icon: GraduationCap,
    defaultUserId: 'STU-001',
    defaultEmail: 'ananya.sharma@student.arkashine.org',
    defaultPass: 'student123',
    accentBg: 'bg-emerald-50 text-emerald-900 border-emerald-200',
    requiresSchool: true,
    requiresStudent: true,
  },
];

export const LoginPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { login, loginWithCredentials } = useAuth();

  const initialPortalParam = searchParams.get('portal') as Role | null;
  const initialRole: Role =
    initialPortalParam && PORTALS.some((p) => p.role === initialPortalParam)
      ? initialPortalParam
      : 'arkashine';

  const [activeRole, setActiveRole] = useState<Role>(initialRole);
  const activePortal = PORTALS.find((p) => p.role === activeRole) || PORTALS[0];

  const schools = storageService.getSchools();
  const [selectedSchoolId, setSelectedSchoolId] = useState<string>(schools[0]?.id || 'SCH-01');

  const students = storageService.getStudents(selectedSchoolId);
  const [selectedStudentId, setSelectedStudentId] = useState<string>(
    students[0]?.id || 'SCH-01-STU-01'
  );

  const [identifier, setIdentifier] = useState(activePortal.defaultUserId);
  const [password, setPassword] = useState(activePortal.defaultPass);
  const [errorMsg, setErrorMsg] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [dbStatus, setDbStatus] = useState<{ online: boolean; dialect: string }>({
    online: false,
    dialect: 'checking...',
  });

  useEffect(() => {
    let active = true;
    apiClient
      .checkHealth()
      .then((res) => {
        if (active) setDbStatus({ online: true, dialect: res.database || 'postgresql' });
      })
      .catch(() => {
        if (active) setDbStatus({ online: false, dialect: 'offline' });
      });
    return () => {
      active = false;
    };
  }, []);

  const handlePortalSwitch = (role: Role) => {
    setActiveRole(role);
    const target = PORTALS.find((p) => p.role === role);
    if (target) {
      setIdentifier(target.defaultUserId);
      setPassword(target.defaultPass);
    }
    setErrorMsg('');
  };

  const handleSchoolChange = (schoolId: string) => {
    setSelectedSchoolId(schoolId);
    const schoolStudents = storageService.getStudents(schoolId);
    if (schoolStudents.length > 0) {
      setSelectedStudentId(schoolStudents[0].id);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!identifier.trim() || !password.trim()) {
      setErrorMsg('Please enter User ID (or Email) and password.');
      return;
    }

    setIsSubmitting(true);
    setErrorMsg('');

    try {
      if (dbStatus.online) {
        await loginWithCredentials(identifier.trim(), password, activeRole, {
          schoolId: selectedSchoolId,
          studentId: selectedStudentId,
          partnerId: 'PARTNER-01',
        });
      } else {
        const matched = PORTALS.find(
          (p) =>
            p.role === activeRole &&
            (p.defaultUserId.toLowerCase() === identifier.trim().toLowerCase() ||
              p.defaultEmail.toLowerCase() === identifier.trim().toLowerCase()) &&
            p.defaultPass === password
        );
        if (!matched) {
          throw new Error(
            `Invalid credentials for ${activePortal.name}. Test User ID: ${activePortal.defaultUserId} / ${activePortal.defaultPass}`
          );
        }
        login(activeRole, {
          userId: matched.defaultUserId,
          email: matched.defaultEmail,
          schoolId: selectedSchoolId,
          studentId: selectedStudentId,
          partnerId: 'PARTNER-01',
        });
      }

      const redirectPath = searchParams.get('redirect') || ROLE_DEFAULT_ROUTES[activeRole];
      navigate(redirectPath, { replace: true });
    } catch (err: unknown) {
      setErrorMsg(err instanceof Error ? err.message : 'Authentication failed.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const selectedSchool = schools.find((s) => s.id === selectedSchoolId) || schools[0];
  const selectedStudent = students.find((s) => s.id === selectedStudentId) || students[0];

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col justify-between selection:bg-purple-500 selection:text-white">
      {/* Background Ambience */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden">
        <div className="absolute -top-40 -left-40 w-96 h-96 bg-purple-600/10 rounded-full blur-3xl" />
        <div className="absolute top-1/3 -right-40 w-96 h-96 bg-emerald-600/10 rounded-full blur-3xl" />
        <div className="absolute -bottom-40 left-1/3 w-96 h-96 bg-sky-600/10 rounded-full blur-3xl" />
      </div>

      {/* Top Navbar */}
      <header className="relative z-10 border-b border-slate-800/80 bg-slate-900/60 backdrop-blur-md px-4 sm:px-8 py-3.5 flex items-center justify-between flex-wrap gap-2">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-emerald-500 to-purple-600 flex items-center justify-center font-black text-white text-base shadow-md">
            A
          </div>
          <div>
            <h1 className="text-sm sm:text-base font-extrabold tracking-tight text-white flex items-center gap-2">
              <span>Arkashine School Innovation Lab</span>
              <span
                className={`text-[10px] font-bold px-2 py-0.5 rounded-full border inline-flex items-center gap-1 ${
                  dbStatus.online
                    ? 'text-emerald-300 bg-emerald-950/80 border-emerald-700/60'
                    : 'text-amber-300 bg-amber-950/80 border-amber-700/60'
                }`}
              >
                <Database className="w-3 h-3" />
                {dbStatus.online
                  ? `FastAPI + ${dbStatus.dialect.toUpperCase()} Connected`
                  : 'Local Cache Mode (Start FastAPI for DB)'}
              </span>
            </h1>
            <p className="text-[11px] text-slate-400">
              National Precision Soil Science Education & Testing Infrastructure
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-400 font-medium hidden sm:inline">
            5 Role Portals • Separate Routes
          </span>
          <span className="px-2.5 py-1 rounded-lg text-xs font-bold bg-slate-800 border border-slate-700 text-slate-300">
            v2.0 Auth Gate
          </span>
        </div>
      </header>

      {/* Main Login Arena */}
      <main className="relative z-10 flex-1 flex items-center justify-center p-4 sm:p-6 lg:p-8">
        <div className="max-w-5xl w-full grid grid-cols-1 lg:grid-cols-12 gap-6 items-stretch">
          {/* Left Column: 5 Portal Selection Strip + Test User IDs */}
          <div className="lg:col-span-5 flex flex-col justify-between space-y-3">
            <div>
              <span className="text-[10px] font-black uppercase tracking-wider text-slate-400 block mb-1">
                Select Role Portal & Test User ID:
              </span>
              <h2 className="text-lg sm:text-xl font-bold text-white tracking-tight">
                Authentication Gate
              </h2>
              <p className="text-xs text-slate-400 mt-0.5 leading-relaxed">
                Select a role below to auto-fill its seeded database User ID & password, or enter credentials manually.
              </p>
            </div>

            <div className="space-y-2 mt-2">
              {PORTALS.map((portal) => {
                const isSelected = activeRole === portal.role;
                const Icon = portal.icon;

                return (
                  <button
                    key={portal.role}
                    type="button"
                    onClick={() => handlePortalSwitch(portal.role)}
                    className={`w-full text-left p-3 rounded-2xl border transition-all cursor-pointer flex items-center justify-between ${
                      isSelected
                        ? 'bg-gradient-to-r from-slate-900 to-slate-800 border-purple-500 shadow-md ring-1 ring-purple-500/50'
                        : 'bg-slate-900/40 hover:bg-slate-900/80 border-slate-800 text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    <div className="flex items-center gap-3 min-w-0">
                      <div
                        className={`w-9 h-9 rounded-xl flex items-center justify-center shrink-0 ${
                          isSelected ? 'bg-purple-600 text-white' : 'bg-slate-800 text-slate-400'
                        }`}
                      >
                        <Icon className="w-5 h-5" />
                      </div>
                      <div className="min-w-0">
                        <div className="flex items-center gap-1.5">
                          <h3
                            className={`text-xs font-bold truncate ${
                              isSelected ? 'text-white' : 'text-slate-300'
                            }`}
                          >
                            {portal.name}
                          </h3>
                        </div>
                        <p className="text-[10px] text-slate-400 truncate mt-0.5 font-mono">
                          ID: <span className="text-emerald-400 font-bold">{portal.defaultUserId}</span> • Pass: {portal.defaultPass}
                        </p>
                      </div>
                    </div>

                    {isSelected && (
                      <span className="text-xs font-bold text-purple-400 flex items-center gap-0.5 shrink-0 ml-2">
                        <span>Selected</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </span>
                    )}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Right Column: Portal Login Box */}
          <div className="lg:col-span-7 bg-slate-900/90 rounded-3xl border border-slate-800 p-6 sm:p-8 shadow-2xl flex flex-col justify-between space-y-6">
            <div>
              <div className="flex items-center justify-between gap-2 mb-2 flex-wrap">
                <span
                  className={`text-[10px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-md border ${activePortal.accentBg}`}
                >
                  {activePortal.badge}
                </span>
                <span className="text-[11px] text-slate-400 flex items-center gap-1">
                  <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
                  Role-Isolated Session
                </span>
              </div>

              <h3 className="text-xl sm:text-2xl font-black text-white tracking-tight flex items-center gap-2">
                <span>{activePortal.name}</span>
              </h3>
              <p className="text-xs text-slate-400 mt-1 leading-relaxed">
                {activePortal.tagline}
              </p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4 text-xs">
              {activePortal.requiresSchool && schools.length > 0 && (
                <div className="p-3 bg-slate-800/60 rounded-2xl border border-slate-700/80 space-y-1.5">
                  <label className="font-bold text-slate-300 flex items-center gap-1 text-[11px]">
                    <MapPin className="w-3.5 h-3.5 text-emerald-400" />
                    Active School Campus:
                  </label>
                  <select
                    value={selectedSchoolId}
                    onChange={(e) => handleSchoolChange(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-xl p-2.5 font-semibold text-xs focus:outline-hidden focus:border-purple-500"
                  >
                    {schools.map((sch) => (
                      <option key={sch.id} value={sch.id}>
                        {sch.name} ({sch.code}) • {sch.city}, {sch.state}
                      </option>
                    ))}
                  </select>
                  {selectedSchool && (
                    <p className="text-[10px] text-slate-400">
                      Coordinator: <strong className="text-slate-200">{selectedSchool.facultyName}</strong>
                    </p>
                  )}
                </div>
              )}

              {activePortal.requiresStudent && students.length > 0 && (
                <div className="p-3 bg-slate-800/60 rounded-2xl border border-slate-700/80 space-y-1.5">
                  <label className="font-bold text-slate-300 flex items-center gap-1 text-[11px]">
                    <Users className="w-3.5 h-3.5 text-emerald-400" />
                    Student Profile:
                  </label>
                  <select
                    value={selectedStudentId}
                    onChange={(e) => setSelectedStudentId(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-700 text-slate-200 rounded-xl p-2.5 font-semibold text-xs focus:outline-hidden focus:border-purple-500"
                  >
                    {students.map((stu) => (
                      <option key={stu.id} value={stu.id}>
                        {stu.name} ({stu.rollNo}) • Class {stu.classGrade}
                      </option>
                    ))}
                  </select>
                  {selectedStudent && (
                    <p className="text-[10px] text-slate-400">
                      Student: <strong className="text-emerald-400">{selectedStudent.name}</strong> • Roll: {selectedStudent.rollNo}
                    </p>
                  )}
                </div>
              )}

              <div className="space-y-1">
                <div className="flex items-center justify-between text-[11px]">
                  <label className="font-semibold text-slate-300 block">
                    User ID or Email
                  </label>
                  <span className="text-[10px] text-emerald-400 font-mono">
                    Test ID: {activePortal.defaultUserId}
                  </span>
                </div>
                <input
                  type="text"
                  value={identifier}
                  onChange={(e) => setIdentifier(e.target.value)}
                  placeholder={`e.g. ${activePortal.defaultUserId} or ${activePortal.defaultEmail}`}
                  className="w-full bg-slate-800/90 border border-slate-700 text-white rounded-xl p-2.5 text-xs font-mono focus:outline-hidden focus:border-purple-500"
                />
              </div>

              <div className="space-y-1">
                <div className="flex items-center justify-between text-[11px]">
                  <label className="font-semibold text-slate-300 block">Password</label>
                  <span className="text-[10px] text-purple-400 font-mono">
                    Test Pass: {activePortal.defaultPass}
                  </span>
                </div>
                <div className="relative">
                  <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="••••••••"
                    className="w-full bg-slate-800/90 border border-slate-700 text-white rounded-xl p-2.5 text-xs focus:outline-hidden focus:border-purple-500"
                  />
                  <Lock className="w-3.5 h-3.5 text-slate-500 absolute right-3 top-1/2 -translate-y-1/2" />
                </div>
              </div>

              {errorMsg && (
                <div className="p-2.5 rounded-xl bg-rose-950/70 border border-rose-800 text-rose-300 text-xs">
                  {errorMsg}
                </div>
              )}

              <div className="pt-2">
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="w-full py-3 px-4 rounded-xl bg-[#5C26C0] hover:bg-[#4C1DA8] disabled:opacity-60 text-white font-bold text-xs shadow-md transition-all flex items-center justify-center gap-2 cursor-pointer"
                >
                  <KeyRound className="w-4 h-4" />
                  <span>{isSubmitting ? 'Authenticating...' : `Sign In to ${activePortal.name}`}</span>
                  <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </form>

            <div className="pt-4 border-t border-slate-800/80 text-[11px] text-slate-400 flex items-center justify-between flex-wrap gap-2">
              <span>All portals & pages open strictly after sign-in</span>
              <span className="text-slate-500">FastAPI + PostgreSQL Auth</span>
            </div>
          </div>
        </div>
      </main>

      <footer className="relative z-10 border-t border-slate-900 bg-slate-950 px-4 py-3 text-center text-xs text-slate-500">
        © 2026 Arkashine Innovations Pvt. Ltd. • School Innovation Lab
      </footer>
    </div>
  );
};
