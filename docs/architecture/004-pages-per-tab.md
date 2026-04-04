# 004 — Astro Pages Per Tab

**Date:** 2026-04-03

## Decision

Each dashboard tab (Overview, Categories, Heatmap, Merchants, Large Txns, Amazon) is its own Astro page. Interactive elements within each page are Svelte islands.

## Context

The original HTML dashboard uses JS-based tab switching in a single page. Need to decide between replicating that pattern or using Astro's native routing.

## Rationale

- Astro-native approach — each page is independently loadable and URL-shareable
- Minimal JS per page — only the islands needed for that tab hydrate
- Amazon tab's lazy init happens naturally (Svelte islands hydrate on navigation, not at initial load)
- Tab switching feels instant since static pages are tiny

## Alternatives Considered

- **Single page with Svelte tab app** — closer to original HTML pattern, smoother transitions, but ships more JS and loses URL-per-tab
