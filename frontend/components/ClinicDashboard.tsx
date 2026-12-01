"use client";

import React, { useState } from "react";
import {
  Users,
  IndianRupee,
  CheckCircle2,
  Activity,
  Calendar,
  Clock,
  ArrowUpRight,
  PlusCircle,
  FileText,
  CreditCard,
  ChevronRight,
  TrendingUp,
  Sparkles
} from "lucide-react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar
} from "recharts";

interface ClinicDashboardProps {
  onOpenNewPrescription: () => void;
  onOpenQuickRegister: () => void;
  onOpenNewInvoice: () => void;
}

export function ClinicDashboard({
  onOpenNewPrescription,
  onOpenQuickRegister,
  onOpenNewInvoice
}: ClinicDashboardProps) {
  const [selectedDate, setSelectedDate] = useState("18");

  // Sample weekly revenue data for Srinagar clinic
  const revenueData = [
    { day: "Mon", revenue: 14500, patients: 22 },
    { day: "Tue", revenue: 18200, patients: 28 },
    { day: "Wed", revenue: 16400, patients: 25 },
    { day: "Thu", revenue: 21000, patients: 34 },
    { day: "Fri", revenue: 24800, patients: 38 },
    { day: "Sat", revenue: 29500, patients: 45 },
    { day: "Sun", revenue: 11200, patients: 18 },
  ];

  const performanceData = [
    { cat: "Gen", value: 45 },
    { cat: "Cardio", value: 65 },
    { cat: "Diab", value: 55 },
    { cat: "ECG", value: 78 },
    { cat: "Labs", value: 92 },
  ];

  return (
    <div className="p-6 space-y-6 max-w-7xl mx-auto">
      {/* Top Banner Greeting */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold tracking-tight text-slate-900">
            Clinic Operations Dashboard
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Welcome back, <span className="font-semibold text-brand-700">Dr. Farooq Ahmad Lone</span>. Here is today&apos;s real-time patient and collection overview.
          </p>
        </div>
        <div className="flex items-center gap-2.5">
          <button
            onClick={onOpenQuickRegister}
            className="px-3.5 py-2 bg-brand-600 hover:bg-brand-700 text-white text-xs font-semibold rounded-xl shadow-xs transition flex items-center gap-1.5"
          >
            <PlusCircle className="w-4 h-4" />
            <span>Walk-In Registration</span>
          </button>
          <button
            onClick={onOpenNewPrescription}
            className="px-3.5 py-2 bg-white hover:bg-slate-50 border border-slate-200 text-slate-700 text-xs font-semibold rounded-xl shadow-xs transition flex items-center gap-1.5"
          >
            <FileText className="w-4 h-4 text-brand-600" />
            <span>New Prescription</span>
          </button>
        </div>
      </div>

      {/* KPI Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Metric 1 */}
        <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500">Registered Patients</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">1,248</p>
            <p className="text-[11px] font-medium text-emerald-600 flex items-center gap-0.5 mt-1">
              <ArrowUpRight className="w-3.5 h-3.5" /> +12% this month
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-teal-50 text-brand-600 flex items-center justify-center">
            <Users className="w-6 h-6" />
          </div>
        </div>

        {/* Metric 2 */}
        <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500">Today&apos;s Collections</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">₹84,300</p>
            <p className="text-[11px] font-medium text-emerald-600 flex items-center gap-0.5 mt-1">
              <ArrowUpRight className="w-3.5 h-3.5" /> +8.1% vs last week
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
            <IndianRupee className="w-6 h-6" />
          </div>
        </div>

        {/* Metric 3 */}
        <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500">Consultations Completed</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">342</p>
            <p className="text-[11px] font-medium text-slate-500 flex items-center gap-0.5 mt-1">
              28 consultations today
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center">
            <CheckCircle2 className="w-6 h-6" />
          </div>
        </div>

        {/* Metric 4 */}
        <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500">System & Queue Health</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">98%</p>
            <p className="text-[11px] font-medium text-teal-600 flex items-center gap-0.5 mt-1">
              Optimal (Avg wait: 8 mins)
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-purple-50 text-purple-600 flex items-center justify-center">
            <Activity className="w-6 h-6" />
          </div>
        </div>
      </div>

      {/* Main Content Grid: Charts on Left, Calendar & Upcoming on Right */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Cols: Revenue Trends & Service Volume */}
        <div className="lg:col-span-2 space-y-6">
          {/* Revenue Chart */}
          <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="font-semibold text-sm text-slate-900">Revenue & Patient Trends</h3>
                <p className="text-xs text-slate-500">Weekly breakdown across consultations & procedures</p>
              </div>
              <div className="flex items-center gap-2">
                <span className="px-2.5 py-1 text-[11px] font-semibold bg-brand-50 text-brand-700 rounded-lg border border-brand-200/60">
                  Weekly
                </span>
              </div>
            </div>

            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={revenueData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="colorRev" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#0d9488" stopOpacity={0.4} />
                      <stop offset="95%" stopColor="#0d9488" stopOpacity={0.0} />
                    </linearGradient>
                  </defs>
                  <XAxis dataKey="day" tickLine={false} axisLine={false} tick={{ fontSize: 12, fill: "#64748b" }} />
                  <YAxis tickLine={false} axisLine={false} tick={{ fontSize: 12, fill: "#64748b" }} />
                  <Tooltip
                    formatter={(value: any) => [`₹${value.toLocaleString()}`, "Revenue"]}
                    contentStyle={{ borderRadius: "12px", border: "1px solid #e2e8f0", boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)" }}
                  />
                  <Area type="monotone" dataKey="revenue" stroke="#0d9488" strokeWidth={3} fillOpacity={1} fill="url(#colorRev)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Performance by Service */}
          <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="font-semibold text-sm text-slate-900">Specialty & Service Volume</h3>
                <p className="text-xs text-slate-500">Distribution of patients across departments</p>
              </div>
            </div>

            <div className="h-44 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={performanceData}>
                  <XAxis dataKey="cat" tickLine={false} axisLine={false} tick={{ fontSize: 11, fill: "#64748b" }} />
                  <YAxis tickLine={false} axisLine={false} tick={{ fontSize: 11, fill: "#64748b" }} />
                  <Tooltip contentStyle={{ borderRadius: "12px", border: "1px solid #e2e8f0" }} />
                  <Bar dataKey="value" fill="#0f766e" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Recent Activity Stream */}
          <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs">
            <h3 className="font-semibold text-sm text-slate-900 mb-3">Live Clinic Activity Feed</h3>
            <div className="space-y-3">
              <div className="flex items-center justify-between p-3 rounded-xl bg-slate-50 border border-slate-100">
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-lg bg-teal-100 text-teal-700 flex items-center justify-center font-bold text-xs">
                    Rx
                  </div>
                  <div>
                    <p className="text-xs font-semibold text-slate-800">New prescription finalized (RX-KHO-2026-000101)</p>
                    <p className="text-[11px] text-slate-500">Patient: Ghulam Hassan Dar &bull; By Dr. Farooq Ahmad Lone</p>
                  </div>
                </div>
                <span className="px-2 py-0.5 text-[10px] font-semibold bg-emerald-100 text-emerald-800 rounded-full">
                  Success
                </span>
              </div>

              <div className="flex items-center justify-between p-3 rounded-xl bg-slate-50 border border-slate-100">
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-lg bg-blue-100 text-blue-700 flex items-center justify-center font-bold text-xs">
                    UPI
                  </div>
                  <div>
                    <p className="text-xs font-semibold text-slate-800">Payment of ₹600 received for Consultation</p>
                    <p className="text-[11px] text-slate-500">Receipt: RCP-KHO-2026-000101 &bull; Collected by Aasia Jan</p>
                  </div>
                </div>
                <span className="px-2 py-0.5 text-[10px] font-semibold bg-blue-100 text-blue-800 rounded-full">
                  Paid
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Col: Mini Calendar, Upcoming & Pro Features */}
        <div className="space-y-6">
          {/* Calendar Widget */}
          <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-semibold text-sm text-slate-900 flex items-center gap-2">
                <Calendar className="w-4 h-4 text-brand-600" />
                <span>November 2026</span>
              </h3>
              <span className="text-xs text-slate-400">Srinagar</span>
            </div>

            {/* Days grid */}
            <div className="grid grid-cols-7 gap-1 text-center text-xs font-medium text-slate-400 mb-2">
              <span>Mo</span><span>Tu</span><span>We</span><span>Th</span><span>Fr</span><span>Sa</span><span>Su</span>
            </div>
            <div className="grid grid-cols-7 gap-1 text-center text-xs">
              {[...Array(30)].map((_, i) => {
                const day = String(i + 1);
                const isSelected = day === selectedDate;
                const isToday = day === "18";
                return (
                  <button
                    key={day}
                    onClick={() => setSelectedDate(day)}
                    className={`h-8 w-8 rounded-lg flex items-center justify-center font-medium transition ${
                      isSelected
                        ? "bg-brand-600 text-white font-bold shadow-xs"
                        : isToday
                        ? "border border-brand-500 text-brand-700 font-bold bg-teal-50"
                        : "text-slate-700 hover:bg-slate-100"
                    }`}
                  >
                    {day}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Upcoming Schedule for Selected Date */}
          <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs space-y-3">
            <h3 className="font-semibold text-sm text-slate-900">Upcoming Clinic Schedule</h3>

            <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/60">
              <p className="text-xs font-semibold text-slate-800">Cardiology OP Consultation Queue</p>
              <p className="text-[11px] text-slate-500 flex items-center gap-1 mt-0.5">
                <Clock className="w-3 h-3 text-brand-600" /> 10:00 AM &ndash; 01:30 PM
              </p>
              <span className="inline-block mt-2 px-2 py-0.5 text-[10px] bg-teal-100 text-teal-800 font-semibold rounded">
                14 Patients Booked
              </span>
            </div>

            <div className="p-3 rounded-xl border border-slate-200 bg-slate-50/60">
              <p className="text-xs font-semibold text-slate-800">Valley PathLabs Report Review</p>
              <p className="text-[11px] text-slate-500 flex items-center gap-1 mt-0.5">
                <Clock className="w-3 h-3 text-brand-600" /> 02:30 PM &ndash; 03:30 PM
              </p>
              <span className="inline-block mt-2 px-2 py-0.5 text-[10px] bg-blue-100 text-blue-800 font-semibold rounded">
                6 Reports Ready
              </span>
            </div>
          </div>

          {/* Kashmir Health Oasis Tier Card */}
          <div className="bg-gradient-to-br from-brand-900 to-sidebar-dark rounded-2xl p-5 text-white shadow-lg">
            <div className="flex items-center gap-2 text-teal-300 text-xs font-semibold uppercase tracking-wider mb-2">
              <Sparkles className="w-4 h-4" />
              <span>Premium Tier Clinic</span>
            </div>
            <h4 className="font-bold text-base">Unlimited Doctor Licences</h4>
            <p className="text-xs text-teal-200/80 mt-1 leading-relaxed">
              Multi-branch enabled with Valley PathLabs integration &amp; SMS DLT Gateway.
            </p>
            <div className="mt-4 pt-3 border-t border-teal-800/60 flex items-center justify-between text-xs">
              <span className="text-teal-300">Renews on Dec 08, 2026</span>
              <span className="font-bold">₹3,499/mo</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

