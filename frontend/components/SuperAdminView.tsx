"use client";

import React, { useState } from "react";
import { ShieldCheck, Plus, X } from "lucide-react";

export function SuperAdminView() {
  const [clinics, setClinics] = useState([
    {
      id: "c1",
      name: "Kashmir Health Oasis Clinic",
      code: "KHO",
      location: "Karan Nagar, Srinagar",
      plan: "Premium",
      price: "₹3,499/mo",
      doctors: 4,
      patients: 1248,
      status: "Active & Verified"
    },
    {
      id: "c2",
      name: "Dalview Medical Care",
      code: "DMC",
      location: "Boulevard Road, Srinagar",
      plan: "Growth",
      price: "₹1,999/mo",
      doctors: 2,
      patients: 412,
      status: "Active & Verified"
    }
  ]);

  const [showAddForm, setShowAddForm] = useState(false);
  const [newName, setNewName] = useState("");
  const [newCode, setNewCode] = useState("");
  const [newLocation, setNewLocation] = useState("Rajbagh, Srinagar");
  const [newPlan, setNewPlan] = useState("Growth");

  const planPrices: Record<string, string> = {
    Basic: "₹1,000/mo",
    Growth: "₹1,999/mo",
    Premium: "₹3,499/mo"
  };

  const planNumeric: Record<string, number> = {
    Basic: 1000,
    Growth: 1999,
    Premium: 3499
  };

  const totalMrr = clinics.reduce((sum, c) => sum + (planNumeric[c.plan] || 1999), 0);

  const handleAddClinic = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newName.trim() || !newCode.trim()) return;
    setClinics([
      {
        id: `c-${Date.now()}`,
        name: newName.trim(),
        code: newCode.trim().toUpperCase(),
        location: newLocation.trim(),
        plan: newPlan,
        price: planPrices[newPlan],
        doctors: 1,
        patients: 0,
        status: "Active & Verified"
      },
      ...clinics
    ]);
    setNewName("");
    setNewCode("");
    setShowAddForm(false);
  };

  return (
    <div className="p-6 space-y-6 max-w-7xl mx-auto">
      <div>
        <h2 className="text-xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
          <ShieldCheck className="w-5 h-5 text-brand-600" />
          <span>Platform Super-Admin Workspace</span>
        </h2>
        <p className="text-xs text-slate-500 mt-0.5">
          ASAL SEHAT Healthcare Operating System &bull; Multi-tenant management for Srinagar, J&amp;K and India
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs">
          <span className="text-xs font-medium text-slate-500">Total Clinics Onboarded</span>
          <p className="text-2xl font-bold text-slate-900 mt-1">{clinics.length}</p>
          <p className="text-[11px] text-emerald-600 font-medium mt-1">100% Verified in Srinagar</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs">
          <span className="text-xs font-medium text-slate-500">Monthly Recurring Revenue</span>
          <p className="text-2xl font-bold text-slate-900 mt-1">₹{totalMrr.toLocaleString()}</p>
          <p className="text-[11px] text-emerald-600 font-medium mt-1">From Clinic SaaS Subscriptions</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs">
          <span className="text-xs font-medium text-slate-500">Total Unified Patients</span>
          <p className="text-2xl font-bold text-slate-900 mt-1">1,660</p>
          <p className="text-[11px] text-brand-700 font-medium mt-1">Single Identity Network</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs">
          <span className="text-xs font-medium text-slate-500">Partner Diagnostic Labs</span>
          <p className="text-2xl font-bold text-slate-900 mt-1">1</p>
          <p className="text-[11px] text-purple-600 font-medium mt-1">Valley PathLabs &amp; Diagnostic</p>
        </div>
      </div>

      {/* Clinic Onboarding & Subscriptions */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="font-semibold text-sm text-slate-900">Registered Clinics in Srinagar</h3>
          <button
            onClick={() => setShowAddForm(!showAddForm)}
            className="px-3 py-1.5 bg-brand-600 hover:bg-brand-700 text-white rounded-xl text-xs font-semibold shadow-xs transition flex items-center gap-1"
          >
            {showAddForm ? <X className="w-3.5 h-3.5" /> : <Plus className="w-3.5 h-3.5" />}
            <span>{showAddForm ? "Close" : "Onboard New Clinic"}</span>
          </button>
        </div>

        {showAddForm && (
          <form onSubmit={handleAddClinic} className="p-4 rounded-xl bg-slate-50 border border-slate-200 grid grid-cols-1 sm:grid-cols-5 gap-3 text-xs items-end">
            <div className="sm:col-span-2 space-y-1">
              <label className="font-semibold text-slate-700">Clinic Name</label>
              <input
                type="text"
                required
                value={newName}
                onChange={(e) => setNewName(e.target.value)}
                placeholder="e.g. Chinar Polyclinic"
                className="w-full px-3 py-1.5 rounded-lg border border-slate-200 bg-white"
              />
            </div>
            <div className="space-y-1">
              <label className="font-semibold text-slate-700">Prefix Code</label>
              <input
                type="text"
                required
                maxLength={5}
                value={newCode}
                onChange={(e) => setNewCode(e.target.value)}
                placeholder="CHN"
                className="w-full px-3 py-1.5 rounded-lg border border-slate-200 bg-white font-mono uppercase"
              />
            </div>
            <div className="space-y-1">
              <label className="font-semibold text-slate-700">Plan</label>
              <select
                value={newPlan}
                onChange={(e) => setNewPlan(e.target.value)}
                className="w-full px-2 py-1.5 rounded-lg border border-slate-200 bg-white"
              >
                <option value="Basic">Basic (₹1,000)</option>
                <option value="Growth">Growth (₹1,999)</option>
                <option value="Premium">Premium (₹3,499)</option>
              </select>
            </div>
            <button
              type="submit"
              className="py-1.5 px-4 bg-brand-600 hover:bg-brand-700 text-white rounded-lg font-semibold"
            >
              Save Clinic
            </button>
          </form>
        )}

        <div className="divide-y divide-slate-100 text-xs">
          {clinics.map((c) => (
            <div key={c.id} className="py-3 flex items-center justify-between">
              <div>
                <p className="font-bold text-slate-900 text-sm">{c.name}</p>
                <p className="text-slate-500 text-[11px]">{c.location} &bull; Code: {c.code}</p>
              </div>
              <div className="flex items-center gap-4">
                <div className="text-right">
                  <span className="px-2 py-0.5 rounded font-bold text-[10px] bg-teal-100 text-brand-800">
                    {c.plan} ({c.price})
                  </span>
                  <p className="text-[10px] text-slate-400 mt-0.5">{c.patients} patients &bull; {c.doctors} doctors</p>
                </div>
                <span className="px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 text-[10px] font-semibold">
                  {c.status}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
