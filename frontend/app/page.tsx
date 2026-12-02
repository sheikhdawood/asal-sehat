"use client";

import React, { useState, useEffect } from "react";
import { API_BASE_URL } from "@/lib/api";
import { Sidebar, type RoleKey } from "@/components/Sidebar";
import { Navbar, type RoleProfile } from "@/components/Navbar";
import { ClinicDashboard } from "@/components/ClinicDashboard";
import { DoctorDashboard } from "@/components/DoctorDashboard";
import { PatientList } from "@/components/PatientList";
import { PrescriptionEditorModal } from "@/components/PrescriptionEditorModal";
import { PatientRegistrationModal } from "@/components/PatientRegistrationModal";
import { BillingModule } from "@/components/BillingModule";
import { PatientAppView } from "@/components/PatientAppView";
import { SuperAdminView } from "@/components/SuperAdminView";
import { LandingPage } from "@/components/LandingPage";

export default function Home() {
  const [currentClinic, setCurrentClinic] = useState("Kashmir Health Oasis Clinic (Karan Nagar)");
  const [currentUser, setCurrentUser] = useState<RoleProfile>({
    name: "Dr. Farooq Ahmad Lone",
    role: "Doctor (Cardiologist)",
    roleKey: "doctor",
    defaultTab: "doctor-workspace"
  });
  const [currentTab, setCurrentTab] = useState("doctor-workspace");

  const [isRegisterOpen, setIsRegisterOpen] = useState(false);
  const [isPrescriptionOpen, setIsPrescriptionOpen] = useState(false);
  const [selectedPatientForPrescription, setSelectedPatientForPrescription] = useState<any>(null);

  useEffect(() => {
    if (typeof window !== "undefined") {
      const params = new URLSearchParams(window.location.search);
      const tab = params.get("tab");
      const modal = params.get("modal");
      if (tab) setCurrentTab(tab);
      if (modal === "register") setIsRegisterOpen(true);
      if (modal === "rx") setIsPrescriptionOpen(true);
    }
  }, []);

  const handleSelectRole = (profile: RoleProfile) => {
    setCurrentUser(profile);
    setCurrentTab(profile.defaultTab);
  };

  const handleOpenConsultation = (patient: any) => {
    if (currentUser.roleKey !== "doctor") return;
    setSelectedPatientForPrescription(patient);
    setIsPrescriptionOpen(true);
  };

  const handleOpenInvoice = () => {
    setCurrentTab("billing");
  };

  if (currentTab === "landing") {
    return (
      <LandingPage
        onEnterERP={() => {
          handleSelectRole({
            name: "Aasia Jan",
            role: "Receptionist",
            roleKey: "receptionist",
            defaultTab: "dashboard"
          });
        }}
        onEnterPatientApp={() => {
          handleSelectRole({
            name: "Ghulam Hassan Dar",
            role: "Patient",
            roleKey: "patient",
            defaultTab: "patient-app"
          });
        }}
      />
    );
  }

  return (
    <div className="flex h-screen overflow-hidden bg-slate-50 font-sans">
      {/* Left Navigation Sidebar (Role-Filtered) */}
      <Sidebar
        currentTab={currentTab}
        setCurrentTab={setCurrentTab}
        roleKey={currentUser.roleKey}
        userRole={currentUser.role}
        clinicName={currentClinic}
      />

      {/* Main App Content Area */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Top Navbar (Role-Scoped Actions & Switcher) */}
        <Navbar
          currentClinic={currentClinic}
          setCurrentClinic={setCurrentClinic}
          currentUser={currentUser}
          onSelectRole={handleSelectRole}
          onQuickRegister={() => setIsRegisterOpen(true)}
          onQuickRx={() => setIsPrescriptionOpen(true)}
        />

        {/* View Switcher */}
        <main className="flex-1 overflow-y-auto">
          {/* Doctor Workspace */}
          {currentTab === "doctor-workspace" && (
            <DoctorDashboard
              doctorName={currentUser.name}
              onStartConsultation={handleOpenConsultation}
              onOpenNewRx={() => setIsPrescriptionOpen(true)}
            />
          )}

          {/* Receptionist Front-Desk Dashboard */}
          {currentTab === "dashboard" && (
            <ClinicDashboard
              onOpenNewPrescription={() => setIsPrescriptionOpen(true)}
              onOpenQuickRegister={() => setIsRegisterOpen(true)}
              onOpenNewInvoice={() => setCurrentTab("billing")}
            />
          )}

          {/* Patient Desk / Authorized Patients */}
          {(currentTab === "patients" || currentTab === "appointments" || currentTab === "consultations") && (
            <PatientList
              roleKey={currentUser.roleKey}
              onOpenRegister={() => setIsRegisterOpen(true)}
              onOpenConsultation={handleOpenConsultation}
              onOpenInvoice={handleOpenInvoice}
            />
          )}

          {/* Digital Prescriptions (Doctor) */}
          {currentTab === "prescriptions" && (
            <div className="p-6 max-w-7xl mx-auto space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-xl font-bold text-slate-900">Digital Prescription Records (ICD-10)</h2>
                  <p className="text-xs text-slate-500">Official printable prescriptions with audit trail and digital doctor signature</p>
                </div>
                <button
                  onClick={() => setIsPrescriptionOpen(true)}
                  className="px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-xl text-xs font-semibold shadow-xs"
                >
                  + New Prescription
                </button>
              </div>

              <div className="bg-white rounded-2xl border border-slate-200/80 p-5 space-y-3">
                <div className="flex items-center justify-between p-3.5 rounded-xl border border-slate-200 bg-slate-50/60">
                  <div>
                    <span className="font-mono font-bold text-sm text-brand-700">RX-KHO-2026-000101</span>
                    <p className="text-xs font-semibold text-slate-800">Ghulam Hassan Dar (KHO-00101)</p>
                    <p className="text-[11px] text-slate-500">Essential hypertension (ICD-10: I10) &bull; Telmisartan 40mg, Amlodipine 5mg</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="px-2 py-0.5 text-[10px] bg-emerald-100 text-emerald-800 font-bold rounded">
                      Digitally Finalized
                    </span>
                    <a
                      href={`${API_BASE_URL}/clinical/prescriptions/RX-KHO-2026-000101/pdf`}
                      target="_blank"
                      rel="noreferrer"
                      className="px-3 py-1.5 bg-brand-600 text-white text-xs font-semibold rounded-lg hover:bg-brand-700"
                    >
                      Download Official A4 PDF
                    </a>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Billing & Invoices (Receptionist) */}
          {currentTab === "billing" && <BillingModule />}

          {/* Diagnostic Labs */}
          {currentTab === "labs" && (
            <div className="p-6 max-w-7xl mx-auto space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-xl font-bold text-slate-900">
                    {currentUser.roleKey === "doctor" ? "Diagnostic Lab Reports & Orders" : "Diagnostic Lab Order Dispatch"}
                  </h2>
                  <p className="text-xs text-slate-500">Partner: Valley PathLabs &amp; Diagnostic Center, Rajbagh, Srinagar</p>
                </div>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-2">
                  <span className="text-[10px] font-bold uppercase text-brand-700 bg-teal-50 px-2 py-0.5 rounded">Biochemistry</span>
                  <h4 className="font-bold text-sm text-slate-900">Comprehensive Lipid Profile</h4>
                  <p className="text-xs text-slate-500">Turnaround: 12 Hours &bull; Serum Blood</p>
                  <p className="font-mono font-bold text-slate-800">₹650</p>
                </div>
                <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-2">
                  <span className="text-[10px] font-bold uppercase text-brand-700 bg-teal-50 px-2 py-0.5 rounded">Biochemistry</span>
                  <h4 className="font-bold text-sm text-slate-900">HbA1c Glycated Hemoglobin</h4>
                  <p className="text-xs text-slate-500">Turnaround: 6 Hours &bull; EDTA Blood</p>
                  <p className="font-mono font-bold text-slate-800">₹450</p>
                </div>
                <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-2">
                  <span className="text-[10px] font-bold uppercase text-brand-700 bg-teal-50 px-2 py-0.5 rounded">Pathology</span>
                  <h4 className="font-bold text-sm text-slate-900">Complete Blood Count (CBC)</h4>
                  <p className="text-xs text-slate-500">Turnaround: 4 Hours &bull; Whole Blood</p>
                  <p className="font-mono font-bold text-slate-800">₹300</p>
                </div>
              </div>
            </div>
          )}

          {/* Patient Mobile App (Patient) */}
          {currentTab === "patient-app" && <PatientAppView />}

          {/* Platform Super Admin */}
          {currentTab === "super-admin" && <SuperAdminView />}
        </main>
      </div>

      {/* Global Modals */}
      <PatientRegistrationModal
        isOpen={isRegisterOpen}
        onClose={() => setIsRegisterOpen(false)}
        onSuccess={() => {
          setIsRegisterOpen(false);
          setCurrentTab("patients");
        }}
      />

      <PrescriptionEditorModal
        isOpen={isPrescriptionOpen}
        onClose={() => setIsPrescriptionOpen(false)}
        patient={selectedPatientForPrescription}
      />
    </div>
  );
}
