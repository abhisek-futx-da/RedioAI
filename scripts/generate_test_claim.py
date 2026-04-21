"""
generate_test_claim.py
----------------------
Creates a realistic multi-page insurance claim PDF (test_claim.pdf) in the
project root directory. Each page represents one of the 9 document types the
Segregator Agent classifies:

  0  claim_forms
  1  cheque_or_bank_details
  2  identity_document
  3  discharge_summary
  4  prescription
  5  investigation_report
  6  cash_receipt
  7  itemized_bill
  8  other

Usage:
    python scripts/generate_test_claim.py
"""

import fitz  # PyMuPDF
from pathlib import Path

OUT_PATH = Path(__file__).parent.parent / "test_claim.pdf"

# ── helpers ──────────────────────────────────────────────────────────────────

def new_doc() -> fitz.Document:
    return fitz.open()


def add_page(doc: fitz.Document, width: float = 595, height: float = 842) -> fitz.Page:
    """Add a blank A4-ish page and return it."""
    return doc.new_page(width=width, height=height)


def header(page: fitz.Page, title: str, subtitle: str = ""):
    """Draw a coloured banner at the top of the page."""
    # Banner rectangle
    page.draw_rect(fitz.Rect(0, 0, page.rect.width, 80), color=(0.1, 0.3, 0.6), fill=(0.1, 0.3, 0.6))
    # Title
    page.insert_text((30, 52), title, fontsize=20, color=(1, 1, 1), fontname="helv")
    if subtitle:
        page.insert_text((30, 72), subtitle, fontsize=10, color=(0.8, 0.9, 1), fontname="helv")


def section(page: fitz.Page, label: str, y: float) -> float:
    """Draw a light-grey section label. Returns new y."""
    page.draw_rect(fitz.Rect(30, y, page.rect.width - 30, y + 20), color=(0.85, 0.85, 0.85), fill=(0.85, 0.85, 0.85))
    page.insert_text((35, y + 14), label.upper(), fontsize=9, color=(0.3, 0.3, 0.3), fontname="helv")
    return y + 26


def field(page: fitz.Page, label: str, value: str, y: float, x: float = 30, w: float = 535) -> float:
    """Draw a label : value row. Returns new y."""
    page.insert_text((x, y), f"{label}:", fontsize=9, color=(0.4, 0.4, 0.4), fontname="helv")
    page.insert_text((x + 160, y), value, fontsize=10, color=(0.05, 0.05, 0.05), fontname="helv")
    # thin underline
    page.draw_line((x, y + 2), (w, y + 2), color=(0.88, 0.88, 0.88), width=0.5)
    return y + 20


def table_header(page: fitz.Page, cols: list, widths: list, y: float, x0: float = 30) -> float:
    """Draw a table header row."""
    x = x0
    page.draw_rect(fitz.Rect(x0, y - 12, x0 + sum(widths), y + 4),
                   color=(0.1, 0.3, 0.6), fill=(0.1, 0.3, 0.6))
    for col, w in zip(cols, widths):
        page.insert_text((x + 3, y), col, fontsize=8, color=(1, 1, 1), fontname="helv")
        x += w
    return y + 14


def table_row(page: fitz.Page, cells: list, widths: list, y: float, x0: float = 30, shade: bool = False) -> float:
    """Draw a table data row."""
    if shade:
        page.draw_rect(fitz.Rect(x0, y - 10, x0 + sum(widths), y + 4),
                       color=(0.94, 0.96, 1), fill=(0.94, 0.96, 1))
    x = x0
    for cell, w in zip(cells, widths):
        page.insert_text((x + 3, y), str(cell), fontsize=8, color=(0.1, 0.1, 0.1), fontname="helv")
        x += w
    return y + 14


def footer(page: fitz.Page, text: str):
    y = page.rect.height - 20
    page.insert_text((30, y), text, fontsize=8, color=(0.6, 0.6, 0.6), fontname="helv")
    page.draw_line((30, y - 5), (page.rect.width - 30, y - 5), color=(0.8, 0.8, 0.8), width=0.5)


# ── page builders ─────────────────────────────────────────────────────────────

