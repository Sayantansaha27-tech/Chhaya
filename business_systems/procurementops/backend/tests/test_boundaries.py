"""ProcurementOps import boundary tests."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
PROCUREMENTOPS_ROOT = ROOT / "business_systems" / "procurementops"
AGENT_BLACKBOX_PATHS = (
    ROOT / "backend" / "app" / "blackbox_core",
    ROOT / "backend" / "app" / "integration_sdk",
    ROOT / "backend" / "app" / "api" / "routes",
)


def python_files(path: Path):
    yield from sorted(file for file in path.rglob("*.py") if file.is_file())


def imports_in(file: Path) -> list[str]:
    tree = ast.parse(file.read_text(encoding="utf-8"), filename=str(file))
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            names.append(module)
            names.extend(f"{module}.{alias.name}" if module else alias.name for alias in node.names)
    return names


class ProcurementOpsBoundaryTest(unittest.TestCase):
    def test_procurementops_does_not_import_agent_blackbox_modules(self) -> None:
        forbidden_prefixes = (
            "backend.app.blackbox_core",
            "backend.app.integration_sdk",
            "backend.app.api.routes.core",
            "backend.app.api.routes.integrations",
        )

        violations: list[tuple[Path, str]] = []
        for file in python_files(PROCUREMENTOPS_ROOT):
            for import_name in imports_in(file):
                if any(import_name == prefix or import_name.startswith(f"{prefix}.") for prefix in forbidden_prefixes):
                    violations.append((file.relative_to(ROOT), import_name))

        self.assertEqual([], violations)

    def test_agent_blackbox_does_not_import_procurementops(self) -> None:
        violations: list[tuple[Path, str]] = []
        for path in AGENT_BLACKBOX_PATHS:
            for file in python_files(path):
                for import_name in imports_in(file):
                    if import_name == "business_systems.procurementops" or import_name.startswith(
                        "business_systems.procurementops."
                    ):
                        violations.append((file.relative_to(ROOT), import_name))

        self.assertEqual([], violations)


if __name__ == "__main__":
    unittest.main()
