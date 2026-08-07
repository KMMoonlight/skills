# Mechanism evidence playbook

Load this reference when browser inspection begins. Gather compact evidence for carriers, operators, roles, and context; avoid DOM or stylesheet dumps.

## Table of contents

- Context matrix
- Viewport and transformation pass
- Carrier and computed-style pass
- Declaration and token pass
- Task, interaction, and state pass
- Content provenance and media pass
- Surface compositing and theme pass
- Evidence ledger
- Interpretation rules

## Context matrix

Select the smallest page/state set that exposes materially different jobs and grammars. Do not select pages to satisfy a website-type template.

| Field | Record |
|---|---|
| Role/job | landing, browse, search, detail, configure, transact, create, monitor, read, support |
| Surface family | marketing, product/app, docs/editorial, commerce, marketplace, directory, support/community |
| Submitted/resolved URL | original and post-redirect canonical URLs |
| Locale/session | language, region, logged-in/out state, consent, visible personalization |
| Dynamic context | query, currency, date, guests/quantity, experiment clues, capture time |
| Template clues | shared shell, body class, layout, navigation mode |
| Mechanism lead | carrier + suspected operator + role to test |
| Unique evidence | what this context can prove that others cannot |

Use navigation, footer, sitemap, and same-origin links to discover contrasts. Prefer five distinct contexts over twenty near-identical pages. A single page may combine families; record its primary job and split major regions only when interaction, density, or token grammar materially differs. Global navigation and footer are cross-family chrome, not standalone families.

Treat routes, component names, and values from a supplied design document as `[Candidate]` inspection leads. Confirm that routes resolve and classify them from rendered behavior. If rendering is unavailable, return an inspection plan rather than promoting the candidate into final evidence.

Completion criterion: every materially different public context is represented or explicitly bounded as a gap, and dynamic snapshot fields that affect rendering are recorded.

## Viewport and transformation pass

Start with these viewports unless the user specifies others:

| Name | Width × height |
|---|---|
| Desktop | 1440 × 1000 |
| Small desktop | 1024 × 900 |
| Tablet portrait | 768 × 1024 |
| Phone | 390 × 844 |

Add 320 or 375 px when mobile is tight. When structure changes between widths, binary-search the transition or inspect media/container queries. Record the real switch rather than the nearest familiar framework breakpoint.

For each important carrier, classify the responsive operator:

- scale;
- wrap;
- reflow or change spans/columns;
- reorder;
- collapse or progressively disclose;
- replace with different anatomy;
- switch to horizontal scroll/overflow;
- crop, reposition, or source-swap media;
- pin, unpin, dock, or move an action;
- hide a decorative or supporting carrier.

Capture navigation, display-type wrapping, section rhythm, grid/list behavior, media framing, sticky controls, footer disclosure, touch targets, and overflow. Screenshots prove composition and rendered transitions; they do not prove exact tokens.

Completion criterion: each structural switch is tied to a query or measured boundary, and every signature mechanism states how it transforms or persists.

## Carrier and computed-style pass

Sample elements by role, then adapt to the mechanism map. Universal roles include `nav`, `main`, `section`, headings, body text, actions, inputs, cards, overlays, sticky regions, and `footer`. Add media frames, illustrations, product depictions, code, diagrams, tables, charts, ratings, prices, filters, or proof content only when they matter.

For each representative element, record:

- selector or stable human-readable role;
- bounding box, containing block, and rendered hit box;
- display/grid/flex, alignment, order, span, gap, and overflow;
- padding, margin, size constraints, and aspect ratio;
- foreground/background, image, opacity, blend mode, and composited parent;
- font family, size, weight, line height, tracking, features, and measure;
- border, radius, shadow, filter, backdrop filter, clip, and mask;
- position, inset, stacking context, and `z-index`;
- transition, animation, transform, cursor, outline, ARIA/state attributes.

Run a **rendered-eligibility pass** before counting. Classify nodes with computed display, visibility, opacity, dimensions, clipping, position/transform, active viewport/state, `aria-hidden`/`inert`, and source/container context. Keep these evidence classes separate:

- visible in the current capture;
- rendered in the document but outside the viewport;
- hidden responsive or state branch;
- assistive-only node;
- preload, `<picture>`/media source alternative, carousel duplicate, or generated clone.

