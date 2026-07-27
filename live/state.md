# Session State

*Updated at the end of each session. Read this FIRST on startup.*

## Last Session
- **Date:** 2026-05-21
- **Summary:** Built social content PDF generator. New equipment: `equipment/generate-social-pdf.py` (reads `live/social/.tmp-social-data.json`, generates branded 3-page PDF per platform: LinkedIn, Instagram, Facebook). Bilingual EN + AR with proper Arabic reshaping via arabic-reshaper + python-bidi. Output to `live/social/` (gitignored). Dependencies added: `arabic-reshaper`, `python-bidi`. Generated first PDF: `live/social/social-posts-20260521.pdf` — thought leadership post on automation gap in MENA SMEs.

## Open Tasks

### Blocked Orders
- **ORD-2026-006 Cairo Halal Logistics** — Build (70% complete) — needs unblocking
- **ORD-2026-003 Kontrast Studio** — Build (65% complete) — needs unblocking
<!-- last synced: 2026-07-27 -->

- Define quarterly goals in detail (intel/wins.md is seeded — refine together)
- Complete HR Consultant Automation project
- **REVIEW & SEND** Foster & Marsh Legal follow-up — Gmail draft ready (ID: r-560701422834561800), go to Gmail Drafts
- **FOLLOW UP** Zayd Property — $6,500 quote sent, follow-up overdue
- Review and send Sahel Cafe Group proposal PDF (`live/proposals/PROP-20260428-2016_sahel-cafe-group.pdf`)
- Fill in remaining .env fields: BUSINESS_ADDRESS, BUSINESS_PHONE, bank details
- **OVERDUE** Website / landing page — deadline was 2026-05-15

## Current Priorities
1. Finding clients
2. Website / landing page — overdue, needs immediate action
3. Pricing structure finalised

## Active Projects
- **HR Consultant Automation** — client onboarding, data scraping, market research. Status: Active.

## Skill Registry (live)

| Skill | Trigger | Status | Scope |
|-------|---------|--------|-------|
| `/frontend-design` | build UI, landing page, component, design | Live | Global |
| `/copywriting` | write copy, rewrite page, marketing copy | Live | Global |
| `/eisenhower` | prioritise tasks, eisenhower matrix | Live | Global |
| `/social-content` | LinkedIn post, Twitter thread, social media, content calendar, social scheduling | Live | Global |

## Subagent Registry (live)

| Agent | Trigger | Status | Location |
|-------|---------|--------|----------|
| `research-trends` | research trends, content trends, trend report, trends PDF | Live | `.claude/agents/research-trends.md` |
| `code-reviewer` | review my code, check my changes, audit this file | Live | `.claude/agents/code-reviewer.md` |
| `lead-qualifier` | qualify [company], research this lead, check this prospect, tell me about [company] before I reach out | Live | `.claude/agents/lead-qualifier.md` |
| `proposal-writer` | write proposal for [client], draft proposal, generate proposal for [client] | Live | `.claude/agents/proposal-writer.md` |
| `morning-brief` | morning brief, daily brief, what's on today, morning update, situation report, brief me | Live | `.claude/agents/morning-brief.md` |
| `n8n-workflow-builder` | build n8n workflow, automate [X] in n8n, create n8n automation, n8n workflow for [X] | Live | `.claude/agents/n8n-workflow-builder.md` |
| `client-email-drafter` | draft follow-up for [client], email [client], follow up [client], write to [client], chase [client] | Live | `.claude/agents/client-email-drafter.md` |
