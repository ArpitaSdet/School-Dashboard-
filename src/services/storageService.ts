import { 
  School, Partner, Student, DailyLog, SoilSample, 
  FarmerOutreach, Campaign, BudgetLine, 
  InventoryItem, AuditLog, NotificationItem, ProgramTargets,
  Role, ChecklistItem
} from '../types';
import { storageCore, STORAGE_KEYS } from './storage/storageCore';
import { schoolStorage } from './storage/schoolStorage';
import { partnerStorage } from './storage/partnerStorage';
import { studentStorage } from './storage/studentStorage';
import { dailyLogStorage } from './storage/dailyLogStorage';
import { soilSampleStorage } from './storage/soilSampleStorage';
import { outreachStorage } from './storage/outreachStorage';
import { budgetInventoryStorage } from './storage/budgetInventoryStorage';
import { auditNotificationStorage } from './storage/auditNotificationStorage';
import { 
  SEED_SCHOOLS, SEED_PARTNERS, DEFAULT_PROGRAM_TARGETS,
  generateStudentsForSchool, generateDailyLogsForSchool,
  generateSoilSamples, generateFarmerOutreach, generateCampaigns,
  generateInventory, generateAuditLogs, generateNotifications
} from '../data/seedData';
import { INITIAL_BUDGET_LINES } from '../data/budgetData';
import { apiClient } from './apiClient';

const isBrowserRuntime = (): boolean =>
  typeof window !== 'undefined' && typeof import.meta !== 'undefined' && import.meta.env?.MODE !== 'test';

function syncInBackground(task: () => Promise<unknown>): void {
  if (!isBrowserRuntime()) return;
  task().catch((err) => {
    console.warn('[storageService] Backend sync skipped or failed:', err?.message || err);
  });
}

export class StorageService {
  public async hydrateFromBackend(): Promise<boolean> {
    if (!isBrowserRuntime()) return false;
    try {
      const data = await apiClient.bootstrap();
      storageCore.clearCache();
      if (data.schools) storageCore.safeWrite(STORAGE_KEYS.SCHOOLS, data.schools);
      if (data.partners) storageCore.safeWrite(STORAGE_KEYS.PARTNERS, data.partners);
      if (data.students) storageCore.safeWrite(STORAGE_KEYS.STUDENTS, data.students);
      if (data.dailyLogs) storageCore.safeWrite(STORAGE_KEYS.DAILY_LOGS, data.dailyLogs);
      if (data.soilSamples) storageCore.safeWrite(STORAGE_KEYS.SOIL_SAMPLES, data.soilSamples);
      if (data.outreach) storageCore.safeWrite(STORAGE_KEYS.OUTREACH, data.outreach);
      if (data.campaigns) storageCore.safeWrite(STORAGE_KEYS.CAMPAIGNS, data.campaigns);
      if (data.budget) storageCore.safeWrite(STORAGE_KEYS.BUDGET, data.budget);
      if (data.inventory) storageCore.safeWrite(STORAGE_KEYS.INVENTORY, data.inventory);
      if (data.auditLogs) storageCore.safeWrite(STORAGE_KEYS.AUDIT_LOGS, data.auditLogs);
      if (data.notifications) storageCore.safeWrite(STORAGE_KEYS.NOTIFICATIONS, data.notifications);
      if (data.targets) storageCore.safeWrite(STORAGE_KEYS.TARGETS, data.targets);
      storageCore.notify();
      return true;
    } catch (err) {
      console.warn('[storageService] Could not hydrate from backend API, using local cache:', err);
      return false;
    }
  }
  public init(): void {
    if (storageCore.getInitialized()) return;
    storageCore.setInitialized(true);

    storageCore.runMigrations();

    // Check if initial seeding needed
    if (!localStorage.getItem(STORAGE_KEYS.SCHOOLS)) {
      this.resetAllData();
    }
  }

