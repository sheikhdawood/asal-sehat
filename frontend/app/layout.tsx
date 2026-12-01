import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ASAL SEHAT | Complete Healthcare Management Ecosystem",
  description: "ERP-First Healthcare Management Platform for Independent Clinics, Doctors, Laboratories & Patients in Srinagar, J&K, India",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="antialiased bg-slate-50 text-slate-900 selection:bg-brand-500 selection:text-white">
        {children}
      </body>
    </html>
  );
}

