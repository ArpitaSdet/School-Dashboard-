import React, { useState } from 'react';
import { 
  X, 
  Building2, 
  User, 
  CheckCircle2, 
  Sparkles,
  School as SchoolIcon,
  Phone,
  Mail
} from 'lucide-react';
import { School, SchoolStatus } from '../../types';
import { storageService } from '../../services/storageService';
import { createInitialChecklist } from '../../data/seed/seedChecklist';
import { generateStudentsForSchool } from '../../data/seed/seedStudents';
import { storageCore, STORAGE_KEYS } from '../../services/storage/storageCore';

interface AddSchoolModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSaved: (school: School) => void;
  defaultPartnerId?: string;
}

export const AddSchoolModal: React.FC<AddSchoolModalProps> = ({
  isOpen,
  onClose,
  onSaved,
  defaultPartnerId = 'PARTNER-01'
}) => {
  const existingSchools = storageService.getSchools();
  const nextNum = existingSchools.length + 1;
  const autoId = `SCH-${nextNum.toString().padStart(2, '0')}`;

  const [name, setName] = useState('');
  const [code, setCode] = useState(`SCH-0${nextNum}`);
  const [city, setCity] = useState('');
  const [state, setState] = useState('Maharashtra');
  const [pinCode, setPinCode] = useState('411001');
  const [status, setStatus] = useState<SchoolStatus>('Running');
  const [partnerId, setPartnerId] = useState(defaultPartnerId);

  const [principalName, setPrincipalName] = useState('');
  const [principalEmail, setPrincipalEmail] = useState('');
  const [principalPhone, setPrincipalPhone] = useState('+91 98220 11223');

  const [facultyName, setFacultyName] = useState('');
  const [facultyPhone, setFacultyPhone] = useState('+91 98900 33445');

  const [errorMsg, setErrorMsg] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    if (!name.trim()) {
      setErrorMsg('School name is required.');
      return;
    }
    if (!city.trim()) {
      setErrorMsg('City is required.');
      return;
    }
    if (!principalName.trim()) {
      setErrorMsg('Principal name is required.');
      return;
    }
    if (!facultyName.trim()) {
      setErrorMsg('Faculty Coordinator name is required.');
      return;
    }

    setIsSubmitting(true);
    setErrorMsg('');

    const newSchool: School = {
      id: autoId,
      code: code.trim().toUpperCase() || `SCH-0${nextNum}`,
      name: name.trim(),
      partnerId,
      principalName: principalName.trim(),
      principalEmail: principalEmail.trim() || `principal@${city.toLowerCase().replace(/\s+/g, '')}school.edu.in`,
      principalPhone: principalPhone.trim(),
      facultyName: facultyName.trim(),
      facultyPhone: facultyPhone.trim(),
      city: city.trim(),
      state: state.trim(),
      pinCode: pinCode.trim(),
      status,
      healthStatus: 'healthy',
      currentDay: status === 'Running' ? 1 : 0,
      totalStudentsSelected: 18,
      coordinates: { lat: 18.5204 + (Math.random() - 0.5), lng: 73.8567 + (Math.random() - 0.5) },
      bannerImage: '/assets/images/hero-banner.webp',
      createdAt: new Date().toISOString().split('T')[0],
      eligibility: {
        score: status === 'Running' ? 95 : 82,
        result: status === 'Running' ? 'Eligible' : 'Eligible_With_Conditions',
        evaluatedAt: new Date().toISOString().split('T')[0],
        evaluatedBy: 'Dr. Sunita Deshmukh',
        conditionsList: status === 'Running' ? [] : ['Power backup inverter installation in progress'],
        rejectionReasons: [],
        items: createInitialChecklist(autoId)
      }
    };

    // Save school to storage
    storageService.saveSchool(newSchool);

    // Auto-generate 18 students for this school so all portals immediately have student rosters
    const newStudents = generateStudentsForSchool(autoId, 18);
    const existingStudents = storageService.getStudents();
    storageCore.safeWrite(STORAGE_KEYS.STUDENTS, [...existingStudents, ...newStudents]);

    setIsSubmitting(false);
    onSaved(newSchool);
    onClose();
  };

  const partners = storageService.getPartners();

  return (
    <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4 overflow-y-auto animate-in fade-in duration-200">
      <div className="bg-white rounded-3xl max-w-2xl w-full p-6 sm:p-7 shadow-2xl border border-slate-200 max-h-[92vh] overflow-y-auto space-y-5">
        
        {/* Header */}
        <div className="flex items-center justify-between pb-3.5 border-b border-slate-100">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-2xl bg-purple-100 text-purple-700 flex items-center justify-center font-bold">
              <Building2 className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-lg font-black text-slate-900 tracking-tight flex items-center gap-2">
                <span>Onboard New School Innovation Lab</span>
                <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded bg-purple-50 text-purple-800 border border-purple-200">
                  {autoId}
                </span>
              </h3>
              <p className="text-xs text-slate-500">
                Register campus, deploy precision SoiLENZ lab, and auto-provision 18 student scientists.
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded-xl hover:bg-slate-100 text-slate-400 hover:text-slate-700 transition-colors cursor-pointer"
            aria-label="Close"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {errorMsg && (
          <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold">
            ⚠️ {errorMsg}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4 text-xs">
          
          {/* Section 1: School Identity */}
          <div className="space-y-3">
            <h4 className="font-extrabold text-slate-800 uppercase tracking-wider text-[11px] flex items-center gap-1.5">
              <SchoolIcon className="w-3.5 h-3.5 text-purple-600" />
              1. School Identification
            </h4>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div className="sm:col-span-2">
                <label className="font-bold text-slate-700 block mb-1">School Full Name *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Kendriya Vidyalaya No. 1 Air Force Station"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-900 focus:outline-hidden focus:border-purple-600"
                />
              </div>

              <div>
                <label className="font-bold text-slate-700 block mb-1">School Code *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. KVN-PUN"
                  value={code}
                  onChange={(e) => setCode(e.target.value)}
                  className="w-full p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-900 font-mono uppercase focus:outline-hidden focus:border-purple-600"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div>
                <label className="font-bold text-slate-700 block mb-1">City / District *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Pune"
                  value={city}
                  onChange={(e) => setCity(e.target.value)}
                  className="w-full p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-900 focus:outline-hidden focus:border-purple-600"
                />
              </div>

              <div>
                <label className="font-bold text-slate-700 block mb-1">State *</label>
                <select
                  value={state}
                  onChange={(e) => setState(e.target.value)}
                  className="w-full p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-900 focus:outline-hidden focus:border-purple-600"
                >
                  <option value="Maharashtra">Maharashtra</option>
                  <option value="Madhya Pradesh">Madhya Pradesh</option>
                  <option value="Gujarat">Gujarat</option>
                  <option value="Haryana">Haryana</option>
                  <option value="Karnataka">Karnataka</option>
                  <option value="Rajasthan">Rajasthan</option>
                  <option value="Tamil Nadu">Tamil Nadu</option>
                </select>
              </div>

              <div>
                <label className="font-bold text-slate-700 block mb-1">PIN Code</label>
                <input
                  type="text"
                  placeholder="e.g. 411001"
                  value={pinCode}
                  onChange={(e) => setPinCode(e.target.value)}
                  className="w-full p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-900 focus:outline-hidden focus:border-purple-600"
                />
              </div>
            </div>
          </div>

          {/* Section 2: Leadership & Coordinators */}
          <div className="space-y-3 pt-2 border-t border-slate-100">
            <h4 className="font-extrabold text-slate-800 uppercase tracking-wider text-[11px] flex items-center gap-1.5">
              <User className="w-3.5 h-3.5 text-purple-600" />
              2. Campus Leadership & Faculty
            </h4>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div>
                <label className="font-bold text-slate-700 block mb-1">Principal Name *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Dr. Rajesh M. Joshi"
                  value={principalName}
                  onChange={(e) => setPrincipalName(e.target.value)}
                  className="w-full p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-900 focus:outline-hidden focus:border-purple-600"
                />
              </div>

              <div>
                <label className="font-bold text-slate-700 block mb-1">Principal Email</label>
                <div className="relative">
                  <Mail className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                  <input
                    type="email"
                    placeholder="e.g. principal@kvnpune.edu.in"
                    value={principalEmail}
                    onChange={(e) => setPrincipalEmail(e.target.value)}
                    className="w-full pl-8 p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-900 focus:outline-hidden focus:border-purple-600"
                  />
                </div>
              </div>

              <div>
                <label className="font-bold text-slate-700 block mb-1">Principal Phone</label>
                <div className="relative">
                  <Phone className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                  <input
                    type="text"
                    placeholder="e.g. +91 98220 11223"
                    value={principalPhone}
                    onChange={(e) => setPrincipalPhone(e.target.value)}
                    className="w-full pl-8 p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-900 focus:outline-hidden focus:border-purple-600"
                  />
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="font-bold text-slate-700 block mb-1">Faculty Coordinator Name *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Prof. Sneha Deshmukh (M.Sc. Chemistry)"
                  value={facultyName}
                  onChange={(e) => setFacultyName(e.target.value)}
                  className="w-full p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-900 focus:outline-hidden focus:border-purple-600"
                />
              </div>

              <div>
                <label className="font-bold text-slate-700 block mb-1">Faculty Contact Phone</label>
                <div className="relative">
                  <Phone className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                  <input
                    type="text"
                    placeholder="e.g. +91 98901 23456"
                    value={facultyPhone}
                    onChange={(e) => setFacultyPhone(e.target.value)}
                    className="w-full pl-8 p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-900 focus:outline-hidden focus:border-purple-600"
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Section 3: Lab Pipeline Status & Partner */}
          <div className="space-y-3 pt-2 border-t border-slate-100">
            <h4 className="font-extrabold text-slate-800 uppercase tracking-wider text-[11px] flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5 text-purple-600" />
              3. Operational Status & Partner Assignment
            </h4>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="font-bold text-slate-700 block mb-1">Enabling Partner</label>
                <select
                  value={partnerId}
                  onChange={(e) => setPartnerId(e.target.value)}
                  className="w-full p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-900 focus:outline-hidden focus:border-purple-600"
                >
                  {partners.map(p => (
                    <option key={p.id} value={p.id}>{p.name} ({p.region})</option>
                  ))}
                  <option value="PARTNER-01">GreenHorizon AgriEd Foundation (Zone 4)</option>
                </select>
              </div>

              <div>
                <label className="font-bold text-slate-700 block mb-1">Initial Cohort Status</label>
                <select
                  value={status}
                  onChange={(e) => setStatus(e.target.value as SchoolStatus)}
                  className="w-full p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-900 font-bold focus:outline-hidden focus:border-purple-600"
                >
                  <option value="Running">Running (Active Cohort • Day 1)</option>
                  <option value="Lab_Setup">Lab Setup (Hardware & Space Audit)</option>
                  <option value="Eligibility_Check">Eligibility Check (MOU Review)</option>
                </select>
              </div>
            </div>

            <div className="p-3 bg-purple-50/70 border border-purple-200 rounded-2xl text-[11px] text-purple-950 flex items-start gap-2">
              <CheckCircle2 className="w-4 h-4 text-purple-700 shrink-0 mt-0.5" />
              <p>
                <strong>Automatic Real-Time Provisioning:</strong> Saving this school will automatically seed <strong>18 student scientists across 5 micro-teams</strong> (Soil Explorers, Earth Guardians, Carbon Trackers, Bio Innovators, Agro Scientists). You will be able to log in as this school's Principal or Faculty immediately!
              </p>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="pt-3 border-t border-slate-100 flex items-center justify-end gap-2.5">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 border border-slate-200 text-slate-600 hover:bg-slate-50 rounded-xl font-bold transition-colors cursor-pointer"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isSubmitting}
              className="px-5 py-2 rounded-xl bg-purple-800 hover:bg-purple-900 text-white font-bold shadow-md transition-colors flex items-center gap-1.5 cursor-pointer"
            >
              <CheckCircle2 className="w-4 h-4" />
              <span>{isSubmitting ? 'Onboarding...' : 'Onboard School Lab'}</span>
            </button>
          </div>

        </form>

      </div>
    </div>
  );
};
