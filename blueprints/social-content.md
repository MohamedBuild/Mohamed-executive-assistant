# Blueprint: Social Content PDF

## Goal
Generate a branded AGENCINA PDF with thought leadership posts repurposed across LinkedIn, Instagram, and Facebook — bilingual (English + Arabic) — in Mohamed's personal brand voice. The PDF is the deliverable: ready to reference when posting, share with a content assistant, or archive.

## Required Inputs
- **Topic / insight** — the core idea to repurpose (1–2 sentences is enough)
- **Brand voice** — personal (Mohamed) or company (AGENCINA)
- **Language** — English only, Arabic only, or bilingual EN + AR
- **Platforms** — default is LinkedIn, Instagram, Facebook

## Pre-flight Checks
1. `equipment/generate-social-pdf.py` is present
2. Dependencies installed: `pip install -r equipment/requirements.txt` (includes `arabic-reshaper`, `python-bidi`)
3. `live/social/` directory exists — the script creates it automatically if not

## Equipment
`equipment/generate-social-pdf.py`

## Sequence

### Step 1 — Write the posts
Architect (me) writes all three platform posts inline. No script needed for this step.

Platform specs:

| Platform | Length | Hook style | Format |
|----------|--------|------------|--------|
| LinkedIn | 300–400 words | Story hook — open with a real observation | Long-form text, soft CTA at end |
| Instagram | 150–200 words + hashtags | Contrarian or curiosity — punchy first line | Short paragraphs, hashtags below AR section |
| Facebook | 200–250 words | Question hook — pull the community in | Conversational, CTA invites comments |

For each platform: write full English post, then full Arabic post.
Voice rules: no jargon, no corporate speak, no emojis, no filler — every sentence earns its place.

### Step 2 — Save to data file
Save all content to `live/social/.tmp-social-data.json` using this schema:

```json
{
  "date": "YYYY-MM-DD",
  "topic": "Short topic label",
  "platforms": {
    "linkedin":  { "en": "...", "ar": "..." },
    "instagram": { "en": "...", "ar": "...", "hashtags_en": [...], "hashtags_ar": [...] },
    "facebook":  { "en": "...", "ar": "..." }
  }
}
```

### Step 3 — Generate PDF
```bash
python equipment/generate-social-pdf.py --data-file live/social/.tmp-social-data.json
```

Output: `live/social/social-posts-YYYYMMDD.pdf`

### Step 4 — Report
- Confirm PDF path and file size
- Surface the LinkedIn post body for quick review (it's the longest)
- Flag any Arabic rendering notes

## Expected Output
- `live/social/social-posts-YYYYMMDD.pdf` — 3-page branded PDF, one page per platform
- Each page: AGENCINA header (dark green), platform colour badge, EN section, AR section (right-aligned), hashtags on Instagram page
- Footer: page number

## PDF Layout Reference
- Header bar: dark green (`#1a5c2a`) with "AGENCINA — Social Content" + date
- Hero strip per page: topic label + platform badge in platform colour
- EN section: cream label, body text
- AR section: gold label, body text right-aligned (properly shaped via arabic-reshaper + bidi)
- Footer bar: dark green with page number

## Failure Handling
| Problem | Action |
|---------|--------|
| `arabic-reshaper` / `python-bidi` not installed | Run `pip install -r equipment/requirements.txt` |
| Segoe UI font not found (`C:/Windows/Fonts/segoeui.ttf`) | Windows-only script. On other OS: replace font path with a Unicode TTF that supports Arabic (e.g. Noto Sans Arabic) |
| `live/social/` unwritable | Check folder permissions — script creates the directory automatically |
| Arabic text appears garbled | Confirm `arabic-reshaper` and `python-bidi` are installed and not throwing import errors |
| PDF is blank or truncated | Check `auto_page_break` margin — reduce if content overflows silently |

## Notes
- Arabic reshaping: uses `arabic-reshaper` (glyph shaping) + `python-bidi` (RTL direction) — text renders correctly right-to-left in the PDF
- Font: Segoe UI (Windows system font) — supports full Unicode including Arabic and special characters like `→`
- The `.tmp-social-data.json` file is the edit point. Change the content there and re-run the script to regenerate without rewriting anything
- `live/social/` is gitignored — PDFs stay local
- Rerunning on the same day overwrites the file (date-stamped filename). Add a time suffix if you need multiple versions in one day
