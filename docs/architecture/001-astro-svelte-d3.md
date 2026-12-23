# 001 — Astro + Svelte + D3

**Date:** 2026-04-03

## Decision

Use Astro as the framework, Svelte for interactive islands, D3 for chart math (scales, axes, layouts) with Svelte owning the DOM.

## Context

Migrating a monolithic 470KB HTML dashboard to a proper web app. The dashboard is mostly static (data baked at build time) with interactive charts and a few dynamic UI elements (modals, sortable tables, tooltips).

## Rationale

- **Astro** — static-first, islands architecture ships minimal JS, file-based routing maps naturally to dashboard tabs
- **Svelte** — smallest bundle of the island framework options, compile-time reactivity aligns with Astro's philosophy, no virtual DOM overhead
- **D3 + Svelte** — D3 handles the math, Svelte handles the DOM. Avoids the D3-fights-React problem. The existing dashboard uses Chart.js but D3 is more composable for the chart variety needed (bars, lines, donuts, heatmap).

## Alternatives Considered

- **Next.js (static export)** — heavier framework, richer ecosystem, but overkill for a local-first static dashboard
- **Vite + vanilla TS** — maximum control, but rebuilds routing/composition from scratch
- **React islands** — larger ecosystem and Recharts integration, but bigger bundles and less aligned with Astro's static-first model
