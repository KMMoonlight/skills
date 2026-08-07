#!/usr/bin/env python3
"""Regression tests for the deterministic Design Preview renderer."""

from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
GENERATOR = SCRIPT_DIR / "generate_design_preview.py"
VALIDATOR = SCRIPT_DIR / "validate_design_preview.py"


FIXTURE = """# Design - Test System

> Analyzed: 2026-08-07
> Scope: Public test surface
> Locale: en
> Preview: [Design.preview.html](./Design.preview.html)

## Overview

A compact, evidence-backed visual system. `[Inferred · cross-context]`

## Coverage & Sources

| Page/job | Surface context | URL | Viewport/state/snapshot | Evidence |
|---|---|---|---|---|
| Landing | Marketing | https://example.com | 1440 + 390 | screenshot |

## Design Mechanism Map

| ID | Carrier | Operator | Role | Scope | Priority | Evidence |
|---|---|---|---|---|---|---|
| M1 | Surface | Tone + divide | Hierarchy | Public | Signature | `[Observed · computed]` |
| M2 | Layout | Stack + replace | Responsive continuity | Public | Structural | `[Observed · measured]` |

## Signature composition

Composes: `M1`, `M2`

Surface tone and responsive replacement work together.

## Colors

| Token | Light value | Dark value | Rendered role | Evidence |
|---|---:|---:|---|---|
| `color.canvas` | `#f7f7f4` | `#14120b` | Page canvas | `[Observed · computed]` |
| `color.text.primary` | `#26251e` | `#edecec` | Primary copy | `[Observed · computed]` |
| `color.accent` | `#f54e00` | `#f54e00` | Accent | `[Observed · computed]` |

## Typography

| Role | Observed treatment | Scope/evidence |
|---|---|---|
| Display | 42/46px, weight 400 | `[Observed · computed]` |

`[Recommended]` Use a system sans when the declared family is unavailable.

## Layout & Spacing

- **Container:** 1180px. `[Observed · measured]`

### Responsive transformations

| Boundary/evidence | Transformation |
|---|---|
| 768px measured | Navigation is replaced. |
| 390px measured | Panels stack. |

## Components

### Primary action

- **Base anatomy:** label and enclosure. `[Observed · rendered]`

## Do's and Don'ts

| Do | Don't |
|---|---|
| Preserve the tonal ladder. | Add unsupported shadows. |

## Known Gaps

- Authenticated surfaces were not observed.
"""


LEGACY_FIXTURE = """## Overview

A legacy-format design document without a level-one title.

## Colors

- **Canvas** (`{colors.canvas}` — #fafafa): Default page background.
- **Block Lime** ({colors.block-lime}): Signature color block; exact value was not recorded.

## Typography

| Role | Size | Weight | Line height |
|---|---:|---:|---:|
| Display | 64px | 400 | 1.0 |

## Layout

- **Base unit**: 8px.

### Responsive Strategy

#### Breakpoints

| Name | Width | Key Changes |
|---|---|---|
| Mobile | <= 640px | Cards stack and navigation is replaced. |
| Tablet | 768px | Cards form a two-column grid. |

## Components

### Primary action

- **Base anatomy:** label and enclosure.
"""


class GeneratorTests(unittest.TestCase):
    def test_generation_is_deterministic_and_preserves_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = root / "Design.md"
            preview = root / "Design.preview.html"
            design.write_text(FIXTURE, encoding="utf-8")
            before = hashlib.sha256(design.read_bytes()).hexdigest()

            first = subprocess.run(
                [sys.executable, str(GENERATOR), str(design)],
                check=True,
                capture_output=True,
                text=True,
                timeout=5,
            )
            first_html = preview.read_text(encoding="utf-8")
            second = subprocess.run(
                [sys.executable, str(GENERATOR), str(design), "--force"],
                check=True,
                capture_output=True,
                text=True,
                timeout=5,
            )
            second_html = preview.read_text(encoding="utf-8")

            self.assertIn("WROTE:", first.stdout)
            self.assertIn("WROTE:", second.stdout)
            self.assertEqual(first_html, second_html)
            self.assertEqual(before, hashlib.sha256(design.read_bytes()).hexdigest())
            self.assertIn('data-preview-role="design-system-specimen"', second_html)
            self.assertIn('data-preview-role="implementation-reference"', second_html)
            self.assertIn('data-preview-section="components"', second_html)
            self.assertIn('data-component="primary-action"', second_html)
            self.assertIn('data-specimen-section="pricing"', second_html)
            self.assertIn('data-specimen-section="inputs"', second_html)
            self.assertIn('data-specimen-section="spacing"', second_html)
            self.assertIn('id="design-system-manifest"', second_html)

            validation = subprocess.run(
                [sys.executable, str(VALIDATOR), str(preview)],
                check=False,
                capture_output=True,
                text=True,
                timeout=5,
            )
            self.assertEqual(validation.returncode, 0, validation.stdout + validation.stderr)

    def test_existing_output_requires_force(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = root / "Design.md"
            preview = root / "Design.preview.html"
            design.write_text(FIXTURE, encoding="utf-8")
            preview.write_text("existing", encoding="utf-8")

            result = subprocess.run(
                [sys.executable, str(GENERATOR), str(design)],
                check=False,
                capture_output=True,
                text=True,
                timeout=5,
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(preview.read_text(encoding="utf-8"), "existing")
            self.assertIn("--force", result.stderr)

    def test_legacy_document_uses_filename_and_preserves_unresolved_roles(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            design = root / "Legacy.md"
            preview = root / "Legacy.preview.html"
            design.write_text(LEGACY_FIXTURE, encoding="utf-8")

            subprocess.run(
                [sys.executable, str(GENERATOR), str(design)],
                check=True,
                capture_output=True,
                text=True,
                timeout=5,
            )
            generated = preview.read_text(encoding="utf-8")

            self.assertIn("<title>Legacy: design system specimen</title>", generated)
            self.assertIn('data-token="block-lime"', generated)
            self.assertIn('data-value-state="unresolved"', generated)
            self.assertIn("Value not stated", generated)
            self.assertIn("&lt;= 640px", generated)
            self.assertIn("Cards stack and navigation is replaced.", generated)

            validation = subprocess.run(
                [sys.executable, str(VALIDATOR), str(preview)],
                check=False,
                capture_output=True,
                text=True,
                timeout=5,
            )
            self.assertEqual(validation.returncode, 0, validation.stdout + validation.stderr)


if __name__ == "__main__":
    unittest.main()
