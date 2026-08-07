#!/usr/bin/env python3
"""Validate the complete visual specimen Preview produced by pick-design."""

from __future__ import annotations

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path


REQUIRED_SECTIONS = (
    "overview",
    "colors",
    "typography",
    "components",
    "spatial",
    "responsive",
)

REQUIRED_SPECIMENS = (
    "actions",
    "status",
    "depth",
    "code",
    "pricing",
    "inputs",
    "inventory",
    "spacing",
    "radii",
    "surfaces",
    "responsive",
    "guidelines",
)

RESOURCE_ATTRS = {
    "audio": ("src",),
    "embed": ("src",),
    "iframe": ("src",),
    "image": ("href", "xlink:href"),
    "img": ("src", "srcset"),
    "input": ("src",),
    "object": ("data",),
    "script": ("src",),
    "source": ("src", "srcset"),
    "track": ("src",),
    "use": ("href", "xlink:href"),
    "video": ("src", "poster"),
}


class PreviewParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: list[tuple[str, dict[str, str], int]] = []
        self.title_parts: list[str] = []
        self.style_parts: list[str] = []
        self._title_depth = 0
        self._style_depth = 0
        self._index = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._index += 1
        attr_map = {name.lower(): value or "" for name, value in attrs}
        self.tags.append((tag.lower(), attr_map, self._index))
        if tag.lower() == "title":
            self._title_depth += 1
        elif tag.lower() == "style":
            self._style_depth += 1

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title" and self._title_depth:
            self._title_depth -= 1
        elif tag.lower() == "style" and self._style_depth:
            self._style_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._title_depth:
            self.title_parts.append(data)
        if self._style_depth:
            self.style_parts.append(data)


def paired_markdown_path(preview_path: Path) -> Path | None:
    suffix = ".preview.html"
    if not preview_path.name.lower().endswith(suffix):
        return None
    return preview_path.with_name(preview_path.name[: -len(suffix)] + ".md")


def is_embedded_image(value: str) -> bool:
    return value.strip().lower().startswith("data:image/")


def is_embedded_reference(value: str) -> bool:
    stripped = value.strip()
    return stripped.startswith("#") or is_embedded_image(stripped)


