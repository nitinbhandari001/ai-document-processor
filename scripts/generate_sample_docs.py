"""Generate sample documents for testing the processor."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = Path(__file__).parent.parent / "sample_docs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def make_invoice_digital():
    """Simple digital PDF invoice — 5 line items."""
    path = OUTPUT_DIR / "invoice_digital.pdf"
    c = canvas.Canvas(str(path), pagesize=letter)
    w, h = letter

    c.setFont("Helvetica-Bold", 18)
    c.drawString(1 * inch, h - 1 * inch, "INVOICE")

    c.setFont("Helvetica", 10)
    c.drawString(1 * inch, h - 1.4 * inch, "Invoice #: INV-2024-0042")
    c.drawString(1 * inch, h - 1.6 * inch, "Invoice Date: 2024-03-15")
    c.drawString(1 * inch, h - 1.8 * inch, "Due Date: 2024-04-15")

    c.drawString(1 * inch, h - 2.2 * inch, "From: Acme Solutions Ltd")
    c.drawString(1 * inch, h - 2.4 * inch, "       123 Business Ave, San Francisco, CA 94105")

    c.drawString(4 * inch, h - 2.2 * inch, "Bill To: TechCorp Inc")
    c.drawString(4 * inch, h - 2.4 * inch, "         456 Tech Blvd, Austin, TX 78701")

    # Line items
    items = [
        ("Software License - Pro", 1, 999.00, 999.00),
        ("Implementation Services", 8, 150.00, 1200.00),
        ("Training Session", 2, 250.00, 500.00),
        ("Support Package - Annual", 1, 299.00, 299.00),
        ("Cloud Hosting Setup", 1, 149.00, 149.00),
    ]
    y = h - 3.0 * inch
    c.setFont("Helvetica-Bold", 9)
    c.drawString(1 * inch, y, "Description")
    c.drawString(3.5 * inch, y, "Qty")
    c.drawString(4.2 * inch, y, "Unit Price")
    c.drawString(5.2 * inch, y, "Amount")
    y -= 0.15 * inch
    c.line(1 * inch, y, 6.5 * inch, y)

    c.setFont("Helvetica", 9)
    for desc, qty, unit, amt in items:
        y -= 0.25 * inch
        c.drawString(1 * inch, y, desc)
        c.drawString(3.5 * inch, y, str(qty))
        c.drawString(4.2 * inch, y, f"${unit:,.2f}")
        c.drawString(5.2 * inch, y, f"${amt:,.2f}")

    y -= 0.4 * inch
    subtotal = sum(amt for _, _, _, amt in items)
    tax = round(subtotal * 0.08, 2)
    total = subtotal + tax

    c.setFont("Helvetica", 9)
    c.drawString(4.2 * inch, y, "Subtotal:")
    c.drawString(5.2 * inch, y, f"${subtotal:,.2f}")
    y -= 0.2 * inch
    c.drawString(4.2 * inch, y, "Tax (8%):")
    c.drawString(5.2 * inch, y, f"${tax:,.2f}")
    y -= 0.2 * inch
    c.setFont("Helvetica-Bold", 10)
    c.drawString(4.2 * inch, y, "Total Due:")
    c.drawString(5.2 * inch, y, f"${total:,.2f}")

    c.save()
    print(f"Created: {path}")
    return path


def make_invoice_complex():
    """Complex invoice with 15 line items."""
    path = OUTPUT_DIR / "invoice_complex.pdf"
    c = canvas.Canvas(str(path), pagesize=letter)
    w, h = letter

    c.setFont("Helvetica-Bold", 18)
    c.drawString(1 * inch, h - 1 * inch, "INVOICE")
    c.setFont("Helvetica", 9)
    c.drawString(1 * inch, h - 1.35 * inch, "Invoice #: INV-2024-0099")
    c.drawString(1 * inch, h - 1.55 * inch, "Date: 2024-03-20   Due: 2024-04-20")
    c.drawString(1 * inch, h - 1.75 * inch, "From: GlobalTech Systems LLC")
    c.drawString(1 * inch, h - 1.95 * inch, "To: Enterprise Client Corp")

    items = [
        (f"Service Item {i+1}", i + 1, float(50 + i * 25), float((i + 1) * (50 + i * 25)))
        for i in range(15)
    ]
    y = h - 2.4 * inch
    c.setFont("Helvetica-Bold", 8)
    c.drawString(1 * inch, y, "Description")
    c.drawString(3.5 * inch, y, "Qty")
    c.drawString(4.1 * inch, y, "Unit Price")
    c.drawString(5.1 * inch, y, "Amount")
    y -= 0.15 * inch
    c.line(1 * inch, y, 6.5 * inch, y)

    c.setFont("Helvetica", 8)
    for desc, qty, unit, amt in items:
        y -= 0.2 * inch
        c.drawString(1 * inch, y, desc)
        c.drawString(3.5 * inch, y, str(qty))
        c.drawString(4.1 * inch, y, f"${unit:,.2f}")
        c.drawString(5.1 * inch, y, f"${amt:,.2f}")

    y -= 0.35 * inch
    subtotal = sum(amt for _, _, _, amt in items)
    tax = round(subtotal * 0.10, 2)
    total = subtotal + tax

    c.setFont("Helvetica", 9)
    c.drawString(4.1 * inch, y, "Subtotal:")
    c.drawString(5.1 * inch, y, f"${subtotal:,.2f}")
    y -= 0.2 * inch
    c.drawString(4.1 * inch, y, "Tax (10%):")
    c.drawString(5.1 * inch, y, f"${tax:,.2f}")
    y -= 0.2 * inch
    c.setFont("Helvetica-Bold", 10)
    c.drawString(4.1 * inch, y, "Total:")
    c.drawString(5.1 * inch, y, f"${total:,.2f}")

    c.save()
    print(f"Created: {path}")
    return path


def make_expense_report():
    path = OUTPUT_DIR / "expense_report.pdf"
    c = canvas.Canvas(str(path), pagesize=letter)
    w, h = letter

    c.setFont("Helvetica-Bold", 16)
    c.drawString(1 * inch, h - 1 * inch, "EXPENSE REPORT")
    c.setFont("Helvetica", 10)
    c.drawString(1 * inch, h - 1.4 * inch, "Employee: John Smith")
    c.drawString(1 * inch, h - 1.6 * inch, "Period: March 1-31, 2024")
    c.drawString(1 * inch, h - 1.8 * inch, "Department: Engineering")

    expenses = [
        ("Flight - SF to NYC", "2024-03-05", 450.00),
        ("Hotel (3 nights)", "2024-03-05", 675.00),
        ("Client Dinner", "2024-03-06", 287.50),
        ("Taxi / Rideshare", "2024-03-07", 45.00),
        ("Conference Registration", "2024-03-08", 299.00),
    ]

    y = h - 2.3 * inch
    c.setFont("Helvetica-Bold", 9)
    c.drawString(1 * inch, y, "Description")
    c.drawString(3.5 * inch, y, "Date")
    c.drawString(5 * inch, y, "Amount")
    y -= 0.15 * inch
    c.line(1 * inch, y, 6.5 * inch, y)

    c.setFont("Helvetica", 9)
    total = 0.0
    for desc, date, amt in expenses:
        y -= 0.25 * inch
        c.drawString(1 * inch, y, desc)
        c.drawString(3.5 * inch, y, date)
        c.drawString(5 * inch, y, f"${amt:,.2f}")
        total += amt

    y -= 0.35 * inch
    c.setFont("Helvetica-Bold", 10)
    c.drawString(4 * inch, y, f"Total Reimbursement: ${total:,.2f}")

    c.save()
    print(f"Created: {path}")
    return path


def make_contract_simple():
    path = OUTPUT_DIR / "contract_simple.pdf"
    c = canvas.Canvas(str(path), pagesize=letter)
    w, h = letter

    c.setFont("Helvetica-Bold", 16)
    c.drawString(1 * inch, h - 1 * inch, "SERVICE AGREEMENT")
    c.setFont("Helvetica", 10)

    text_lines = [
        "",
        "This Service Agreement ('Agreement') is entered into as of March 1, 2024",
        "('Effective Date') between the following parties:",
        "",
        "Party A: Acme Solutions Ltd, a California corporation",
        "Party B: TechCorp Inc, a Delaware corporation",
        "",
        "Contract Value: $50,000.00 USD",
        "Term: 12 months from Effective Date",
        "Expiry Date: 2025-03-01",
        "",
        "1. SERVICES",
        "Provider shall deliver software development services as described in SOW-001.",
        "",
        "2. PAYMENT",
        "Client shall pay $4,166.67 monthly, due on the 1st of each month.",
        "",
        "3. CONFIDENTIALITY",
        "Both parties agree to maintain strict confidentiality of proprietary information.",
    ]

    y = h - 1.5 * inch
    for line in text_lines:
        c.drawString(1 * inch, y, line)
        y -= 0.22 * inch

    c.save()
    print(f"Created: {path}")
    return path


def make_receipt_photo():
    """Create a receipt image (JPEG) with drawn text."""
    path = OUTPUT_DIR / "receipt_photo.jpg"
    img = Image.new("RGB", (400, 600), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)

    lines = [
        ("COFFEE SHOP RECEIPT", 30, True),
        ("", 10, False),
        ("Date: 2024-03-15", 16, False),
        ("Receipt #: RCP-8842", 16, False),
        ("", 10, False),
        ("Espresso x2         $6.00", 14, False),
        ("Croissant x1        $3.50", 14, False),
        ("Oat Milk Add-on     $0.75", 14, False),
        ("", 10, False),
        ("Subtotal:          $10.25", 14, False),
        ("Tax (8.5%):         $0.87", 14, False),
        ("Total:             $11.12", 16, True),
        ("", 10, False),
        ("Payment: Credit Card", 14, False),
        ("Thank you!", 16, False),
    ]

    y = 30
    for text, size, bold in lines:
        if text:
            draw.text((20, y), text, fill=(0, 0, 0))
        y += size + 8

    img.save(path, "JPEG", quality=85)
    print(f"Created: {path}")
    return path


def make_invoice_scanned():
    """Render digital invoice as image, re-embed as image-only PDF."""
    path = OUTPUT_DIR / "invoice_scanned.pdf"
    # Create a simple text image to simulate scanned invoice
    img = Image.new("RGB", (800, 1000), color=(248, 248, 248))
    draw = ImageDraw.Draw(img)

    lines = [
        "INVOICE",
        "",
        "Invoice #: INV-SCAN-007",
        "Date: 2024-02-28",
        "Due: 2024-03-28",
        "",
        "From: Scanner Test Co",
        "To: Document Processing Inc",
        "",
        "Description          Qty    Price    Amount",
        "-------------------------------------------",
        "Consulting Hours      10   $100.00  $1000.00",
        "Travel Expenses        1   $250.00   $250.00",
        "",
        "Subtotal:                           $1250.00",
        "Tax (8%):                            $100.00",
        "Total Due:                          $1350.00",
    ]

    y = 60
    for line in lines:
        draw.text((60, y), line, fill=(20, 20, 20))
        y += 40

    # Convert to PDF by embedding as image
    img_rgb = img.convert("RGB")
    c = canvas.Canvas(str(path), pagesize=letter)
    w, h = letter
    # Save temp image
    tmp_img = OUTPUT_DIR / "_tmp_scan.jpg"
    img_rgb.save(tmp_img, "JPEG", quality=90)
    c.drawImage(str(tmp_img), 0.5 * inch, 0.5 * inch, width=w - inch, height=h - inch)
    c.save()
    tmp_img.unlink(missing_ok=True)
    print(f"Created: {path}")
    return path


if __name__ == "__main__":
    print(f"Generating sample documents in {OUTPUT_DIR}/")
    make_invoice_digital()
    make_invoice_complex()
    make_expense_report()
    make_contract_simple()
    make_receipt_photo()
    make_invoice_scanned()
    print(f"\nDone! {len(list(OUTPUT_DIR.iterdir()))} files created.")