def page_claim_form(doc: fitz.Document):
    """Page 0 – claim_forms"""
    page = add_page(doc)
    header(page, "HEALTH INSURANCE CLAIM FORM", "Standard Claim Submission — Form HC-1A")
    y = 100
    y = section(page, "Policyholder Information", y)
    y = field(page, "Policy Number", "HC-2025-00847312", y)
    y = field(page, "Insurer Name", "MediShield Insurance Co.", y)
    y = field(page, "Group / Plan", "Corporate Premier Plan", y)
    y = field(page, "Policyholder Name", "John Michael Smith", y)
    y = field(page, "Date of Birth", "15-MAR-1985", y)
    y = field(page, "Gender", "Male", y)
    y = field(page, "Contact Number", "+1 (312) 555-0192", y)
    y += 10
    y = section(page, "Claim Details", y)
    y = field(page, "Claim ID", "CLAIM-TEST-2025-001", y)
    y = field(page, "Date of Admission", "20-JAN-2025", y)
    y = field(page, "Date of Discharge", "25-JAN-2025", y)
    y = field(page, "Hospital Name", "City Medical Center", y)
    y = field(page, "Diagnosis", "Community Acquired Pneumonia (CAP)", y)
    y = field(page, "Type of Claim", "Hospitalisation", y)
    y = field(page, "Total Bill Amount", "USD 6,418.65", y)
    y = field(page, "Amount Claimed", "USD 5,134.92", y)
    y += 10
    y = section(page, "Bank Details for Reimbursement", y)
    y = field(page, "Bank Name", "First National Bank", y)
    y = field(page, "Account Holder", "John Michael Smith", y)
    y = field(page, "Account Number", "****  ****  4821", y)
    y = field(page, "Routing Number", "071000013", y)
    y += 30
    page.insert_text((30, y), "Claimant Signature: ________________________   Date: 27-JAN-2025", fontsize=10)
    footer(page, "Page 1 of 9  |  Claim Document Processing Pipeline — Test Claim")


def page_cheque(doc: fitz.Document):
    """Page 1 – cheque_or_bank_details"""
    page = add_page(doc)
    header(page, "BANKING & PAYMENT DETAILS", "Direct Deposit Authorisation Form")
    y = 100
    y = section(page, "Cheque / Bank Transfer Details", y)
    y = field(page, "Payee Name", "John Michael Smith", y)
    y = field(page, "Bank", "First National Bank, Springfield IL", y)
    y = field(page, "Account Type", "Checking", y)
    y = field(page, "Account Number", "4821-0099-3312-4821", y)
    y = field(page, "Routing / ABA No.", "071000013", y)
    y = field(page, "SWIFT / BIC", "FNBAUS44", y)
    y = field(page, "IBAN", "US71 0710 0001 3000 0048 2100 9", y)
    y += 20

    # Render a cheque mockup box
    cheque_rect = fitz.Rect(30, y, 565, y + 140)
    page.draw_rect(cheque_rect, color=(0.7, 0.7, 0.7), fill=(0.97, 0.97, 0.97), width=1)
    page.insert_text((45, y + 20), "FIRST NATIONAL BANK", fontsize=12, color=(0.1, 0.3, 0.6), fontname="helv")
    page.insert_text((45, y + 35), "Springfield, IL 62701", fontsize=8, color=(0.5, 0.5, 0.5))
    page.insert_text((380, y + 20), "Date: 27-JAN-2025", fontsize=9)
    page.insert_text((45, y + 60), "Pay to the order of:  MediShield Insurance Co.", fontsize=10)
    page.draw_line((45, y + 75), (400, y + 75), color=(0.5, 0.5, 0.5))
    page.insert_text((45, y + 90), "Amount: **** FIVE THOUSAND ONE HUNDRED THIRTY FOUR AND 92/100 USD ****", fontsize=9)
    page.insert_text((380, y + 110), "$ 5,134.92", fontsize=12, color=(0.1, 0.3, 0.6))
    page.insert_text((45, y + 125), "Memo: Claim CLAIM-TEST-2025-001 | Policy HC-2025-00847312", fontsize=8, color=(0.5, 0.5, 0.5))
    page.draw_line((350, y + 130), (520, y + 130), color=(0.5, 0.5, 0.5))
    page.insert_text((360, y + 138), "Authorised Signature", fontsize=8, color=(0.5, 0.5, 0.5))
    footer(page, "Page 2 of 9  |  Claim Document Processing Pipeline — Test Claim")


