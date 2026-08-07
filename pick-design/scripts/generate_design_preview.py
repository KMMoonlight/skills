#!/usr/bin/env python3
"""Generate a complete design-system specimen page from a Design.md profile.

The renderer is deterministic and uses only Python's standard library. It does
not fetch resources, call a model, or modify the source Markdown document.
Design.md guides agents; the Preview is an independent visual specimen catalog.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from string import Template


SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = SKILL_ROOT / "assets" / "design-system-preview.html"


@dataclass(frozen=True)
class ColorToken:
    name: str
    value: str
    swatch: str
    role: str
    evidence: str


@dataclass(frozen=True)
class TypeRole:
    name: str
    treatment: str
    scope: str
    size: float | None
    evidence: str


@dataclass(frozen=True)
class Component:
    name: str
    slug: str
    summary: str
    facts: tuple[str, ...]


def strip_inline(value: str) -> str:
    value = re.sub(r"<!--.*?-->", "", value, flags=re.DOTALL)
    value = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"`([^`]+)`", r"\1", value)
    value = re.sub(r"\*\*([^*]+)\*\*", r"\1", value)
    value = re.sub(r"__([^_]+)__", r"\1", value)
    value = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"\1", value)
    value = re.sub(r"(?<!_)_([^_]+)_(?!_)", r"\1", value)
    return re.sub(r"\s+", " ", value.replace("\\|", "|")).strip()


def without_evidence(value: str) -> str:
    return re.sub(
        r"\s*\[(?:Observed|Inferred|Recommended)(?:\s*[·:].*?)?\]\s*",
        " ",
        value,
        flags=re.IGNORECASE,
    ).strip()


def evidence_of(value: str, default: str = "observed") -> str:
    if re.search(r"\[Recommended(?:\s*[·:]|\])", value, re.IGNORECASE):
        return "recommended"
    if re.search(r"\[Inferred(?:\s*[·:]|\])", value, re.IGNORECASE):
        return "inferred"
    return default


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", strip_inline(value).lower()).strip("-") or "item"


def h(value: object) -> str:
    return html.escape(str(value), quote=True)


def document_title(text: str, fallback: str = "Extracted design") -> str:
    match = re.search(r"(?m)^#\s+Design\s*(?:[-—:]|\u2013)\s*(.+?)\s*$", text)
    if match:
        return strip_inline(match.group(1))
    match = re.search(r"(?m)^#\s+(.+?)\s*$", text)
    return strip_inline(match.group(1)) if match else fallback


def metadata(text: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for key, value in re.findall(r"(?m)^>\s*([^:]+):\s*(.+?)\s*$", text):
        result[strip_inline(key).lower()] = strip_inline(value)
    return result


def section_text(text: str, title: str) -> str:
    match = re.search(rf"(?im)^##\s+{re.escape(title)}\s*$", text)
    if not match:
        return ""
    next_match = re.search(r"(?m)^##\s+", text[match.end() :])
    end = match.end() + next_match.start() if next_match else len(text)
    return text[match.end() : end].strip()


def find_section(text: str, names: tuple[str, ...]) -> str:
    for name in names:
        section = section_text(text, name)
        if section:
            return section
    return ""


def split_table_row(line: str) -> list[str]:
    value = line.strip().strip("|")
    cells: list[str] = []
    current: list[str] = []
    escaped = False
    in_code = False
    for char in value:
        if escaped:
            current.append(char)
            escaped = False
        elif char == "\\":
            escaped = True
            current.append(char)
        elif char == "`":
            in_code = not in_code
            current.append(char)
        elif char == "|" and not in_code:
            cells.append(strip_inline("".join(current)))
            current = []
        else:
            current.append(char)
    cells.append(strip_inline("".join(current)))
    return cells


def is_separator_row(line: str) -> bool:
    cells = split_table_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells)


def parse_tables(value: str) -> list[tuple[list[str], list[list[str]]]]:
    lines = value.splitlines()
    tables: list[tuple[list[str], list[list[str]]]] = []
    index = 0
    while index + 1 < len(lines):
        if "|" not in lines[index] or not is_separator_row(lines[index + 1]):
            index += 1
            continue
        headers = split_table_row(lines[index])
        rows: list[list[str]] = []
        index += 2
        while index < len(lines) and lines[index].strip().startswith("|"):
            cells = split_table_row(lines[index])
            cells.extend([""] * max(0, len(headers) - len(cells)))
            rows.append(cells[: len(headers)])
            index += 1
        tables.append((headers, rows))
    return tables


def paragraphs(value: str) -> list[str]:
    cleaned = re.sub(r"(?m)^#{3,6}\s+.*$", "", value)
    result: list[str] = []
    for chunk in re.split(r"\n\s*\n", cleaned):
        if not chunk.strip() or chunk.lstrip().startswith(("|", "- ", "* ", ">")):
            continue
        item = strip_inline(without_evidence(chunk))
        if item and not re.match(r"^Composes\s*:", item, re.IGNORECASE):
            result.append(item)
    return result


def bullet_items(value: str) -> list[str]:
    result: list[str] = []
    for line in value.splitlines():
        match = re.match(r"^\s*[-*+]\s+(.+)$", line)
        if match:
            item = strip_inline(without_evidence(match.group(1)))
            if item:
                result.append(item)
    return result


def first_hex(value: str) -> str:
    match = re.search(r"#[0-9a-fA-F]{3,8}\b", value)
    return match.group(0) if match else ""


def parse_colors(text: str) -> list[ColorToken]:
    source = find_section(text, ("Colors", "Color Palette and Roles"))
    tokens: list[ColorToken] = []
    for headers, rows in parse_tables(source):
        normalized = [slugify(header) for header in headers]
        token_index = next((i for i, key in enumerate(normalized) if key in {"token", "name", "semantic-alias"}), 0)
        role_index = next((i for i, key in enumerate(normalized) if "role" in key or "usage" in key or key == "use"), None)
        evidence_index = next((i for i, key in enumerate(normalized) if "evidence" in key), None)
        value_indexes = [i for i, key in enumerate(normalized) if "value" in key or key in {"hex", "light", "dark"}]
        for row in rows:
            name = row[token_index] if token_index < len(row) else ""
            for value_index in value_indexes or list(range(1, len(row))):
                if not name or value_index >= len(row):
                    continue
                value = row[value_index]
                swatch = first_hex(value)
                if not swatch:
                    continue
                key = normalized[value_index]
                suffix = " / light" if "light" in key else " / dark" if "dark" in key else ""
                role = row[role_index] if role_index is not None and role_index < len(row) else ""
                evidence = row[evidence_index] if evidence_index is not None and evidence_index < len(row) else value
                tokens.append(ColorToken(f"{name}{suffix}", value, swatch, without_evidence(role), evidence_of(evidence)))

    for name, value in re.findall(r"`([^`]+)`\s*:\s*`?(#[0-9a-fA-F]{3,8})`?", source):
        tokens.append(ColorToken(strip_inline(name), value, value, "Declared color role", evidence_of(source)))

    for line in source.splitlines():
        if not re.match(r"^\s*[-*+]\s+", line):
            continue
        matches = list(re.finditer(r"\{(colors\.[^}]+)\}", line, re.IGNORECASE))
        for index, match in enumerate(matches):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(line)
            value = first_hex(line[match.end() : end])
            label_match = re.search(r"\*\*([^*]+)\*\*", line[: match.start()])
            label = strip_inline(label_match.group(1)) if label_match and index == 0 else strip_inline(match.group(1))
            role = strip_inline(without_evidence(re.sub(r"^\s*[-*+]\s+", "", line)))
            tokens.append(ColorToken(label, value or "Value not stated", value, role[:260], evidence_of(line)))

    deduped: list[ColorToken] = []
    seen: set[tuple[str, str]] = set()
    for token in tokens:
        key = (token.name.lower(), token.value.lower())
        if key not in seen:
            seen.add(key)
            deduped.append(token)
    return deduped


def numeric_size(value: str) -> float | None:
    match = re.search(r"(?<![\d.])(\d+(?:\.\d+)?)\s*(?:px|/)", value, re.IGNORECASE)
    return max(12.0, min(float(match.group(1)), 64.0)) if match else None


def parse_typography(text: str) -> list[TypeRole]:
    source = find_section(text, ("Typography", "Typography Rules"))
    roles: list[TypeRole] = []
    for headers, rows in parse_tables(source):
        if len(headers) < 2:
            continue
        normalized = [slugify(header) for header in headers]
        evidence_index = next((i for i, key in enumerate(normalized) if "evidence" in key or "scope" in key or key == "use"), None)
        treatment_index = next((i for i, key in enumerate(normalized) if "treatment" in key), None)
        for row in rows:
            if not row or not row[0]:
                continue
            if treatment_index is not None and treatment_index < len(row):
                treatment = row[treatment_index]
            else:
                parts = [
                    f"{headers[index]}: {cell}"
                    for index, cell in enumerate(row[1:], start=1)
                    if cell and index != evidence_index
                ]
                treatment = " · ".join(parts) or row[1]
            scope = row[evidence_index] if evidence_index is not None and evidence_index < len(row) else ""
            roles.append(TypeRole(row[0], without_evidence(treatment), without_evidence(scope), numeric_size(treatment), evidence_of(" ".join(row))))
    return roles


def heading_subsections(source: str) -> list[tuple[str, str]]:
    matches = list(re.finditer(r"(?m)^###\s+(.+?)\s*$", source))
    result: list[tuple[str, str]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(source)
        result.append((strip_inline(match.group(1)), source[match.end() : end].strip()))
    return result


def parse_components(text: str) -> list[Component]:
    source = find_section(text, ("Components", "Component Stylings"))
    result: list[Component] = []
    for name, body in heading_subsections(source):
        facts = bullet_items(body)
        prose = paragraphs(body)
        summary = facts[0] if facts else prose[0] if prose else "Documented component behavior."
        result.append(Component(name, slugify(name), summary, tuple(facts[:4])))
    return result


def parse_responsive(text: str) -> list[tuple[str, str]]:
    layout = find_section(text, ("Layout & Spacing", "Layout and Spacing", "Layout", "Responsive Behavior"))
    match = re.search(r"(?im)^###\s+Responsive[^\n]*\s*$", layout)
    responsive = layout[match.end() :] if match else layout
    result: list[tuple[str, str]] = []
    for headers, rows in parse_tables(responsive):
        normalized = [slugify(header) for header in headers]
        behavior_index = next((i for i, key in enumerate(normalized) if any(term in key for term in ("change", "transform", "behavior", "rule"))), len(headers) - 1)
        boundary_index = next((i for i, key in enumerate(normalized) if any(term in key for term in ("boundary", "width", "breakpoint"))), 0)
        label_index = next((i for i, key in enumerate(normalized) if key in {"name", "label"}), None)
        for row in rows:
            if len(row) <= max(boundary_index, behavior_index):
                continue
            boundary = row[boundary_index]
            if label_index is not None and label_index != boundary_index and label_index < len(row):
                boundary = f"{row[label_index]} · {boundary}"
            result.append((without_evidence(boundary), without_evidence(row[behavior_index])))
    return result[:8]


def parse_layout_facts(text: str) -> list[str]:
    source = find_section(text, ("Layout & Spacing", "Layout and Spacing", "Layout"))
    match = re.search(r"(?im)^###\s+Responsive[^\n]*\s*$", source)
    return bullet_items(source[: match.start()] if match else source)[:10]


def parse_dos(text: str) -> list[tuple[str, str]]:
    source = find_section(text, ("Do's and Don'ts", "Dos and Donts"))
    for headers, rows in parse_tables(source):
        if len(headers) >= 2:
            return [(without_evidence(row[0]), without_evidence(row[1])) for row in rows if len(row) >= 2][:6]
    return []


def choose_theme(colors: list[ColorToken]) -> dict[str, str]:
    def pick(terms: tuple[str, ...], fallback: str, exclude: tuple[str, ...] = ()) -> str:
        for token in colors:
            label = f"{token.name} {token.role}".lower()
            if token.swatch and any(term in label for term in terms) and not any(term in label for term in exclude):
                return token.swatch
        return fallback

    canvas = pick(("canvas", "background", "page"), "#f7f7f4", ("dark", "inverse"))
    ink = pick(("text.primary", "primary text", " ink", "ink "), "#26251e", ("dark", "inverse", "secondary"))
    accent = pick(("accent", "primary", "brand"), "#f54e00", ("text", "canvas", "surface", "dark", "inverse"))
    return {
        "canvas": canvas,
        "surface": pick(("surface.elevated", "elevated", "surface", "card"), "#f2f1ed", ("hover", "dark", "inverse")),
        "hover": pick(("surface.hover", "hover"), "#ebeae5", ("dark", "inverse")),
        "ink": ink,
        "accent": accent,
        "dark": pick(("dark", "inverse"), "#14120b"),
        "success": pick(("success", "green"), "#1f8a65"),
        "danger": pick(("error", "danger", "red"), "#cf2d56"),
        "warning": pick(("warning", "amber", "orange"), "#c98b2f"),
        "blue": pick(("blue", "link", "docs accent"), "#6f8fc9"),
    }


def hex_luminance(value: str) -> float:
    match = re.fullmatch(r"#([0-9a-fA-F]{6})", value)
    if not match:
        return 1.0
    raw = match.group(1)
    rgb = [int(raw[index : index + 2], 16) / 255 for index in (0, 2, 4)]
    return sum(channel * weight for channel, weight in zip(rgb, (0.2126, 0.7152, 0.0722)))


def color_group(token: ColorToken) -> str:
    label = f"{token.name} {token.role}".lower()
    if any(term in label for term in ("status", "semantic", "success", "error", "warning", "danger", "info")):
        return "Contextual"
    if any(term in label for term in ("canvas", "surface", "background", "elevated", "hover")):
        return "Canvas & surfaces"
    if any(term in label for term in ("text", "ink", "border", "hairline", "muted", "faint")):
        return "Text & hairlines"
    return "Brand & accent"


def render_colors(colors: list[ColorToken]) -> str:
    groups = {name: [] for name in ("Brand & accent", "Canvas & surfaces", "Text & hairlines", "Contextual")}
    for token in colors:
        groups[color_group(token)].append(token)
    parts: list[str] = []
    for group, tokens in groups.items():
        if not tokens:
            continue
        cards = "".join(
            f'''<article class="token-card" data-token="{h(slugify(token.name))}" data-value-state="{'resolved' if token.swatch else 'unresolved'}"{f' style="--token-color:{h(token.swatch)}"' if token.swatch else ''}>
              <div class="token-swatch" aria-hidden="true"></div><div class="token-copy"><strong>{h(token.name)}</strong><code>{h(token.value)}</code><p>{h(token.role or 'Color role')}</p></div>
            </article>'''
            for token in tokens[:12]
        )
        parts.append(f'<div class="token-group"><h3>{h(group)}</h3><div class="token-grid">{cards}</div></div>')
    return "".join(parts) or '<p class="empty-note">No explicit color values were recorded; neutral specimen defaults are shown throughout the page.</p>'


def render_typography(roles: list[TypeRole]) -> str:
    samples = (
        "Built to make you extraordinarily productive",
        "Section heading",
        "Sub-section heading",
        "Card group title",
        "Component title",
        "Default body on a warm canvas with quiet hierarchy.",
        "Muted helper text",
    )
    rows: list[str] = []
    for index, role in enumerate(roles[:12]):
        size = role.size or (18 if "family" in role.name.lower() else 15)
        sample = samples[min(index, len(samples) - 1)]
        rows.append(f'''<article class="type-specimen" data-token="type.{h(slugify(role.name))}" style="--sample-size:{size}px">
          <div><span>{h(role.name)}</span><code>{h(role.treatment)}</code></div><p>{h(sample)}</p><small>{h(role.scope or 'Documented type role')}</small>
        </article>''')
    return "".join(rows) or '<p class="empty-note">Typography values were not explicit; the local system stack is used for the specimen.</p>'


def numeric_values(source: str, context_pattern: str, defaults: list[float]) -> list[float]:
    values: list[float] = []
    for line in source.splitlines():
        if not re.search(context_pattern, line, re.IGNORECASE):
            continue
        for raw in re.findall(r"(?<![\d.])(\d+(?:\.\d+)?)\s*px", line, re.IGNORECASE):
            value = float(raw)
            if 0 <= value <= 160 and value not in values:
                values.append(value)
    return sorted(values)[:10] if len(values) >= 4 else defaults


def fmt_number(value: float) -> str:
    numeric = float(value)
    return str(int(numeric)) if numeric.is_integer() else f"{numeric:g}"


def render_spacing(values: list[float]) -> str:
    return "".join(
        f'<article class="measure"><span style="width:{max(6, min(180, value * 1.8))}px"></span><code>{fmt_number(value)}px</code></article>'
        for value in values
    )


def render_radii(values: list[float]) -> str:
    return "".join(
        f'<article class="radius-sample"><div style="border-radius:{"999px" if value >= 999 else f"{fmt_number(value)}px"}"></div><code>{"full" if value >= 999 else fmt_number(value) + "px"}</code></article>'
        for value in values
    )


def render_components(components: list[Component]) -> str:
    cards: list[str] = []
    for component in components[:10]:
        facts = "".join(f"<li>{h(item)}</li>" for item in component.facts[1:3])
        cards.append(f'''<article class="inventory-card" data-component="{h(component.slug)}">
          <span>{h(component.name)}</span><p>{h(component.summary)}</p>{f'<ul>{facts}</ul>' if facts else ''}
        </article>''')
    return "".join(cards) or '<article class="inventory-card" data-component="sample-surface"><span>Sample surface</span><p>Canonical specimen generated from the visual profile.</p></article>'


def render_responsive(rules: list[tuple[str, str]]) -> str:
    if not rules:
        rules = [("Desktop", "Full specimen grid"), ("Tablet", "Two-column groups"), ("Phone", "Single-column flow")]
    return "".join(
        f'<tr><th scope="row">{h(boundary)}</th><td>{h(behavior)}</td></tr>'
        for boundary, behavior in rules
    )


def render_guidelines(items: list[tuple[str, str]]) -> str:
    if not items:
        items = [("Preserve the semantic hierarchy.", "Add decorative depth without a role.")]
    return "".join(
        f'<article><div><span>Do</span><p>{h(do)}</p></div><div><span>Avoid</span><p>{h(dont)}</p></div></article>'
        for do, dont in items
    )


def render_preview(source: str, fallback_title: str = "Extracted design") -> str:
    if not TEMPLATE_PATH.is_file():
        raise FileNotFoundError(f"Preview template not found: {TEMPLATE_PATH}")

    title = document_title(source, fallback=fallback_title)
    meta = metadata(source)
    overview_parts = paragraphs(find_section(source, ("Overview",)))
    overview = overview_parts[0] if overview_parts else "A practical visual specimen for the extracted design system."
    colors = parse_colors(source)
    typography = parse_typography(source)
    components = parse_components(source)
    responsive = parse_responsive(source)
    layout_facts = parse_layout_facts(source)
    theme = choose_theme(colors)
    spacing = numeric_values("\n".join(layout_facts), r"spacing|padding|gutter|rhythm|gap|inset", [4, 8, 12, 16, 24, 32, 48, 64])
    radii = numeric_values(source, r"radius|rounded|pill", [0, 4, 8, 12, 24, 999])
    if re.search(r"\b(?:pill|fully round|full rounding)\b", source, re.IGNORECASE) and 999 not in radii:
        radii = (radii + [999])[:8]

    canvas_is_dark = hex_luminance(theme["canvas"]) < 0.42
    accent_is_dark = hex_luminance(theme["accent"]) < 0.55
    family_names = [role.treatment for role in typography if "family" in role.name.lower()][:3]
    family_line = " + ".join(name.split(",")[0] for name in family_names) or "Local system sans + mono"
    code_sample = (
        '<span class="syntax-selector">:root</span> {\n'
        f'  <span class="syntax-property">--canvas</span>: <span class="syntax-value">{h(theme["canvas"])}</span>;\n'
        f'  <span class="syntax-property">--surface</span>: <span class="syntax-value">{h(theme["surface"])}</span>;\n'
        f'  <span class="syntax-property">--ink</span>: <span class="syntax-value">{h(theme["ink"])}</span>;\n'
        f'  <span class="syntax-property">--accent</span>: <span class="syntax-value">{h(theme["accent"])}</span>;\n'
        '}\n\n'
        '<span class="syntax-selector">.action-primary</span> {\n'
        '  <span class="syntax-property">color</span>: <span class="syntax-function">var</span>(--on-accent);\n'
        '  <span class="syntax-property">background</span>: <span class="syntax-function">var</span>(--accent);\n'
        '  <span class="syntax-property">border-radius</span>: <span class="syntax-function">var</span>(--radius-action);\n'
        '}'
    )
    manifest = {
        "name": title,
        "purpose": "Human-readable specimen and machine-readable design reference",
        "theme": theme,
        "colors": [
            {"token": token.name, "value": token.value, "role": token.role}
            for token in colors
        ],
        "typography": [
            {"role": role.name, "treatment": role.treatment, "scope": role.scope}
            for role in typography
        ],
        "components": [
            {"name": component.name, "summary": component.summary}
            for component in components
        ],
        "spacing_px": spacing,
        "radii_px": radii,
        "responsive": [
            {"boundary": boundary, "behavior": behavior}
            for boundary, behavior in responsive
        ],
    }
    template = Template(TEMPLATE_PATH.read_text(encoding="utf-8"))
    return template.substitute(
        title=h(title),
        document_title=h(f"{title}: design system specimen"),
        heading=h(f"Design System Analysis of {title}"),
        overview=h(overview[:900]),
        analyzed=h(meta.get("analyzed", "Analysis date recorded in Design.md")),
        scope=h(meta.get("scope", "Visual system specimen")),
        family_line=h(family_line),
        canvas=theme["canvas"],
        surface=theme["surface"],
        surface_hover=theme["hover"],
        ink=theme["ink"],
        accent=theme["accent"],
        dark=theme["dark"],
        success=theme["success"],
        danger=theme["danger"],
        warning=theme["warning"],
        blue=theme["blue"],
        on_accent="#f7f7f4" if accent_is_dark else "#14120b",
        mode="dark" if canvas_is_dark else "light",
        color_groups=render_colors(colors),
        type_rows=render_typography(typography),
        code_sample=code_sample,
        component_inventory=render_components(components),
        spacing_samples=render_spacing(spacing),
        radius_samples=render_radii(radii),
        responsive_rows=render_responsive(responsive),
        guideline_rows=render_guidelines(parse_dos(source)),
        manifest_json=json.dumps(manifest, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"),
    )


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=path.parent,
        prefix=f".{path.name}.",
        suffix=".tmp",
        delete=False,
    )
    temporary = Path(handle.name)
    try:
        with handle:
            handle.write(content)
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def default_output_path(design_path: Path) -> Path:
    if design_path.suffix.lower() != ".md":
        raise ValueError("Design source filename must end in .md")
    return design_path.with_name(design_path.stem + ".preview.html")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design_md", type=Path, help="Design.md visual profile")
    parser.add_argument("--output", type=Path, help="Output path; defaults to the paired .preview.html path")
    parser.add_argument("--force", action="store_true", help="Replace an existing generated Preview")
    args = parser.parse_args()

    design_path = args.design_md.resolve()
    if not design_path.is_file():
        print(f"ERROR: file not found: {design_path}", file=sys.stderr)
        return 2
    try:
        output_path = args.output.resolve() if args.output else default_output_path(design_path)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if output_path.exists() and not args.force:
        print(f"ERROR: output exists; pass --force to replace it: {output_path}", file=sys.stderr)
        return 2
    if output_path.resolve() == design_path:
        print("ERROR: output path must differ from Design.md", file=sys.stderr)
        return 2

    try:
        preview = render_preview(design_path.read_text(encoding="utf-8"), fallback_title=design_path.stem)
    except Exception as exc:
        print(f"ERROR: could not generate Preview: {exc}", file=sys.stderr)
        return 1
    atomic_write(output_path, preview)
    print(f"WROTE: {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