  public resetAllData(): void {
    storageCore.clearCache();

    // Reset schools
    storageCore.safeWrite(STORAGE_KEYS.SCHOOLS, SEED_SCHOOLS);

    // Reset partners
    storageCore.safeWrite(STORAGE_KEYS.PARTNERS, SEED_PARTNERS);

    // Reset students
    const initialStudents: Student[] = [];
    ['SCH-01', 'SCH-02', 'SCH-03'].forEach(sId => {
      initialStudents.push(...generateStudentsForSchool(sId, 18));
    });
    storageCore.safeWrite(STORAGE_KEYS.STUDENTS, initialStudents);

    // Reset daily logs
    const initialLogs: DailyLog[] = [];
    SEED_SCHOOLS.forEach(sch => {
      if (sch.status === 'Running') {
        initialLogs.push(...generateDailyLogsForSchool(sch, 28));
      }
    });
    storageCore.safeWrite(STORAGE_KEYS.DAILY_LOGS, initialLogs);

    // Reset samples, outreach, inventory, budget, logs
    storageCore.safeWrite(STORAGE_KEYS.SOIL_SAMPLES, generateSoilSamples());
    storageCore.safeWrite(STORAGE_KEYS.OUTREACH, generateFarmerOutreach());
    storageCore.safeWrite(STORAGE_KEYS.CAMPAIGNS, generateCampaigns());
    storageCore.safeWrite(STORAGE_KEYS.BUDGET, INITIAL_BUDGET_LINES);
    storageCore.safeWrite(STORAGE_KEYS.INVENTORY, generateInventory());
    storageCore.safeWrite(STORAGE_KEYS.AUDIT_LOGS, generateAuditLogs());
    storageCore.safeWrite(STORAGE_KEYS.NOTIFICATIONS, generateNotifications());
    storageCore.safeWrite(STORAGE_KEYS.TARGETS, DEFAULT_PROGRAM_TARGETS);
    storageCore.safeRemove(STORAGE_KEYS.DRAFT_DAILY_LOG);

    storageCore.notify();
    syncInBackground(() => apiClient.resetDatabase());
  }

  public runMigrations(): void {
    storageCore.runMigrations();
  }

  public clearCache(): void {
    storageCore.clearCache();
  }

  // --- SCHOOLS ---
  public getSchools(): School[] {
    this.init();
    return schoolStorage.getSchools();
  }

  public getSchool(id: string): School | undefined {
    this.init();
    return schoolStorage.getSchool(id);
  }

  public saveSchool(school: School): School {
    this.init();
    const saved = schoolStorage.saveSchool(school);
    syncInBackground(() => apiClient.saveSchool(saved));
    return saved;
  }

  // --- PARTNERS ---
  public getPartners(): Partner[] {
    this.init();
    return partnerStorage.getPartners();
  }

  public getPartner(id: string): Partner | undefined {
    this.init();
    return partnerStorage.getPartner(id);
  }

  public savePartner(partner: Partner): Partner {
    this.init();
    const saved = partnerStorage.savePartner(partner);
    syncInBackground(() => apiClient.savePartner(saved));
    return saved;
  }

  // --- STUDENTS ---
  public getStudents(schoolId?: string): Student[] {
    this.init();
    return studentStorage.getStudents(schoolId);
  }

  public getStudent(id: string): Student | undefined {
    this.init();
    return studentStorage.getStudent(id);
  }

  public saveStudent(student: Student): Student {
    this.init();
    const saved = studentStorage.saveStudent(student);
    syncInBackground(() => apiClient.saveStudent(saved));
    return saved;
  }

  public issueCertificate(studentId: string, actorName: string = 'Arkashine Super Admin'): { success: boolean; message: string; student?: Student } {
    this.init();
    const res = studentStorage.issueCertificate(studentId, actorName);
    if (res.success && res.student) {
      syncInBackground(() => apiClient.issueCertificate(studentId));
      this.addAuditLog({
        id: `AUD-${Date.now()}`,
        timestamp: new Date().toISOString(),
        actorName,
        actorRole: 'arkashine',
        action: 'CERTIFICATE_ISSUED',
        details: `Issued Young Soil Scientist Certificate ${res.student.certificateId} for ${res.student.name} (${res.student.rollNo})`,
        schoolId: res.student.schoolId
      });
    }
    return res;
  }

