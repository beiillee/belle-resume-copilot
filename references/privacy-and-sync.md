# Privacy, agent access, and synchronization

- Keep personal records, contact details, source documents, audit history, and private links in `belle-experience-vault` only. Never add them to this public project or its history.
- An agent may read the private vault only after the user authorizes that agent and the current task. Authorization to use this skill does not authorize transfer to another agent, repository, or service.
- Keep the private Git repository as the single authority. A connector-enabled agent must fetch the latest `main` version before edits, then commit data and audit/history updates only when the user authorizes the sync. A local-only agent must disclose the local copy may lag GitHub; do not sync automatically.
- If no GitHub connector is available, use a clone with normal Git credentials: `git clone https://github.com/beiillee/belle-experience-vault.git`; set `BELLE_EXPERIENCE_VAULT` to that clone; pull before editing, then validate, review the diff, commit, and push only after the user authorizes the sync.
- Use JSON import/export for external application integration. This project provides an interface only; it must not modify unrelated application code or transmit data unless explicitly requested.
- Before public publication, inspect staged files and all Git history for names, email, phone, credentials, private URLs, personal timelines, and source material. Publish only after the user reviews the exact proposed public contents and confirms.
- When transferring records, export only the requested subset and destination. Prefer a temporary file with restrictive permissions; remove it after confirmed import.

Suggested environment override: `BELLE_EXPERIENCE_VAULT=/absolute/path/to/belle-experience-vault`.