def page_identity(doc: fitz.Document):
    """Page 2 – identity_document"""
    page = add_page(doc)
    header(page, "IDENTITY DOCUMENT", "Government Issued Photo ID — Driving Licence")

    # ID card mockup
    card = fitz.Rect(50, 110, 545, 310)
    page.draw_rect(card, color=(0.1, 0.3, 0.6), fill=(0.94, 0.97, 1), width=2)
    # Top stripe
    page.draw_rect(fitz.Rect(50, 110, 545, 140), color=(0.1, 0.3, 0.6), fill=(0.1, 0.3, 0.6))
    page.insert_text((60, 132), "STATE OF ILLINOIS  —  DRIVER'S LICENCE", fontsize=11, color=(1, 1, 1), fontname="helv")
    # Photo placeholder
    page.draw_rect(fitz.Rect(60, 150, 160, 290), color=(0.7, 0.7, 0.7), fill=(0.85, 0.85, 0.85))
    page.insert_text((72, 225), "PHOTO", fontsize=10, color=(0.5, 0.5, 0.5))

    x_text = 175
    page.insert_text((x_text, 165), "SMITH, JOHN MICHAEL", fontsize=12, color=(0.05, 0.05, 0.4), fontname="helv")
    page.insert_text((x_text, 185), "456 Oak Street, Apt 12B", fontsize=9)
    page.insert_text((x_text, 198), "Springfield, IL  62701", fontsize=9)
    page.insert_text((x_text, 218), "DOB: 15-MAR-1985", fontsize=9, color=(0.2, 0.2, 0.2))
    page.insert_text((x_text, 232), "SEX: M          HT: 5'11\"         WT: 175 lb", fontsize=9)
    page.insert_text((x_text, 248), "EYE: BLU         HAIR: BRN", fontsize=9)
    page.insert_text((x_text, 268), "LIC NO:  ID-987-654-321", fontsize=10, color=(0.1, 0.3, 0.6), fontname="helv")
    page.insert_text((x_text, 282), "EXP: 15-MAR-2029", fontsize=9, color=(0.6, 0.1, 0.1))

    y = 330
    y = section(page, "Supporting Identity Documents", y)
    y = field(page, "Passport Number", "US-P-8834521-A", y)
    y = field(page, "Social Security (last 4)", "****-**-6754", y)
    y = field(page, "Insurance Member ID", "MED-HC-847312-JS", y)
    y = field(page, "Employer / Sponsor", "Acme Corporation, Springfield IL", y)
    footer(page, "Page 3 of 9  |  Claim Document Processing Pipeline — Test Claim")


def page_discharge(doc: fitz.Document):
    """Page 3 – discharge_summary"""
    page = add_page(doc)
    header(page, "DISCHARGE SUMMARY", "City Medical Center  |  Inpatient Services")
    y = 100
    y = section(page, "Patient & Admission Information", y)
    y = field(page, "Patient Name", "John Michael Smith", y)
    y = field(page, "Date of Birth", "15-MAR-1985  (Age: 39)", y)
    y = field(page, "MRN", "CMC-2025-09341", y)
    y = field(page, "Admission Date", "20-JAN-2025  09:15", y)
    y = field(page, "Discharge Date", "25-JAN-2025  14:30", y)
    y = field(page, "Length of Stay", "5 Days", y)
    y = field(page, "Department", "Internal Medicine — Respiratory Ward", y)
    y = field(page, "Attending Physician", "Dr. Sarah Johnson, MD", y)
    y += 8
    y = section(page, "Diagnoses", y)
    y = field(page, "Primary Diagnosis", "Community Acquired Pneumonia (CAP)  [J18.9]", y)
    y = field(page, "Secondary", "Mild Hypoxaemia, Reactive Thrombocytosis", y)
    y += 8
    y = section(page, "Clinical Summary", y)
    notes = [
        "Patient presented to ER with 4-day history of high-grade fever (39.8°C),",
        "productive cough, and progressive shortness of breath.",
        "Chest X-ray on admission: right lower lobe consolidation consistent with pneumonia.",
        "Started on IV Ceftriaxone 1g OD and supportive oxygen therapy (4 L/min).",
        "Fever resolved by Day 3; SpO2 improved to 96% on room air by Day 4.",
        "Repeat CXR Day 5: marked improvement. Stepped down to oral Amoxicillin.",
        "Patient discharged in stable condition with outpatient follow-up in 2 weeks.",
    ]
    for note in notes:
        page.insert_text((35, y), note, fontsize=9, color=(0.15, 0.15, 0.15))
        y += 14
    y += 8
    y = section(page, "Discharge Instructions & Medications", y)
    y = field(page, "Follow-up", "Dr. Sarah Johnson — 07-FEB-2025", y)
    y = field(page, "Medications", "Amoxicillin 500mg TDS x 7 days, Paracetamol PRN", y)
    y = field(page, "Activity", "Rest at home; avoid strenuous activity for 2 weeks", y)
    y = field(page, "Diet", "High-protein, high-fluid diet", y)
    y += 20
    page.insert_text((30, y), "Physician Sign-off: Dr. Sarah Johnson, MD         Date: 25-JAN-2025", fontsize=9)
    footer(page, "Page 4 of 9  |  Claim Document Processing Pipeline — Test Claim")


