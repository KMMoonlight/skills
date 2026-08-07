# Mechanism-composed Design.md contract

Load this reference immediately before drafting. Keep the invariant evidence shell, then generate compound sections from the mechanism ledger. Delete all instructional placeholders.

## Invariant shell

Every output contains:

- `# Design — <site or product>` and analysis metadata;
- a relative link to its paired `.preview.html` artifact;
- `## Overview` with a visual/behavioral thesis and three to seven predictive characteristics;
- `## Coverage & Sources` with representative contexts and evidence;
- `## Design Mechanism Map` containing the highest-value atomic mechanisms;
- core sections for color, typography, layout, and components;
- `## Do's and Don'ts` as bounded reproduction rules;
- `## Known Gaps` with missing evidence and scope impact.

Core sections may move or remain compact. Compound sections generated from signature mechanisms should receive the deepest treatment and appear before supporting core sections when appropriate.

```markdown
# Design — <site or product name>

> Analyzed: YYYY-MM-DD
> Scope: <public-site-wide or named contexts>
> Locale: <resolved locale>
> Signature mechanisms: <one to three carrier/operator/role mechanisms>
> Evidence labels: `[Observed]`, `[Inferred]`, `[Recommended]`
> Preview: [<paired filename>.preview.html](./<paired filename>.preview.html)

## Overview

State what carries identity, how attention and structure are operated on, which
user roles those choices serve, and where the claims are bounded. End with 3–7
characteristics that predict the mechanism map rather than a website category.

## Coverage & Sources

| Page/job | Surface context | URL | Viewport/state/snapshot | Evidence |
|---|---|---|---|---|
| ... | ... | https://... | 1440 + 390; default/open; locale/session | screenshot, DOM, computed style, behavior |

Record redirects, locale, theme, session, exclusions, dynamic snapshot fields,
third-party boundaries, and whether each claim is context-bounded or recurring.

## Design Mechanism Map

| ID | Carrier | Operator | Role | Scope | Priority | Evidence |
|---|---|---|---|---|---|---|
| M1 | ... | ... | ... | ... | Signature / Structural / Supporting | `[Observed · ...]` |

Include the atomic mechanisms that explain the document. Keep site categories,
mood adjectives, and compound marketing labels out of this table.

Keep each `M#` identifier stable in the paired Preview. The Preview uses those
same IDs in `data-mechanism-id` attributes so a rendered specimen can be traced
back to this map.

<!-- Insert generated compound sections here. -->

## Colors

Document rendered color mechanisms and semantic aliases. Separate structural/UI,
status, decorative, content-derived, and third-party roles. Bound themes,
campaigns, locales, sub-brands, and product depictions.

## Typography

Document declared faces and the operators applied to text: size, weight, tracking,
measure, family/mono contrast, features, and responsive transformation. Mark
substitutes `[Recommended]`.

## Layout & Spacing

Document alignment, order, span, grouping, enclosure, repetition, rhythm, density,
containers, gutters, and real responsive operators. Promote values to tokens only
after rendered recurrence.

## Components

Document the smallest rendered inventory explaining the sampled contexts. For
each component, distinguish anatomy, subcomponents, stable variants, transient
states, tokens, task role, responsive transformation, and evidence.

## Do's and Don'ts

Translate signature and structural mechanisms into reproducible rules while
retaining evidence scope. Prefer positive rules; use prohibitions only when
repeated or exhaustive evidence establishes a real constraint.

## Known Gaps

List unavailable contexts, uncertain values, unobserved states, dynamic variation,
and browser/provider boundaries. State which mechanisms each gap limits.
```

`[Candidate]` belongs only in pre-inspection working notes. When source evidence is unavailable, return an inspection plan instead of filling this contract from a supplied reference.

## Mechanism composition

Generate compound sections instead of selecting them from a site-type menu:

1. Start with the highest-priority atomic records in `Design Mechanism Map`.
2. Cluster records only when they share a role, causally constrain each other, or repeatedly co-occur.
3. Name the section after the observed relationship in source-appropriate language.
4. State which mechanism IDs the section composes.
5. Explain interaction, tokens/components involved, context switches, states, and responsive consequences.
6. Keep uncoupled mechanisms in their nearest core section.

Example shapes:

```markdown
## <Generated compound name>

Composes: `M1`, `M3`, `M6`

- Principle and role served.
- Carrier/operator interaction.
- Context and surface-family boundaries.
- Component/state manifestation.
- Responsive transformation.
- Evidence and uncertainty.
```

Do not create a compound section merely because a familiar site category exists. Two mechanisms with similar visual appearance remain separate when they serve different roles or contexts. Avoid repeating a mechanism under both its compound section and a core section; use a compact cross-reference.

## Core-section routing

Core sections are evidence homes, not equal-sized checklist chapters:

- place color contrast, semantic aliasing, inversion, and compositing under `Colors` unless they participate in a signature compound;
- place text emphasis, hierarchy, measure, and family-role division under `Typography`;
- place space, alignment, grid, ordering, grouping, density, and breakpoint transformations under `Layout & Spacing`;
- place control anatomy, media frames, navigation objects, proof objects, variants, and states under `Components`;
- create a generated section when several carriers/operators interact to explain identity, a major task, or a repeated structural behavior.

Low-signal geometry, elevation, motion, voice, data, or media facts belong inside the closest section. Give them standalone treatment only when their mechanism scores justify it.

## Context and ontology rules

- Surface families scope evidence; they do not select templates.
- Tokens are scalar style decisions; components are recurring anatomy/behavior; subcomponents are reusable internal anatomy; variants are stable differences; states are transient conditions.
- Product captures, inventory/user media, illustrations, first-party chrome, and third-party embeds remain separate provenance namespaces.
- Dynamic marketplace content records locale, currency, query/date/quantity, session, experiment clues, and capture time when relevant.
- One raw color can support distinct semantic aliases; one visual mood can result from several different mechanisms.
- A configured state is not an observed interaction; a screenshot cannot prove declarations or hidden behavior.

## Evidence style

Use compact annotations:

```markdown
- **M2 — Action enclosure:** the primary action combines filled color, compact
  padding, and stable placement to preserve priority in the pricing context.
  `[Observed · /pricing · 1440/default · selector + computed style]`
- **M5 — Media normalization:** heterogeneous inventory is cropped into a repeated
  frame to support comparison. `[Inferred · results + detail · desktop + phone]`
- **Fallback body face:** use Inter when the declared proprietary face is not
  available. `[Recommended]`
```

One annotation may support a coherent group of ordinary facts. Exact, surprising, signature, or accessibility claims need traceable context and method.
