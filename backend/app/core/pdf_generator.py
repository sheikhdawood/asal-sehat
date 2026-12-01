import io
import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm

def generate_prescription_pdf(
    clinic_name: str,
    clinic_address: str,
    clinic_phone: str,
    doctor_name: str,
    doctor_qualification: str,
    doctor_reg_no: str,
    doctor_specialty: str,
    patient_name: str,
    patient_gender: str,
    patient_age: str,
    clinic_patient_id: str,
    prescription_number: str,
    date_str: str,
    vitals: dict,
    diagnoses: list,
    medications: list,
    advice: str = "",
    follow_up: str = ""
) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    
    # Custom styles
    primary_color = colors.HexColor("#0f766e") # Teal-700
    dark_slate = colors.HexColor("#0f172a") # Slate-900
    subtext_color = colors.HexColor("#475569") # Slate-600
    light_bg = colors.HexColor("#f8fafc") # Slate-50

    title_style = ParagraphStyle(
        'ClinicTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=primary_color
    )
    
    clinic_sub_style = ParagraphStyle(
        'ClinicSub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=subtext_color
    )
    
    doc_title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=dark_slate,
        alignment=2 # Right
    )
    
    doc_sub_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=subtext_color,
        alignment=2 # Right
    )

    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13,
        textColor=dark_slate
    )

    bold_label = ParagraphStyle(
        'BoldLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=13,
        textColor=dark_slate
    )

    rx_symbol_style = ParagraphStyle(
        'RxSymbol',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=22,
        textColor=primary_color
    )

    story = []

    # 1. Header with Clinic on Left, Doctor on Right
    header_data = [
        [
            Paragraph(f"<b>{clinic_name}</b>", title_style),
            Paragraph(f"<b>{doctor_name}</b>", doc_title_style)
        ],
        [
            Paragraph(f"{clinic_address}<br/>Ph: {clinic_phone}", clinic_sub_style),
            Paragraph(f"{doctor_qualification} | {doctor_specialty}<br/>Reg. No: {doctor_reg_no}", doc_sub_style)
        ]
    ]
    header_table = Table(header_data, colWidths=[3.5*inch, 3.5*inch])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=2, color=primary_color, spaceBefore=4, spaceAfter=8))

    # 2. Patient Demographics Strip
    pt_data = [
        [
            Paragraph(f"<b>Patient:</b> {patient_name}", body_style),
            Paragraph(f"<b>Age/Sex:</b> {patient_age} / {patient_gender}", body_style),
            Paragraph(f"<b>Patient ID:</b> {clinic_patient_id}", body_style),
            Paragraph(f"<b>Date:</b> {date_str}", body_style)
        ],
        [
            Paragraph(f"<b>Rx No:</b> {prescription_number}", body_style),
            Paragraph(f"<b>BP:</b> {vitals.get('bp', 'N/A')}", body_style),
            Paragraph(f"<b>Pulse:</b> {vitals.get('pulse', 'N/A')}", body_style),
            Paragraph(f"<b>Weight:</b> {vitals.get('weight', 'N/A')}", body_style)
        ]
    ]
    pt_table = Table(pt_data, colWidths=[2.2*inch, 1.8*inch, 1.6*inch, 1.6*inch])
    pt_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), light_bg),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(pt_table)
    story.append(Spacer(1, 12))

    # 3. Diagnosis & Chief Complaints
    if diagnoses:
        diag_text = ", ".join([f"{d.get('name', '')} ({d.get('code', 'ICD-10')})" for d in diagnoses])
        story.append(Paragraph(f"<b>Diagnosis:</b> {diag_text}", bold_label))
        story.append(Spacer(1, 8))

    # 4. Rx Symbol & Medicines Table
    story.append(Paragraph("℞", rx_symbol_style))
    story.append(Spacer(1, 4))

    med_header = [
        Paragraph("<b>#</b>", bold_label),
        Paragraph("<b>Medicine Name & Strength</b>", bold_label),
        Paragraph("<b>Dosage</b>", bold_label),
        Paragraph("<b>Frequency</b>", bold_label),
        Paragraph("<b>Duration</b>", bold_label),
        Paragraph("<b>Instructions</b>", bold_label)
    ]
    med_rows = [med_header]

    for idx, med in enumerate(medications, 1):
        med_rows.append([
            Paragraph(str(idx), body_style),
            Paragraph(f"<b>{med.get('name', '')}</b>", body_style),
            Paragraph(med.get('dosage', '1 Tab'), body_style),
            Paragraph(med.get('frequency', 'Once daily'), body_style),
            Paragraph(med.get('duration', '7 Days'), body_style),
            Paragraph(med.get('instructions', 'After meals'), body_style)
        ])

    med_table = Table(med_rows, colWidths=[0.3*inch, 2.5*inch, 0.9*inch, 1.1*inch, 0.9*inch, 1.5*inch])
    med_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(med_table)
    story.append(Spacer(1, 14))

    # 5. General Advice & Follow-up
    if advice:
        story.append(Paragraph(f"<b>Advice & Diet:</b> {advice}", body_style))
        story.append(Spacer(1, 6))
    if follow_up:
        story.append(Paragraph(f"<b>Follow Up Date:</b> {follow_up}", bold_label))
        story.append(Spacer(1, 14))

    # 6. Doctor Signature Area (Push to bottom or keep together)
    sig_data = [
        [
            Paragraph("<i>Electronically verified via ASAL SEHAT</i>", ParagraphStyle('Watermark', fontName='Helvetica-Oblique', fontSize=8, textColor=subtext_color)),
            Paragraph(f"<b>{doctor_name}</b><br/>{doctor_specialty}<br/>[Digitally Finalised]", ParagraphStyle('Sig', fontName='Helvetica', fontSize=9, alignment=2))
        ]
    ]
    sig_table = Table(sig_data, colWidths=[3.5*inch, 3.5*inch])
    sig_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'BOTTOM'),
        ('TOPPADDING', (0,0), (-1,-1), 20),
    ]))
    story.append(KeepTogether(sig_table))

    doc.build(story)
    return buffer.getvalue()