def page_prescription(doc: fitz.Document):
    """Page 4 – prescription"""
    page = add_page(doc)
    header(page, "PRESCRIPTION", "City Medical Center — Outpatient Pharmacy")
    y = 100
    y = section(page, "Prescriber", y)
    y = field(page, "Physician", "Dr. Sarah Johnson, MD  |  NPI: 1234567890", y)
    y = field(page, "Clinic", "City Medical Center, Dept. of Internal Medicine", y)
    y = field(page, "Date Issued", "25-JAN-2025", y)
    y = field(page, "Patient", "John Michael Smith  |  DOB: 15-MAR-1985", y)
    y += 12

    # Prescription items
    rx_items = [
        ("Rx 1", "Amoxicillin 500 mg Capsules", "1 capsule three times daily x 7 days", "21 caps"),
        ("Rx 2", "Acetaminophen 500 mg Tablets", "1–2 tablets every 6 hours as needed for fever", "20 tabs"),
        ("Rx 3", "Cetirizine 10 mg Tablets", "1 tablet once daily (antihistamine)", "10 tabs"),
        ("Rx 4", "Omeprazole 20 mg Capsules", "1 capsule twice daily before meals", "14 caps"),
        ("Rx 5", "Albuterol Inhaler 90 mcg", "2 puffs every 4–6 hours as needed for wheeze", "1 inhaler"),
        ("Rx 6", "Vitamin D3 1000 IU Tablets", "1 tablet once daily", "30 tabs"),
        ("Rx 7", "Probiotic Capsules", "1 capsule once daily after meals", "30 caps"),
    ]
    cols = ["Ref", "Drug Name", "Instructions", "Qty"]
    widths = [35, 165, 230, 60]
    y = table_header(page, cols, widths, y)
    for i, item in enumerate(rx_items):
        y = table_row(page, item, widths, y, shade=bool(i % 2))
    y += 15
    y = section(page, "Dispensing Notes", y)
    page.insert_text((35, y + 14), "Dispense as written. Substitution not permitted for Rx 2.", fontsize=9)
    page.insert_text((35, y + 28), "Patient counselled on medication adherence and possible side effects.", fontsize=9)
    y += 50
    page.insert_text((30, y), "Pharmacist: ___________________   DEA/Lic: PH-IL-204831   Date Dispensed: 25-JAN-2025", fontsize=9)
    footer(page, "Page 5 of 9  |  Claim Document Processing Pipeline — Test Claim")