Use `getComputedStyle` when script evaluation is available. Adapt selectors to semantic roles rather than sampling the first matching anchor. Count logical rendered instances, not raw DOM nodes: responsive copies, visually-hidden labels, media alternatives, and carousel clones do not establish recurrence. Hidden branches may prove declarations or configured variants only after their activating viewport or state is safely exercised. Frequency shows recurrence, not semantic equivalence.

Completion criterion: every high-priority mechanism has a carrier-level observation with source, viewport/state, and method.

## Declaration and token pass

Inspect in this order:

1. custom properties on root, theme, and component scopes;
2. relevant author rules and same-origin stylesheets;
3. computed styles on rendered representatives;
4. browser defaults only when author styles are absent.

Cross-origin styles may be unreadable through `document.styleSheets`; use computed styles or a permitted stylesheet fetch instead of treating access failure as absence.

For fonts, record declared family, source, variable axes/features, and rendered role. Do not download proprietary binaries. Mark an available substitute `[Recommended]` without replacing the `[Observed]` declaration.

Treat multilingual typography as rendered evidence, not a property-string shortcut. `getComputedStyle(...).fontFamily` reports the requested cascade and does not prove which face supplied each glyph. Record locale and script alongside wrapping, line height, weight, tracking, numeral features, and role. Do not claim that a proprietary Latin face renders CJK, Arabic, Devanagari, or another unsupported script without glyph-level evidence from a font inspector or equivalent source. When glyph-level evidence is unavailable, report the declared stack `[Observed]`, describe the visible locale-specific wrapping separately, and keep the actual fallback face `Unknown` or `[Inferred]` with its basis.

For color, assign observed uses before normalization:

- structural/UI — action, navigation, focus, border, selection;
- semantic/status — success, warning, error, information;
- decorative/illustrative — brand graphics, stickers, spot art;
- content-derived — product captures, user/vendor media, logos, chart or map content;
- third-party — provider-owned tiles, widgets, or embedded UI.

One raw value may need distinct brand, action, link, selected, and status aliases when scope or behavior differs. Near-equal values are not automatically one token; cascade, opacity, compositing, theme, and state may make both intentional.

For spacing, radius, shadow, and surface ladders, require rendered recurrence. Sequential variable names do not prove an active scale, order, nesting, or semantic role. Record declared-but-unused values separately from the rendered system.

Completion criterion: each promoted token has rendered role evidence; declared values without use stay declarations or gaps.

## Task, interaction, and state pass

Trace the page's real user operations without submitting, saving, purchasing, reserving, logging in, or mutating remote state. Useful task primitives include browse, search/filter, compare, configure, read, create/edit, monitor, communicate, request, and transact.

For each important task, record:

1. entry and orientation;
2. information required to proceed;
3. progressive disclosure and intermediate choices;
4. hierarchy of primary, secondary, and escape actions;
5. feedback, validation, loading, empty, error, and success states that are safely visible;
6. continuity across list/detail, step transitions, overlays, or responsive replacement;
7. the safe boundary before remote mutation.

Exercise reversible states: hover, `:focus-visible`, press, expand/collapse, tabs, filters, date/quantity selectors, menus, and reversible overlays. Record configured CSS separately from observed behavior. Inspect reduced-motion rules and scroll/sticky transformations when present.

Keep stable ontology:

- token — scalar style decision;
- component — recurring anatomy or behavior;
- subcomponent — reusable internal anatomy;
- variant — stable role or anatomical change;
- state — transient condition such as hover, focus, selected, saved, loading, error, or disabled.

Run a **component co-variation test** on representative instances before normalizing:

| Dimension | Examples | Classification question |
|---|---|---|
| Semantic role | primary action, secondary action, selection, navigation | Does the role predict the visual change? |
| Anatomy/behavior | label, icon, disclosure, target, persistence | What truly recurs as the base component? |
| Visual operators | fill, border, radius, padding, type, size, shadow | Which values co-vary, and which change independently? |
| Context | page family, surface, viewport, state | Is the difference a stable variant or only a bounded exception? |

Keep only co-varying invariants in the base component. Promote a cluster to a variant when role or anatomy predicts it; keep independent dimensions composable. Shared black fill, for example, does not prove that radius, padding, size, and typography are also globally fixed.

Measure the interactive element's hit box rather than its visible glyph. State WCAG conformance only after checking the named criterion, contrast or size calculation, spacing exceptions, focus behavior, and accessible labeling in scope.

Completion criterion: the state model remains attached to base components, task claims stop at the safe boundary, and unobserved consequential states become gaps.

## Content provenance and media pass

Classify every non-text content carrier before extracting its grammar:

