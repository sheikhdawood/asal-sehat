"use client";

import React from "react";
import { Search, Bell, Building2, ChevronDown, FileText, ShieldCheck, Smartphone, UserPlus } from "lucide-react";
import type { RoleKey } from "./Sidebar";

export interface RoleProfile {
  name: string;
  role: string;
  roleKey: RoleKey;
  defaultTab: string;
}

interface NavbarProps {
  currentClinic: string;
  setCurrentClinic: (clinic: string) => void;
  currentUser: RoleProfile;
  onSelectRole: (profile: RoleProfile) => void;
  onQuickRegister: () => void;
  onQuickRx: () => void;
}

export function Navbar({
  currentClinic,
  setCurrentClinic,
  currentUser,
  onSelectRole,
  onQuickRegister,
  onQuickRx
}: NavbarProps) {
  const clinics = [
    { id: "kho", name: "Kashmir Health Oasis Clinic (Karan Nagar)", code: "KHO" },
    { id: "dmc", name: "Dalview Medical Care (Boulevard Road)", code: "DMC" }
  ];

  const roleProfiles: RoleProfile[] = [
    { name: "Dr. Farooq Ahmad Lone", role: "Doctor (Cardiologist)", roleKey: "doctor", defaultTab: "doctor-workspace" },
    { name: "Aasia Jan", role: "Receptionist", roleKey: "receptionist", defaultTab: "dashboard" },
    { name: "Ghulam Hassan Dar", role: "Patient", roleKey: "patient", defaultTab: "patient-app" },
    { name: "Platform Super Admin", role: "Super Admin", roleKey: "super_admin", defaultTab: "super-admin" }
  ];

  const isClinicUser = currentUser.roleKey === "doctor" || currentUser.roleKey === "receptionist";

  return (
    <header className="h-16 bg-white border-b border-slate-200 px-6 flex items-center justify-between shadow-xs shrink-0">
      {/* Left: Role-Appropriate Context & Search */}
      <div className="flex items-center gap-4">
        {isClinicUser ? (
          <div className="relative group">
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50/80 text-xs font-medium text-slate-700 hover:bg-slate-100 transition cursor-pointer">
              <Building2 className="w-3.5 h-3.5 text-brand-600" />
              <span className="font-semibold">{currentClinic}</span>
              <ChevronDown className="w-3 h-3 text-slate-400" />
            </div>
            <div className="absolute top-full left-0 mt-1 w-72 bg-white rounded-xl shadow-xl border border-slate-200 py-1.5 hidden group-hover:block z-50">
              <p className="px-3 py-1 text-[10px] uppercase font-bold text-slate-400">Switch Clinic Tenant</p>
              {clinics.map((c) => (
                <button
                  key={c.id}
                  onClick={() => setCurrentClinic(c.name)}
                  className="w-full text-left px-3 py-2 text-xs hover:bg-teal-50 hover:text-brand-700 flex items-center justify-between"
                >
                  <span>{c.name}</span>
                  <span className="px-1.5 py-0.5 text-[10px] bg-slate-100 rounded text-slate-600 font-mono">{c.code}</span>
                </button>
              ))}
            </div>
          </div>
        ) : currentUser.roleKey === "patient" ? (
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-emerald-50 border border-emerald-200 text-xs font-semibold text-emerald-800">
            <Smartphone className="w-3.5 h-3.5 text-emerald-600" />
            <span>Patient Portal &bull; Health ID: AS-PAT-000101</span>
          </div>
        ) : (
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-purple-50 border border-purple-200 text-xs font-semibold text-purple-800">
            <ShieldCheck className="w-3.5 h-3.5 text-purple-600" />
            <span>ASAL SEHAT Platform Administration (Pan-India)</span>
          </div>
        )}

        {isClinicUser && (
          <div className="relative w-72 hidden lg:block">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search patients by name, mobile, or ID..."
              className="w-full pl-9 pr-3 py-1.5 rounded-lg border border-slate-200 text-xs bg-slate-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 transition"
            />
          </div>
        )}
      </div>

      {/* Right: Role-Specific Primary Action + Persona Switcher */}
      <div className="flex items-center gap-3">
        {currentUser.roleKey === "receptionist" && (
          <button
            onClick={onQuickRegister}
            className="px-3.5 py-1.5 bg-brand-600 hover:bg-brand-700 text-white text-xs font-semibold rounded-lg shadow-sm transition flex items-center gap-1.5"
          >
            <UserPlus className="w-3.5 h-3.5" />
            <span>Quick Register</span>
          </button>
        )}

        {currentUser.roleKey === "doctor" && (
          <button
            onClick={onQuickRx}
            className="px-3.5 py-1.5 bg-brand-600 hover:bg-brand-700 text-white text-xs font-semibold rounded-lg shadow-sm transition flex items-center gap-1.5"
          >
            <FileText className="w-3.5 h-3.5" />
            <span>New Digital Rx</span>
          </button>
        )}

        {/* Notifications */}
        <div className="relative">
          <button className="p-2 rounded-lg text-slate-500 hover:bg-slate-100 hover:text-slate-800 transition relative">
            <Bell className="w-4 h-4" />
            <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-emerald-500 ring-2 ring-white"></span>
          </button>
        </div>

        <div className="h-6 w-px bg-slate-200"></div>

        {/* Role Persona Switcher */}
        <div className="relative group">
          <div className="flex items-center gap-2.5 px-2.5 py-1.5 rounded-lg hover:bg-slate-100 transition cursor-pointer">
            <div className="w-8 h-8 rounded-full bg-brand-100 text-brand-700 font-bold flex items-center justify-center text-xs border border-brand-200">
              {currentUser.name.charAt(0)}
            </div>
            <div className="text-left hidden md:block">
              <p className="text-xs font-semibold text-slate-800 leading-tight">{currentUser.name}</p>
              <p className="text-[10px] text-brand-700 font-medium leading-tight">{currentUser.role}</p>
            </div>
            <ChevronDown className="w-3.5 h-3.5 text-slate-400" />
          </div>

          <div className="absolute top-full right-0 mt-1 w-64 bg-white rounded-xl shadow-xl border border-slate-200 py-1.5 hidden group-hover:block z-50">
            <p className="px-3 py-1 text-[10px] uppercase font-bold text-slate-400">Switch Role View</p>
            {roleProfiles.map((p) => {
              const active = p.roleKey === currentUser.roleKey;
              return (
                <button
                  key={p.name}
                  onClick={() => onSelectRole(p)}
                  className={`w-full text-left px-3 py-2 text-xs hover:bg-teal-50 hover:text-brand-700 flex items-center justify-between ${
                    active ? "bg-teal-50/70 font-semibold" : ""
                  }`}
                >
                  <div>
                    <p className="font-medium text-slate-800">{p.name}</p>
                    <p className="text-[10px] text-slate-500">{p.role}</p>
                  </div>
                  {active && <span className="w-2 h-2 rounded-full bg-brand-600"></span>}
                </button>
              );
            })}
          </div>
        </div>
      </div>
    </header>
  );
}
