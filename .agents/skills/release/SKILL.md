---
name: release
description: Prepare a new flask-openapi release by bumping only the version string in flask_openapi/__version__.py and prepending a matching entry to CHANGELOG.md. Use when the user asks to bump the version, cut a release, or prepare a new version.
---

# Release Skill

Prepare a release of flask-openapi. This skill has a **strict, narrow scope**: it may modify **only** two files.

## Hard constraints

- The **only** files you may edit are:
  - `flask_openapi/__version__.py` — change the version string only
  - `CHANGELOG.md` — prepend one new version section
- Do **not** touch any other source file, the docs, `pyproject.toml`, `uv.lock`, tests, or CI workflows. The version is read dynamically by hatchling, so never add or change a `version` field in `pyproject.toml`.
- Do **not** run `git commit`, create a tag, or push. Committing is a separate decision the user makes explicitly.
- Do not invent changes. Every changelog bullet must be backed by real commits.

## Procedure

### 1. Read the current state

- Read the current version from `flask_openapi/__version__.py` (a single line: `__version__ = "X.Y.Z"`).
- Read the top of `CHANGELOG.md` to confirm the heading/date/bullet style and the last released version.
- Inspect `git log` since the last release to collect the changes to document. A tag for the current version may not exist yet; when unsure, use the most recent `## vX.Y.Z` heading in `CHANGELOG.md` as the baseline and confirm with the user.

### 2. Confirm the target version

- Use the version the user specifies. If none is given, propose the next version and ask before writing.
- Follow semantic versioning `MAJOR.MINOR.PATCH`:
  - PATCH — bug fixes only
  - MINOR — backward-compatible new features
  - MAJOR — breaking changes
- The changelog heading uses the `v` prefix (`v5.0.1`); `__version__.py` does not (`"5.0.1"`).

### 3. Update `flask_openapi/__version__.py`

Replace only the version string, keeping the exact one-line form, e.g.:

```python
__version__ = "5.0.1"
```

### 4. Prepend the `CHANGELOG.md` entry

Add a new section at the very top, above the current latest version, following the existing format exactly:

```markdown
## vX.Y.Z YYYY-MM-DD

- Short description by @author in #PR
```

Rules:

- Date is today's date in `YYYY-MM-DD` (use the current date provided in the session, not a hardcoded value).
- Derive each bullet from the actual commits since the last release (`git log`). Keep the existing phrasing style: a short description, then `by @author in #PR` when that information is available in the commit message.
- Do not duplicate bullets already present under an earlier version.
- Preserve all existing entries verbatim; only insert the new block.

### 5. Verify

- Re-read both files and confirm:
  - `flask_openapi/__version__.py` contains only the new version string.
  - The new changelog section is at the top and correctly formatted.
- Run `git diff -- flask_openapi/__version__.py CHANGELOG.md` and report the diff to the user.
- Do not commit. Tell the user the files are ready and let them decide when to commit.

## Summary to report

State the old version, the new version, the date used in the changelog, and the number of bullets added — then stop.