def page_investigation(doc: fitz.Document):
    """Page 5 – investigation_report"""
    page = add_page(doc)
    header(page, "LABORATORY INVESTIGATION REPORT", "City Medical Center — Accredited Diagnostic Lab")
    y = 100
    y = section(page, "Patient & Sample Details", y)
    y = field(page, "Patient", "John Michael Smith  |  MRN: CMC-2025-09341", y)
    y = field(page, "Ordering Physician", "Dr. Sarah Johnson, MD", y)
    y = field(page, "Sample Collected", "20-JAN-2025  10:05", y)
    y = field(page, "Report Issued", "20-JAN-2025  13:45", y)
    y += 10

    # CBC table
    y = section(page, "Complete Blood Count (CBC)", y)
    cols = ["Parameter", "Result", "Unit", "Reference Range", "Flag"]
    widths = [130, 70, 60, 150, 50]
    y = table_header(page, cols, widths, y)
    cbc = [
        ("WBC", "14.2", "10³/µL", "4.5 – 11.0", "H"),
        ("RBC", "4.85", "10⁶/µL", "4.50 – 5.50", ""),
        ("Haemoglobin", "13.8", "g/dL", "13.5 – 17.5", ""),
        ("Haematocrit", "41.2", "%", "41.0 – 53.0", ""),
        ("MCV", "84.9", "fL", "80.0 – 100.0", ""),
        ("Platelets", "398", "10³/µL", "150 – 400", "H"),
        ("Neutrophils", "82.4", "%", "50 – 70", "H"),
        ("Lymphocytes", "11.6", "%", "20 – 40", "L"),
    ]
    for i, row in enumerate(cbc):
        y = table_row(page, row, widths, y, shade=bool(i % 2))
    y += 10

    y = section(page, "C-Reactive Protein (CRP)", y)
    cols2 = ["Parameter", "Result", "Unit", "Reference", "Flag"]
    y = table_header(page, cols2, widths, y)
    y = table_row(page, ("CRP", "68.4", "mg/L", "< 10.0", "H"), widths, y)
    y += 15
    page.insert_text((35, y), "INTERPRETATION: Elevated WBC with neutrophilia and raised CRP consistent with acute", fontsize=9, color=(0.6, 0.1, 0.1))
    page.insert_text((35, y + 14), "bacterial infection. Findings correlate with clinical picture of pneumonia.", fontsize=9, color=(0.6, 0.1, 0.1))
    y += 35
    page.insert_text((30, y), "Pathologist: Dr. A. Kumar, MBBS, MD(Path)    Verified: 20-JAN-2025  14:00", fontsize=9)
    footer(page, "Page 6 of 9  |  Claim Document Processing Pipeline — Test Claim")


def page_cash_receipt(doc: fitz.Document):
    """Page 6 – cash_receipt"""
    page = add_page(doc)
    header(page, "OFFICIAL CASH RECEIPT", "City Medical Center — Finance Department")
    y = 110

    # Receipt box
    receipt_rect = fitz.Rect(60, y, 535, y + 280)
    page.draw_rect(receipt_rect, color=(0.3, 0.5, 0.2), fill=(0.97, 1, 0.97), width=1.5)
    page.insert_text((75, y + 25), "CITY MEDICAL CENTER", fontsize=16, color=(0.1, 0.35, 0.1), fontname="helv")
    page.insert_text((75, y + 42), "123 Hospital Blvd, Springfield, IL 62701  |  Tel: +1-312-800-4000", fontsize=8, color=(0.4, 0.4, 0.4))
    page.draw_line((75, y + 50), (520, y + 50), color=(0.3, 0.5, 0.2))

    page.insert_text((75, y + 68), "Receipt No.:", fontsize=9, color=(0.4, 0.4, 0.4))
    page.insert_text((175, y + 68), "RCP-2025-084731", fontsize=10)
    page.insert_text((350, y + 68), "Date:", fontsize=9, color=(0.4, 0.4, 0.4))
    page.insert_text((380, y + 68), "25-JAN-2025", fontsize=10)

    page.insert_text((75, y + 90), "Received from:", fontsize=9, color=(0.4, 0.4, 0.4))
    page.insert_text((175, y + 90), "John Michael Smith", fontsize=11)
    page.insert_text((75, y + 108), "Against Claim:", fontsize=9, color=(0.4, 0.4, 0.4))
    page.insert_text((175, y + 108), "CLAIM-TEST-2025-001", fontsize=10)

    page.draw_line((75, y + 120), (520, y + 120), color=(0.8, 0.8, 0.8), width=0.5)

    rows = [
        ("Hospital Charges (Room + ER + ICU)", "USD 2,400.00"),
        ("Laboratory & Imaging", "USD  630.00"),
        ("Pharmacy & Medicines", "USD  383.30"),
        ("Medical Services & Therapy", "USD 1,060.00"),
        ("Miscellaneous / Other", "USD  340.00"),
        ("Taxes (GST/VAT ~ 5%)", "USD  305.65"),
    ]
    ry = y + 138
    for label, amount in rows:
        page.insert_text((80, ry), label, fontsize=9)
        page.insert_text((430, ry), amount, fontsize=9)
        ry += 18

    page.draw_line((75, ry), (520, ry), color=(0.3, 0.5, 0.2), width=1)
    ry += 16
    page.insert_text((80, ry), "TOTAL AMOUNT PAID", fontsize=11, color=(0.1, 0.35, 0.1), fontname="helv")
    page.insert_text((400, ry), "USD  6,418.65", fontsize=12, color=(0.1, 0.35, 0.1), fontname="helv")
    ry += 18
    page.insert_text((80, ry), "Payment Mode: Credit Card (Visa xxxx-4821)", fontsize=9, color=(0.4, 0.4, 0.4))

    ry += 30
    page.insert_text((75, ry), "Cashier: ___________________    Stamp: [CMC OFFICIAL SEAL]    ", fontsize=9)

    footer(page, "Page 7 of 9  |  Claim Document Processing Pipeline — Test Claim")


