"use client";

import React from "react";
import {
  Stethoscope,
  Users,
  CheckCircle2,
  Clock,
  FlaskConical,
  FileText,
  Calendar,
  PlayCircle
} from "lucide-react";

interface DoctorDashboardProps {
  doctorName: string;
  onStartConsultation: (patient: any) => void;
  onOpenNewRx: () => void;
}

export function DoctorDashboard({
  doctorName,
  onStartConsultation,
  onOpenNewRx
}: DoctorDashboardProps) {
  const waitingQueue = [
    {
      token: "#02",
      name: "Saima Bano",
      clinicPatientId: "KHO-00102",
      fileNumber: "FILE-0102",
      age: 34,
      gender: "Female",
      type: "Walk-in",
      complaint: "Chest palpitations and anxiety after mild exertion",
      waitTime: "12 mins",
      status: "Waiting"
    },
    {
      token: "#03",
      name: "Showkat Ahmad Wani",
      clinicPatientId: "KHO-00105",
      fileNumber: "FILE-0105",
      age: 42,
      gender: "Male",
      type: "Scheduled",
      complaint: "Follow-up for hypertension & lipid profile review",
      waitTime: "5 mins",
      status: "Checked In"
    },
    {
      token: "#04",
      name: "Zahida Parveen",
      clinicPatientId: "KHO-00104",
      fileNumber: "FILE-0104",
      age: 29,
      gender: "Female",
      type: "Scheduled",
      complaint: "Shortness of breath & fatigue",
      waitTime: "2 mins",
      status: "Scheduled"
    }
  ];

  return (
    <div className="p-6 space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-teal-100 text-teal-800 text-[11px] font-bold mb-1">
            <Stethoscope className="w-3.5 h-3.5" /> Doctor Clinical Workspace
          </span>
          <h2 className="text-2xl font-bold tracking-tight text-slate-900">
            {doctorName}
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Consultant Cardiologist &bull; Today&apos;s OP Queue, Clinical Notes &amp; Digital Prescriptions
          </p>
        </div>

        <button
          onClick={onOpenNewRx}
          className="px-4 py-2.5 bg-brand-600 hover:bg-brand-700 text-white text-xs font-semibold rounded-xl shadow-xs transition flex items-center gap-2"
        >
          <FileText className="w-4 h-4" />
          <span>+ Write Digital Prescription</span>
        </button>
      </div>

      {/* Doctor-Only Operational & Clinical KPIs */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500">Patients in Queue</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">3</p>
            <p className="text-[11px] text-amber-600 font-medium mt-1">Next: Token #02 (Saima Bano)</p>
          </div>
          <div className="w-11 h-11 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center">
            <Users className="w-5 h-5" />
          </div>
        </div>

        <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500">Completed Today</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">12</p>
            <p className="text-[11px] text-emerald-600 font-medium mt-1">12 prescriptions finalized</p>
          </div>
          <div className="w-11 h-11 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
            <CheckCircle2 className="w-5 h-5" />
          </div>
        </div>

        <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500">Lab Reports to Review</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">4</p>
            <p className="text-[11px] text-purple-600 font-medium mt-1">Valley PathLabs synced</p>
          </div>
          <div className="w-11 h-11 rounded-xl bg-purple-50 text-purple-600 flex items-center justify-center">
            <FlaskConical className="w-5 h-5" />
          </div>
        </div>

        <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500">OPD Session</p>
            <p className="text-lg font-bold text-slate-900 mt-1">10:00 &ndash; 1:30</p>
            <p className="text-[11px] text-brand-700 font-medium mt-1">Karan Nagar Main Clinic</p>
          </div>
          <div className="w-11 h-11 rounded-xl bg-teal-50 text-brand-600 flex items-center justify-center">
            <Calendar className="w-5 h-5" />
          </div>
        </div>
      </div>

      {/* Live Patient Queue for Doctor */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-xs overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-100 flex items-center justify-between">
          <div>
            <h3 className="font-bold text-sm text-slate-900">Live Consultation Queue</h3>
            <p className="text-xs text-slate-500">Click &ldquo;Start Consultation&rdquo; to open patient vitals, ICD-10 diagnosis, and Rx editor</p>
          </div>
          <span className="px-2.5 py-1 rounded-lg bg-emerald-50 text-emerald-700 text-xs font-semibold">
            Doctor Status: Available
          </span>
        </div>

        <div className="divide-y divide-slate-100">
          {waitingQueue.map((pt) => (
            <div key={pt.clinicPatientId} className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4 hover:bg-teal-50/30 transition">
              <div className="flex items-start gap-3.5">
                <div className="w-11 h-11 rounded-xl bg-slate-900 text-white font-mono font-bold text-xs flex items-center justify-center shrink-0">
                  {pt.token}
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <p className="font-bold text-sm text-slate-900">{pt.name}</p>
                    <span className="font-mono text-[11px] px-2 py-0.5 bg-slate-100 text-slate-700 rounded">
                      {pt.clinicPatientId}
                    </span>
                    <span className="text-[11px] px-2 py-0.5 bg-sky-50 text-sky-700 rounded font-medium">
                      {pt.type}
                    </span>
                  </div>
                  <p className="text-xs text-slate-600 mt-0.5">
                    {pt.age} yrs / {pt.gender} &bull; <span className="text-slate-800 font-medium">Chief Complaint:</span> {pt.complaint}
                  </p>
                  <p className="text-[11px] text-slate-400 flex items-center gap-1 mt-1">
                    <Clock className="w-3 h-3" /> Waiting {pt.waitTime} &bull; Status: {pt.status}
                  </p>
                </div>
              </div>

              <button
                onClick={() => onStartConsultation(pt)}
                className="px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white text-xs font-semibold rounded-xl shadow-xs transition flex items-center gap-1.5 shrink-0"
              >
                <PlayCircle className="w-4 h-4" />
                <span>Start Consultation &amp; Rx</span>
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
