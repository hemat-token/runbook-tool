# Security Policy

## Model

- **Read-only** toward the analyzed project: nothing is written, deleted or executed there. Output inside the project is
  refused unless `--allow-output-in-project`.
- No network access and nothing is sent anywhere.
- Symlinks are not followed; XML containing DTD/ENTITY declarations is rejected.
- Tokens, passwords, API keys, JWTs, private keys and URL credentials are redacted before they reach the database or reports
  (`--no-redact` disables this). Redaction is pattern-based and does not guarantee every secret is caught; add your own
  patterns via `redaction.extra_patterns` in `config.json`.
- `ai-task.md` marks log and source excerpts as data, not instructions, to reduce prompt-injection risk. Agents should still
  treat log content as untrusted.

## Reporting a vulnerability

Please report privately to the maintainers (do not open a public issue) with reproduction steps and the version.
We aim to respond within 7 days.
