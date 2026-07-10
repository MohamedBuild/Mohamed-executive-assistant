"""
generate-invoice-html.py
Generates professional AGENCINA PDF invoices from an HTML/CSS template.
Uses Playwright (Chromium) + Jinja2 for pixel-perfect PDF output.

Usage:
  python equipment/generate-invoice-html.py --batch-file live/invoices/_batch_input.json
"""

import argparse
import json
import os
import re
import tempfile
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from jinja2 import Environment, FileSystemLoader

load_dotenv()

TEMPLATE_DIR  = Path("templates/invoice_html").resolve()
TEMPLATE_FILE = "invoice_template.html"
OUTPUT_DIR    = Path("live/invoices").resolve()


def fmt_date(date_str: str) -> str:
    try:
        dt = datetime.strptime(date_str.strip(), "%Y-%m-%d")
        return f"{dt.day} {dt.strftime('%B %Y')}"
    except Exception:
        return date_str or ""


def fmt_money(val) -> str:
    try:
        return f"{float(str(val).replace(',', '')):,.2f}"
    except Exception:
        return str(val)


def build_context(inv: dict, env: dict) -> dict:
    def to_float(val, default=0.0):
        try:
            return float(str(val).replace(",", ""))
        except (ValueError, TypeError):
            return default

    subtotal   = to_float(inv.get("subtotal", 0))
    vat_pct    = to_float(inv.get("vat_pct", 0))
    total      = to_float(inv.get("total", subtotal))
    vat_amount = round(subtotal * vat_pct / 100, 2)

    status_raw = str(inv.get("status", "")).lower()
    is_paid    = status_raw == "paid"
    status     = "Paid" if is_paid else "Outstanding"

    vat_pct_str = str(int(vat_pct)) if vat_pct == int(vat_pct) else str(vat_pct)

    return {
        "invoice_number":   inv.get("invoice_number", ""),
        "issue_date":       fmt_date(inv.get("issue_date", "")),
        "due_date":         fmt_date(inv.get("due_date", "")),
        "status":           status,
        "is_paid":          is_paid,
        "client_company":   inv.get("client_company", ""),
        "description":      inv.get("description", ""),
        "subtotal":         fmt_money(subtotal),
        "vat_pct":          vat_pct_str,
        "vat_amount":       fmt_money(vat_amount),
        "total":            fmt_money(total),
        "currency":         inv.get("currency", "USD"),
        "business_name":    env.get("BUSINESS_NAME", "AGENCINA"),
        "business_address": env.get("BUSINESS_ADDRESS", ""),
        "business_email":   env.get("BUSINESS_EMAIL", ""),
        "business_phone":   env.get("BUSINESS_PHONE", ""),
        "bank_name":        env.get("BANK_NAME", ""),
        "bank_account":     env.get("BANK_ACCOUNT", ""),
        "bank_iban":        env.get("BANK_IBAN", ""),
        "bank_swift":       env.get("BANK_SWIFT", ""),
    }


def generate_invoice(inv: dict, env: dict) -> Path:
    invoice_number = re.sub(r"[^a-zA-Z0-9_-]", "", inv.get("invoice_number", "UNKNOWN"))
    client_slug    = re.sub(r"[^a-zA-Z0-9_-]", "",
                            inv.get("client_slug", "client").replace(" ", "-").lower())
    pdf_name = f"{invoice_number}_{client_slug}.pdf"
    pdf_path = OUTPUT_DIR / pdf_name
    if not pdf_path.resolve().is_relative_to(OUTPUT_DIR.resolve()):
        raise ValueError(f"Path traversal detected: {pdf_name}")

    jinja_env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)), autoescape=True)
    template  = jinja_env.get_template(TEMPLATE_FILE)
    context   = build_context(inv, env)
    html      = template.render(**context)

    with tempfile.NamedTemporaryFile(
        suffix=".html", delete=False, mode="w", encoding="utf-8"
    ) as tmp:
        tmp.write(html)
        tmp_path = Path(tmp.name)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    from playwright.sync_api import sync_playwright
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page    = browser.new_page()
            page.goto(tmp_path.as_uri())
            page.wait_for_timeout(2000)
            page.pdf(
                path=str(pdf_path),
                format="A4",
                print_background=True,
                margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            )
            browser.close()
    finally:
        tmp_path.unlink(missing_ok=True)
    return pdf_path


def main():
    parser = argparse.ArgumentParser(description="Generate AGENCINA HTML/PDF invoices.")
    parser.add_argument("--batch-file", metavar="JSON_FILE", required=True)
    args = parser.parse_args()

    batch_file = Path(args.batch_file)
    if not batch_file.exists():
        raise FileNotFoundError(f"Batch file not found: {batch_file}")

    with open(batch_file, encoding="utf-8") as fh:
        invoices = json.load(fh)

    env = {
        "BUSINESS_NAME":    os.getenv("BUSINESS_NAME", "AGENCINA"),
        "BUSINESS_ADDRESS": os.getenv("BUSINESS_ADDRESS", ""),
        "BUSINESS_EMAIL":   os.getenv("BUSINESS_EMAIL", ""),
        "BUSINESS_PHONE":   os.getenv("BUSINESS_PHONE", ""),
        "BANK_NAME":        os.getenv("BANK_NAME", ""),
        "BANK_ACCOUNT":     os.getenv("BANK_ACCOUNT", ""),
        "BANK_IBAN":        os.getenv("BANK_IBAN", ""),
        "BANK_SWIFT":       os.getenv("BANK_SWIFT", ""),
        "CURRENCY":         os.getenv("CURRENCY", "USD"),
    }

    print(f"Generating {len(invoices)} invoice(s)...\n")
    generated = []
    for inv in invoices:
        try:
            pdf      = generate_invoice(inv, env)
            total    = inv.get("total", "?")
            currency = inv.get("currency", "USD")
            print(f"  OK  {pdf.name}  ({total} {currency})")
            generated.append(pdf)
        except Exception as e:
            print(f"  ERR {inv.get('invoice_number', '?')} - {e}")

    print(f"\n{len(generated)} PDF(s) saved to {OUTPUT_DIR}/")
    print("Nothing has been sent. Review before sharing with clients.")


if __name__ == "__main__":
    main()
