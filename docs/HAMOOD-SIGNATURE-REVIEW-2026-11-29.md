# Fleedfolio — Hamood signature design review

**Date:** 29 November 2026  
**Targets:** `https://folio.fleed.app` and `https://fleed.online` (verified as the same application build)  
**Base checkpoint:** `bc0f05b8389895f23c72f2ee600bb1e6daf5bd40`  
**Branch:** `design/hamood-signature-2026`

## Product boundary

Fleedfolio is the portfolio/CV editor. It is distinct from the public project index at `fleed.app`, Studeed and FleedAI. Its root route is the guest editor; public portfolios are separate routes. This design pass is an editor-chrome and shared visual-language pass, not a replacement editor or landing-page migration.

## Three drafts reviewed

### Draft A — Editorial desk (selected)
Keep the creator's portfolio as the canvas. Bring the app chrome into the Hamood family: near-black/paper contrast, cooler neutral accents, precise typographic rhythm, thin separators and a carefully restrained frosted dock and sheets. Portfolio typography and composition remain controlled by the creator's chosen expression. The editor stays immediate, quiet and content-first.

### Draft B — Atelier canvas
A more tactile, light-led workspace with a paper editing surface, serif display type, a side panel and large preview transitions. It could feel special for creative users, but makes the editor shell and portfolio canvas harder to distinguish and risks making the default editor too opinionated.

### Draft C — Studio control surface
A dense panel-led interface with a layout library, settings inspector and a compact canvas. Strong for advanced creators, but it would overcomplicate the guest-first default and repeat controls that the existing dock already exposes.

**Decision:** Draft A. Retain the existing Folio/Atelier/Index/Studio/Terminal expressions and creator palettes. Apply the Hamood signature to the surrounding product chrome, not by flattening each user's own portfolio into one theme.

## Shared signature tokens

Use the Hamood neutral family: `#09090b`, `#111114`, `#19191d`, `#f7f7f8`, `#f0f0f2`, `#dedee2`, `#a6a6af`, `#73737d`; cool slate accent `#a7abc2` only for focus and small state cues. Keep the existing creator palette system authoritative within the canvas.

## Non-negotiable guardrails

- Guest creation, local drafts, preview, publishing, custom slugs, published edit tokens, CV and JSON backup/import remain available.
- Preserve `blank:draft`, `blank:published`, `fleedfolio:custom-slug` and onboarding preference keys.
- Preserve old `/p/{id}` and `/@username` routes, published IDs, D1 schema and existing Worker/binding identities.
- Don't merge layout or typography chrome changes into the user's actual portfolio canvas without a clear boundary.
- Keep onboarding skippable and reopenable; respect reduced motion and keyboard/touch alternatives.
- No fabricated examples presented as users, client quotes, metrics or product claims.
- No new storage, paid services, auth, DNS or production D1 migrations.
- Never enable image upload claims until the storage route works end-to-end.

## Review checklist

Check the blank guest state and populated portfolio, very long project descriptions/URLs, all five expressions, theme switching, editor/preview switching, publish/update, slug validation, JSON export/import, printable CV, old published URLs, focus order, touch controls, reduced motion, and 375/768/1440 widths. A passing typecheck is not visual QA.

## Change boundary

The companion stylesheet is loaded after existing portfolio styles so it can refine the app shell without deleting the established component system. This branch does not change Worker/D1 settings or deploy to production.
