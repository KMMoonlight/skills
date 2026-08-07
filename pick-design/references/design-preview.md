# Program-generated design-system Preview contract

Load this reference before generating the paired artifacts. `Design.md` and
`Design.preview.html` serve different readers:

- `Design.md` teaches an agent how to design with the extracted system.
- `Design.preview.html` is a complete visual specimen page for humans and a
  structured implementation reference for agents.

They share a visual profile, product name, and output basename. They do not
need matching section structures, matching component inventories, or a
one-to-one mechanism mapping.

Generate the Preview only with `scripts/generate_design_preview.py`. The
program may read normalized colors, typography, density, shape, component
names, and responsive facts from `Design.md`, but its sample-page catalog is
fixed and complete. Never ask the model to author or patch generated HTML.

## Visual target

Render a long, dense design-system handbook like a professional specimen sheet:

- warm or source-derived page canvas;
- compact local top navigation;
- short title and visual thesis;
- numbered sections separated by hairlines;
- actual swatches, type samples, controls, cards, fields, measures, shapes, and
  responsive diagrams;
- small labels and values next to every visual sample;
- restrained depth and no decorative hero treatment.

The page is not an audit report, repository landing page, or Markdown reader.
Do not lead with coverage tables, mechanism ledgers, evidence prose, generator
branding, GitHub metadata, or an oversized synthetic hero.

## Canonical specimen catalog

Always render these sample sections, regardless of how `Design.md` is divided:

1. colors: brand/accent, canvas/surfaces, text/hairlines, contextual roles;
2. typography: declared hierarchy as real type rows;
3. actions: primary, accent, secondary, outline, and compact controls;
4. status: compact semantic tags;
5. depth: tonal, hairline, and utility elevation comparisons;
6. code: copyable implementation variables;
7. complex cards: a baseline pricing/comparison specimen;
8. inputs: default, filled, and disabled fields;
9. inventory: documented component names and behavior;
10. spacing: visual bar scale;
11. radii: shape comparison including full rounding when applicable;
12. surfaces: canvas, panel, hover, and inverse roles;
13. responsive: rule table plus viewport diagram;
14. guardrails: do/avoid pairs.

These are canonical test carriers, not claims that the source product contains
the exact sample labels or business content. Use synthetic, non-proprietary
copy and make that distinction visible where confusion is possible.

## Visual-profile translation

Translate the extracted profile into the specimen catalog:

1. Derive canvas, surface, hover, ink, accent, inverse, success, danger,
   warning, and informational values from semantic color roles.
2. Preserve unresolved color roles. Show a labeled striped specimen with
   `Value not stated`; do not guess an exact observed value.
3. Render proprietary type roles with local fallbacks while retaining the
   declared family and metrics as labels.
4. Derive spacing and radius comparisons from recorded measures when possible;
   use the generator's documented neutral specimen scale when the source does
   not provide enough values.
5. Use the source's visual material across canonical samples: contrast,
   enclosure, density, hairlines, tonal steps, radius philosophy, and accent
   distribution.
6. Keep the specimen catalog stable across websites. Do not branch on website
   type or industry.

## Human and agent reference

The Preview must work in both modes.

For humans:

- show, do not merely describe;
- keep the page scannable from section titles alone;
- place values next to their visible effects;
- align repeated cards, labels, prices, and actions intentionally;
- keep the complete page suitable for screenshot capture and print.

For agents:

- add semantic `data-token`, `data-component`, `data-preview-section`, and
  `data-specimen-section` hooks;
- put `data-ai-reference="true"` on the main specimen region;
- include a visible implementation-reference code section;
- embed one non-executable `<script type="application/json"
  id="design-system-manifest">` containing theme, color, typography,
  component, spacing, radius, and responsive data;
- keep visible labels and JSON values consistent.

## Required semantic structure

The page contains exactly one root with:

```html
<main
  id="main-content"
  data-preview-role="design-system-specimen"
  data-ai-reference="true"
>
```

It contains these `data-preview-section` regions once each:

- `overview`
- `colors`
- `typography`
- `components`
- `spatial`
- `responsive`

It contains every canonical `data-specimen-section` value listed in the
catalog. Components use stable semantic `data-component` names. Color and type
samples use stable `data-token` names.

## One-file and accessibility contract

- Emit HTML5 with `lang`, UTF-8, viewport metadata, a useful title, a
  visible-on-focus skip link, and `<main id="main-content">`.
- Inline all CSS. Inline JavaScript is unnecessary; the manifest script is
  data only.
- Load no remote or local stylesheet, script, font, image, video, iframe,
  analytics, or tracking resource.
- Give every button an explicit `type`. Associate field labels and accessible
  names with inputs. Maintain logical headings and visible keyboard focus.
- Include real responsive CSS at desktop, intermediate, and narrow-phone
  widths.
- Avoid `transition: all`, decorative animation, glass effects, gradient text,
  and generic floating card grids.
- Avoid page-level horizontal overflow. Locally scrolling code or navigation
  remains contained.

## Responsive and screenshot QA

Generate HTML first, then use one short-lived browser session only for final
verification. Inspect 1440, 1024, 768, 600, 390, and 375px.

At every width:

1. confirm `document.scrollWidth <= viewport width`;
2. inspect swatches, type rows, buttons, plan cards, inputs, spacing bars,
   radius samples, tables, code, and long labels;
3. verify aligned repeated card regions and no orphan action rows;
4. confirm mobile changes to one-column flow where pressure requires it;
5. capture the entire page at least once and compare it with the long-form
   specimen target.

Put browser cleanup in a `finally` path. Reset the viewport, stop the local
server, and finish the in-app browser with
`browser.tabs.finalize({keep: []})`. With `agent-browser`, close the named
session. Browser verification is never part of HTML generation.

## Forbidden output

Do not include `[Candidate]`, `TODO`, `TBD`, template placeholders,
`getdesign.md`, `awesome-design-md`, GitHub/repository badges, model names,
“generated by,” “powered by,” tracking, or promotional chrome.

The Preview is complete when a person can understand the design language by
scrolling the sample page and an agent can recover the same implementation
profile from semantic hooks and the embedded manifest.
