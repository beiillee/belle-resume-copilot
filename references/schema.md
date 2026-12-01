# Experience vault schema

The authoritative file is `data/experiences.json` in the private vault. Format: UTF-8 JSON object with `schema_version`, `profile`, `skills`, `certificates`, `awards`, `portfolio`, and `experiences` arrays.

Every experience record contains:

| Field | Type | Meaning |
|---|---|---|
| `id` | string | Stable unique ID, such as `EXP-001` |
| `category` | string | `education`, `internship`, `project`, `research`, `competition`, `campus`, or `other` |
| `name` | string | Display name |
| `start_date`, `end_date` | string or null | ISO date/month/year or null; preserve source precision |
| `background` | string | Context and objective |
| `responsibilities` | string array | User's work, not team-wide assumptions |
| `tech_stack` | string array | Tools and methods evidenced in the source |
| `quantified_results` | string array | Verified measurements only; empty when none are established |
| `status` | string | `completed`, `launched`, `in_progress`, `planned`, `offer_pending`, `needs_verification` |
| `links` | string array | Verified live project or portfolio URLs |
| `skill_tags` | string array | Searchable skills |
| `source` | string array | Provenance, such as source file and user confirmation |
| `created_at`, `updated_at` | string | UTC ISO-8601 timestamps |
| `notes` | string | Qualification, uncertainty, or next verification action |

Profile details and skills also include sources and a verification state. Do not coerce an unknown or approximate date into a precise date. Preserve metrics with their original unit and scope. `needs_verification` is not evidence of completion.

The JSON Schema is in `experience.schema.json`. Run `python3 scripts/vault.py validate --vault PATH` after imports or edits. Duplicate detection compares normalized name, category, and overlapping dates; review flagged records rather than merging automatically.

Use `collection-list`, `collection-add`, `collection-update`, and `collection-delete` for skills, certificates, awards, and portfolio links. Collection entries get stable IDs and timestamps. These changes create a data snapshot and audit-log entry just like experience updates.
