#!/usr/bin/env python3
"""Validate the mechanism-composed output contract for pick-design Design.md."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote


REQUIRED_SECTIONS = (
    "Overview",
    "Coverage & Sources",
    "Colors",
    "Typography",
    "Components",
    "Do's and Don'ts",
    "Known Gaps",
)

LAYOUT_ALIASES = (
    "Layout",
    "Layout & Spacing",
    "Structure & Layout",
    "Information Architecture & Layout",
)

MECHANISM_MAP_ALIASES = (
    "Design Mechanism Map",
    "Mechanism Map",
)


def section_bodies(text: str) -> dict[str, str]:
    matches = list(re.finditer(r"(?m)^##\s+(.+?)\s*$", text))
    bodies: dict[str, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        bodies[match.group(1).strip()] = text[match.end() : end].strip()
    return bodies


def find_section(bodies: dict[str, str], names: tuple[str, ...]) -> tuple[str, str] | None:
    for name in names:
        if name in bodies:
            return name, bodies[name]
    return None


def validate(path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not path.is_file():
        return [f"file not found: {path}"], warnings

    text = path.read_text(encoding="utf-8")
    bodies = section_bodies(text)

    if not re.search(r"(?m)^#\s+Design\b", text):
        errors.append("missing top-level '# Design ...' title")

    for section in REQUIRED_SECTIONS:
        if section not in bodies:
            errors.append(f"missing required section: ## {section}")
        elif len(bodies[section]) < 24:
            errors.append(f"section is empty or too thin: ## {section}")

    layout = find_section(bodies, LAYOUT_ALIASES)
    if not layout:
        errors.append("missing layout section; accepted headings: " + ", ".join(LAYOUT_ALIASES))
    elif len(layout[1]) < 24:
        errors.append(f"section is empty or too thin: ## {layout[0]}")

    mechanism_map = find_section(bodies, MECHANISM_MAP_ALIASES)
    if not mechanism_map:
        errors.append(
            "missing mechanism map section; accepted headings: "
            + ", ".join(MECHANISM_MAP_ALIASES)
        )
    else:
        map_body = mechanism_map[1]
        if len(map_body) < 120:
            errors.append(f"section is empty or too thin: ## {mechanism_map[0]}")
        for field in ("Carrier", "Operator", "Role", "Scope", "Evidence"):
            if not re.search(rf"(?i)\b{field}\b", map_body):
                errors.append(f"mechanism map missing field: {field}")
        if not re.search(r"(?m)(?:^|\|)\s*M\d+\s*(?:\||$)", map_body):
            errors.append("mechanism map must contain at least one mechanism ID such as M1")

    coverage = bodies.get("Coverage & Sources", "")
    if not re.search(r"https?://[^\s)>|]+", coverage):
        errors.append("Coverage & Sources must contain at least one source URL")

    if not re.search(r"(?i)analy[sz]ed\s*:\s*20\d{2}-\d{2}-\d{2}", text):
        errors.append("missing analysis date in YYYY-MM-DD form")

    if not re.search(r"(?im)^>\s*Signature mechanisms?\s*:\s*\S", text):
        errors.append("missing non-empty 'Signature mechanisms:' metadata")

    preview_match = re.search(
        r"(?im)^>\s*Preview\s*:\s*(?:\[[^\]]+\]\(([^)]+\.preview\.html)\)|(\S+\.preview\.html))\s*$",
        text,
    )
    if not preview_match:
        errors.append("missing relative 'Preview:' metadata linking the paired .preview.html artifact")
    else:
        preview_href = unquote(preview_match.group(1) or preview_match.group(2))
        if re.match(r"^[a-z][a-z0-9+.-]*://", preview_href, re.IGNORECASE):
            errors.append("Preview metadata must use a relative local path")
        else:
            actual_preview = (path.parent / preview_href).resolve()
            expected_preview = path.with_name(path.name[:-3] + ".preview.html").resolve()
            if actual_preview != expected_preview:
                errors.append(
                    "Preview metadata does not follow paired naming; expected "
                    + expected_preview.name
                )
            elif not actual_preview.is_file():
                errors.append(f"paired Preview file not found: {actual_preview}")

    for label in ("[Observed]", "[Inferred]"):
        if label not in text and not re.search(re.escape(label[:-1]) + r"\s*·", text):
            errors.append(f"missing evidence label: {label}")

    if "[Candidate]" in text or re.search(r"\[Candidate\s*·", text):
        errors.append("[Candidate] is a working-ledger status and must not appear in final Design.md")

    placeholder = re.search(
        r"(?im)\b(?:TODO|TBD|FIXME)\b|\{\{[^}\n]+\}\}|"
        r"<(?:site|project|url|date|locale|value|name|viewport)(?:\s+[^>]*)?>",
        text,
    )
    if placeholder:
        errors.append(f"unresolved placeholder: {placeholder.group(0)!r}")

    urls = set(re.findall(r"https?://[^\s)>|]+", coverage))
    if len(urls) < 3:
        warnings.append(
            "fewer than three unique source URLs; acceptable for explicit single-page scope, "
            "otherwise broaden template and surface-family coverage"
        )

    if not re.search(r"(?im)^\s*Composes\s*:\s*`?M\d+", text):
        warnings.append(
            "no generated compound section references mechanism IDs with 'Composes:'; "
            "acceptable when all mechanisms remain uncoupled inside core sections"
        )

    if "[Recommended]" not in text and not re.search(r"\[Recommended\s*·", text):
        warnings.append("no [Recommended] guidance; confirm the document intentionally contains source facts only")

    if len(text.splitlines()) < 70:
        warnings.append("document is under 70 lines; confirm its depth matches the site's actual complexity")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design_md", type=Path, help="Path to Design.md")
    args = parser.parse_args()

    errors, warnings = validate(args.design_md)
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")

    if errors:
        print(f"FAIL: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1

    print(f"PASS: 0 errors, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