def page_itemized_bill(doc: fitz.Document):
    """Page 7 – itemized_bill"""
    page = add_page(doc)
    header(page, "ITEMIZED BILL", "City Medical Center  |  Billing Department")
    y = 100
    y = section(page, "Patient: John Michael Smith  |  Claim: CLAIM-TEST-2025-001  |  Stay: 20–25 JAN 2025", y)
    y += 4
    cols = ["Description", "Category", "Qty", "Unit ($)", "Amount ($)"]
    widths = [165, 120, 30, 65, 70]
    y = table_header(page, cols, widths, y)
    items = [
        ("Room – Semi-Private (5 days)",     "Hospital Charges",     5,  200.00, 1000.00),
        ("Admission Fee",                     "Hospital Charges",     1,  150.00,  150.00),
        ("Emergency Room Services",           "Hospital Charges",     1,  500.00,  500.00),
        ("Physician Consultation x5",         "Hospital Charges",     5,  150.00,  750.00),
        ("Chest X-Ray",                       "Imaging",              2,  120.00,  240.00),
        ("CT Scan Chest",                     "Imaging",              1,  800.00,  800.00),
        ("CBC (Complete Blood Count) x3",     "Laboratory",           3,   45.00,  135.00),
        ("Blood Culture",                     "Laboratory",           2,   80.00,  160.00),
        ("Arterial Blood Gas (ABG)",          "Laboratory",           1,   95.00,   95.00),
        ("IV Fluids – Normal Saline x10",     "Medical Supplies",    10,   25.00,  250.00),
        ("Ceftriaxone 1g Injection x5",       "Medical Supplies",     5,   30.00,  150.00),
        ("Paracetamol Injection x6",          "Medical Supplies",     6,    8.00,   48.00),
        ("Nebulisation Treatment x4",         "Medical Services",     4,   35.00,  140.00),
        ("Oxygen Therapy (48 hr)",            "Medical Services",    48,    5.00,  240.00),
        ("Nursing Care (per day x5)",         "Medical Services",     5,  100.00,  500.00),
        ("Physiotherapy x3",                  "Therapy",              3,   60.00,  180.00),
        ("Amoxicillin 500mg x21",             "Pharmacy",            21,    1.50,   31.50),
        ("Acetaminophen 500mg x20",           "Pharmacy",            20,    0.80,   16.00),
        ("Omeprazole 20mg x14",               "Pharmacy",            14,    1.20,   16.80),
        ("Albuterol Inhaler",                 "Pharmacy",             1,   35.00,   35.00),
        ("Medical Supplies & Consumables",    "Miscellaneous",        1,  250.00,  250.00),
        ("Laboratory Processing Fee",         "Miscellaneous",        1,   75.00,   75.00),
        ("Pharmacy Dispensing Fee",           "Miscellaneous",        1,   50.00,   50.00),
    ]
    for i, item in enumerate(items):
        row = [item[0], item[1], item[2], f"{item[3]:.2f}", f"{item[4]:.2f}"]
        y = table_row(page, row, widths, y, shade=bool(i % 2))

    y += 6
    page.draw_line((30, y), (535, y), color=(0.3, 0.3, 0.3), width=0.8)
    y += 12
    page.insert_text((380, y), "Subtotal:", fontsize=10)
    page.insert_text((470, y), "6,113.00", fontsize=10)
    y += 16
    page.insert_text((380, y), "Tax (5%):", fontsize=10)
    page.insert_text((470, y), "  305.65", fontsize=10)
    y += 16
    page.insert_text((370, y), "GRAND TOTAL:", fontsize=11, color=(0.1, 0.3, 0.6), fontname="helv")
    page.insert_text((470, y), "6,418.65", fontsize=11, color=(0.1, 0.3, 0.6), fontname="helv")
    y += 14
    page.insert_text((380, y), "Currency: USD", fontsize=8, color=(0.5, 0.5, 0.5))
    footer(page, "Page 8 of 9  |  Claim Document Processing Pipeline — Test Claim")