def validate(path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not path.is_file():
        return [f"file not found: {path}"], warnings

    text = path.read_text(encoding="utf-8")
    parser = PreviewParser()
    try:
        parser.feed(text)
        parser.close()
    except Exception as exc:  # HTMLParser errors are uncommon, but make failures explicit.
        return [f"HTML parse failure: {exc}"], warnings

    tags = parser.tags
    styles = "\n".join(parser.style_parts)

    if not re.search(r"(?is)^\s*<!doctype\s+html\s*>", text):
        errors.append("missing HTML5 doctype")

    html_tags = [attrs for tag, attrs, _ in tags if tag == "html"]
    if not html_tags or not html_tags[0].get("lang", "").strip():
        errors.append("missing non-empty lang attribute on <html>")

    meta_tags = [attrs for tag, attrs, _ in tags if tag == "meta"]
    if not any(attrs.get("charset", "").lower().replace("-", "") == "utf8" for attrs in meta_tags):
        errors.append("missing UTF-8 charset metadata")
    viewport_values = [
        attrs.get("content", "").lower()
        for attrs in meta_tags
        if attrs.get("name", "").lower() == "viewport"
    ]
    if not any("width=device-width" in value for value in viewport_values):
        errors.append("missing responsive viewport metadata")
    if any(attrs.get("name", "").lower() == "generator" for attrs in meta_tags):
        errors.append("generator metadata is not allowed")
    if any(
        attrs.get("http-equiv", "").lower() == "refresh" and "url=" in attrs.get("content", "").lower()
        for attrs in meta_tags
    ):
        errors.append("meta refresh URLs are not allowed")

    if not "".join(parser.title_parts).strip():
        errors.append("missing non-empty <title>")

    main_positions = [index for tag, attrs, index in tags if tag == "main" and attrs.get("id") == "main-content"]
    if not main_positions:
        errors.append('missing <main id="main-content">')

    skip_positions = [
        index
        for tag, attrs, index in tags
        if tag == "a" and attrs.get("href") == "#main-content"
    ]
    if not skip_positions:
        errors.append("missing skip-to-content link targeting #main-content")
    elif main_positions and min(skip_positions) > min(main_positions):
        errors.append("skip-to-content link must appear before the main content")
    if skip_positions and not re.search(r"(?is)(?:skip-link|skip-to-content|a\s*:\s*focus|a:focus)", styles):
        warnings.append("confirm the skip link becomes visible on keyboard focus")

    if not styles.strip():
        errors.append("missing non-empty inline <style>")
    if not re.search(r"@media\s*\([^)]*(?:max|min)-width\s*:", styles, re.IGNORECASE):
        errors.append("missing a width-based responsive media query")

    sections: dict[str, int] = {}
    for _, attrs, _ in tags:
        section = attrs.get("data-preview-section", "").strip().lower()
        if section:
            sections[section] = sections.get(section, 0) + 1
    for section in REQUIRED_SECTIONS:
        if section not in sections:
            errors.append(f"missing data-preview-section: {section}")
        elif sections[section] > 1:
            warnings.append(f"data-preview-section={section!r} appears more than once")

    implementation_refs = [
        attrs
        for _, attrs, _ in tags
        if attrs.get("data-preview-role", "").strip().lower() == "implementation-reference"
    ]
    if not implementation_refs:
        errors.append('missing data-preview-role="implementation-reference" region')
    elif len(implementation_refs) > 1:
        warnings.append("implementation-reference region appears more than once")

    specimen_roots = [
        attrs
        for _, attrs, _ in tags
        if attrs.get("data-preview-role", "").strip().lower() == "design-system-specimen"
    ]
    if len(specimen_roots) != 1:
        errors.append('expected exactly one data-preview-role="design-system-specimen" region')

    specimen_sections = {
        attrs.get("data-specimen-section", "").strip().lower()
        for _, attrs, _ in tags
        if attrs.get("data-specimen-section", "").strip()
    }
    for specimen in REQUIRED_SPECIMENS:
        if specimen not in specimen_sections:
            errors.append(f"missing canonical specimen section: {specimen}")

    tokens = [attrs for _, attrs, _ in tags if attrs.get("data-token", "").strip()]
    if not tokens:
        errors.append("missing token specimen with data-token")

    evidence_values: list[str] = []
    component_specs = []
    for _, attrs, _ in tags:
        evidence = attrs.get("data-evidence", "").strip().lower()
        if evidence:
            evidence_values.append(evidence)
            if evidence not in {"observed", "inferred", "recommended"}:
                errors.append(f"invalid data-evidence value: {evidence!r}")
        if attrs.get("data-component", "").strip():
            component_specs.append(attrs)

    if len(component_specs) < 8:
        errors.append("fewer than eight component specimens; the sample page is too sparse")
    if any(value in {"inferred", "recommended"} for value in evidence_values) and not re.search(
        r"\[data-evidence(?:\s*=|=)", styles, re.IGNORECASE
    ):
        warnings.append("confirm inferred/recommended specimens are visually distinguished from observed evidence")
    if evidence_values and "observed" not in evidence_values:
        warnings.append("data-evidence is used but no observed source item is labeled")

    manifest_match = re.search(
        r'(?is)<script\b[^>]*\bid=["\']design-system-manifest["\'][^>]*>(.*?)</script>',
        text,
    )
    if not manifest_match:
        errors.append("missing embedded design-system-manifest JSON")
    else:
        try:
            manifest = json.loads(manifest_match.group(1))
        except json.JSONDecodeError as exc:
            errors.append(f"invalid design-system-manifest JSON: {exc}")
        else:
            for key in ("name", "theme", "colors", "typography", "components", "spacing_px", "radii_px", "responsive"):
                if key not in manifest:
                    errors.append(f"design-system-manifest missing key: {key}")

    if re.search(r"\[Candidate(?:\]|\s*·)", text, re.IGNORECASE):
        errors.append("[Candidate] must not appear in a final Preview")
    placeholder = re.search(
        r"(?im)\b(?:TODO|TBD|FIXME|REPLACE_ME)\b|\{\{[^}\n]+\}\}|"
        r"<(?:site|project|url|date|locale|value|name|viewport)(?:\s+[^>]*)?>",
        text,
    )
    if placeholder:
        errors.append(f"unresolved placeholder: {placeholder.group(0)!r}")

    forbidden_patterns = {
        "getdesign branding": r"getdesign(?:\.md)?",
        "awesome-design-md branding": r"awesome-design-md",
        "generator attribution": r"generated\s+by",
        "powered-by attribution": r"powered\s+by",
        "repository badge": r"(?:repo(?:sitory)?|github)\s+(?:badge|stars?|repository)",
        "GitHub repository link": r"github\.com/",
        "badge service": r"shields\.io|badgen\.net",
    }
    for label, pattern in forbidden_patterns.items():
        if re.search(pattern, text, re.IGNORECASE):
            errors.append(f"forbidden {label} found")

    if re.search(r"@import\b", styles, re.IGNORECASE):
        errors.append("CSS @import is not allowed")
    if re.search(r"transition\s*:\s*all\b", styles, re.IGNORECASE):
        errors.append("transition: all is not allowed; list the animated properties")
    for raw_url in re.findall(r"url\(\s*(['\"]?)(.*?)\1\s*\)", styles, re.IGNORECASE):
        value = raw_url[1].strip()
        if value and not value.lower().startswith("data:") and not value.startswith("#"):
            errors.append(f"non-embedded CSS resource is not allowed: {value!r}")

    for tag, attrs, _ in tags:
        if tag == "link" and attrs.get("href", "").strip():
            errors.append("<link> resources are not allowed; inline all Preview assets and styles")
        for attr in RESOURCE_ATTRS.get(tag, ()):
            value = attrs.get(attr, "").strip()
            if not value:
                continue
            if attr in {"href", "xlink:href"} and is_embedded_reference(value):
                continue
            if tag == "img" and attr == "src" and is_embedded_image(value):
                continue
            errors.append(f"non-embedded resource is not allowed: <{tag} {attr}=...>")
        inline_style = attrs.get("style", "")
        for _, value in re.findall(r"url\(\s*(['\"]?)(.*?)\1\s*\)", inline_style, re.IGNORECASE):
            if value and not value.lower().startswith("data:") and not value.startswith("#"):
                errors.append(f"non-embedded inline-style resource is not allowed: {value!r}")
        if tag == "img" and "alt" not in attrs:
            errors.append("every <img> requires an alt attribute")
        if tag == "button" and not attrs.get("type", "").strip():
            errors.append("every <button> requires an explicit type attribute")

    if re.search(
        r"(?:google-analytics|googletagmanager|segment\.io|mixpanel|posthog|plausible\.io)",
        text,
        re.IGNORECASE,
    ):
        errors.append("analytics or tracking code is not allowed")
    if re.search(
        r"\b(?:fetch|XMLHttpRequest|WebSocket|EventSource|sendBeacon)\s*\(",
        text,
        re.IGNORECASE,
    ):
        errors.append("network-capable inline script is not allowed")

    motion = re.search(
        r"(?im)^\s*(?:animation(?:-[\w-]+)?|transition(?:-[\w-]+)?)\s*:\s*"
        r"(?!none\b|0(?:ms|s)?\b)",
        styles,
    )
    if motion and not re.search(
        r"@media\s*\(\s*prefers-reduced-motion\s*:\s*reduce\s*\)",
        styles,
        re.IGNORECASE,
    ):
        errors.append("motion is present without a prefers-reduced-motion: reduce override")

    markdown_path = paired_markdown_path(path)
    if markdown_path is None:
        errors.append("Preview filename must end in .preview.html")
    elif not markdown_path.is_file():
        errors.append(f"paired Markdown file not found: {markdown_path}")

    if len(text.splitlines()) < 100:
        warnings.append("Preview is under 100 lines; confirm it has enough depth for the extracted system")
    if not re.search(r"--[a-z0-9-]+\s*:", styles, re.IGNORECASE):
        warnings.append("no CSS custom properties found; confirm extracted tokens are expressed coherently")

    width_queries = {
        value
        for value in re.findall(
            r"@media\s*\([^)]*(?:max|min)-width\s*:\s*([0-9.]+(?:px|rem|em))",
            styles,
            re.IGNORECASE,
        )
    }
    if len(width_queries) < 2:
        warnings.append("fewer than two width-query boundaries; confirm intermediate-width behavior was exercised")

    ids = {attrs.get("id", "").strip() for _, attrs, _ in tags if attrs.get("id", "").strip()}
    local_links = [
        attrs.get("href", "").strip()[1:]
        for tag, attrs, _ in tags
        if tag == "a" and attrs.get("href", "").strip().startswith("#")
    ]
    missing_targets = sorted({target for target in local_links if target and target not in ids})
    if missing_targets:
        errors.append("local navigation targets are missing: " + ", ".join(missing_targets))

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design_preview", type=Path, help="Path to Design.preview.html")
    args = parser.parse_args()

    errors, warnings = validate(args.design_preview)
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
