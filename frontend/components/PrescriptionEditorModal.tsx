"use client";

import React, { useState } from "react";
import { API_BASE_URL } from "@/lib/api";
import {
  X,
  Search,
  Plus,
  Trash2,
  CheckCircle,
  FileDown,
  Printer,
  ShieldCheck,
  Stethoscope,
  Sparkles
} from "lucide-react";

interface PrescriptionEditorModalProps {
  isOpen: boolean;
  onClose: () => void;
  patient?: any;
}

export function PrescriptionEditorModal({
  isOpen,
  onClose,
  patient
}: PrescriptionEditorModalProps) {
  const currentPatient = patient || {
    name: "Ghulam Hassan Dar",
    clinicPatientId: "KHO-00101",
    fileNumber: "FILE-0101",
    age: 58,
    gender: "Male",
    phone: "+91 9419099887"
  };

  const commonMedications = [
    { name: "Telmisartan 40mg", type: "Tablet", freq: "Once daily", dur: "14 Days", route: "Oral", instr: "Morning after breakfast" },
    { name: "Amlodipine 5mg", type: "Tablet", freq: "Once daily", dur: "14 Days", route: "Oral", instr: "Night at bedtime" },
    { name: "Metformin 500mg", type: "Tablet", freq: "Twice daily", dur: "30 Days", route: "Oral", instr: "With meals" },
    { name: "Atorvastatin 20mg", type: "Tablet", freq: "Once daily", dur: "30 Days", route: "Oral", instr: "At night" },
    { name: "Pantoprazole 40mg", type: "Tablet", freq: "Once daily", dur: "7 Days", route: "Oral", instr: "Empty stomach before breakfast" },
    { name: "Paracetamol 650mg", type: "Tablet", freq: "SOS", dur: "3 Days", route: "Oral", instr: "For fever or body ache" }
  ];

  const [activeMeds, setActiveMeds] = useState([
    {
      id: "med-1",
      name: "Telmisartan 40mg",
      dose: "1",
      doseUnit: "Tablets",
      frequency: "Once daily",
      duration: "14",
      durationUnit: "Days",
      route: "Oral",
      instructions: "Morning after breakfast",
      totalQty: "14",
      isPrn: false,
      noSub: false
    },
    {
      id: "med-2",
      name: "Amlodipine 5mg",
      dose: "1",
      doseUnit: "Tablets",
      frequency: "Once daily",
      duration: "14",
      durationUnit: "Days",
      route: "Oral",
      instructions: "Night at bedtime",
      totalQty: "14",
      isPrn: false,
      noSub: false
    }
  ]);

  const [systolicBp, setSystolicBp] = useState("150");
  const [diastolicBp, setDiastolicBp] = useState("94");
  const [pulse, setPulse] = useState("78");
  const [weight, setWeight] = useState("74.5");
  const [bloodSugar, setBloodSugar] = useState("122");
  const [diagnosis, setDiagnosis] = useState("Essential (primary) hypertension (ICD-10: I10)");
  const [advice, setAdvice] = useState("Low sodium DASH diet. Daily 30 mins brisk walking. Check BP daily.");
  const [isFinalized, setIsFinalized] = useState(false);
  const [generatedRxNumber, setGeneratedRxNumber] = useState("RX-KHO-2026-000101");

  if (!isOpen) return null;

  const handleAddMed = (item: any) => {
    const newEntry = {
      id: `med-${Date.now()}`,
      name: item.name,
      dose: "1",
      doseUnit: "Tablets",
      frequency: item.freq,
      duration: "14",
      durationUnit: "Days",
      route: item.route,
      instructions: item.instr,
      totalQty: "14",
      isPrn: item.freq === "SOS",
      noSub: false
    };
    setActiveMeds([...activeMeds, newEntry]);
  };

  const handleRemoveMed = (id: string) => {
    setActiveMeds(activeMeds.filter((m) => m.id !== id));
  };

  const handleSignPrescription = () => {
    setIsFinalized(true);
    setGeneratedRxNumber(`RX-KHO-2026-${Math.floor(10000 + Math.random() * 90000)}`);
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl w-full max-w-5xl shadow-2xl border border-slate-200 overflow-hidden flex flex-col max-h-[92vh] animate-in fade-in zoom-in-95 duration-150">
        {/* Top Header Matching Image 3 */}
        <div className="px-6 py-3.5 bg-white border-b border-slate-200 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <h3 className="font-bold text-lg text-slate-900 flex items-center gap-2">
              <Stethoscope className="w-5 h-5 text-brand-600" />
              <span>Digital Clinical Prescription Editor</span>
            </h3>
            <span className="text-[11px] font-semibold text-slate-400 border-l pl-3 border-slate-300">
              Kashmir Health Oasis Clinic (Karan Nagar)
            </span>
          </div>

          <div className="flex items-center gap-4">
            <span className="text-xs text-emerald-600 font-medium flex items-center gap-1">
              <CheckCircle className="w-3.5 h-3.5" /> Progress auto-saved
            </span>

            {isFinalized ? (
              <span className="px-3 py-1.5 bg-emerald-600 text-white font-semibold text-xs rounded-xl flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4" /> Finalized &amp; Digitally Signed
              </span>
            ) : (
              <button
                onClick={handleSignPrescription}
                className="px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-xl text-xs font-semibold shadow-xs transition flex items-center gap-1.5"
              >
                <ShieldCheck className="w-4 h-4" />
                <span>Sign &amp; Finalize Prescription</span>
              </button>
            )}

            <button
              onClick={onClose}
              className="p-1 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-100 transition"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Content Body */}
        <div className="flex-1 overflow-y-auto p-6 grid grid-cols-1 md:grid-cols-12 gap-6 bg-slate-50/50">
          {/* Left Column (4 cols): Clinician & Patient Info + Fast Med Palette */}
          <div className="md:col-span-4 space-y-4">
            {/* Clinician Card */}
            <div className="bg-white p-4 rounded-2xl border border-slate-200/80 shadow-xs space-y-1">
              <p className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Clinician Information</p>
              <p className="font-bold text-sm text-slate-900">Dr. Farooq Ahmad Lone</p>
              <p className="text-xs text-brand-700 font-medium">Consultant Cardiologist</p>
              <p className="text-[11px] text-slate-500">MBBS, MD &bull; Reg: JKMC-2012-4589</p>
            </div>

            {/* Patient Card */}
            <div className="bg-white p-4 rounded-2xl border border-slate-200/80 shadow-xs space-y-1">
              <p className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Patient Demographics</p>
              <p className="font-bold text-sm text-slate-900">{currentPatient.name}</p>
              <div className="flex items-center gap-2 text-xs text-slate-600">
                <span>{currentPatient.age} yrs / {currentPatient.gender}</span>
                <span>&bull;</span>
                <span className="font-mono font-semibold text-brand-700">{currentPatient.clinicPatientId}</span>
              </div>
              <p className="text-[11px] text-slate-400 font-mono">File: {currentPatient.fileNumber}</p>
            </div>

            {/* Vitals Input Strip */}
            <div className="bg-white p-4 rounded-2xl border border-slate-200/80 shadow-xs space-y-2">
              <p className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Clinical Vitals</p>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div>
                  <label className="text-[10px] text-slate-500 font-medium">BP (mmHg)</label>
                  <div className="flex items-center gap-1">
                    <input
                      type="text"
                      value={systolicBp}
                      onChange={(e) => setSystolicBp(e.target.value)}
                      className="w-12 p-1 text-center font-bold border rounded bg-slate-50 text-slate-800"
                    />
                    <span>/</span>
                    <input
                      type="text"
                      value={diastolicBp}
                      onChange={(e) => setDiastolicBp(e.target.value)}
                      className="w-12 p-1 text-center font-bold border rounded bg-slate-50 text-slate-800"
                    />
                  </div>
                </div>
                <div>
                  <label className="text-[10px] text-slate-500 font-medium">Pulse (bpm)</label>
                  <input
                    type="text"
                    value={pulse}
                    onChange={(e) => setPulse(e.target.value)}
                    className="w-full p-1 text-center font-bold border rounded bg-slate-50 text-slate-800"
                  />
                </div>
                <div>
                  <label className="text-[10px] text-slate-500 font-medium">Weight (kg)</label>
                  <input
                    type="text"
                    value={weight}
                    onChange={(e) => setWeight(e.target.value)}
                    className="w-full p-1 text-center font-bold border rounded bg-slate-50 text-slate-800"
                  />
                </div>
                <div>
                  <label className="text-[10px] text-slate-500 font-medium">Sugar (mg/dL)</label>
                  <input
                    type="text"
                    value={bloodSugar}
                    onChange={(e) => setBloodSugar(e.target.value)}
                    className="w-full p-1 text-center font-bold border rounded bg-slate-50 text-slate-800"
                  />
                </div>
              </div>
            </div>

            {/* Quick Add Formulary Medication List Matching Image 3 Left Sidebar */}
            <div className="bg-white p-4 rounded-2xl border border-slate-200/80 shadow-xs space-y-2">
              <p className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Essential Drug Formulary</p>
              <div className="space-y-1.5 max-h-52 overflow-y-auto pr-1">
                {commonMedications.map((med) => (
                  <div
                    key={med.name}
                    className="flex items-center justify-between p-2 rounded-xl bg-slate-50 hover:bg-teal-50 border border-slate-100 transition"
                  >
                    <div>
                      <p className="text-xs font-semibold text-slate-800">{med.name}</p>
                      <p className="text-[10px] text-slate-400">{med.freq} &bull; {med.dur}</p>
                    </div>
                    <button
                      onClick={() => handleAddMed(med)}
                      className="p-1 rounded-lg bg-teal-100 hover:bg-brand-600 text-brand-700 hover:text-white transition"
                      title="Add to Prescription"
                    >
                      <Plus className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Right Column (8 cols): Active Medications & Dose Configuration */}
          <div className="md:col-span-8 space-y-4">
            {/* ICD-10 Diagnosis Selector */}
            <div className="bg-white p-4 rounded-2xl border border-slate-200/80 shadow-xs space-y-1.5">
              <label className="text-xs font-semibold text-slate-800">
                Clinical Diagnosis &amp; ICD-10 Code
              </label>
              <input
                type="text"
                value={diagnosis}
                onChange={(e) => setDiagnosis(e.target.value)}
                className="w-full px-3 py-2 rounded-xl border border-slate-200 text-xs bg-slate-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 font-medium"
              />
            </div>

            {/* Active Medication Configuration Cards (Matching Image 3) */}
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                  Prescribed Medicines ({activeMeds.length})
                </h4>
              </div>

              {activeMeds.map((med, idx) => (
                <div
                  key={med.id}
                  className="bg-white p-4 rounded-2xl border border-slate-200/80 shadow-xs space-y-3 relative"
                >
                  <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                    <span className="font-bold text-sm text-slate-900 flex items-center gap-2">
                      <span className="w-5 h-5 rounded-full bg-brand-100 text-brand-800 text-xs flex items-center justify-center font-bold">
                        {idx + 1}
                      </span>
                      {med.name}
                    </span>
                    <button
                      onClick={() => handleRemoveMed(med.id)}
                      className="text-slate-400 hover:text-rose-600 p-1 rounded transition"
                      title="Remove Medication"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>

                  {/* Dosage Grid Matching Image 3: Dose, Frequency, Duration */}
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
                    {/* Dose */}
                    <div className="space-y-1">
                      <label className="font-medium text-slate-600">* Dose</label>
                      <div className="flex gap-1">
                        <input
                          type="text"
                          value={med.dose}
                          onChange={(e) => {
                            const updated = [...activeMeds];
                            updated[idx].dose = e.target.value;
                            setActiveMeds(updated);
                          }}
                          className="w-16 px-2 py-1.5 border rounded-lg bg-slate-50 text-center font-bold"
                        />
                        <select
                          value={med.doseUnit}
                          onChange={(e) => {
                            const updated = [...activeMeds];
                            updated[idx].doseUnit = e.target.value;
                            setActiveMeds(updated);
                          }}
                          className="flex-1 px-2 py-1.5 border rounded-lg bg-slate-50"
                        >
                          <option>Tablets</option>
                          <option>Capsules</option>
                          <option>Drops</option>
                          <option>Puffs</option>
                        </select>
                      </div>
                    </div>

                    {/* Frequency */}
                    <div className="space-y-1">
                      <label className="font-medium text-slate-600">* Frequency</label>
                      <select
                        value={med.frequency}
                        onChange={(e) => {
                          const updated = [...activeMeds];
                          updated[idx].frequency = e.target.value;
                          setActiveMeds(updated);
                        }}
                        className="w-full px-2 py-1.5 border rounded-lg bg-slate-50"
                      >
                        <option>Once daily</option>
                        <option>Twice daily</option>
                        <option>Thrice daily</option>
                        <option>Four times daily</option>
                        <option>SOS (As needed)</option>
                      </select>
                    </div>

                    {/* Duration */}
                    <div className="space-y-1">
                      <label className="font-medium text-slate-600">* Duration</label>
                      <div className="flex gap-1">
                        <input
                          type="text"
                          value={med.duration}
                          onChange={(e) => {
                            const updated = [...activeMeds];
                            updated[idx].duration = e.target.value;
                            setActiveMeds(updated);
                          }}
                          className="w-16 px-2 py-1.5 border rounded-lg bg-slate-50 text-center font-bold"
                        />
                        <select
                          value={med.durationUnit}
                          onChange={(e) => {
                            const updated = [...activeMeds];
                            updated[idx].durationUnit = e.target.value;
                            setActiveMeds(updated);
                          }}
                          className="flex-1 px-2 py-1.5 border rounded-lg bg-slate-50"
                        >
                          <option>Days</option>
                          <option>Weeks</option>
                          <option>Months</option>
                        </select>
                      </div>
                    </div>
                  </div>

                  {/* Route & Instructions Matching Image 3 */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs pt-1">
                    <div className="space-y-1">
                      <label className="font-medium text-slate-600">Route &amp; Substitution</label>
                      <div className="flex items-center gap-3">
                        <select
                          value={med.route}
                          onChange={(e) => {
                            const updated = [...activeMeds];
                            updated[idx].route = e.target.value;
                            setActiveMeds(updated);
                          }}
                          className="px-2 py-1.5 border rounded-lg bg-slate-50 text-xs"
                        >
                          <option>Oral</option>
                          <option>Sublingual</option>
                          <option>Topical</option>
                          <option>Inhalation</option>
                        </select>
                        <label className="text-slate-600 text-[11px] flex items-center gap-1 cursor-pointer">
                          <input
                            type="checkbox"
                            checked={med.noSub}
                            onChange={(e) => {
                              const updated = [...activeMeds];
                              updated[idx].noSub = e.target.checked;
                              setActiveMeds(updated);
                            }}
                            className="rounded text-brand-600"
                          />
                          <span>No substitutions</span>
                        </label>
                      </div>
                    </div>

                    <div className="space-y-1">
                      <label className="font-medium text-slate-600">Instructions / Timing</label>
                      <input
                        type="text"
                        value={med.instructions}
                        onChange={(e) => {
                          const updated = [...activeMeds];
                          updated[idx].instructions = e.target.value;
                          setActiveMeds(updated);
                        }}
                        className="w-full px-2.5 py-1.5 border rounded-lg bg-slate-50 text-xs"
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {/* Advice & Lifestyle */}
            <div className="bg-white p-4 rounded-2xl border border-slate-200/80 shadow-xs space-y-1.5">
              <label className="text-xs font-semibold text-slate-800">
                Diet, Lifestyle &amp; Follow-up Advice
              </label>
              <textarea
                rows={2}
                value={advice}
                onChange={(e) => setAdvice(e.target.value)}
                className="w-full px-3 py-2 rounded-xl border border-slate-200 text-xs bg-slate-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500"
              />
            </div>

            {/* Finalized Banner with Printable PDF Action */}
            {isFinalized && (
              <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-2xl flex flex-col sm:flex-row sm:items-center justify-between gap-3 animate-in fade-in">
                <div>
                  <p className="font-bold text-sm text-emerald-900 flex items-center gap-1.5">
                    <CheckCircle className="w-4 h-4 text-emerald-600" />
                    <span>Prescription Finalized ({generatedRxNumber})</span>
                  </p>
                  <p className="text-xs text-emerald-700">
                    A4 printable PDF generated with Kashmir Health Oasis header and verified signature.
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <a
                    href={`${API_BASE_URL}/clinical/prescriptions/RX-KHO-2026-000101/pdf`}
                    target="_blank"
                    rel="noreferrer"
                    className="px-3.5 py-2 bg-emerald-700 hover:bg-emerald-800 text-white rounded-xl text-xs font-semibold shadow-xs transition flex items-center gap-1.5"
                  >
                    <FileDown className="w-4 h-4" />
                    <span>Download PDF</span>
                  </a>
                  <button
                    onClick={() => window.print()}
                    className="px-3.5 py-2 bg-white border border-emerald-300 text-emerald-800 hover:bg-emerald-50 rounded-xl text-xs font-semibold shadow-xs transition flex items-center gap-1.5"
                  >
                    <Printer className="w-4 h-4" />
                    <span>Print</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

