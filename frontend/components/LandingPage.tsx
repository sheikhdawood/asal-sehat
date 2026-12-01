"use client";

import React from "react";
import {
  HeartPulse,
  ShieldCheck,
  CheckCircle2,
  Stethoscope,
  Building2,
  Smartphone,
  CreditCard,
  FileText,
  Users,
  ChevronRight,
  ArrowRight
} from "lucide-react";

interface LandingPageProps {
  onEnterERP: () => void;
  onEnterPatientApp: () => void;
}

export function LandingPage({ onEnterERP, onEnterPatientApp }: LandingPageProps) {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col font-sans">
      {/* Navbar */}
      <header className="h-20 bg-white/90 backdrop-blur-md border-b border-slate-200/80 sticky top-0 z-40 px-6 sm:px-12 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-brand-600 to-teal-400 flex items-center justify-center text-white shadow-md shadow-brand-500/20">
            <HeartPulse className="w-6 h-6 animate-pulse" />
          </div>
          <div>
            <span className="font-extrabold text-xl tracking-tight text-slate-900">ASAL SEHAT</span>
            <span className="block text-[10px] text-brand-700 font-bold uppercase tracking-wider">Healthcare Operating System</span>
          </div>
        </div>

        <div className="hidden md:flex items-center gap-8 text-xs font-semibold text-slate-600">
          <a href="#erp" className="hover:text-brand-600 transition">Clinic ERP</a>
          <a href="#doctors" className="hover:text-brand-600 transition">Doctor Suite</a>
          <a href="#patients" className="hover:text-brand-600 transition">Patient Network</a>
          <a href="#pricing" className="hover:text-brand-600 transition">Subscription Pricing</a>
          <a href="#faq" className="hover:text-brand-600 transition">FAQs</a>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={onEnterPatientApp}
            className="px-4 py-2 border border-slate-300 hover:border-brand-500 text-slate-700 hover:text-brand-700 rounded-xl text-xs font-semibold transition"
          >
            Patient App
          </button>
          <button
            onClick={onEnterERP}
            className="px-5 py-2 bg-brand-600 hover:bg-brand-700 text-white rounded-xl text-xs font-bold shadow-md shadow-brand-600/20 transition flex items-center gap-1.5"
          >
            <span>Launch Clinic ERP</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-20 px-6 sm:px-12 max-w-7xl mx-auto text-center space-y-6">
        <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-teal-50 border border-teal-200 text-brand-700 text-xs font-semibold">
          <span className="w-2 h-2 rounded-full bg-brand-600 animate-ping"></span>
          <span>Now Live in Srinagar, Jammu &amp; Kashmir</span>
        </div>

        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-slate-900 max-w-4xl mx-auto leading-tight">
          The ERP-First Healthcare Ecosystem for Clinics, Doctors &amp; Patients
        </h1>

        <p className="text-base sm:text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed">
          ASAL SEHAT connects independent clinics, specialist doctors, diagnostic laboratories and patients through one unified platform. Featuring digital prescriptions, compliant invoicing, and patient-controlled cross-clinic record sharing.
        </p>

        <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
          <button
            onClick={onEnterERP}
            className="w-full sm:w-auto px-8 py-3.5 bg-brand-600 hover:bg-brand-700 text-white rounded-2xl text-sm font-bold shadow-lg shadow-brand-600/25 transition flex items-center justify-center gap-2"
          >
            <span>Get Started with Clinic ERP</span>
            <ArrowRight className="w-4 h-4" />
          </button>
          <button
            onClick={onEnterPatientApp}
            className="w-full sm:w-auto px-8 py-3.5 bg-white border border-slate-300 text-slate-800 hover:bg-slate-50 rounded-2xl text-sm font-bold shadow-xs transition"
          >
            Explore Free Patient Portal
          </button>
        </div>
      </section>

      {/* 3 Pillars Grid */}
      <section id="erp" className="py-16 bg-white border-y border-slate-200 px-6 sm:px-12">
        <div className="max-w-7xl mx-auto space-y-12">
          <div className="text-center space-y-2">
            <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">Built for Clinical Excellence &amp; Operational Speed</h2>
            <p className="text-xs sm:text-sm text-slate-500">Everything needed to run a single or multi-branch clinic smoothly.</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Card 1 */}
            <div className="p-6 rounded-3xl bg-slate-50 border border-slate-200/80 space-y-4">
              <div className="w-12 h-12 rounded-2xl bg-teal-100 text-brand-700 flex items-center justify-center font-bold">
                <Building2 className="w-6 h-6" />
              </div>
              <h3 className="font-bold text-base text-slate-900">Complete Clinic ERP</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                High-throughput receptionist registration desk, clinic-specific patient IDs, live queue token management, and sequential billing.
              </p>
            </div>

            {/* Card 2 */}
            <div className="p-6 rounded-3xl bg-slate-50 border border-slate-200/80 space-y-4">
              <div className="w-12 h-12 rounded-2xl bg-blue-100 text-blue-700 flex items-center justify-center font-bold">
                <Stethoscope className="w-6 h-6" />
              </div>
              <h3 className="font-bold text-base text-slate-900">Mandatory Digital Prescriptions</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                ICD-10 coded clinical observations, structured dosage builder, drug monographs, and instant printable A4 PDF prescriptions.
              </p>
            </div>

            {/* Card 3 */}
            <div className="p-6 rounded-3xl bg-slate-50 border border-slate-200/80 space-y-4">
              <div className="w-12 h-12 rounded-2xl bg-purple-100 text-purple-700 flex items-center justify-center font-bold">
                <ShieldCheck className="w-6 h-6" />
              </div>
              <h3 className="font-bold text-base text-slate-900">Cross-Clinic Record Sharing</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Patient-controlled cryptographic consent. Clinics can request historical records; patients review, approve, or revoke access at any time.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Pricing Plans Section */}
      <section id="pricing" className="py-20 px-6 sm:px-12 max-w-7xl mx-auto space-y-12">
        <div className="text-center space-y-2">
          <span className="text-xs font-bold text-brand-700 uppercase tracking-widest">Predictable Subscriptions</span>
          <h2 className="text-3xl font-bold text-slate-900">Clinic ERP Subscription Plans</h2>
          <p className="text-xs sm:text-sm text-slate-500">Free for patients. Clinics subscribe to the ERP software.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {/* Basic */}
          <div className="bg-white p-8 rounded-3xl border border-slate-200 shadow-xs space-y-6 flex flex-col justify-between">
            <div className="space-y-4">
              <span className="font-bold text-sm text-slate-500 uppercase">Basic</span>
              <div className="flex items-baseline gap-1">
                <span className="text-4xl font-extrabold text-slate-900">₹1,000</span>
                <span className="text-xs text-slate-400">/ month</span>
              </div>
              <p className="text-xs text-slate-500">For single-doctor independent clinics.</p>
              <ul className="space-y-2 text-xs text-slate-700">
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-600" /> Up to 2 doctors</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-600" /> Patient registration &amp; file numbers</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-600" /> Live appointment queue</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-600" /> Cash/UPI billing &amp; receipts</li>
              </ul>
            </div>
            <button
              onClick={onEnterERP}
              className="w-full py-2.5 bg-slate-900 hover:bg-slate-800 text-white font-bold rounded-xl text-xs transition"
            >
              Choose Basic
            </button>
          </div>

          {/* Growth */}
          <div className="bg-white p-8 rounded-3xl border-2 border-brand-500 shadow-xl space-y-6 flex flex-col justify-between relative">
            <span className="absolute -top-3 left-1/2 -translate-x-1/2 px-3 py-1 bg-brand-600 text-white rounded-full text-[10px] font-extrabold tracking-wider uppercase">
              Most Popular
            </span>
            <div className="space-y-4">
              <span className="font-bold text-sm text-brand-700 uppercase">Growth</span>
              <div className="flex items-baseline gap-1">
                <span className="text-4xl font-extrabold text-slate-900">₹1,999</span>
                <span className="text-xs text-slate-400">/ month</span>
              </div>
              <p className="text-xs text-slate-500">For busy polyclinics and group practices.</p>
              <ul className="space-y-2 text-xs text-slate-700">
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-600" /> Up to 5 doctors</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-600" /> Digital prescriptions with ICD-10</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-600" /> Automated DLT SMS notifications</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-600" /> Cross-clinic consent authorization</li>
              </ul>
            </div>
            <button
              onClick={onEnterERP}
              className="w-full py-2.5 bg-brand-600 hover:bg-brand-700 text-white font-bold rounded-xl text-xs shadow-md shadow-brand-600/20 transition"
            >
              Choose Growth
            </button>
          </div>

          {/* Premium */}
          <div className="bg-white p-8 rounded-3xl border border-slate-200 shadow-xs space-y-6 flex flex-col justify-between">
            <div className="space-y-4">
              <span className="font-bold text-sm text-slate-500 uppercase">Premium</span>
              <div className="flex items-baseline gap-1">
                <span className="text-4xl font-extrabold text-slate-900">₹3,499</span>
                <span className="text-xs text-slate-400">/ month</span>
              </div>
              <p className="text-xs text-slate-500">For multi-specialty centers and hospitals.</p>
              <ul className="space-y-2 text-xs text-slate-700">
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-600" /> Unlimited doctors &amp; staff</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-600" /> Multi-branch clinic support</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-600" /> Valley PathLabs integration</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-emerald-600" /> Dedicated support &amp; custom branding</li>
              </ul>
            </div>
            <button
              onClick={onEnterERP}
              className="w-full py-2.5 bg-slate-900 hover:bg-slate-800 text-white font-bold rounded-xl text-xs transition"
            >
              Choose Premium
            </button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="mt-auto bg-slate-900 text-slate-400 py-12 px-6 sm:px-12 text-xs border-t border-slate-800">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
          <p>&copy; 2026 ASAL SEHAT Healthcare Technologies Pvt. Ltd. Srinagar, Jammu &amp; Kashmir, India.</p>
          <div className="flex gap-6">
            <a href="#" className="hover:text-white">Privacy &amp; DPDP Policy</a>
            <a href="#" className="hover:text-white">Clinical Terms</a>
            <a href="#" className="hover:text-white">Kashmir Clinic Support</a>
          </div>
        </div>
      </footer>
    </div>
  );
}

