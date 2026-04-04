# 003 — Implicit Data Fallback with Demo Badge

**Date:** 2026-04-03

## Decision

Data loaders check `data/generated/` first (personal), fall back to `data-sample/generated/` (demo). A visible "Sample Data" badge appears in the UI when running in demo mode.

## Context

The repo is public. Personal financial data must be gitignored, but the app should be buildable and runnable by anyone who clones it.

## Rationale

- Implicit fallback means `npm run dev` just works for new contributors — zero setup
- The demo badge prevents confusion about which data you're looking at
- No env vars or config flags needed for the common case

## Alternatives Considered

- **Explicit mode only** (`DEMO_MODE=true`) — extra friction for new users, easy to forget which mode you're in
- **Silent fallback without badge** — risk of developing against sample data without realizing it
