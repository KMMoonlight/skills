#!/usr/bin/env python3
"""Validate a mechanism-based DESIGN.application.md contract."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


REQUIRED_HEADINGS = (
    "Target Scope",
    "Source Contract",
    "Target Mechanism Map",
    "State & Responsive Matrix",
    "Token Bindings",
    "Implementation Sequence",
    "Acceptance Checks",
    "Known Gaps",
)

MAP_HEADERS = (
    "target surface/state",
    "region",
    "role",
    "mechanism ids",
    "adaptation",
    "acceptance check",
)

STATE_HEADERS = (
    "state/viewport",
    "product job",
    "mechanism ids",
    "transformation",
    "acceptance check",
)

ACCEPTANCE_LABELS = (
    "signature coverage",
    "theme",
    "computed style",
    "behavior",
    "responsive",
    "screenshot",
)

PLACEHOLDER_RE = re.compile(r"(?:<[^>\n]+>|\bTODO\b|\bTBD\b|\[Candidate\])", re.IGNORECASE)
MECHANISM_RE = re.compile(r"\bM\d+\b", re.IGNORECASE)


def normalize_cell(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().strip("`").lower())


def sections(markdown: str) -> dict[str, str]:
    matches = list(re.finditer(r"^##\s+(.+?)\s*$", markdown, re.MULTILINE))
    result: dict[str, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(markdown)
        result[match.group(1).strip()] = markdown[match.end() : end]
    return result


def parse_first_table(section: str) -> tuple[list[str], list[list[str]]]:
    table_lines = [line.strip() for line in section.splitlines() if line.strip().startswith("|")]
    if len(table_lines) < 2:
        return [], []

    def cells(line: str) -> list[str]:
        return [cell.strip() for cell in line.strip("|").split("|")]

    headers = cells(table_lines[0])
    rows: list[list[str]] = []
    for line in table_lines[1:]:
        row = cells(line)
        if all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in row):
            continue
        rows.append(row)
    return headers, rows


def signature_ids(markdown: str) -> set[str]:
    match = re.search(r"^>\s*Signature mechanism IDs:\s*(.+)$", markdown, re.MULTILINE | re.IGNORECASE)
    if not match:
        return set()
    return {item.upper() for item in MECHANISM_RE.findall(match.group(1))}


def validate(path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    try:
        markdown = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        return [f"cannot read {path}: {error}"], warnings

    if not re.search(r"^#\s+Design Application\s+—\s+\S", markdown, re.MULTILINE):
        errors.append("title must be '# Design Application — <target product>'")

    placeholder = PLACEHOLDER_RE.search(markdown)
    if placeholder:
        errors.append(f"unresolved placeholder: {placeholder.group(0)}")

    document_sections = sections(markdown)
    for heading in REQUIRED_HEADINGS:
        if heading not in document_sections:
            errors.append(f"missing required heading: ## {heading}")

    signatures = signature_ids(markdown)
    if not signatures:
        errors.append("metadata must declare at least one Signature mechanism ID such as M1")

    for label in ("Source Design", "Target", "Mode", "Source default theme", "Target default theme"):
        if not re.search(rf"^>\s*{re.escape(label)}:\s*\S", markdown, re.MULTILINE | re.IGNORECASE):
            errors.append(f"missing metadata field: > {label}:")

    mapped_ids: set[str] = set()
    primary_state_ids: dict[str, set[str]] = {}
    map_section = document_sections.get("Target Mechanism Map", "")
    map_headers, map_rows = parse_first_table(map_section)
    if tuple(normalize_cell(header) for header in map_headers) != MAP_HEADERS:
        errors.append("Target Mechanism Map table headers do not match the contract")
    if not map_rows:
        errors.append("Target Mechanism Map must contain at least one mapping row")
    for index, row in enumerate(map_rows, start=1):
        if len(row) != len(MAP_HEADERS):
            errors.append(f"Target Mechanism Map row {index} has {len(row)} cells; expected {len(MAP_HEADERS)}")
            continue
        ids = {item.upper() for item in MECHANISM_RE.findall(row[3])}
        if not ids:
            errors.append(f"Target Mechanism Map row {index} has no M# mechanism ID")
        mapped_ids.update(ids)
        state_name = normalize_cell(row[0])
        if state_name.startswith("primary ·") or state_name.startswith("primary /"):
            primary_state_ids.setdefault(state_name, set()).update(ids)
        if len(row[5].strip()) < 12:
            warnings.append(f"Target Mechanism Map row {index} has a weak acceptance check")

    missing_signatures = signatures - mapped_ids
    if missing_signatures:
        errors.append("signature mechanisms absent from Target Mechanism Map: " + ", ".join(sorted(missing_signatures)))
    if not primary_state_ids:
        errors.append("Target Mechanism Map must mark at least one state with 'Primary ·'")
    required_signature_count = min(2, len(signatures))
    for state_name, ids in primary_state_ids.items():
        covered = ids & signatures
        if len(covered) < required_signature_count:
            errors.append(
                f"{state_name} covers {len(covered)} signature mechanism(s); "
                f"expected at least {required_signature_count}"
            )

    state_section = document_sections.get("State & Responsive Matrix", "")
    state_headers, state_rows = parse_first_table(state_section)
    if tuple(normalize_cell(header) for header in state_headers) != STATE_HEADERS:
        errors.append("State & Responsive Matrix table headers do not match the contract")
    if not state_rows:
        errors.append("State & Responsive Matrix must contain at least one state/viewport row")
    for index, row in enumerate(state_rows, start=1):
        if len(row) != len(STATE_HEADERS):
            errors.append(f"State & Responsive Matrix row {index} has {len(row)} cells; expected {len(STATE_HEADERS)}")
            continue
        if not MECHANISM_RE.search(row[2]):
            errors.append(f"State & Responsive Matrix row {index} has no M# mechanism ID")

    acceptance = document_sections.get("Acceptance Checks", "").lower()
    for label in ACCEPTANCE_LABELS:
        match = re.search(rf"\*\*{re.escape(label)}:\*\*\s*(.+)", acceptance, re.IGNORECASE)
        if not match:
            errors.append(f"Acceptance Checks must include '**{label.title()}:**'")
        elif len(match.group(1).strip()) < 12:
            errors.append(f"Acceptance Checks entry '{label.title()}' is too weak")

    token_section = document_sections.get("Token Bindings", "")
    _, token_rows = parse_first_table(token_section)
    if not token_rows:
        warnings.append("Token Bindings has no binding rows")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", type=Path, help="path to DESIGN.application.md")
    args = parser.parse_args()

    errors, warnings = validate(args.contract)
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"Contract is invalid: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"Contract is valid: {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
