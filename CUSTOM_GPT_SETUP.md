# Custom GPT setup

`custom-gpt/config.json` is a settings template for manual setup in ChatGPT GPT Builder; it is not a directly importable GPT package. Create a GPT, copy its name, description, instructions, and conversation starters from that file, then select capabilities to match. Add the supplied SVG icon if the builder accepts it. Keep Web Search off unless a specific task needs it.

Upload private `data/experiences.json` to Knowledge only after you choose to give this GPT access. This is a static copy: update it manually after vault changes and remove the old copy. A custom GPT cannot read the local vault or private GitHub repository by these files alone. Do not add an Action or external API until you deliberately configure authentication and access controls.

## Quick start prompts

- **Resume:** “Use the authorized vault and this JD to draft a one-page Chinese resume. Mark ongoing work accurately and list only verified metrics.”
- **JD match:** “Extract the role requirements, map them to direct evidence, transferable experience, and gaps, then recommend the strongest records.”
- **Add experience:** “Help me add this experience. Ask for missing dates, responsibilities, status, source, and verified outcomes, then show the proposed record before saving.”
- **Manage records:** “List my experiences by status and category. Show records needing verification and suggest safe updates.”
- **Interview:** “Prepare likely interview questions and evidence-based answer outlines for this JD. Flag unsupported claims.”
- **English resume:** “Draft a one-page English resume for this JD from authorized records; preserve status, scope, and uncertainty.”

## Implementation status

Implemented in this project: Agent Skills metadata and folders; Codex selector metadata; icon asset; GPT Builder setup template; six conversation starters; local JSON vault operations and resume export scripts. A GPT has not been created in the user's account. Native selection depends on each host's Skill support. Private vault connectivity and automated GPT synchronization require a separately authorized integration.
