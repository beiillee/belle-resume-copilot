# Independent plugin extension plan

**Status: planned.** No plugin, API server, OAuth flow, or remote vault access is implemented.

1. Keep this Agent Skill as the workflow layer and add a narrowly scoped MCP server as the data/action layer.
2. Implement read-only vault lookup first. Add create/update/delete only after per-user OAuth, explicit confirmation on writes, schema validation, audit snapshots, and private repository authorization are in place.
3. Use a per-user private GitHub connection or a user-hosted local bridge. Do not embed tokens in the skill, plugin manifest, or GPT instructions.
4. Package the skill under `skills/belle-resume-copilot/`, add a portable plugin manifest and MCP configuration, and add Codex-specific metadata only where needed. Keep the personal vault outside the package.
5. Build integration tests for authorization denial, read scope, write confirmation, rollback, and public/private boundary. Review the exact scopes and data flow before enabling any account connection.

An independently installable plugin requires authentication, endpoint hosting or a local server, security review, and platform-specific publishing. The current deliverable is a native Agent Skill and a manual GPT Builder template.