def page_other(doc: fitz.Document):
    """Page 8 – other (consent / miscellaneous)"""
    page = add_page(doc)
    header(page, "PATIENT CONSENT & AUTHORIZATION FORM", "City Medical Center")
    y = 100
    y = section(page, "Consent to Treat", y)
    for line in [
        "I, John Michael Smith, hereby authorise City Medical Center and its medical staff",
        "to administer all necessary medical treatment, procedures, and diagnostic tests",
        "deemed appropriate by the attending physician during my inpatient stay.",
        "",
        "I understand my rights as a patient, including the right to refuse treatment,",
        "and acknowledge receipt of the Patient's Rights and Responsibilities notice.",
    ]:
        page.insert_text((35, y), line, fontsize=9)
        y += 14
    y += 10
    y = section(page, "Assignment of Insurance Benefits", y)
    for line in [
        "I hereby assign and transfer to City Medical Center all insurance benefits",
        "payable for services rendered. I authorise MediShield Insurance Co. to pay",
        "directly to the hospital any sums owing under Policy HC-2025-00847312.",
    ]:
        page.insert_text((35, y), line, fontsize=9)
        y += 14
    y += 10
    y = section(page, "Release of Medical Information", y)
    for line in [
        "I authorise City Medical Center to release any medical information necessary",
        "to process the insurance claim, including discharge summary, lab results,",
        "itemized billing statements, and medication records.",
    ]:
        page.insert_text((35, y), line, fontsize=9)
        y += 14
    y += 30
    page.insert_text((30, y), "Patient Signature:  ________________________   Date: 20-JAN-2025", fontsize=10)
    y += 25
    page.insert_text((30, y), "Witness Signature:  ________________________   Date: 20-JAN-2025", fontsize=10)
    y += 25
    page.insert_text((30, y), "Relationship to Patient: Self", fontsize=9, color=(0.4, 0.4, 0.4))
    footer(page, "Page 9 of 9  |  Claim Document Processing Pipeline — Test Claim")


# ── main ─────────────────────────────────────────────────────────────────────

def main():
    doc = new_doc()
    page_claim_form(doc)       # page 0 → claim_forms
    page_cheque(doc)           # page 1 → cheque_or_bank_details
    page_identity(doc)         # page 2 → identity_document
    page_discharge(doc)        # page 3 → discharge_summary
    page_prescription(doc)     # page 4 → prescription
    page_investigation(doc)    # page 5 → investigation_report
    page_cash_receipt(doc)     # page 6 → cash_receipt
    page_itemized_bill(doc)    # page 7 → itemized_bill
    page_other(doc)            # page 8 → other

    doc.save(str(OUT_PATH))
    doc.close()
    print(f"✅  Test PDF saved → {OUT_PATH}")
    print(f"    Pages : 9")
    print(f"    Types : claim_forms, cheque_or_bank_details, identity_document,")
    print(f"            discharge_summary, prescription, investigation_report,")
    print(f"            cash_receipt, itemized_bill, other")


if __name__ == "__main__":
    main()
