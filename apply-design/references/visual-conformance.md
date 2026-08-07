# Visual conformance QA

Use this reference after implementation or during an audit. Compare four layers without collapsing them:

1. source `Design.md` — mechanism semantics and evidence bounds;
2. source Preview — visual profile and implementation values;
3. target application contract — target-specific composition and checks;
4. rendered target — actual computed and behavioral evidence.

## Baseline

Capture the target before changing it when a runnable baseline exists. Record route, viewport, theme, state, content fixture, and capture time. Preserve functional differences that are product requirements; flag visual defaults that have no contract basis.

## Conformance passes

### Theme pass

- Determine the actual initial theme with cleared local state.
- Inspect the root theme attribute, system-preference branches, persisted choice, and computed canvas.
- Verify the selected default is deterministic.
- Test each supported alternate theme separately; do not infer parity from token declarations.

### Signature pass

For every primary state, locate the visible carriers for its required signature IDs. Fail the state when the IDs exist only in documentation, variables, hidden DOM, or irrelevant components. Judge the interaction of mechanisms: carrier, operator, role, and surrounding context must all be present.

### Composition pass

- Check hierarchy before decoration: canvas, surface ladder, measure, alignment, evidence density, type pacing, and action priority.
- Confirm target-native content occupies the identity-bearing carriers.
- Distinguish purposeful quiet space from an unfinished empty canvas.
- Check that repeated regions align by anatomy or flow independently by design.

### Component and state pass

Exercise default, hover, focus-visible, pressed, selected, disabled, loading, validation, success, error, destructive, and overlay states that the target exposes. Confirm anatomy and behavior survive the visual transfer.

### Responsive pass

Use the contract matrix. Check the boundary on both sides when an exact breakpoint matters. Record whether each carrier reflows, crops, discloses, replaces, persists, or locally scrolls. Confirm `document.scrollWidth <= viewport width` unless the contract names contained local overflow.

### Content stress pass

Test long labels, empty data, dense data, multiline messages, code/tables/media, error copy, and relevant locale wrapping. A design transfer that works only with short specimen copy is incomplete.

## Screenshot comparison

Compare screenshots to the application contract and the source visual thesis. Use the Preview as a profile reference for contrast, type, density, enclosure, and accent distribution. Do not use pixel similarity to the Preview because its specimen layout serves a different product job.

For each representative capture, record:

| Route/state | Viewport | Theme | Signature carriers | Result | Gap |
|---|---:|---|---|---|---|
| ... | ... | ... | ... | pass/fail | ... |

## Failure taxonomy

- **Theme drift:** a preference or synthesized palette replaces the selected default.
- **Token-only transfer:** values match while primary states lack signature composition.
- **Template fallback:** target regions use familiar generic layout without mechanism mapping.
- **Source copying:** source page/component anatomy appears despite a different target role.
- **Context invention:** an unobserved theme, state, or component is presented as source fact.
- **Responsive averaging:** one global stack/scale rule replaces carrier-specific transformations.
- **Behavior regression:** styling damages interaction, accessibility, or product semantics.

Report the smallest causal layer. Fix theme drift before judging color balance, structural composition before component polish, and functional regressions before screenshot refinement.