  public bulkIssueEligibleCertificates(schoolId: string, actorName: string = 'Arkashine Super Admin'): { count: number; message: string } {
    this.init();
    const res = studentStorage.bulkIssueEligibleCertificates(schoolId, actorName);
    syncInBackground(() => apiClient.bulkIssueCertificates(schoolId, actorName));
    return res;
  }

  public getStudentByVerificationHash(hash: string): { student: Student; school?: School } | null {
    this.init();
    return studentStorage.getStudentByVerificationHash(hash);
  }

  // --- DAILY LOGS ---
  public getDailyLogs(schoolId?: string): DailyLog[] {
    this.init();
    return dailyLogStorage.getDailyLogs(schoolId);
  }

  public getDailyLog(schoolId: string, dayNumber: number): DailyLog | undefined {
    this.init();
    return dailyLogStorage.getDailyLog(schoolId, dayNumber);
  }

  public saveDailyLog(log: DailyLog, actorName: string = 'Faculty'): DailyLog {
    this.init();
    const saved = dailyLogStorage.saveDailyLog(log, actorName);
    syncInBackground(() => apiClient.saveDailyLog(saved));
    this.addAuditLog({
      id: `AUD-${Date.now()}`,
      timestamp: new Date().toISOString(),
      actorName,
      actorRole: 'faculty',
      action: 'DAILY_LOG_UPDATED',
      details: `Saved Day ${log.dayNumber} log for ${log.schoolId} (${log.hoursTaught} hrs taught).`,
      schoolId: log.schoolId
    });
    return saved;
  }

  public saveAttendanceForDay(
    schoolId: string,
    dayNumber: number,
    attendanceMap: Record<string, 'present' | 'absent' | 'late'>
  ): { success: boolean; stats: { present: number; absent: number; late: number; rate: number } } {
    this.init();
    const res = dailyLogStorage.saveAttendanceForDay(schoolId, dayNumber, attendanceMap);
    syncInBackground(() => apiClient.saveAttendance(schoolId, dayNumber, attendanceMap));
    return res;
  }

  public getDraftDailyLog(): Partial<DailyLog> | null {
    this.init();
    return dailyLogStorage.getDraftDailyLog();
  }

  public saveDraftDailyLog(draft: Partial<DailyLog>): void {
    this.init();
    dailyLogStorage.saveDraftDailyLog(draft);
  }

  public clearDraftDailyLog(): void {
    this.init();
    dailyLogStorage.clearDraftDailyLog();
  }

  // --- SOIL SAMPLES ---
  public getSoilSamples(schoolId?: string): SoilSample[] {
    this.init();
    return soilSampleStorage.getSoilSamples(schoolId);
  }

  public saveSoilSample(sample: SoilSample): SoilSample {
    this.init();
    const saved = soilSampleStorage.saveSoilSample(sample);
    syncInBackground(() => apiClient.saveSoilSample(saved));
    return saved;
  }

  // --- OUTREACH & CAMPAIGNS ---
  public getFarmerOutreach(schoolId?: string): FarmerOutreach[] {
    this.init();
    return outreachStorage.getFarmerOutreach(schoolId);
  }

  public saveFarmerOutreach(item: FarmerOutreach): FarmerOutreach {
    this.init();
    const saved = outreachStorage.saveFarmerOutreach(item);
    syncInBackground(() => apiClient.saveOutreach(saved));
    return saved;
  }

  public getCampaigns(schoolId?: string): Campaign[] {
    this.init();
    return outreachStorage.getCampaigns(schoolId);
  }

  public saveCampaign(item: Campaign): Campaign {
    this.init();
    const saved = outreachStorage.saveCampaign(item);
    syncInBackground(() => apiClient.saveCampaign(saved));
    return saved;
  }

  // --- BUDGET & INVENTORY ---
  public getBudgetLines(): BudgetLine[] {
    this.init();
    return budgetInventoryStorage.getBudgetLines();
  }

  public saveBudgetLine(line: BudgetLine): BudgetLine {
    this.init();
    const saved = budgetInventoryStorage.saveBudgetLine(line);
    syncInBackground(() => apiClient.saveBudgetLine(saved));
    return saved;
  }

