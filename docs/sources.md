# Sources

## Phase 2 (looked up 2026-12-16)

- Claude Code plugin manifest: https://code.claude.com/docs/en/plugins-reference (2026-12-16). Manifest at `.claude-plugin/plugin.json`; the manifest is optional and only `name` is required (kebab-case). Skills are found in `skills/<name>/SKILL.md` at the plugin root. `claude plugin validate .` is the authoritative check; it reports "Validation passed", "passed with warnings" or "failed".
- Agent Skills specification: https://agentskills.io/specification (2026-12-16). `name`: 1-64 chars, lowercase letters, digits, hyphens, must match the folder name. `description`: 1-1024 chars. Body under 500 lines recommended. Reference validator: `skills-ref` (https://github.com/agentskills/agentskills/tree/main/skills-ref). Installed from PyPI (`pip install skills-ref`, version 0.1.1, author Keith Lazuka, anthropic.com address) into a throwaway venv outside the project; its command is `agentskills validate skills/color-cycling` (the `skills-ref` command name from the docs is not installed by this version).
