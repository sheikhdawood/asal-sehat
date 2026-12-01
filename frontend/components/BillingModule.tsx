"use client";

import React, { useState } from "react";
import {
  CreditCard,
  IndianRupee,
  Plus,
  Receipt,
  CheckCircle2,
  Clock,
  Printer,
  FileText,
  AlertCircle
} from "lucide-react";

export function BillingModule() {
  const [selectedMethod, setSelectedMethod] = useState("UPI");
  const [upiRef, setUpiRef] = useState("UPI/2026/9419099887");
  const [discount, setDiscount] = useState(0);
  const [isPaidSuccess, setIsPaidSuccess] = useState(false);

  const [invoiceItems, setInvoiceItems] = useState([
    { id: 1, desc: "Specialist Cardiology Consultation", type: "Consultation", price: 600, qty: 1, taxRate: 0 },
    { id: 2, desc: "12-Lead Electrocardiogram (ECG)", type: "Diagnostic", price: 350, qty: 1, taxRate: 0 }
  ]);

  const subtotal = invoiceItems.reduce((acc, it) => acc + it.price * it.qty, 0);
  const totalAmount = Math.max(0, subtotal - discount);

  const sampleRecentInvoices = [
    {
      invNo: "KHO/2026/000101",
      rcpNo: "RCP-KHO-2026-000101",
      patient: "Ghulam Hassan Dar",
      clinicId: "KHO-00101",
      amount: 600,
      status: "Paid",
      method: "UPI",
      date: "18 Nov 2026, 11:15 AM"
    },
    {
      invNo: "KHO/2026/000102",
      rcpNo: "RCP-KHO-2026-000102",
      patient: "Tariq Ahmad Bhat",
      clinicId: "KHO-00103",
      amount: 500,
      status: "Paid",
      method: "Cash",
      date: "18 Nov 2026, 10:45 AM"
    },
    {
      invNo: "KHO/2026/000103",
      rcpNo: "-",
      patient: "Saima Bano",
      clinicId: "KHO-00102",
      amount: 600,
      status: "Unpaid",
      method: "-",
      date: "18 Nov 2026, 09:30 AM"
    }
  ];

  const handleRecordPayment = (e: React.FormEvent) => {
    e.preventDefault();
    setIsPaidSuccess(true);
  };

  return (
    <div className="p-6 space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
            <CreditCard className="w-5 h-5 text-brand-600" />
            <span>Clinic Billing &amp; Sequential Invoicing</span>
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Sequential clinic invoices &bull; Tax/GST compliant &bull; Instant cash/UPI payment collection
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left (7 cols): Active Invoice Builder */}
        <div className="lg:col-span-7 space-y-4">
          <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400">Invoice Reference</span>
                <p className="font-mono font-bold text-sm text-slate-900">KHO/2026/000104</p>
              </div>
              <div className="text-right">
                <span className="text-[10px] uppercase font-bold text-slate-400">Patient</span>
                <p className="font-semibold text-xs text-slate-800">Ghulam Hassan Dar (KHO-00101)</p>
              </div>
            </div>

            {/* Line Items Table */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-slate-700">Services &amp; Procedures</span>
                <button
                  onClick={() =>
                    setInvoiceItems([
                      ...invoiceItems,
                      { id: Date.now(), desc: "Blood Glucose Rapid Test", type: "Diagnostic", price: 100, qty: 1, taxRate: 0 }
                    ])
                  }
                  className="text-xs text-brand-600 font-semibold hover:text-brand-700 flex items-center gap-1"
                >
                  <Plus className="w-3.5 h-3.5" /> Add Service
                </button>
              </div>

              <div className="rounded-xl border border-slate-200 overflow-hidden text-xs">
                <table className="w-full text-left">
                  <thead className="bg-slate-50 text-slate-500 font-semibold border-b border-slate-200">
                    <tr>
                      <th className="py-2.5 px-3">Description</th>
                      <th className="py-2.5 px-3 text-center">Qty</th>
                      <th className="py-2.5 px-3 text-right">Price</th>
                      <th className="py-2.5 px-3 text-right">Total</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {invoiceItems.map((item) => (
                      <tr key={item.id} className="hover:bg-slate-50">
                        <td className="py-2.5 px-3">
                          <p className="font-medium text-slate-800">{item.desc}</p>
                          <span className="text-[10px] text-slate-400">{item.type} (SAC: 999312)</span>
                        </td>
                        <td className="py-2.5 px-3 text-center">{item.qty}</td>
                        <td className="py-2.5 px-3 text-right font-mono">₹{item.price}</td>
                        <td className="py-2.5 px-3 text-right font-mono font-semibold">₹{item.price * item.qty}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Calculation Summary */}
            <div className="bg-slate-50 rounded-xl p-3.5 space-y-1.5 text-xs text-slate-600">
              <div className="flex justify-between">
                <span>Subtotal</span>
                <span className="font-mono font-semibold text-slate-800">₹{subtotal}</span>
              </div>
              <div className="flex justify-between items-center">
                <span>Discount / Waiver (₹)</span>
                <input
                  type="number"
                  value={discount}
                  onChange={(e) => setDiscount(Number(e.target.value))}
                  className="w-20 px-2 py-0.5 text-right font-mono border rounded bg-white"
                />
              </div>
              <div className="flex justify-between">
                <span>Healthcare GST (0% Exempt)</span>
                <span className="font-mono text-slate-500">₹0.00</span>
              </div>
              <div className="border-t border-slate-200 pt-2 flex justify-between font-bold text-sm text-slate-900">
                <span>Net Total Payable</span>
                <span className="text-brand-700 font-mono">₹{totalAmount}</span>
              </div>
            </div>

            {/* Record Payment Form */}
            {isPaidSuccess ? (
              <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-xl text-center space-y-2">
                <CheckCircle2 className="w-8 h-8 text-emerald-600 mx-auto" />
                <h4 className="font-bold text-sm text-slate-900">Payment Recorded Successfully</h4>
                <p className="text-xs text-slate-600">
                  Receipt: <span className="font-mono font-bold text-emerald-800">RCP-KHO-2026-000104</span> ({selectedMethod})
                </p>
                <button
                  onClick={() => setIsPaidSuccess(false)}
                  className="px-4 py-1.5 bg-emerald-700 text-white rounded-lg text-xs font-semibold hover:bg-emerald-800 transition"
                >
                  Create Next Bill
                </button>
              </div>
            ) : (
              <form onSubmit={handleRecordPayment} className="space-y-3 pt-2">
                <label className="text-xs font-semibold text-slate-800 block">Payment Method</label>
                <div className="grid grid-cols-4 gap-2 text-xs">
                  {["UPI", "Cash", "Card", "Bank Transfer"].map((method) => (
                    <button
                      key={method}
                      type="button"
                      onClick={() => setSelectedMethod(method)}
                      className={`py-2 rounded-xl border font-semibold transition ${
                        selectedMethod === method
                          ? "bg-brand-600 text-white border-brand-600 shadow-xs"
                          : "bg-white text-slate-700 border-slate-200 hover:bg-slate-50"
                      }`}
                    >
                      {method}
                    </button>
                  ))}
                </div>

                {selectedMethod === "UPI" && (
                  <div className="space-y-1">
                    <label className="text-[11px] font-medium text-slate-500">UPI Reference / UTR Number</label>
                    <input
                      type="text"
                      value={upiRef}
                      onChange={(e) => setUpiRef(e.target.value)}
                      placeholder="e.g. UPI/2026/XXXXX"
                      className="w-full px-3 py-1.5 rounded-lg border border-slate-200 text-xs font-mono"
                    />
                  </div>
                )}

                <button
                  type="submit"
                  className="w-full py-2.5 bg-brand-600 hover:bg-brand-700 text-white rounded-xl text-xs font-semibold shadow-xs transition"
                >
                  Collect ₹{totalAmount} &amp; Generate Receipt
                </button>
              </form>
            )}
          </div>
        </div>

        {/* Right (5 cols): Today's Invoices & Collection Log */}
        <div className="lg:col-span-5 space-y-4">
          <div className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold text-sm text-slate-900">Today&apos;s Receipts &amp; Ledger</h3>
              <span className="text-xs font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">
                Total: ₹1,100
              </span>
            </div>

            <div className="space-y-2.5">
              {sampleRecentInvoices.map((inv) => (
                <div
                  key={inv.invNo}
                  className="p-3 rounded-xl border border-slate-200 bg-slate-50/60 hover:bg-white transition space-y-1.5"
                >
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-mono font-bold text-slate-800">{inv.invNo}</span>
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        inv.status === "Paid"
                          ? "bg-emerald-100 text-emerald-800"
                          : "bg-rose-100 text-rose-800"
                      }`}
                    >
                      {inv.status}
                    </span>
                  </div>

                  <div className="flex items-center justify-between text-xs">
                    <div>
                      <p className="font-semibold text-slate-900">{inv.patient}</p>
                      <p className="text-[10px] text-slate-400">{inv.clinicId} &bull; {inv.date}</p>
                    </div>
                    <div className="text-right">
                      <p className="font-mono font-bold text-slate-900">₹{inv.amount}</p>
                      <span className="text-[10px] text-slate-500 font-mono">{inv.method}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