  public getInventory(schoolId?: string): InventoryItem[] {
    this.init();
    return budgetInventoryStorage.getInventory(schoolId);
  }

  public saveInventory(item: InventoryItem): InventoryItem {
    this.init();
    const saved = budgetInventoryStorage.saveInventory(item);
    syncInBackground(() => apiClient.saveInventory(saved));
    return saved;
  }

  public getProgramTargets(): ProgramTargets {
    this.init();
    return budgetInventoryStorage.getProgramTargets();
  }

  public saveProgramTargets(targets: ProgramTargets): ProgramTargets {
    this.init();
    const saved = budgetInventoryStorage.saveProgramTargets(targets);
    syncInBackground(() => apiClient.saveTargets(saved));
    return saved;
  }

  // --- AUDIT & NOTIFICATIONS ---
  public getAuditLogs(): AuditLog[] {
    this.init();
    return auditNotificationStorage.getAuditLogs();
  }

  public addAuditLog(log: AuditLog): AuditLog {
    this.init();
    const saved = auditNotificationStorage.addAuditLog(log);
    syncInBackground(() => apiClient.addAuditLog(saved));
    return saved;
  }

  public getNotifications(role?: Role): NotificationItem[] {
    this.init();
    return auditNotificationStorage.getNotifications(role);
  }

  public markNotificationRead(id: string): void {
    this.init();
    auditNotificationStorage.markNotificationRead(id);
    syncInBackground(() => apiClient.markNotificationRead(id));
  }

  // --- ELIGIBILITY & ENROLLMENT ---
  public updateSchoolEligibilityCheck(schoolId: string, items: ChecklistItem[], evaluator: string): School {
    this.init();
    const school = schoolStorage.updateSchoolEligibilityCheck(schoolId, items, evaluator);
    this.addAuditLog({
      id: `AUD-${Date.now()}`,
      timestamp: new Date().toISOString(),
      actorName: evaluator,
      actorRole: 'partner',
      action: 'ELIGIBILITY_EVALUATION',
      details: `Evaluated ${school.name}: Score ${school.eligibility.score}%, Result: ${school.eligibility.result}`,
      schoolId: school.id
    });
    return school;
  }

  public enrollSchool(schoolId: string, actorName: string = 'Arkashine Admin'): { success: boolean; message: string } {
    this.init();
    const school = this.getSchool(schoolId);
    if (!school) return { success: false, message: 'School not found' };

    if (school.eligibility.result === 'Not_Eligible') {
      return { 
        success: false, 
        message: `School cannot be enrolled because it is deemed Not Eligible (${school.eligibility.score}%). Resolve safety and infrastructure disqualifiers first.` 
      };
    }

    if (school.eligibility.result === 'Pending' || school.eligibility.items.length === 0) {
      return { 
        success: false, 
        message: 'Eligibility evaluation has not been completed. Please complete and submit the checklist.' 
      };
    }

    if (school.status === 'Approved' || school.status === 'Lab_Setup') {
      school.status = 'Enrolled';
    } else if (school.status === 'Enrolled') {
      school.status = 'Running';
      school.currentDay = 1;
      if (this.getStudents(schoolId).length === 0) {
        const students = generateStudentsForSchool(schoolId, 18);
        const existing = this.getStudents();
        storageCore.safeWrite(STORAGE_KEYS.STUDENTS, [...existing, ...students]);
      }
      if (this.getDailyLogs(schoolId).length === 0) {
        const logs = generateDailyLogsForSchool(school, 28);
        const existingLogs = this.getDailyLogs();
        storageCore.safeWrite(STORAGE_KEYS.DAILY_LOGS, [...existingLogs, ...logs]);
      }
    }

    this.saveSchool(school);
    this.addAuditLog({
      id: `AUD-${Date.now()}`,
      timestamp: new Date().toISOString(),
      actorName,
      actorRole: 'arkashine',
      action: 'SCHOOL_STATUS_ADVANCED',
      details: `Advanced ${school.name} to status: ${school.status}`,
      schoolId: school.id
    });

    return { success: true, message: `School successfully moved to ${school.status}` };
  }
}

export const storageService = new StorageService();
export * from './storage/useStorage';
