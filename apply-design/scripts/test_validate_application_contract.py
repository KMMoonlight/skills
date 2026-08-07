from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("validate_application_contract.py")
SPEC = importlib.util.spec_from_file_location("validate_application_contract", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


VALID_CONTRACT = """# Design Application — Claw

> Source Design: [DESIGN.md](./DESIGN.md)
> Source Preview: [DESIGN.preview.html](./DESIGN.preview.html)
> Target: Claw web workspace
> Mode: build
> Signature mechanism IDs: `M1`, `M2`, `M3`
> Source default theme: observed dark
> Target default theme: deterministic dark
> Decision labels: `[Source]`, `[Product]`, `[Adaptation]`, `[Recommended]`

## Target Scope

Workspace empty and populated states at desktop and phone widths.

## Source Contract

| Mechanism ID | Carrier + operator + role | Source scope | Transfer obligation |
|---|---|---|---|
| M1 | tonal carrier | public dark | preserve hierarchy |
| M2 | type pacing | public | preserve contrast |
| M3 | evidence frame | marketing | adapt to product evidence |

## Target Mechanism Map

| Target surface/state | Region | Role | Mechanism IDs | Adaptation | Acceptance check |
|---|---|---|---|---|---|
| Primary · empty | Workspace | Establish hierarchy | M1, M2, M3 | `[Adaptation]` product evidence | Dark tonal frame and evidence carrier are visible at 1440px |

## State & Responsive Matrix

| State/viewport | Product job | Mechanism IDs | Transformation | Acceptance check |
|---|---|---|---|---|
| Empty · 1440px | Begin a conversation | M1, M2, M3 | Wide evidence region | No global overflow and all signature carriers remain visible |

## Token Bindings

| Source role | Source value | Target token | Target usage | Status |
|---|---|---|---|---|
| Canvas | `#08090a` | `--canvas` | Workspace | `[Source]` |

## Implementation Sequence

1. Bind theme and canvas.

## Acceptance Checks

- **Signature coverage:** M1, M2, and M3 appear in the empty state.
- **Theme:** Dark remains the deterministic default.
- **Computed style:** Canvas resolves to the bound source value.
- **Behavior:** Composer behavior remains intact.
- **Responsive:** The named viewport has no global overflow.
- **Screenshot:** The capture shows the required signature carriers.

## Known Gaps

- Populated destructive state remains out of scope.
"""


class ContractValidatorTests(unittest.TestCase):
    def validate_text(self, text: str) -> tuple[list[str], list[str]]:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "DESIGN.application.md"
            path.write_text(text, encoding="utf-8")
            return MODULE.validate(path)

    def test_accepts_complete_contract(self) -> None:
        errors, warnings = self.validate_text(VALID_CONTRACT)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_rejects_unmapped_signature(self) -> None:
        changed = VALID_CONTRACT.replace("`M1`, `M2`, `M3`", "`M1`, `M2`, `M3`, `M4`", 1)
        errors, _ = self.validate_text(changed)
        self.assertTrue(any("M4" in error for error in errors))

    def test_rejects_placeholder(self) -> None:
        errors, _ = self.validate_text(VALID_CONTRACT.replace("Claw web workspace", "<target>"))
        self.assertTrue(any("placeholder" in error for error in errors))

    def test_rejects_missing_acceptance_category(self) -> None:
        errors, _ = self.validate_text(VALID_CONTRACT.replace("- **Screenshot:**", "- **Visual:**"))
        self.assertTrue(any("Screenshot" in error for error in errors))

    def test_rejects_token_only_primary_state(self) -> None:
        changed = VALID_CONTRACT.replace(
            "| Primary · empty | Workspace | Establish hierarchy | M1, M2, M3 |",
            "| Primary · empty | Workspace | Establish hierarchy | M1 |",
        )
        errors, _ = self.validate_text(changed)
        self.assertTrue(any("signature mechanism" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
