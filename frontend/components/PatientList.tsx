"use client";

import React, { useState } from "react";
import {
  Search,
  UserPlus,
  FileText,
  Stethoscope,
  Filter,
  CheckCircle2,
  AlertCircle,
  Eye,
  IndianRupee,
  Clock,
  CreditCard
} from "lucide-react";

interface PatientListProps {
  roleKey?: "doctor" | "receptionist" | "patient" | "super_admin";
  onOpenRegister: () => void;
  onOpenConsultation: (patient: any) => void;
  onOpenInvoice: (patient: any) => void;
}

export function PatientList({
  roleKey = "receptionist",
  onOpenRegister,
  onOpenConsultation,
  onOpenInvoice
}: PatientListProps) {
  const [searchTerm, setSearchTerm] = useState("");

  const samplePatients = [
    {
      id: "pt-1",
      fileNumber: "FILE-0101",
      clinicPatientId: "KHO-00101",
      globalPatientId: "AS-PAT-000101",
      name: "Ghulam Hassan Dar",
      phone: "+91 9419099887",
      age: 58,
      gender: "Male",
      city: "Lal Bazar, Srinagar",
      balance: 0,
      consultationCase: "CASE20261118-01",
      treatmentCase: "TREAT2026-004",
      createdDate: "18-11-2026",
      status: "Consulted"
    },
    {
      id: "pt-2",
      fileNumber: "FILE-0102",
      clinicPatientId: "KHO-00102",
      globalPatientId: "AS-PAT-000102",
      name: "Saima Bano",
      phone: "+91 9906123456",
      age: 34,
      gender: "Female",
      city: "Rajbagh, Srinagar",
      balance: 600,
      consultationCase: null,
      treatmentCase: null,
      createdDate: "18-11-2026",
      status: "Waiting"
    },
    {
      id: "pt-3",
      fileNumber: "FILE-0103",
      clinicPatientId: "KHO-00103",
      globalPatientId: "AS-PAT-000103",
      name: "Tariq Ahmad Bhat",
      phone: "+91 9419055443",
      age: 46,
      gender: "Male",
      city: "Nowhatta, Downtown",
      balance: 0,
      consultationCase: "CASE20261117-08",
      treatmentCase: null,
      createdDate: "17-11-2026",
      status: "Completed"
    },
    {
      id: "pt-4",
      fileNumber: "FILE-0104",
      clinicPatientId: "KHO-00104",
      globalPatientId: "AS-PAT-000104",
      name: "Zahida Parveen",
      phone: "+91 9419077665",
      age: 29,
      gender: "Female",
      city: "Karan Nagar, Srinagar",
      balance: 350,
      consultationCase: null,
      treatmentCase: null,
      createdDate: "16-11-2026",
      status: "Scheduled"
    }
  ];

  const filteredPatients = samplePatients.filter(
    (p) =>
      p.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      p.fileNumber.toLowerCase().includes(searchTerm.toLowerCase()) ||
      p.clinicPatientId.toLowerCase().includes(searchTerm.toLowerCase()) ||
      p.phone.includes(searchTerm)
  );

  return (
    <div className="p-6 space-y-6 max-w-7xl mx-auto">
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
            <span>{roleKey === "doctor" ? "Authorized Patient Profiles" : "Patient Registration & File Records"}</span>
            <span className="text-xs px-2.5 py-0.5 rounded-full bg-teal-100 text-teal-800 font-semibold">
              Branch: Main (Karan Nagar)
            </span>
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            {roleKey === "doctor"
              ? "Clinical view: open authorized patient profiles, review histories, and write digital prescriptions."
              : "Receptionist fast desk: check global identity, assign clinic file numbers, manage balances, and book visits."}
          </p>
        </div>

        {roleKey === "receptionist" && (
          <button
            onClick={onOpenRegister}
            className="px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white text-xs font-semibold rounded-xl shadow-xs transition flex items-center gap-2"
          >
            <UserPlus className="w-4 h-4" />
            <span>+ Register New Patient</span>
          </button>
        )}
      </div>

      {/* Filter and Search Bar */}
      <div className="bg-white rounded-2xl p-4 border border-slate-200/80 shadow-xs flex flex-col sm:flex-row items-center justify-between gap-3">
        <div className="relative w-full sm:w-96">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search by name, file #, patient ID or phone..."
            className="w-full pl-9 pr-3 py-2 rounded-xl border border-slate-200 text-xs bg-slate-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500"
          />
        </div>

        <div className="flex items-center gap-2 w-full sm:w-auto justify-end">
          <span className="text-xs text-slate-500 font-medium">
            Showing <strong className="text-slate-800">{filteredPatients.length}</strong> patients
          </span>
        </div>
      </div>

      {/* Patient Table Matching Image 2 */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-600 font-semibold border-b border-slate-200">
              <tr>
                <th className="py-3 px-4 w-12 text-center">#</th>
                <th className="py-3 px-4">File Number</th>
                <th className="py-3 px-4">Balance</th>
                <th className="py-3 px-4">Patient Name</th>
                <th className="py-3 px-3 text-center">Age/Sex</th>
                <th className="py-3 px-4">Location (City)</th>
                <th className="py-3 px-4 text-center">Consultation</th>
                <th className="py-3 px-4 text-center">Treatment</th>
                <th className="py-3 px-4">Created</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              {filteredPatients.map((p, index) => (
                <tr key={p.id} className="hover:bg-teal-50/40 transition">
                  {/* # */}
                  <td className="py-3 px-4 text-center font-medium text-slate-400">{index + 1}</td>

                  {/* File Number */}
                  <td className="py-3 px-4">
                    <span className="font-mono font-semibold text-slate-900 bg-slate-100 px-2 py-0.5 rounded text-[11px]">
                      {p.fileNumber}
                    </span>
                    <p className="text-[10px] text-teal-700 font-mono mt-0.5">{p.clinicPatientId}</p>
                  </td>

                  {/* Balance */}
                  <td className="py-3 px-4 font-semibold">
                    {p.balance > 0 ? (
                      <span className="text-rose-600 bg-rose-50 px-2 py-0.5 rounded">
                        ₹{p.balance}
                      </span>
                    ) : (
                      <span className="text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">
                        ₹0 (Clear)
                      </span>
                    )}
                  </td>

                  {/* Patient Name */}
                  <td className="py-3 px-4">
                    <div className="flex items-center gap-2.5">
                      <div className="w-8 h-8 rounded-full bg-teal-100 text-teal-800 font-bold flex items-center justify-center text-xs shrink-0">
                        {p.name.split(" ").map((n) => n[0]).slice(0, 2).join("")}
                      </div>
                      <div>
                        <p className="font-semibold text-slate-900">{p.name}</p>
                        <p className="text-[11px] text-slate-400">{p.phone}</p>
                      </div>
                    </div>
                  </td>

                  {/* Age/Sex */}
                  <td className="py-3 px-3 text-center">
                    <span className="text-slate-800 font-medium">{p.age}</span>
                    <span className="text-slate-400 text-[11px]"> / {p.gender.charAt(0)}</span>
                  </td>

                  {/* City */}
                  <td className="py-3 px-4 text-slate-600">{p.city}</td>

                  {/* Consultation Column */}
                  <td className="py-3 px-4 text-center">
                    {p.consultationCase ? (
                      <span className="px-2 py-1 bg-sky-50 text-sky-700 border border-sky-200 rounded font-mono text-[11px] font-medium">
                        {p.consultationCase}
                      </span>
                    ) : (
                      <button
                        onClick={() => onOpenConsultation(p)}
                        className="w-7 h-7 rounded-lg bg-teal-50 hover:bg-teal-100 text-brand-700 font-bold flex items-center justify-center mx-auto transition"
                        title="Start Consultation"
                      >
                        +
                      </button>
                    )}
                  </td>

                  {/* Treatment Column */}
                  <td className="py-3 px-4 text-center">
                    {p.treatmentCase ? (
                      <span className="px-2 py-1 bg-emerald-50 text-emerald-700 border border-emerald-200 rounded font-mono text-[11px] font-medium">
                        {p.treatmentCase}
                      </span>
                    ) : (
                      <button
                        className="w-7 h-7 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-500 font-bold flex items-center justify-center mx-auto transition"
                        title="Add Treatment"
                      >
                        +
                      </button>
                    )}
                  </td>

                  {/* Created Date */}
                  <td className="py-3 px-4 text-slate-500 text-[11px] font-mono">{p.createdDate}</td>

                  {/* Actions (Role-Scoped) */}
                  <td className="py-3 px-4 text-right">
                    <div className="flex items-center justify-end gap-1.5">
                      {roleKey === "receptionist" && (
                        <button
                          onClick={() => onOpenInvoice(p)}
                          className="p-1.5 rounded-lg hover:bg-slate-100 text-slate-500 hover:text-brand-600 transition"
                          title="Create Bill / Invoice"
                        >
                          <CreditCard className="w-4 h-4" />
                        </button>
                      )}
                      {roleKey === "doctor" && (
                        <button
                          onClick={() => onOpenConsultation(p)}
                          className="p-1.5 rounded-lg hover:bg-slate-100 text-slate-500 hover:text-brand-600 transition"
                          title="Open Clinical Rx"
                        >
                          <Stethoscope className="w-4 h-4" />
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
