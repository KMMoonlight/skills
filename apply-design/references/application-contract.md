# Design application contract

Load this reference immediately before writing `DESIGN.application.md`. The contract is the bridge between a source design language and one target product. It is not a second extraction report and not a code-change log.

## Required document

Use this structure and delete all placeholders:

```markdown
# Design Application — <target product>

> Source Design: [<file>](./<file>)
> Source Preview: [<file>](./<file>) or `Not supplied`
> Target: <repository, app, routes, and states>
> Mode: plan | build | repair
> Signature mechanism IDs: `M1`, `M2`, `M3`
> Source default theme: <observed theme/state and evidence boundary>
> Target default theme: <deterministic selected default and reason>
> Decision labels: `[Source]`, `[Product]`, `[Adaptation]`, `[Recommended]`

## Target Scope

- Product jobs and user-visible behaviors in scope.
- Routes/screens/states and viewport matrix.
- Existing behavior, accessibility, and technical constraints to preserve.
- Explicit exclusions.

## Source Contract

| Mechanism ID | Carrier + operator + role | Source scope | Transfer obligation |
|---|---|---|---|
| M1 | ... | ... | ... |

State source theme bounds, type availability, provenance restrictions, and known gaps that intersect the target. Translate each gap into either an adaptation decision or an unresolved item.

## Target Mechanism Map

| Target surface/state | Region | Role | Mechanism IDs | Adaptation | Acceptance check |
|---|---|---|---|---|---|
| Primary · empty | Main evidence region | Explain readiness without generic decoration | M1, M2, M3 | `[Adaptation]` ... | At 1440px ... |

Use one row per behavior-bearing or identity-bearing region. Prefix every primary visible state with `Primary ·`; repeated rows for the same state must use the same state label so signature coverage can be checked across its regions. Name the product role before the component. Reuse a source component only when the role and anatomy match; otherwise compose the target region from source mechanisms.

## State & Responsive Matrix

| State/viewport | Product job | Mechanism IDs | Transformation | Acceptance check |
|---|---|---|---|---|
| Empty · 1440px | ... | M1, M2, M3 | ... | ... |
| Populated · 390px | ... | M1, M6, M8 | ... | ... |

Include every primary state and each pressure boundary. Distinguish reflow, crop, disclosure, replacement, local scroll, and fixed behavior. Do not write one universal “stack on mobile” rule.

## Token Bindings

| Source role | Source value | Target token | Target usage | Status |
|---|---|---|---|---|
| Canvas level 0 | `#...` | `--canvas` | Workspace canvas | `[Source]` |

Bind semantic roles, not raw values alone. Keep source facts separate from target-normalized or synthesized `[Recommended]` values. For an alternate theme, add a separate table and state how each signature relationship is preserved.

## Implementation Sequence

1. Name files/components and the smallest safe implementation slice.
2. Order canvas/theme, structural carriers, signature mechanisms, components/states, and responsive behavior.
3. Name functional tests and rendered checks after each slice.

Keep the sequence specific enough to execute without rediscovering the mapping. Do not paste source code or narrate completed work.

## Acceptance Checks

- **Signature coverage:** <primary states and required mechanism combinations>.
- **Theme:** <selected default, persistence/system behavior, and alternate-theme boundary>.
- **Computed style:** <tokens and representative carriers to inspect>.
- **Behavior:** <interactions and accessibility that must remain intact>.
- **Responsive:** <viewport/state matrix and overflow expectations>.
- **Screenshot:** <representative captures and qualitative identity checks>.

## Known Gaps

- Unavailable target states, source gaps, proprietary assets/fonts, uncertain values, deferred regions, and impact on acceptance.
```

## Transfer rules

### Preserve relationships

Transfer the source relationship, not merely its output value. A source mechanism such as:

> dark tonal carrier + one-pixel separation + dense evidence + restrained accent

may become a conversation timeline, monitoring panel, editor canvas, or transaction summary when that target carrier serves the same role. It does not require copying a pricing card or marketing hero.

### Bind exceptions

When the target requires a state absent from source evidence, compose it from observed primitives and label the composition `[Adaptation]`. Label newly invented themes, scales, or interaction conventions `[Recommended]`. State what source relationship the choice preserves.

### Make identity observable

“Uses M1” is not an acceptance check. Name a rendered outcome that can be inspected, for example:

- the canvas and nested panel remain distinguishable by tonal step plus hairline at the selected default theme;
- the empty state combines the source display treatment with one target-native evidence carrier;
- the narrow layout replaces the sidebar with a drawer while preserving the same navigation hierarchy;
- accent color remains confined to selection, focus, and decisive action roles.

### Keep the Preview in its lane

Use the Preview to understand color balance, type contrast, enclosure, density, and component finish. Its specimen catalog is a diagnostic carrier. Target layout similarity to the Preview is neither required nor evidence of successful transfer.
