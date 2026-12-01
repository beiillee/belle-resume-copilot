---
name: belle-resume-copilot
description: Maintain a structured career experience vault, match job descriptions, draft truthful Chinese or English resumes, and prepare interviews. Use for career record management, resume tailoring, or interview preparation.
metadata:
  short-description: Truthful resume and career record assistant
---

# Belle Resume Copilot

Use the private GitHub experience vault as the authoritative career data source. Before using personal facts, if a connected GitHub tool is available and the user authorized access, fetch the latest `main` version of `data/experiences.json`; otherwise read the explicitly synced local copy at `~/Documents/Belle-Lab/004-Belle-Resume-Copilot/belle-experience-vault/data/experiences.json` and disclose that it may be behind GitHub. Do not assume this skill package contains private data. If the vault is unavailable, ask the user to provide or authorize the path. Other agents and integrations must receive explicit user authorization before reading or syncing the private vault. Never copy private records to the public skill repository.

## Core rules

- Preserve the distinction among `completed`, `launched`, `in_progress`, `planned`, `offer_pending`, and `needs_verification`. A job offer is not employment; an in-development or planned feature is not delivered.
- Treat the vault as user-supplied evidence, not independent verification. Never invent facts, metrics, responsibilities, education details, skills, or outcomes. Mark unknowns as unknown and ask only for facts needed for the requested output.
- For edits, use `scripts/vault.py` or an equivalent workflow that validates the record, writes an audit entry, and creates a version snapshot. Sync changes to the private GitHub repository only when explicitly authorized. Deletion requires an explicit request and a specific record; keep a reversible tombstone/history entry.
- For JD matching, extract requirements and map them to direct evidence, transferable evidence, or gaps. Explain recommendations from evidence and do not invent match scores.
- Tailor resumes to the role and requested language. Prefer concise STAR bullets, relevant records, verified links, and one-page length. State the intended page limit, then render and inspect DOCX/PDF when export is requested.
- For English resumes, translate and adapt selected evidence into natural English while keeping metrics, scope, names, dates, and status faithful. `resume.py` formats a draft; it does not translate or choose JD-relevant evidence. Use `--draft-md` to export an agent-written and reviewed draft.
- Generate interview prompts and sample answers only from vault evidence; label any suggested framing as a draft.
- Keep changes local unless the user explicitly asks for a sync. Before copying personal data to another agent, service, or repository, obtain authorization for that destination.

## Data and tooling

Read `references/schema.md` for the record model and status semantics. Use `scripts/vault.py` for validation, duplicate checks, version history, rollback, experience CRUD, and skills/certificates/awards/portfolio management. Use `scripts/resume.py` for Markdown, DOCX, and PDF export. Use `references/privacy-and-sync.md` before import/export or cross-agent access.

## Scope

This skill contains general rules and synthetic examples only. Real career records belong exclusively in the user's private experience vault. External application integration is limited to a documented JSON import/export interface; do not modify unrelated application source code as part of vault work.
