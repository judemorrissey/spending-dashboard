# 002 — Keep Pipeline in Python

**Date:** 2026-04-03

## Decision

Keep all pipeline scripts (PDF stripping, statement parsing, Amazon export parsing) in Python. Provide npm script wrappers for convenience.

## Context

The data pipeline converts raw inputs (Chase PDF statements, Amazon order exports) into processed CSV/JSON that Astro reads at build time.

## Rationale

- `pdfplumber` (Python) has no JS equivalent for structured table extraction from bank statement PDFs
- Since Python is required for statement parsing anyway, porting the Amazon parser to TS doesn't eliminate the Python dependency
- The pipeline runs infrequently (new statements ~monthly) — language consistency matters less here than in the dashboard code
- npm wrappers (`npm run pipeline:statements`, `npm run pipeline:amazon`) reduce friction

## Alternatives Considered

- **Port everything to TS** — blocked by lack of JS PDF table parsing library
- **Port only Amazon parser to TS** — possible but creates a split without eliminating Python dependency
