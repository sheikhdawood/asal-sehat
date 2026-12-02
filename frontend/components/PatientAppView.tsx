"use client";

import React, { useState } from "react";
import { API_BASE_URL } from "@/lib/api";
import {
  FileText,
  Clock,
  FlaskConical,
  ShieldCheck,
  Calendar,
  Search,
  CheckCircle2,
  Heart,
  Droplet,
  FileDown,
  MapPin,
  XCircle,
  Activity,
  Stethoscope,
  History,
  AlertCircle
} from "lucide-react";

export type PatientSection = "home" | "prescriptions" | "history" | "reports" | "consents" | "appointments";

interface PatientAppViewProps {
  initialSection?: PatientSection;
}

export function PatientAppView({ initialSection = "home" }: PatientAppViewProps) {
  const [section, setSection] = useState<PatientSection>(initialSection);

  // Doctor discovery & booking state
  const [searchQuery, setSearchQuery] = useState("");
  const [specialtyFilter, setSpecialtyFilter] = useState("All");
  const [selectedDoctorId, setSelectedDoctorId] = useState("doc-1");
  const [selectedDate, setSelectedDate] = useState("2026-12-01");
  const [selectedSlot, setSelectedSlot] = useState("10:30 AM");
  const [chiefComplaint, setChiefComplaint] = useState("");
  const [bookingBanner, setBookingBanner] = useState<string | null>(null);

  const doctors = [
    {
      id: "doc-1",
      name: "Dr. Farooq Ahmad Lone",
      specialty: "Cardiology",
      title: "Consultant Cardiologist (MBBS, MD)",
      regNo: "JKMC-2012-4589",
      experience: "14 yrs exp.",
      clinic: "Kashmir Health Oasis Clinic",
      location: "Karan Nagar, Srinagar",
      fee: 600,
      slots: ["10:30 AM", "11:30 AM", "01:00 PM", "03:30 PM"]
    },
    {
      id: "doc-2",
      name: "Dr. Mehreen Qadir",
      specialty: "Diabetology",
      title: "Consultant Physician & Diabetologist",
      regNo: "JKMC-2016-7812",
      experience: "9 yrs exp.",
      clinic: "Dalview Medical Care",
      location: "Boulevard Road, Dalgate, Srinagar",
      fee: 500,
      slots: ["09:30 AM", "11:00 AM", "02:30 PM", "04:00 PM"]
    }
  ];

  const [appointments, setAppointments] = useState([
    {
      id: "apt-101",
      ref: "APT-20261118-0001",
      doctor: "Dr. Farooq Ahmad Lone",
      specialty: "Cardiology",
      clinic: "Kashmir Health Oasis Clinic, Karan Nagar",
      date: "18 Nov 2026",
      time: "10:30 AM",
      fee: 600,
      status: "Completed"
    }
  ]);

  // Cross-clinic consent requests state
  const [consents, setConsents] = useState([
    {
      id: "cst-1",
      sourceClinic: "Kashmir Health Oasis Clinic (Karan Nagar)",
      requestingClinic: "Dalview Medical Care (Boulevard Road)",
      requestingDoctor: "Dr. Mehreen Qadir",
      purpose: "Cardiology & Hypertension history review for diabetes management",
      scope: "Prescriptions & Lab Reports",
      requestedAt: "30 Nov 2026, 11:10 AM",
      expiresAt: "30 Dec 2026",
      status: "Pending" as "Pending" | "Approved" | "Declined" | "Revoked"
    },
    {
      id: "cst-2",
      sourceClinic: "Kashmir Health Oasis Clinic (Karan Nagar)",
      requestingClinic: "Valley PathLabs & Diagnostic Center (Rajbagh)",
      requestingDoctor: "Pathology Desk",
      purpose: "Correlate Lipid Profile with active statin therapy",
      scope: "Diagnostic Summary Only",
      requestedAt: "18 Nov 2026, 02:15 PM",
      expiresAt: "18 Dec 2026",
      status: "Approved" as "Pending" | "Approved" | "Declined" | "Revoked"
    }
  ]);

  const [auditLog, setAuditLog] = useState([
    { id: "aud-1", action: "APPROVED", detail: "Access granted to Valley PathLabs (Diagnostic Summary)", time: "18 Nov 2026, 02:18 PM" },
    { id: "aud-2", action: "REQUESTED", detail: "Dalview Medical Care requested Cardiology & Hypertension records", time: "30 Nov 2026, 11:10 AM" }
  ]);

  const prescriptions = [
    {
      rxNo: "RX-KHO-2026-000101",
      date: "18 Nov 2026",
      doctor: "Dr. Farooq Ahmad Lone",
      clinic: "Kashmir Health Oasis Clinic",
      diagnosis: "Essential (primary) hypertension (ICD-10: I10)",
      vitals: "BP 150/94 mmHg • Pulse 78 bpm • Weight 74.5 kg",
      medicines: [
        { name: "Telmisartan 40mg", dosage: "1 Tablet", freq: "Once daily", dur: "14 Days", instr: "Morning after breakfast" },
        { name: "Amlodipine 5mg", dosage: "1 Tablet", freq: "Once daily", dur: "14 Days", instr: "Night at bedtime" }
      ],
      advice: "Low sodium DASH diet. 30 minutes brisk walking daily."
    }
  ];

  const labReports = [
    {
      id: "rep-1",
      orderNo: "LBO-202611-0001",
      testName: "Comprehensive Lipid Profile",
      lab: "Valley PathLabs & Diagnostic Center, Rajbagh",
      date: "19 Nov 2026",
      summary: "Total Cholesterol: 192 mg/dL | LDL: 112 mg/dL | HDL: 46 mg/dL | Triglycerides: 148 mg/dL",
      status: "Report Ready",
      isAbnormal: false
    },
    {
      id: "rep-2",
      orderNo: "LBO-202611-0002",
      testName: "HbA1c (Glycated Hemoglobin)",
      lab: "Valley PathLabs & Diagnostic Center, Rajbagh",
      date: "19 Nov 2026",
      summary: "HbA1c: 6.1% (Borderline / Pre-diabetic range — follow up advised)",
      status: "Report Ready",
      isAbnormal: true
    }
  ];

  const filteredDoctors = doctors.filter((d) => {
    const matchesSpec = specialtyFilter === "All" || d.specialty === specialtyFilter;
    const matchesSearch =
      d.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      d.clinic.toLowerCase().includes(searchQuery.toLowerCase()) ||
      d.specialty.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesSpec && matchesSearch;
  });

  const activeDoc = doctors.find((d) => d.id === selectedDoctorId) || doctors[0];

  const handleBookAppointment = (e: React.FormEvent) => {
    e.preventDefault();
    const newApt = {
      id: `apt-${Date.now()}`,
      ref: `APT-20261130-${Math.floor(1000 + Math.random() * 9000)}`,
      doctor: activeDoc.name,
      specialty: activeDoc.specialty,
      clinic: `${activeDoc.clinic}, ${activeDoc.location}`,
      date: selectedDate,
      time: selectedSlot,
      fee: activeDoc.fee,
      status: "Scheduled"
    };
    setAppointments([newApt, ...appointments]);
    setChiefComplaint("");
    setBookingBanner(`Appointment ${newApt.ref} confirmed with ${activeDoc.name} on ${selectedDate} at ${selectedSlot}. Pay ₹${activeDoc.fee} directly at the clinic.`);
  };

  const handleCancelAppointment = (id: string) => {
    setAppointments(
      appointments.map((a) => (a.id === id ? { ...a, status: "Cancelled" } : a))
    );
  };

  const handleConsentAction = (id: string, newStatus: "Approved" | "Declined" | "Revoked") => {
    const target = consents.find((c) => c.id === id);
    setConsents(consents.map((c) => (c.id === id ? { ...c, status: newStatus } : c)));
    if (target) {
      setAuditLog([
        {
          id: `aud-${Date.now()}`,
          action: newStatus.toUpperCase(),
          detail: `${target.requestingClinic} (${target.scope})`,
          time: "Just now"
        },
        ...auditLog
      ]);
    }
  };

  const pendingConsentsCount = consents.filter((c) => c.status === "Pending").length;

  const subNav = [
    { id: "home" as PatientSection, label: "Overview & Book Doctor", icon: Stethoscope },
    { id: "appointments" as PatientSection, label: `My Appointments (${appointments.length})`, icon: Calendar },
    { id: "prescriptions" as PatientSection, label: `Prescriptions (${prescriptions.length})`, icon: FileText },
    { id: "reports" as PatientSection, label: `Lab Reports (${labReports.length})`, icon: FlaskConical },
    { id: "consents" as PatientSection, label: `Cross-Clinic Consents (${pendingConsentsCount} Pending)`, icon: ShieldCheck }
  ];

  return (
    <div className="p-6 space-y-6 max-w-7xl mx-auto">
      {/* Top Unified Identity Header */}
      <div className="bg-gradient-to-r from-brand-800 via-brand-700 to-teal-600 rounded-2xl p-6 text-white shadow-md flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1.5">
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full bg-white/20 text-[11px] font-bold uppercase tracking-wider">
              Free Patient Account
            </span>
            <span className="px-2.5 py-0.5 rounded-full bg-emerald-400/20 text-emerald-100 text-[11px] font-mono font-semibold">
              Global ID: AS-PAT-000101
            </span>
          </div>
          <h2 className="text-2xl font-bold tracking-tight">Welcome, Ghulam Hassan Dar</h2>
          <p className="text-xs text-teal-100">
            Lal Bazar, Srinagar &bull; Linked Clinic IDs: <strong className="font-mono">KHO-00101</strong> (Kashmir Health Oasis) &bull; Zero Platform Booking Fees
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => setSection("home")}
            className="px-4 py-2 bg-white text-brand-800 hover:bg-teal-50 rounded-xl text-xs font-bold shadow-xs transition"
          >
            + Book Doctor Visit
          </button>
          <button
            onClick={() => setSection("consents")}
            className="px-4 py-2 bg-white/15 hover:bg-white/25 text-white border border-white/25 rounded-xl text-xs font-semibold transition flex items-center gap-1.5"
          >
            <ShieldCheck className="w-4 h-4" />
            <span>Manage Consents ({pendingConsentsCount})</span>
          </button>
        </div>
      </div>

      {/* Horizontal Section Tabs */}
      <div className="flex flex-wrap items-center gap-2 border-b border-slate-200 pb-3">
        {subNav.map((item) => {
          const Icon = item.icon;
          const active = section === item.id;
          return (
            <button
              key={item.id}
              onClick={() => setSection(item.id)}
              className={`px-3.5 py-2 rounded-xl text-xs font-semibold flex items-center gap-2 transition ${
                active
                  ? "bg-brand-600 text-white shadow-xs"
                  : "bg-white text-slate-600 border border-slate-200 hover:bg-slate-50"
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{item.label}</span>
            </button>
          );
        })}
      </div>

      {/* =================================================================== */}
      {/* SECTION: HOME & DOCTOR BOOKING                                      */}
      {/* =================================================================== */}
      {section === "home" && (
        <div className="space-y-6">
          {/* Quick Health Record Cards + Vitals */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <button
              onClick={() => setSection("prescriptions")}
              className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs hover:border-brand-400 hover:shadow-md transition text-left flex items-center justify-between"
            >
              <div>
                <p className="text-xs font-medium text-slate-500">Digital Prescriptions</p>
                <p className="text-2xl font-bold text-slate-900 mt-1">{prescriptions.length}</p>
                <p className="text-[11px] text-brand-700 font-semibold mt-1">View &amp; Download PDF &rarr;</p>
              </div>
              <div className="w-11 h-11 rounded-xl bg-teal-50 text-brand-700 flex items-center justify-center font-bold text-sm">
                Rx
              </div>
            </button>

            <button
              onClick={() => setSection("reports")}
              className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs hover:border-purple-400 hover:shadow-md transition text-left flex items-center justify-between"
            >
              <div>
                <p className="text-xs font-medium text-slate-500">Diagnostic Lab Reports</p>
                <p className="text-2xl font-bold text-slate-900 mt-1">{labReports.length}</p>
                <p className="text-[11px] text-purple-700 font-semibold mt-1">Valley PathLabs Ready &rarr;</p>
              </div>
              <div className="w-11 h-11 rounded-xl bg-purple-50 text-purple-600 flex items-center justify-center">
                <FlaskConical className="w-5 h-5" />
              </div>
            </button>

            <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-slate-500">Last Blood Pressure</p>
                <p className="text-2xl font-bold text-slate-900 mt-1">150/94</p>
                <p className="text-[11px] text-amber-600 font-medium mt-1">mmHg &bull; 18 Nov 2026</p>
              </div>
              <div className="w-11 h-11 rounded-xl bg-rose-50 text-rose-600 flex items-center justify-center">
                <Heart className="w-5 h-5" />
              </div>
            </div>

            <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-slate-500">Random Blood Sugar</p>
                <p className="text-2xl font-bold text-slate-900 mt-1">122</p>
                <p className="text-[11px] text-blue-600 font-medium mt-1">mg/dL &bull; Normal range</p>
              </div>
              <div className="w-11 h-11 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center">
                <Droplet className="w-5 h-5" />
              </div>
            </div>
          </div>

          {bookingBanner && (
            <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-2xl flex items-center justify-between gap-3">
              <div className="flex items-center gap-2.5 text-xs text-emerald-900 font-medium">
                <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />
                <span>{bookingBanner}</span>
              </div>
              <button
                onClick={() => setSection("appointments")}
                className="px-3 py-1.5 bg-emerald-700 text-white rounded-lg text-xs font-semibold shrink-0"
              >
                View Appointments
              </button>
            </div>
          )}

          {/* Doctor Discovery & Booking Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Left 7 Cols: Search & Doctor Directory */}
            <div className="lg:col-span-7 space-y-4">
              <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div>
                    <h3 className="font-bold text-sm text-slate-900">Find Verified Doctors in Srinagar</h3>
                    <p className="text-xs text-slate-500">Select a specialist to view visiting hours and book directly</p>
                  </div>
                  <div className="flex gap-1.5">
                    {["All", "Cardiology", "Diabetology"].map((sp) => (
                      <button
                        key={sp}
                        onClick={() => setSpecialtyFilter(sp)}
                        className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold transition ${
                          specialtyFilter === sp
                            ? "bg-brand-600 text-white"
                            : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                        }`}
                      >
                        {sp}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="relative">
                  <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                  <input
                    type="text"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="Search by doctor name, clinic, or specialty..."
                    className="w-full pl-9 pr-3 py-2 rounded-xl border border-slate-200 text-xs bg-slate-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/20"
                  />
                </div>

                <div className="space-y-3">
                  {filteredDoctors.map((doc) => {
                    const isSelected = doc.id === activeDoc.id;
                    return (
                      <div
                        key={doc.id}
                        onClick={() => {
                          setSelectedDoctorId(doc.id);
                          setSelectedSlot(doc.slots[0]);
                        }}
                        className={`p-4 rounded-2xl border cursor-pointer transition flex flex-col sm:flex-row sm:items-center justify-between gap-3 ${
                          isSelected
                            ? "border-brand-500 bg-teal-50/40 ring-2 ring-brand-500/15"
                            : "border-slate-200 bg-white hover:border-slate-300"
                        }`}
                      >
                        <div className="flex items-start gap-3">
                          <div className="w-12 h-12 rounded-xl bg-brand-100 text-brand-800 font-bold flex items-center justify-center text-sm shrink-0">
                            {doc.name.split(" ").slice(1, 3).map((n) => n[0]).join("")}
                          </div>
                          <div>
                            <div className="flex items-center gap-2">
                              <p className="font-bold text-sm text-slate-900">{doc.name}</p>
                              <span className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 text-[10px] font-bold">
                                Verified ({doc.regNo})
                              </span>
                            </div>
                            <p className="text-xs text-brand-700 font-medium">{doc.title} &bull; {doc.experience}</p>
                            <p className="text-[11px] text-slate-500 flex items-center gap-1 mt-1">
                              <MapPin className="w-3 h-3 text-slate-400" /> {doc.clinic} &mdash; {doc.location}
                            </p>
                          </div>
                        </div>

                        <div className="text-right shrink-0">
                          <p className="font-mono font-bold text-sm text-slate-900">₹{doc.fee}</p>
                          <p className="text-[10px] text-slate-400">Pay at clinic</p>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>

            {/* Right 5 Cols: Booking Panel */}
            <div className="lg:col-span-5">
              <form onSubmit={handleBookAppointment} className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs space-y-4">
                <div className="border-b border-slate-100 pb-3">
                  <span className="text-[10px] uppercase font-bold text-brand-700">Appointment Booking</span>
                  <h3 className="font-bold text-sm text-slate-900 mt-0.5">{activeDoc.name}</h3>
                  <p className="text-xs text-slate-500">{activeDoc.clinic} &bull; Consultation Fee: ₹{activeDoc.fee}</p>
                </div>

                <div className="space-y-1">
                  <label className="text-xs font-semibold text-slate-700">Select Visit Date</label>
                  <input
                    type="date"
                    value={selectedDate}
                    onChange={(e) => setSelectedDate(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-200 text-xs bg-slate-50"
                  />
                </div>

                <div className="space-y-1.5">
                  <label className="text-xs font-semibold text-slate-700">Available Time Slots</label>
                  <div className="grid grid-cols-2 gap-2">
                    {activeDoc.slots.map((slot) => (
                      <button
                        key={slot}
                        type="button"
                        onClick={() => setSelectedSlot(slot)}
                        className={`py-2 rounded-xl text-xs font-semibold border transition ${
                          selectedSlot === slot
                            ? "bg-brand-600 text-white border-brand-600"
                            : "bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100"
                        }`}
                      >
                        {slot}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="space-y-1">
                  <label className="text-xs font-semibold text-slate-700">Reason for Visit / Symptoms (Optional)</label>
                  <textarea
                    rows={2}
                    value={chiefComplaint}
                    onChange={(e) => setChiefComplaint(e.target.value)}
                    placeholder="e.g. Follow-up blood pressure check..."
                    className="w-full px-3 py-2 rounded-xl border border-slate-200 text-xs bg-slate-50 focus:bg-white"
                  />
                </div>

                <button
                  type="submit"
                  className="w-full py-2.5 bg-brand-600 hover:bg-brand-700 text-white rounded-xl text-xs font-bold shadow-xs transition"
                >
                  Confirm Appointment (₹0 Platform Fee)
                </button>
              </form>
            </div>
          </div>
        </div>
      )}

      {/* =================================================================== */}
      {/* SECTION: MY APPOINTMENTS                                            */}
      {/* =================================================================== */}
      {section === "appointments" && (
        <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-bold text-base text-slate-900">My Appointments</h3>
              <p className="text-xs text-slate-500">Manage upcoming visits and review past consultations</p>
            </div>
            <button
              onClick={() => setSection("home")}
              className="px-3.5 py-2 bg-brand-600 text-white rounded-xl text-xs font-semibold"
            >
              + Book New Visit
            </button>
          </div>

          <div className="divide-y divide-slate-100">
            {appointments.map((apt) => (
              <div key={apt.id} className="py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono font-bold text-xs text-brand-700">{apt.ref}</span>
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        apt.status === "Completed"
                          ? "bg-emerald-100 text-emerald-800"
                          : apt.status === "Cancelled"
                          ? "bg-rose-100 text-rose-800"
                          : "bg-sky-100 text-sky-800"
                      }`}
                    >
                      {apt.status}
                    </span>
                  </div>
                  <p className="font-bold text-sm text-slate-900 mt-1">{apt.doctor} ({apt.specialty})</p>
                  <p className="text-xs text-slate-500">{apt.clinic} &bull; {apt.date} at {apt.time}</p>
                </div>

                <div className="flex items-center gap-3">
                  <span className="font-mono font-bold text-xs text-slate-800">₹{apt.fee}</span>
                  {apt.status === "Scheduled" && (
                    <button
                      onClick={() => handleCancelAppointment(apt.id)}
                      className="px-3 py-1.5 border border-rose-200 text-rose-600 hover:bg-rose-50 rounded-lg text-xs font-semibold flex items-center gap-1"
                    >
                      <XCircle className="w-3.5 h-3.5" />
                      <span>Cancel</span>
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* =================================================================== */}
      {/* SECTION: PRESCRIPTIONS                                              */}
      {/* =================================================================== */}
      {section === "prescriptions" && (
        <div className="space-y-4">
          {prescriptions.map((rx) => (
            <div key={rx.rxNo} className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-4">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono font-bold text-sm text-brand-700">{rx.rxNo}</span>
                    <span className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 text-[10px] font-bold">
                      Digitally Signed
                    </span>
                  </div>
                  <p className="font-bold text-base text-slate-900 mt-1">{rx.doctor} &mdash; {rx.clinic}</p>
                  <p className="text-xs text-slate-500">{rx.date} &bull; {rx.vitals}</p>
                </div>

                <a
                  href={`${API_BASE_URL}/clinical/prescriptions/${rx.rxNo}/pdf`}
                  target="_blank"
                  rel="noreferrer"
                  className="px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-xl text-xs font-semibold shadow-xs flex items-center gap-1.5 shrink-0"
                >
                  <FileDown className="w-4 h-4" />
                  <span>Download Official A4 PDF</span>
                </a>
              </div>

              <div className="text-xs">
                <span className="font-bold text-slate-800">Diagnosis: </span>
                <span className="text-slate-700">{rx.diagnosis}</span>
              </div>

              <div className="rounded-xl border border-slate-200 overflow-hidden text-xs">
                <table className="w-full text-left">
                  <thead className="bg-slate-50 text-slate-600 font-semibold border-b border-slate-200">
                    <tr>
                      <th className="py-2.5 px-3">Medicine</th>
                      <th className="py-2.5 px-3">Dosage</th>
                      <th className="py-2.5 px-3">Frequency</th>
                      <th className="py-2.5 px-3">Duration</th>
                      <th className="py-2.5 px-3">Instructions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {rx.medicines.map((m) => (
                      <tr key={m.name}>
                        <td className="py-2.5 px-3 font-semibold text-slate-900">{m.name}</td>
                        <td className="py-2.5 px-3">{m.dosage}</td>
                        <td className="py-2.5 px-3">{m.freq}</td>
                        <td className="py-2.5 px-3">{m.dur}</td>
                        <td className="py-2.5 px-3 text-slate-600">{m.instr}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <p className="text-xs text-slate-600 bg-slate-50 p-3 rounded-xl border border-slate-100">
                <strong>Doctor Advice:</strong> {rx.advice}
              </p>
            </div>
          ))}
        </div>
      )}

      {/* =================================================================== */}
      {/* SECTION: LAB REPORTS                                                */}
      {/* =================================================================== */}
      {section === "reports" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {labReports.map((rep) => (
            <div key={rep.id} className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs space-y-3">
              <div className="flex items-start justify-between">
                <div>
                  <span className="font-mono text-[11px] font-bold text-purple-700">{rep.orderNo}</span>
                  <h4 className="font-bold text-sm text-slate-900 mt-0.5">{rep.testName}</h4>
                  <p className="text-xs text-slate-500">{rep.lab} &bull; {rep.date}</p>
                </div>
                <span
                  className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                    rep.isAbnormal ? "bg-amber-100 text-amber-800" : "bg-emerald-100 text-emerald-800"
                  }`}
                >
                  {rep.isAbnormal ? "Attention Advised" : "Normal"}
                </span>
              </div>
              <p className="text-xs text-slate-700 bg-slate-50 p-3 rounded-xl border border-slate-100 font-mono">
                {rep.summary}
              </p>
            </div>
          ))}
        </div>
      )}

      {/* =================================================================== */}
      {/* SECTION: CROSS-CLINIC CONSENT MANAGEMENT                            */}
      {/* =================================================================== */}
      {section === "consents" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-7 space-y-4">
            <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs space-y-4">
              <div>
                <h3 className="font-bold text-base text-slate-900">Cross-Clinic Record Sharing Permissions</h3>
                <p className="text-xs text-slate-500">
                  Clinics cannot view your records from another clinic without your explicit approval. Revoking blocks all future access immediately.
                </p>
              </div>

              <div className="space-y-3">
                {consents.map((c) => (
                  <div key={c.id} className="p-4 rounded-2xl border border-slate-200 bg-slate-50/50 space-y-3">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <p className="font-bold text-sm text-slate-900">{c.requestingClinic}</p>
                        <p className="text-xs text-slate-500">
                          Requesting access to records from <strong>{c.sourceClinic}</strong>
                        </p>
                      </div>
                      <span
                        className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold ${
                          c.status === "Approved"
                            ? "bg-emerald-100 text-emerald-800"
                            : c.status === "Pending"
                            ? "bg-amber-100 text-amber-800"
                            : "bg-rose-100 text-rose-800"
                        }`}
                      >
                        {c.status}
                      </span>
                    </div>

                    <div className="text-xs text-slate-700 space-y-1">
                      <p><strong>Purpose:</strong> {c.purpose}</p>
                      <p><strong>Scope:</strong> {c.scope} &bull; <strong>Expires:</strong> {c.expiresAt}</p>
                    </div>

                    <div className="flex flex-wrap gap-2 pt-1">
                      {c.status === "Pending" && (
                        <>
                          <button
                            onClick={() => handleConsentAction(c.id, "Approved")}
                            className="px-4 py-1.5 bg-brand-600 hover:bg-brand-700 text-white rounded-xl text-xs font-semibold transition"
                          >
                            Approve Sharing
                          </button>
                          <button
                            onClick={() => handleConsentAction(c.id, "Declined")}
                            className="px-4 py-1.5 bg-slate-200 hover:bg-slate-300 text-slate-700 rounded-xl text-xs font-semibold transition"
                          >
                            Decline
                          </button>
                        </>
                      )}
                      {c.status === "Approved" && (
                        <button
                          onClick={() => handleConsentAction(c.id, "Revoked")}
                          className="px-4 py-1.5 bg-rose-600 hover:bg-rose-700 text-white rounded-xl text-xs font-semibold transition"
                        >
                          Revoke Permission Immediately
                        </button>
                      )}
                      {(c.status === "Revoked" || c.status === "Declined") && (
                        <button
                          onClick={() => handleConsentAction(c.id, "Approved")}
                          className="px-4 py-1.5 border border-brand-600 text-brand-700 hover:bg-teal-50 rounded-xl text-xs font-semibold transition"
                        >
                          Re-Authorize Access
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Right 5 Cols: Immutable Audit Trail */}
          <div className="lg:col-span-5">
            <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs space-y-3">
              <h3 className="font-bold text-sm text-slate-900 flex items-center gap-2">
                <History className="w-4 h-4 text-brand-600" />
                <span>Consent &amp; Access Audit Log</span>
              </h3>
              <div className="space-y-2.5">
                {auditLog.map((log) => (
                  <div key={log.id} className="p-3 rounded-xl bg-slate-50 border border-slate-100 text-xs space-y-0.5">
                    <div className="flex items-center justify-between">
                      <span className="font-mono font-bold text-[11px] text-brand-700">{log.action}</span>
                      <span className="text-[10px] text-slate-400">{log.time}</span>
                    </div>
                    <p className="text-slate-700">{log.detail}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
