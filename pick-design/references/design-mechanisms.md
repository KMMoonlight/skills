# Composable design-mechanism model

Load this reference after representative contexts are selected and before deep evidence capture. Infer mechanisms from rendered evidence; never choose a website category and use it as a template.

## Table of contents

- Mechanism grammar
- Vocabulary
- Mechanism records
- Priority scoring
- Composition
- Context boundaries
- Failure modes

## Mechanism grammar

Express every design mechanism as:

> **Carrier** is changed by an **Operator** to serve a **Role**, within a bounded **Context**, supported by **Evidence**.

These parts are orthogonal and freely composable. A site label such as “SaaS,” “marketplace,” “editorial,” or “luxury” is not a mechanism. It may help choose pages, but it cannot determine section order or conclusions.

Examples:

- Inventory **media** is **cropped, repeated, and overlaid** to support **rapid comparison and saving** on **result cards at phone and desktop widths**. `[Observed · rendered cards + computed styles]`
- Nested **surfaces** use **small luminance steps and hairlines** to establish **hierarchy without heavy shadow** in a **dark public product page family**. `[Inferred · repeated rendered levels]`
- Display **text** uses **weight contrast and negative tracking** to carry **brand identity and section hierarchy** in **acquisition surfaces**. `[Observed · declarations + computed roles]`

Avoid adjective-only claims. “Clean,” “warm,” “premium,” and “technical” become useful only after decomposition into observable carriers and operators; keep the resulting interpretation `[Inferred]`.

## Vocabulary

Use the smallest adequate term. Extend this vocabulary only when an observed mechanism cannot be expressed by composition.

### Carriers — what the design acts on

| Carrier | Includes |
|---|---|
| Surface | canvas, section, panel, card, overlay, scrim |
| Text | display, body, label, caption, code, numerals |
| Media | controlled photography, inventory/user images, video, product capture |
| Graphic | illustration, icon, sticker, diagram, logo, decorative asset |
| Control | action, input, selector, filter, tab, menu, command |
| Navigation | global/local nav, sidebar, breadcrumb, taxonomy, pagination |
| Data/technical content | table, chart, metric, code, terminal, node/link diagram |
| Identity/proof content | rating, review, author/seller, badge, logo, policy, testimonial |

Content provenance is part of the carrier: first-party brand asset, live product UI, reconstructed marketing demo, captured product media, user/vendor inventory, or third-party embed.

### Operators — what changes perception or behavior

| Operator family | Atomic operators |
|---|---|
| Emphasis | contrast, scale, weight, color, opacity, isolation |
| Space | margin, padding, gap, measure, density, whitespace |
| Structure | align, order, span, group, divide, enclose, repeat |
| Shape | round, crop, mask, outline, stroke, clip |
| Depth | layer, overlap, shadow, tonal-step, blur, translucency, edge-highlight |
| Spatial geometry | translate, rotate, skew, perspective |
| Compositing | blend, composite, isolate |
| Visibility | reveal, hide, disclose, truncate, scroll, paginate |
| Persistence | pin, stick, float, dock, anchor |
| Transformation | reflow, reorder, collapse, replace, source-swap, invert |
| Time | transition, animate, sequence, delay, respond |

### Roles — why the mechanism exists

| Role | Questions |
|---|---|
| Identity | What remains recognizable with the brand name removed? |
| Hierarchy | What becomes primary, secondary, grouped, or subordinate? |
| Comprehension | What improves reading, scanning, comparison, or data interpretation? |
| Navigation | What communicates location, taxonomy, path, or available destinations? |
| Action | What makes an affordance discoverable and indicates priority? |
| Feedback | What communicates state, validation, progress, success, or failure? |
| Trust | What establishes provenance, reputation, safety, proof, or risk reduction? |
| Conversion | What moves a decision toward configuration, request, reservation, or purchase? |
| Pacing | What controls narrative rhythm, density, or time-on-section? |

### Context — where the claim is true

Record all relevant bounds:

- page/template and surface family;
- viewport, container, orientation, and input modality;
- default, hover, focus, selected, disabled, loading, error, or open state;
- theme, campaign, locale, currency, query, date, account/session, and experiment;
- content provenance and first-party versus third-party ownership.

Surface-family labels are scopes, not design answers. A marketing page and an authenticated application may share mechanisms or use different operators on the same carrier; observe both before consolidating.

## Mechanism records

Build a private mechanism ledger before drafting:

| ID | Carrier | Operator | Role | Context | Evidence | Identity | Reach | Recurrence | Confidence |
|---|---|---|---|---|---|---:|---:|---:|---:|
| M1 | media | crop + repeat + overlay | comparison | results, desktop + phone | cards + computed styles | 2 | 3 | 3 | 3 |

Scores use `0–3`:

- **Identity** — how much distinctiveness disappears if removed;
- **Reach** — how much layout, behavior, or content it governs;
- **Recurrence** — how many distinct templates, states, or viewports support it;
- **Confidence** — quality and reproducibility of evidence.

Keep observations atomic. “Photo-led marketplace system” is too broad for one record; decompose it into media framing, result repetition, metadata hierarchy, trust overlays, query persistence, and conversion anchoring.

