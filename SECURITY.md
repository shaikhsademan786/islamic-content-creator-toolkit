# Security Policy

This repository is a documentation and manual-workflow project at present. It contains no
cloud backend, no accounts, no analytics, and no automated publishing system. If those are
added later, this policy applies with the same expectations and the scope should be updated.

## Supported versions

| Version | Supported |
|---|---|
| `main` | Yes — fixes are applied here |
| Released versions | None yet; no releases exist |

There are no packaged binaries or hosted services to secure at this time.

## Reporting a vulnerability

Please report security issues privately rather than opening a public issue.

- Prefer GitHub's private vulnerability reporting / Security Advisories feature if it is
  enabled on this repository.
- If that is unavailable, contact the maintainer through the GitHub profile at
  https://github.com/shaikhsademan786 and avoid posting sensitive details publicly.
- Include: a description, the affected file or component, steps to reproduce, expected and
  actual behavior, potential impact, and the commit or version involved.
- Do not include real credentials, private keys, or personal data. Redact them.
- Target response is acknowledgment within 10 business days; this is a target, not a
  guarantee. Reports are reviewed as capacity allows.

Please do not run destructive, disruptive, or unauthorized tests against this project or
its infrastructure. Because the project is local-first and documentation-only, most reports
will concern repository hygiene, dependency or build configuration, or unsafe handling of
data if software is added.

## Scope

In scope:

- Committed or accidentally exposed secrets, credentials, and API keys.
- Dependency and supply-chain risks (unpinned or malicious packages, unverified downloads).
- Unsafe data handling: personal information, user content, backups, and exports.
- Path or filesystem issues if local tools are added (for example, following symlinks or
  writing outside an intended directory).
- Injection or tool-abuse risks if any AI or automation capability is added.
- Integrity problems: fabricated citations, forged verification records, or altered evidence.
- Insecure default configuration, logging of sensitive data, or missing encryption where a
  feature is added.

Out of scope:

- Security of third-party services, platforms, or accounts that are not operated by this
  project.
- Theological or religious accuracy disputes. Those are content-integrity matters handled
  under `policies/verification-policy.md` and `policies/source-policy.md`; report them there
  or in an issue so they can be traced to a source record.

## Secrets and credentials

- Never commit API keys, tokens, private keys, `.env` files, or credentials. `.gitignore`
  covers common patterns, but ignore rules are not a substitute for not creating the file.
- Prefer environment variables or the operating system's secure credential store. Do not
  put keys in prompts, logs, exports, screenshots, or the verification ledger.
- Use scoped and rotatable credentials where a provider supports it. Separate development
  and production use.
- If a secret may have been committed or exposed: assume it is compromised, rotate or revoke
  it first, and then report it. Do not attempt silent history rewriting; coordinate with the
  maintainer.
- If a report contains a live secret, revoke it immediately rather than waiting for the
  normal triage process.

## Data protection

- The project is local-first by design. Minimize collection and avoid requiring personal
  data. The ledger is intended to contain source and verification metadata only, not
  personal information.
- Do not store personal data, credentials, or private content in the ledger or in
  documentation templates.
- Backups should be protected where they contain user content. Encrypt backups when the
  data is sensitive.
- If an AI or cloud capability is added later, disclosure and consent are required before
  any content leaves the device. Review the provider's current data-retention and
  training terms for the specific plan; do not assume a provider is private or unused for
  training without checking.
- Any future web service must keep credentials server-side, use transport encryption, and
  define retention, deletion, and access rules.

## Supply chain and dependencies

- Pin dependencies and use lockfiles when a package manager is introduced.
- Review dependency updates; avoid unnecessary dependencies.
- Verify downloads and checksums where the provider provides them.
- Review the license and provenance of any model artifact, dataset, or translation before
  use. Source and licensing rules are in `policies/source-policy.md`.
- Do not install or execute code from untrusted archives without inspecting it and keeping
  it in an isolated directory.

## Engineering expectations when software is added

- Validate and sanitize all external input; treat model output, web content, and uploaded
  files as untrusted.
- Keep automation least-privilege. Do not grant broad filesystem, network, or tool access.
- No automated publishing or autonomous distribution of religious content. Publication
  requires the human gate in `policies/publication-policy.md`.
- If any multi-user or hosted feature is added, use correct authentication and
  authorization, least-privilege scopes, and secure session handling.
- Enable secret scanning and dependency vulnerability scanning; add tests for unsafe input
  handling.
- Log minimally and redact credentials and personal data.

## Disclosure

Report issues through the private channel above so they can be fixed before public detail.
Coordinate timing with the maintainer. Credit for responsible disclosure is welcome but
optional.

## Contact

Maintainer: https://github.com/shaikhsademan786