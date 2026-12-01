"use client";

import React from "react";
import {
  LayoutDashboard,
  CalendarDays,
  UserPlus,
  Stethoscope,
  FileText,
  CreditCard,
  FlaskConical,
  Smartphone,
  ShieldCheck,
  HeartPulse,
  LogOut
} from "lucide-react";

export type RoleKey = "doctor" | "receptionist" | "patient" | "super_admin";

interface SidebarProps {
  currentTab: string;
  setCurrentTab: (tab: string) => void;
  roleKey: RoleKey;
  userRole: string;
  clinicName: string;
}

export function Sidebar({ currentTab, setCurrentTab, roleKey, userRole, clinicName }: SidebarProps) {
  const allNavItems = [
    // Doctor-only views
    { id: "doctor-workspace", label: "Doctor Queue & OPD", icon: Stethoscope, roles: ["doctor"] },
    { id: "consultations", label: "Authorized Patients", icon: CalendarDays, roles: ["doctor"] },
    { id: "prescriptions", label: "Digital Rx (ICD-10)", icon: FileText, roles: ["doctor"] },

    // Receptionist-only views
    { id: "dashboard", label: "Front-Desk Dashboard", icon: LayoutDashboard, roles: ["receptionist"] },
    { id: "patients", label: "Patient Registration", icon: UserPlus, roles: ["receptionist"] },
    { id: "billing", label: "Billing & Invoices", icon: CreditCard, roles: ["receptionist"] },

    // Shared clinical/lab dispatch (Doctor & Receptionist)
    { id: "labs", label: roleKey === "doctor" ? "Lab Reports" : "Lab Order Dispatch", icon: FlaskConical, roles: ["doctor", "receptionist"] },

    // Patient-only views
    { id: "patient-app", label: "Patient Portal", icon: HeartPulse, roles: ["patient"] },

    // Super-Admin-only views
    { id: "super-admin", label: "Platform Admin", icon: ShieldCheck, roles: ["super_admin"] },

    // Public portal accessible to Patient & Super Admin
    { id: "landing", label: "Public Website", icon: HeartPulse, roles: ["patient", "super_admin"] },
  ];

  const navItems = allNavItems.filter((item) => item.roles.includes(roleKey));

  const roleBadgeStyle: Record<RoleKey, string> = {
    doctor: "bg-teal-900/70 text-teal-300 border-teal-700/50",
    receptionist: "bg-sky-900/70 text-sky-300 border-sky-700/50",
    patient: "bg-emerald-900/70 text-emerald-300 border-emerald-700/50",
    super_admin: "bg-purple-900/70 text-purple-300 border-purple-700/50",
  };

  const contextLabel: Record<RoleKey, string> = {
    doctor: "Active Clinic Tenant",
    receptionist: "Active Clinic Tenant",
    patient: "Unified Patient Account",
    super_admin: "Platform Scope",
  };

  const contextValue: Record<RoleKey, string> = {
    doctor: clinicName || "Kashmir Health Oasis Clinic",
    receptionist: clinicName || "Kashmir Health Oasis Clinic",
    patient: "AS-PAT-000101 (Global)",
    super_admin: "All Clinics & Labs (India)",
  };

  return (
    <aside className="w-64 bg-sidebar-dark text-slate-200 flex flex-col justify-between shrink-0 min-h-screen border-r border-teal-900/40 shadow-xl">
      <div>
        {/* Brand Header */}
        <div className="p-5 flex items-center gap-3 border-b border-teal-950/60">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-brand-600 to-teal-400 flex items-center justify-center text-white shadow-lg shadow-teal-900/50">
            <HeartPulse className="w-6 h-6 animate-pulse" />
          </div>
          <div>
            <h1 className="font-bold text-lg tracking-tight text-white flex items-center gap-1.5">
              ASAL SEHAT
            </h1>
            <p className="text-[11px] text-teal-300/80 font-medium tracking-wide uppercase">
              Healthcare Ecosystem
            </p>
          </div>
        </div>

        {/* Role-Scoped Context */}
        <div className="px-4 py-3 mx-3 my-3 rounded-lg bg-sidebar-darker/70 border border-teal-800/30">
          <p className="text-[10px] font-semibold text-teal-400 uppercase tracking-wider">{contextLabel[roleKey]}</p>
          <p className="text-xs font-medium text-white truncate mt-0.5">{contextValue[roleKey]}</p>
          <span className={`inline-block px-1.5 py-0.5 mt-1.5 text-[10px] font-semibold rounded border ${roleBadgeStyle[roleKey]}`}>
            {userRole}
          </span>
        </div>

        {/* Role-Filtered Navigation Links */}
        <nav className="px-3 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = currentTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setCurrentTab(item.id)}
                className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all duration-150 ${
                  isActive
                    ? "bg-brand-600 text-white shadow-md shadow-brand-900/40 font-semibold"
                    : "text-slate-300 hover:bg-sidebar-active/60 hover:text-white"
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? "text-white" : "text-teal-400/80"}`} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      </div>

      {/* Footer Info */}
      <div className="p-4 border-t border-teal-950/60 text-xs text-slate-400 flex items-center justify-between">
        <div>
          <p className="text-slate-200 font-medium">Srinagar Hub v1.0</p>
          <p className="text-[10px] text-teal-500/80">J&amp;K, India</p>
        </div>
        <button
          onClick={() => alert("Logged out safely.")}
          title="Sign out"
          className="p-2 rounded-lg hover:bg-slate-800 text-slate-400 hover:text-rose-400 transition"
        >
          <LogOut className="w-4 h-4" />
        </button>
      </div>
    </aside>
  );
}
