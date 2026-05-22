"""
generate-social-pdf.py
Generates a branded AGENCINA social content PDF with platform-specific posts,
bilingual (English + Arabic), from a structured JSON data file.

Arabic rendering uses arabic-reshaper + python-bidi for proper glyph shaping.
Text direction is handled via bidi algorithm; content aligns right for AR sections.

Usage:
    python equipment/generate-social-pdf.py --data-file live/social/.tmp-social-data.json
"""

import argparse
import json
from datetime import datetime
from pathlib import Path

from fpdf import FPDF

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    ARABIC_SUPPORT = True
except ImportError:
    ARABIC_SUPPORT = False

# ── Brand colours ─────────────────────────────────────────────────────────────
GREEN_DARK = (26, 92, 42)      # #1a5c2a
GOLD       = (196, 149, 16)    # #c49510
CREAM      = (242, 238, 234)   # #f2eeea
TEXT_DARK  = (30, 45, 32)
MUTED      = (94, 112, 96)
WHITE      = (255, 255, 255)
DIVIDER    = (200, 215, 202)
GOLD_LIGHT = (250, 244, 220)

FONT_DIR = "C:/Windows/Fonts"

PLATFORM_COLOURS = {
    "linkedin":  (10, 102, 194),
    "instagram": (131, 58, 180),
    "facebook":  (24, 119, 242),
}

PLATFORM_LABELS = {
    "linkedin":  "LinkedIn",
    "instagram": "Instagram",
    "facebook":  "Facebook",
}


def prepare_arabic(text: str) -> str:
    """Reshape Arabic glyphs and apply bidi algorithm for correct RTL display."""
    if not ARABIC_SUPPORT:
        return text
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)


class SocialPDF(FPDF):
    def __init__(self, date_str: str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.date_str = date_str
        self.add_font("Segoe", style="",  fname=f"{FONT_DIR}/segoeui.ttf")
        self.add_font("Segoe", style="B", fname=f"{FONT_DIR}/segoeuib.ttf")

    def header(self):
        self.set_fill_color(*GREEN_DARK)
        self.rect(0, 0, 210, 16, "F")
        self.set_text_color(*WHITE)
        self.set_font("Segoe", "B", 9)
        self.set_xy(12, 4)
        self.cell(0, 8, "AGENCINA  —  Social Content", new_x="RIGHT", new_y="TOP")
        self.set_font("Segoe", "", 8)
        self.set_text_color(180, 220, 180)
        self.set_xy(0, 4)
        self.cell(198, 8, self.date_str, align="R", new_x="LMARGIN", new_y="NEXT")

    def footer(self):
        self.set_y(-13)
        self.set_fill_color(*GREEN_DARK)
        self.rect(0, self.get_y(), 210, 13, "F")
        self.set_text_color(140, 190, 140)
        self.set_font("Segoe", "", 7)
        self.set_y(-10)
        self.cell(
            0, 6,
            f"AGENCINA Social Content   |   Page {self.page_no()}",
            align="C",
        )


def draw_platform_section(pdf: SocialPDF, platform: str, data: dict) -> None:
    colour = PLATFORM_COLOURS[platform]
    label  = PLATFORM_LABELS[platform]
    en_text = data.get("en", "")
    ar_text = data.get("ar", "")
    hashtags_en = data.get("hashtags_en", [])
    hashtags_ar = data.get("hashtags_ar", [])

    # Platform badge
    pdf.set_fill_color(*colour)
    pdf.set_text_color(*WHITE)
    pdf.set_font("Segoe", "B", 11)
    pdf.set_x(14)
    pdf.cell(45, 9, f"  {label}", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    # EN label
    pdf.set_fill_color(*CREAM)
    pdf.set_text_color(*GREEN_DARK)
    pdf.set_font("Segoe", "B", 7)
    pdf.set_x(14)
    pdf.cell(12, 5, "  EN", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # EN body
    pdf.set_x(14)
    pdf.set_text_color(*TEXT_DARK)
    pdf.set_font("Segoe", "", 9.5)
    pdf.multi_cell(182, 5.5, en_text)
    pdf.ln(6)

    # Divider
    pdf.set_draw_color(*DIVIDER)
    pdf.set_line_width(0.3)
    pdf.line(14, pdf.get_y(), 196, pdf.get_y())
    pdf.ln(6)

    # AR label
    pdf.set_fill_color(*GOLD_LIGHT)
    pdf.set_text_color(*GOLD)
    pdf.set_font("Segoe", "B", 7)
    pdf.set_x(14)
    pdf.cell(12, 5, "  AR", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # AR body — reshaped + bidi, right-aligned
    ar_display = prepare_arabic(ar_text)
    pdf.set_x(14)
    pdf.set_text_color(*TEXT_DARK)
    pdf.set_font("Segoe", "", 9.5)
    pdf.multi_cell(182, 5.5, ar_display, align="R")
    pdf.ln(4)

    # Hashtags (Instagram only)
    if hashtags_en or hashtags_ar:
        pdf.set_fill_color(*CREAM)
        pdf.set_text_color(*MUTED)
        pdf.set_font("Segoe", "", 8)
        pdf.set_x(14)
        en_tags = "  ".join(hashtags_en)
        ar_tags = "  ".join(prepare_arabic(tag) for tag in hashtags_ar)
        tag_line = en_tags
        if ar_tags:
            tag_line += "    " + ar_tags
        pdf.multi_cell(182, 5, tag_line, fill=True)
        pdf.ln(2)


def build_pdf(data: dict, output_path: Path) -> None:
    date_str = datetime.now().strftime("%d %B %Y")
    pdf = SocialPDF(date_str=date_str, orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.set_margins(14, 20, 14)

    topic = data.get("topic", "Social Content")
    platform_data = data["platforms"]

    for platform in ["linkedin", "instagram", "facebook"]:
        pdf.add_page()
        pdf.ln(8)

        # Topic hero strip
        hero_y = pdf.get_y()
        pdf.set_fill_color(*CREAM)
        pdf.rect(0, hero_y, 210, 22, "F")
        pdf.set_fill_color(*GREEN_DARK)
        pdf.rect(0, hero_y, 4, 22, "F")
        pdf.set_xy(14, hero_y + 3)
        pdf.set_text_color(*MUTED)
        pdf.set_font("Segoe", "", 7)
        pdf.cell(0, 4, "THOUGHT LEADERSHIP  —  MENA SMEs", new_x="LMARGIN", new_y="NEXT")
        pdf.set_x(14)
        pdf.set_text_color(*TEXT_DARK)
        pdf.set_font("Segoe", "B", 13)
        pdf.cell(0, 8, topic, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(12)

        draw_platform_section(pdf, platform, platform_data[platform])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(output_path))


def main():
    parser = argparse.ArgumentParser(description="Generate branded AGENCINA social content PDF.")
    parser.add_argument("--data-file", required=True, help="Path to JSON data file")
    args = parser.parse_args()

    with open(args.data_file, "r", encoding="utf-8") as fh:
        data = json.load(fh)

    date_tag    = datetime.now().strftime("%Y%m%d")
    output_path = Path(f"live/social/social-posts-{date_tag}.pdf")

    print("Generating social content PDF ...")
    build_pdf(data, output_path)
    print(f"PDF_PATH:{output_path}")
    if not ARABIC_SUPPORT:
        print("WARNING: arabic-reshaper / python-bidi not installed. Arabic text rendered without reshaping.")


if __name__ == "__main__":
    main()