## Priority scoring

Assign output treatment from the four scores, using judgment rather than a blind sum:

| Treatment | Minimum shape | Output |
|---|---|---|
| Signature mechanism | identity ≥2, recurrence ≥2, confidence ≥2 | Name in metadata and give dedicated or leading treatment |
| Structural mechanism | reach ≥2 and recurrence ≥2 | Full subsection or focused table |
| Supporting mechanism | necessary but low identity/reach | Compact fact inside the closest section |
| Gap | important role with insufficient confidence | `Known Gaps` with missing evidence and scope impact |

Choose one to three signature mechanisms. A signature is an evidence-backed mechanism, not a mood word or site type.

## Composition

Compose the document after scoring:

1. Select the highest-priority atomic mechanisms.
2. Cluster only mechanisms that causally interact: they share a role, one constrains another, or together explain a repeated pattern.
3. Name the compound in source-specific language after clustering.
4. Route the compound to a dedicated section; keep uncoupled mechanisms in core Color, Typography, Layout, or Components sections.
5. Cross-reference instead of duplicating the same mechanism in multiple sections.

Possible compositions, not templates:

- controlled media + full-bleed scale + responsive crop + sparse copy → a staged media narrative;
- inventory media + repeated frames + metadata hierarchy + trust overlays → a browse-and-compare grammar;
- tonal-step surfaces + hairline division + restrained accent + dense product capture → a low-chrome evidence frame;
- tinted canvas + white content wells + modular repetition + decorative graphic layer → a document-like branded composition;
- mono text + node/link graphics + hairline grid + compact controls → a technical representation grammar.

The same mechanism may appear in unrelated products, and superficially similar sites may compose different mechanisms. Add a new primitive only when carrier/operator/role/context composition cannot express the observation—not when a new website category appears.

## Context boundaries

Keep these boundaries explicit:

- **State** is a transient condition of a component; **variant** is a stable role or anatomy change.
- **Subcomponent** is reusable internal anatomy; **token** is a scalar style decision.
- A shared raw color may require separate semantic aliases for brand, action, link, selection, or status.
- Product depictions, user/vendor media, third-party widgets, and first-party chrome retain separate evidence namespaces.
- Dynamic inventory, price, ranking, availability, copy, and imagery are snapshot content; their surrounding frame and decision grammar may become mechanisms.
- Repeated dark pages establish a dark-default family, not the absence of alternate themes. A local inverse control is not a complete inverse theme.

## Failure modes

### Abstraction failures

- **Category shortcut** — “marketplace,” “developer,” or “editorial” directly selects sections. Decompose the rendered system into mechanism records first.
- **Checklist symmetry** — every visual dimension receives equal space. Allocate depth from mechanism scores.
- **Genericism** — conclusions stop at minimal, modern, warm, premium, or responsive. Name the carriers and operators producing that interpretation.
- **Component-ontology collapse** — tokens, subcomponents, variants, and states are flattened into one component list.
- **Component-bundle inflation** — a shared role, label, or raw color causes independently changing shape, spacing, type, size, and behavior to be frozen into one universal recipe.
- **Duplicate composition** — the same mechanism is repeated under a compound section and a core section. Keep one source of truth and cross-reference.

### Evidence failures

- **Reference anchoring** — a supplied `Design.md` dictates structure or values. Treat it as `[Candidate]` working material and verify independently.
- **Reference confirmation bias** — inspection seeks examples that fit a supplied signature or universal claim but never looks for a contrasting page, viewport, state, locale, campaign, or provenance that would falsify it.
- **Framework-prior substitution** — familiar scales, grids, or breakpoints replace declarations and measured transitions.
- **Declared-system inflation** — token names or unused rules are presented as rendered ladders, themes, or components.
- **DOM-multiplicity inflation** — assistive nodes, hidden responsive branches, media alternatives, carousel clones, or repeated wrappers are counted as distinct rendered occurrences.
- **Exhaustive-language inflation** — always, never, only, exactly, or zero appears without exhaustive coverage.
- **Intent laundering** — an interpretation or competitor story is presented as authorial fact.
- **Accessibility shortcut** — one size or color is called WCAG-conformant without checking the named criterion and rendered context.
- **Gap laundering** — `Known Gaps` carries certainty or advice rather than uncertainty and scope impact.

### Context failures

- **Surface flattening** — marketing, application, docs, commerce, marketplace, locale, campaign, or sub-brand grammars are averaged.
- **Snapshot universalization** — one query, currency, date, ranking, session, or experiment becomes a universal system rule.
- **Provenance contamination** — screenshot, inventory, illustration, map, embed, or third-party values become first-party tokens.
- **Mode inflation** — one inverted region or repeated dark default becomes global theme support or prohibition.
- **State inflation** — hover, pressed, selected, focused, or disabled becomes a separate component without stable anatomy or role.

### Output failures

- **Invented inventory** — downstream kit examples or unseen components appear as extracted source components.
- **Process leakage** — generic agent workflow or lint instructions appear as site-specific design guidance.
- **Recommendation blending** — substitutes, normalization, or accessibility improvements are written as source behavior.
