"use client";

import React, { useState } from "react";
import { X, Search, CheckCircle2, Smartphone, ShieldCheck, UserCheck, AlertTriangle } from "lucide-react";

interface PatientRegistrationModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

export function PatientRegistrationModal({
  isOpen,
  onClose,
  onSuccess
}: PatientRegistrationModalProps) {
  const [phoneNumber, setPhoneNumber] = useState("9419088776");
  const [fullName, setFullName] = useState("");
  const [gender, setGender] = useState("Male");
  const [age, setAge] = useState("42");
  const [address, setAddress] = useState("Karan Nagar, Srinagar");
  const [complaint, setComplaint] = useState("Severe knee pain and stiffness");
  const [autoAppointment, setAutoAppointment] = useState(true);

  const [lookupStatus, setLookupStatus] = useState<"idle" | "checking" | "found" | "new">("idle");
  const [registeredResult, setRegisteredResult] = useState<any>(null);

  if (!isOpen) return null;

  const handleLookup = () => {
    setLookupStatus("checking");
    setTimeout(() => {
      if (phoneNumber === "9419099887") {
        // Ghulam Hassan Dar already registered
        setLookupStatus("found");
        setFullName("Ghulam Hassan Dar");
        setAddress("Lal Bazar, Srinagar");
      } else {
        // New patient
        setLookupStatus("new");
        if (!fullName) setFullName("Showkat Ahmad Wani");
      }
    }, 400);
  };

  const handleRegister = (e: React.FormEvent) => {
    e.preventDefault();
    const result = {
      globalPatientId: "AS-PAT-000105",
      clinicPatientId: "KHO-00105",
      fileNumber: "FILE-0105",
      tokenNumber: 3,
      smsStatus: "DELIVERED"
    };
    setRegisteredResult(result);
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl w-full max-w-xl shadow-2xl border border-slate-200 overflow-hidden animate-in fade-in zoom-in-95 duration-150">
        {/* Header */}
        <div className="px-6 py-4 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
          <div>
            <h3 className="font-bold text-base text-slate-900">
              Receptionist Patient Registration
            </h3>
            <p className="text-xs text-slate-500">
              Kashmir Health Oasis Clinic &bull; Unified Identity Verification
            </p>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-200 transition"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {registeredResult ? (
          /* Success Screen */
          <div className="p-6 text-center space-y-4">
            <div className="w-14 h-14 bg-emerald-100 text-emerald-600 rounded-full flex items-center justify-center mx-auto">
              <CheckCircle2 className="w-8 h-8" />
            </div>
            <div>
              <h4 className="text-lg font-bold text-slate-900">Patient Successfully Registered</h4>
              <p className="text-xs text-slate-500">SMS notification delivered with clinic patient ID &amp; app link.</p>
            </div>

            <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-left grid grid-cols-2 gap-3 text-xs">
              <div>
                <span className="text-slate-400 block text-[10px] uppercase font-bold">Unified Global Health ID</span>
                <span className="font-mono font-bold text-slate-800">{registeredResult.globalPatientId}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px] uppercase font-bold">Clinic Patient ID</span>
                <span className="font-mono font-bold text-brand-700">{registeredResult.clinicPatientId}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px] uppercase font-bold">Clinic File Number</span>
                <span className="font-mono text-slate-800">{registeredResult.fileNumber}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px] uppercase font-bold">Live Queue Token</span>
                <span className="font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">
                  Token #{registeredResult.tokenNumber} (Waiting)
                </span>
              </div>
            </div>

            <div className="p-3 bg-teal-50 border border-teal-200 rounded-xl text-left text-xs text-teal-800 flex items-start gap-2">
              <Smartphone className="w-4 h-4 text-brand-600 shrink-0 mt-0.5" />
              <span>
                <strong>DLT SMS Sent:</strong> &ldquo;Welcome to ASAL SEHAT. Registration at Kashmir Health Oasis complete. Patient ID: {registeredResult.clinicPatientId}. Download app to view prescriptions.&rdquo;
              </span>
            </div>

            <button
              onClick={() => {
                setRegisteredResult(null);
                onSuccess();
                onClose();
              }}
              className="w-full py-2.5 bg-brand-600 hover:bg-brand-700 text-white rounded-xl text-xs font-semibold shadow-xs transition"
            >
              Done &amp; Return to Desk
            </button>
          </div>
        ) : (
          /* Registration Form */
          <form onSubmit={handleRegister} className="p-6 space-y-4">
            {/* Phone Check Box */}
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-700">Patient Mobile Number (10 Digits)</label>
              <div className="flex gap-2">
                <div className="relative flex-1">
                  <span className="absolute left-3 top-1/2 -translate-y-1/2 text-xs font-semibold text-slate-400">
                    +91
                  </span>
                  <input
                    type="tel"
                    required
                    value={phoneNumber}
                    onChange={(e) => setPhoneNumber(e.target.value)}
                    placeholder="94190XXXXX"
                    className="w-full pl-12 pr-3 py-2 rounded-xl border border-slate-200 text-xs bg-slate-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 font-mono"
                  />
                </div>
                <button
                  type="button"
                  onClick={handleLookup}
                  className="px-4 py-2 bg-slate-800 hover:bg-slate-900 text-white text-xs font-semibold rounded-xl transition flex items-center gap-1.5 shrink-0"
                >
                  <Search className="w-3.5 h-3.5" />
                  <span>Check Phone</span>
                </button>
              </div>
            </div>

            {/* Verification Status Banner */}
            {lookupStatus === "found" && (
              <div className="p-2.5 bg-amber-50 border border-amber-200 rounded-xl text-xs text-amber-800 flex items-center gap-2">
                <UserCheck className="w-4 h-4 text-amber-600 shrink-0" />
                <span>Unified account found: <strong>{fullName}</strong>. Creating local file for Kashmir Health Oasis.</span>
              </div>
            )}
            {lookupStatus === "new" && (
              <div className="p-2.5 bg-teal-50 border border-teal-200 rounded-xl text-xs text-teal-800 flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-teal-600 shrink-0" />
                <span>New patient. Unified ASAL SEHAT account will be generated automatically.</span>
              </div>
            )}

            {/* Demographics */}
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1">
                <label className="text-xs font-semibold text-slate-700">Full Name</label>
                <input
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="e.g. Showkat Ahmad Wani"
                  className="w-full px-3 py-2 rounded-xl border border-slate-200 text-xs bg-slate-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-2">
                <div className="space-y-1">
                  <label className="text-xs font-semibold text-slate-700">Gender</label>
                  <select
                    value={gender}
                    onChange={(e) => setGender(e.target.value)}
                    className="w-full px-2 py-2 rounded-xl border border-slate-200 text-xs bg-slate-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500"
                  >
                    <option>Male</option>
                    <option>Female</option>
                    <option>Other</option>
                  </select>
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-semibold text-slate-700">Age</label>
                  <input
                    type="number"
                    value={age}
                    onChange={(e) => setAge(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-200 text-xs bg-slate-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500"
                  />
                </div>
              </div>
            </div>

            <div className="space-y-1">
              <label className="text-xs font-semibold text-slate-700">Residential Address (Srinagar / J&amp;K)</label>
              <input
                type="text"
                value={address}
                onChange={(e) => setAddress(e.target.value)}
                placeholder="Locality, Tehsil, District"
                className="w-full px-3 py-2 rounded-xl border border-slate-200 text-xs bg-slate-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500"
              />
            </div>

            {/* Quick Visit & Queue Options */}
            <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 space-y-2">
              <div className="flex items-center justify-between">
                <label className="text-xs font-semibold text-slate-800 flex items-center gap-1.5 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={autoAppointment}
                    onChange={(e) => setAutoAppointment(e.target.checked)}
                    className="rounded text-brand-600 focus:ring-brand-500"
                  />
                  <span>Create instant Walk-in Visit &amp; Token</span>
                </label>
                <span className="text-[11px] font-semibold text-brand-700">Dr. Farooq Ahmad Lone</span>
              </div>

              {autoAppointment && (
                <input
                  type="text"
                  value={complaint}
                  onChange={(e) => setComplaint(e.target.value)}
                  placeholder="Chief complaint / Reason for visit"
                  className="w-full px-3 py-1.5 rounded-lg border border-slate-200 text-xs bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500"
                />
              )}
            </div>

            {/* Submit Button */}
            <div className="pt-2 flex items-center justify-end gap-2">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2 rounded-xl text-xs font-medium text-slate-600 hover:bg-slate-100 transition"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-5 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-xl text-xs font-semibold shadow-xs transition"
              >
                Complete Registration
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}