| Provenance | Safe claims |
|---|---|
| First-party controlled media | art direction, repeated crop/lighting/composition after cross-asset validation |
| User/vendor inventory | platform frame, crop, gallery, overlay, placeholder, loading, fallback; not a unified subject style |
| Live public product UI | exercised layout and states within that observed surface |
| Captured screenshot/video | visible hierarchy and composition; no hidden behavior or declarations |
| Reconstructed HTML/SVG/CSS demo | marketing depiction grammar and depicted state; not authenticated-product behavior |
| Stylized illustration/diagram | visual metaphor, line, color, shape, and layering system |
| Third-party embed | provider-owned content plus separately evidenced first-party wrapper/overlays |

Inspect, as relevant:

- ratio, crop, `object-fit`, object position, masks, and source switching;
- gallery ordering, carousel controls, pagination, thumbnails, and responsive framing;
- loading, lazy loading, placeholders, fallbacks, truncation, and quality variation;
- line weight, fill/outline balance, texture, palette assignment, overlap, glow, and motif recurrence;
- relationship to nearby type, controls, proof, and conversion;
- whether content disappears or changes source on smaller viewports.

Keep depiction-internal colors, type, status, spacing, and controls outside page-level tokens unless the carrier is live/reconstructed DOM and the claim is explicitly bounded to it. Asset colors do not become semantic UI tokens by resemblance.

Completion criterion: every important media/graphic carrier has provenance, safe-claim bounds, and responsive behavior or a named gap.

## Surface compositing and theme pass

For near-neighbor surfaces, translucent layers, paper-like wells, gradients, or dark modes, record:

- background value, opacity, image, backdrop, and parent surface;
- rendered nesting and recurrence;
- borders/dividers after compositing and optical edge highlights;
- shadow, glow, blur, noise, or gradient affecting apparent depth;
- state movement between surface levels;
- text/control/media inversion and contrast;
- scope: one component, section, page family, configured theme, or exercised user choice.

Use these bounds:

| Evidence | Safe conclusion |
|---|---|
| One inverted component/section | Local inversion only |
| Repeated light/dark bands | Surface choreography for the observed family |
| Repeated dark templates | Dark-default observed family; alternate availability unknown |
| Theme roots/queries plus rendered recurrence | Configured theme system for observed surfaces |
| Exercised theme switch | Interactive theme support within tested coverage |

Name an ordered surface ladder only after rendered use establishes order, nesting, and roles.

Completion criterion: composited appearance and scope are explicit; local inversion is not promoted to global theme behavior.

## Evidence ledger

Keep working evidence in mechanism form:

| ID | Carrier | Operator | Role | Context | Status | Source | Evidence |
|---|---|---|---|---|---|---|---|
| M1 | action | color + enclosure | action priority | pricing, desktop/default | Observed | URL | selector + computed values |
| M2 | media | crop + repeat | comparison | results, phone + desktop | Inferred | 2 URLs | repeated frames and styles |
| M3 | body text | family substitution | implementation | downstream build | Recommended | n/a | licensed source unavailable |

`[Candidate]` is allowed only in the working ledger for supplied, unverified claims. Omit it from final `Design.md`. Exact, surprising, or identity-bearing claims retain traceable evidence near the final prose.

For every supplied claim that asserts identity or broad scope, also keep: asserted scope, evidence required, a plausible falsifier, and final disposition. Seek the falsifier deliberately on a contrasting context; do not let repeated confirming examples stand in for a scope test.

## Interpretation rules

- Repetition on one page proves a component pattern; repetition across distinct contexts supports a broader mechanism.
- A variable name may reveal author intent, but rendered use still determines the extracted system.
- An absent state is `not observed`, not `does not exist`.
- A page exception becomes a variant only when it has a stable role or anatomy.
- Familiar grids, scales, containers, and breakpoints remain hypotheses until declared or measured.
- Campaign media operations remain content-specific unless repeated as a mechanism.
- Mood, trust, friendliness, technicality, and category positioning are interpretations supported by observable operators; label the synthesis `[Inferred]`.
- Dynamic inventory, ranking, price, availability, and user content remain snapshot data; their surrounding grammar may become a mechanism.
- Product depictions, inventory media, third-party content, sub-brands, locales, and first-party chrome retain separate namespaces.
- A final component inventory contains rendered source components only; downstream examples belong in a separately requested `[Recommended]` translation.
- If an exact claim cannot be reproduced, downgrade it, give a measured range, or move it to `Known Gaps` with scope impact.
