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

## Iteration cycle 2 — research-informed direction

**New draft: Draft D — The living document studio.** This replaces the earlier "Editorial desk" as the preferred candidate for further implementation. It is a more specific, more authored design—not a change to the data model or editor workflow.

### Why the first draft was not enough

The first signature CSS changed only a small part of the dock and the top navigation. It did not fully resolve the relationship between Edit/Preview, Add, Customise, Hide and Publish, and it did not meaningfully refine the two contextual sheets. It was a colour pass, not a finished editor design.

### Draft D anatomy

- **Canvas first:** portfolio remains full-width and immersive. No permanent sidebar that squeezes the published page. The creator sees what they're making.
- **Dock as one instrument:** one floating capsule with a mode group (Edit / Preview), tool group (Add / Customise) and action group (Hide / Publish). The publish button is the only high-emphasis action. Hide is deliberately quieter.
- **Star-state language:** one small four-point star marker sits in the mode group. It morphs into related rounded geometric states as Preview, Add or Customise becomes active. It never duplicates itself, pulses constantly, or becomes a glitter field. It is an active-state indicator, not a logo. Hamood's pointer-following cursor remains exclusive to hamood.uk.
- **Add shelf:** keep the existing searchable Elements library. Improve the visual grouping and clarity of each choice; no duplicate element catalogue or new block schema.
- **Customise:** retain the existing Feel / Fine tune split. Feel gives a visual, swipeable choice of expressions and palette previews. Fine tune remains the home for detailed typography, spacing, sections, atmosphere, import/export, CV, walkthrough, custom address and reset. Keep utility actions accessible but not in the first visual row.
- **Publish:** use a single clear Publish / Update action, real loading/disabled feedback, then the existing share dialog. Do not add another save system or false published state.
- **Motion:** the dock, star marker and sheets share one spring/easing family. The canvas does not zoom or slide away unnecessarily. Reduce motion and reduced transparency are respected.
- **Responsive fit:** at 1440px the dock reads as a single intentional control surface; at 768px it remains centred with sensible grouping; at 390/320px labels collapse while tap targets remain usable and sheets stay inside the visible viewport/safe area.

### Critique of Draft D

| Test | Draft D assessment | Required correction |
|---|---|---|
| Canvas priority | Strong | Do not introduce a permanent editor rail |
| Dock hierarchy | Stronger than the first pass | Verify exact width and spacing at 320/390px |
| Star motif | Signature-bearing | One marker only; avoid decorative duplication |
| Add vs Customise | Clear separate jobs | Make sheets visually related but recognisably different |
| Craft influence | Contextual block shelf and readable canvas | Don't copy Craft's two-sidebar desktop layout |
| Apple influence | Hideable tools, clear primary action, keyboard/touch | Never make essential commands hover-only |
| Google influence | Morphing geometry provides expressive state feedback | Motion must not carry meaning by itself |
| Framer influence | Real canvas and responsive preview | No unsupported layer-tree/canvas features |
| Release risk | Low when CSS/markup-only | Run the actual browser workflow and preserve storage/URLs |

### Evidence still required before release

Run the existing Playwright review at 320, 390, 768 and 1440px, then inspect its screenshots—not only the green CI state. Specifically inspect the dock, both sheets, the publish/share dialog (using a mocked success state, never a real publish), a long portfolio, CV mode, and reduced motion. The current browser test only exercises a subset of the UI; extend it to verify star marker states and dock positioning without weakening existing assertions.

Reference synthesis: [Craft](https://www.craft.do/), [Apple HIG design principles](https://developer.apple.com/design/human-interface-guidelines/design-principles), [Apple macOS guidance](https://developer.apple.com/design/human-interface-guidelines/designing-for-macos), [Material 3 Expressive research](https://design.google/library/expressive-material-design-google-research), [Raycast Settings](https://manual.raycast.com/settings), [Framer interface](https://www.framer.com/academy/lessons/framer-interface), and [Mohammed Natsha's portfolio](https://natsha.me/).


## Shared aesthetic, product-specific interactive UX

The Fleed ecosystem shares **Hamood's visual identity**, not a single interaction template. The common signature is the ink/paper palette, editorial typography, deliberate grid, restrained Apple-inspired glass on functional layers, ambient detail, precise icon language and the small star-to-shape state motif. That is the part to recognise across the ecosystem.

The user experience must remain native to each product's actual job. Fleedfolio is a canvas/editor with an immersive dock and contextual shelves; Studeed is a guided learning environment with unit paths, retries, worked support and focused sessions; FleedAI is an operational workbench with real run inspection, routing and memory controls; Fleed is an editorial project index. Never add a shared sidebar, dock, dashboard, command palette or workflow simply for visual consistency. Each visible interaction must help the product's real user task, respond clearly to input, and work with keyboard, pointer and touch where appropriate.

**Interactive does not mean noisy.** A useful interaction has an understandable state, a clear response, a way to reverse or recover, and a reduced-motion fallback. The star is a restrained active-state instrument that can morph into a related shape; it is not a universal logo, a sparkle trail or a substitute for a text label. Use richer interactions where they improve the workflow, not decorative animation on every surface.


## Portfolio content — evidence over performance

The portfolio is a place to make real work easy to inspect, not to manufacture an impressive persona.

- Prefer a small number of meaningful projects with clear descriptions, the creator's actual contribution, and a working demo or source link where available.
- Avoid generic claims such as being passionate about crafting beautiful experiences, unverified superlatives, inflated impact metrics, and boilerplate descriptions.
- Do not foreground framework names, technology badges, language-logo walls, editor badges, contribution-score widgets or popularity counters as substitutes for evidence.
- Do not prompt creators to publish private hobbies, personal goals, reading lists, knowledge graphs, detailed location or other personal information that isn't needed to understand their work.
- A role and concise introduction are optional context. They should not crowd out the work itself.
- Empty-state and helper copy should use ordinary language, ask for concrete details and avoid corporate or AI-like phrasing.
- Keep all claims user-authored. Never fabricate customers, testimonials, metrics, project outcomes or experience.
