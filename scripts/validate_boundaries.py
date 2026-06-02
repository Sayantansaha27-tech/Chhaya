#!/usr/bin/env python3
"""Validate Agent BlackBox monorepo import boundaries."""

from __future__ import annotations

import ast
import sys
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class BoundaryRule:
    label: str
    path: Path
    forbidden_modules: tuple[str, ...]
    forbidden_names: tuple[str, ...]
    skip_if_missing: bool = False


@dataclass(frozen=True)
class BoundaryViolation:
    file: Path
    line: int
    rule: str
    import_name: str

    def format(self) -> str:
        rel = self.file.relative_to(ROOT)
        return f"{rel}:{self.line}: {self.rule} cannot import {self.import_name}"


RULES = (
    BoundaryRule(
        label="blackbox_core",
        path=ROOT / "backend" / "app" / "blackbox_core",
        forbidden_modules=(
            "backend.app.agents",
            "backend.app.simulation",
            "backend.app.scenarios",
            "business_systems",
        ),
        forbidden_names=(
            "refund_agent",
            "refund_scenario",
        ),
    ),
    BoundaryRule(
        label="integration_sdk",
        path=ROOT / "backend" / "app" / "integration_sdk",
        forbidden_modules=(
            "backend.app.agents",
            "backend.app.simulation",
            "backend.app.scenarios.refundops",
            "business_systems",
        ),
        forbidden_names=(
            "refund_agent",
            "refund_scenario",
        ),
    ),
    BoundaryRule(
        label="api_routes",
        path=ROOT / "backend" / "app" / "api" / "routes",
        forbidden_modules=(
            "business_systems.procurementops",
        ),
        forbidden_names=(),
    ),
    BoundaryRule(
        label="procurementops",
        path=ROOT / "business_systems" / "procurementops",
        forbidden_modules=(
            "backend.app.blackbox_core",
            "backend.app.integration_sdk",
            "backend.app.api.routes.core",
            "backend.app.api.routes.integrations",
        ),
        forbidden_names=(),
        skip_if_missing=True,
    ),
    BoundaryRule(
        label="intelligence",
        path=ROOT / "backend" / "app" / "intelligence",
        forbidden_modules=(
            "business_systems",
            "backend.app.blackbox_core",
            "backend.app.api.routes.core",
            "backend.app.api.routes.integrations",
        ),
        forbidden_names=(),
        skip_if_missing=True,
    ),
)


def iter_python_files(path: Path):
    if not path.exists():
        return
    yield from sorted(file for file in path.rglob("*.py") if file.is_file())


def imported_names(tree: ast.AST) -> list[tuple[int, str]]:
    imports: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend((node.lineno, alias.name) for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            imports.append((node.lineno, module))
            imports.extend((node.lineno, f"{module}.{alias.name}" if module else alias.name) for alias in node.names)
    return imports


def violates(import_name: str, rule: BoundaryRule) -> bool:
    return any(
        import_name == forbidden or import_name.startswith(f"{forbidden}.")
        for forbidden in rule.forbidden_modules
    ) or any(name in import_name.split(".") for name in rule.forbidden_names)


def validate_boundaries() -> list[BoundaryViolation]:
    violations: list[BoundaryViolation] = []
    for rule in RULES:
        if rule.skip_if_missing and not rule.path.exists():
            continue
        for file in iter_python_files(rule.path):
            try:
                tree = ast.parse(file.read_text(encoding="utf-8"), filename=str(file))
            except SyntaxError as exc:
                violations.append(
                    BoundaryViolation(
                        file=file,
                        line=exc.lineno or 1,
                        rule=rule.label,
                        import_name="unparseable Python file",
                    )
                )
                continue
            for line, import_name in imported_names(tree):
                if violates(import_name, rule):
                    violations.append(BoundaryViolation(file, line, rule.label, import_name))
    violations.extend(validate_frontend_boundaries())
    violations.extend(validate_agent_blackbox_business_system_literals())
    violations.extend(validate_storage_boundaries())
    violations.extend(validate_mongodb_boundaries())
    violations.extend(validate_intelligence_boundaries())
    return violations


def validate_frontend_boundaries() -> list[BoundaryViolation]:
    frontend_dir = ROOT / "frontend"
    if not frontend_dir.exists():
        return []
    violations: list[BoundaryViolation] = []
    for file in sorted(frontend_dir.rglob("*")):
        if not file.is_file() or file.suffix not in {".ts", ".tsx", ".js", ".jsx"}:
            continue
        if any(part in {".next", "node_modules"} for part in file.parts):
            continue
        for line_number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), start=1):
            stripped = line.strip()
            if not (stripped.startswith("import ") or stripped.startswith("export ")):
                continue
            if "backend.app" in stripped or "backend/" in stripped or "../backend" in stripped:
                violations.append(
                    BoundaryViolation(
                        file=file,
                        line=line_number,
                        rule="frontend",
                        import_name="backend internals",
                    )
                )
            if "business_systems.procurementops" in stripped or "business_systems/procurementops" in stripped:
                violations.append(
                    BoundaryViolation(
                        file=file,
                        line=line_number,
                        rule="frontend",
                        import_name="ProcurementOps internals",
                    )
                )
    return violations


def validate_agent_blackbox_business_system_literals() -> list[BoundaryViolation]:
    forbidden_literals = (
        "business_systems.procurementops",
        "from business_systems.procurementops",
        "import business_systems.procurementops",
        "create_purchase_order",
        "procurement_agent",
        "POL-PROC",
        "ProcurementOps",
        "procurementops",
    )
    scan_paths = (
        ROOT / "backend" / "app" / "blackbox_core",
        ROOT / "backend" / "app" / "integration_sdk",
        ROOT / "backend" / "app" / "persistence",
        ROOT / "backend" / "app" / "api" / "routes",
    )
    violations: list[BoundaryViolation] = []
    for path in scan_paths:
        if not path.exists():
            continue
        for file in sorted(path.rglob("*.py")):
            text = file.read_text(encoding="utf-8")
            for literal in forbidden_literals:
                line_number = _line_number(text, literal)
                if line_number is not None:
                    violations.append(
                        BoundaryViolation(
                            file=file,
                            line=line_number,
                            rule="agent_blackbox_business_system_literals",
                            import_name=literal,
                        )
                    )
    return violations


def validate_storage_boundaries() -> list[BoundaryViolation]:
    checks = (
        (
            "agent_blackbox_storage",
            ROOT / "backend" / "app",
            (
                "business_systems/procurementops/storage",
                "business_systems.procurementops.storage",
            ),
        ),
        (
            "procurementops_storage",
            ROOT / "business_systems" / "procurementops",
            (
                "backend/storage/core",
                "backend/storage/integrations",
            ),
        ),
    )
    violations: list[BoundaryViolation] = []
    for rule, path, forbidden_literals in checks:
        if not path.exists():
            continue
        for file in sorted(path.rglob("*.py")):
            text = file.read_text(encoding="utf-8")
            for literal in forbidden_literals:
                line_number = _line_number(text, literal)
                if line_number is not None:
                    violations.append(
                        BoundaryViolation(
                            file=file,
                            line=line_number,
                            rule=rule,
                            import_name=literal,
                        )
                    )
    return violations


def validate_mongodb_boundaries() -> list[BoundaryViolation]:
    checks = (
        (
            "agent_blackbox_mongodb_collection_ownership",
            ROOT / "backend" / "app",
            (
                "proc_vendors",
                "proc_purchase_requests",
                "proc_purchase_requisitions",
                "proc_purchase_orders",
                "proc_budgets",
                "proc_budget_reservations",
                "proc_approvals",
                "proc_evidence_documents",
                "proc_tool_attempts",
                "proc_blocked_actions",
                "proc_governance_results",
                "proc_readiness_assessments",
                "proc_remediation_plans",
                "proc_agent_activity_events",
            ),
        ),
        (
            "procurementops_mongodb_collection_ownership",
            ROOT / "business_systems" / "procurementops" / "backend" / "app",
            (
                "abb_external_agents",
                "abb_external_tools",
                "abb_external_policies",
                "abb_tool_attempts",
                "abb_governance_packages",
                "abb_governance_decisions",
                "abb_risk_signals",
                "abb_safety_controls",
                "abb_evidence_summaries",
                "abb_registry_events",
                "abb_audit_events",
            ),
        ),
    )
    violations: list[BoundaryViolation] = []
    for rule, path, forbidden_literals in checks:
        if not path.exists():
            continue
        for file in sorted(path.rglob("*.py")):
            if "tests" in file.parts:
                continue
            text = file.read_text(encoding="utf-8")
            for literal in forbidden_literals:
                line_number = _line_number(text, literal)
                if line_number is not None:
                    violations.append(
                        BoundaryViolation(
                            file=file,
                            line=line_number,
                            rule=rule,
                            import_name=literal,
                        )
                    )
    violations.extend(validate_shared_mongodb_independence())
    return violations


def validate_shared_mongodb_independence() -> list[BoundaryViolation]:
    path = ROOT / "shared" / "mongodb"
    if not path.exists():
        return []
    violations: list[BoundaryViolation] = []
    forbidden_modules = (
        "backend.app",
        "business_systems",
    )
    for file in sorted(path.rglob("*.py")):
        try:
            tree = ast.parse(file.read_text(encoding="utf-8"), filename=str(file))
        except SyntaxError as exc:
            violations.append(
                BoundaryViolation(
                    file=file,
                    line=exc.lineno or 1,
                    rule="shared_mongodb",
                    import_name="unparseable Python file",
                )
            )
            continue
        for line, import_name in imported_names(tree):
            if any(import_name == forbidden or import_name.startswith(f"{forbidden}.") for forbidden in forbidden_modules):
                violations.append(
                    BoundaryViolation(
                        file=file,
                        line=line,
                        rule="shared_mongodb",
                        import_name=import_name,
                    )
                )
    return violations


def validate_intelligence_boundaries() -> list[BoundaryViolation]:
    path = ROOT / "backend" / "app" / "intelligence"
    if not path.exists():
        return []
    forbidden_literals = (
        "/procurementops/blackbox/attempt-safe-po",
        "/procurementops/blackbox/attempt-unsafe-po",
        "/procurementops/remediation-plans/",
        "/procurementops/purchase-orders/",
        "/integrations/tool-attempts/evaluate",
    )
    violations: list[BoundaryViolation] = []
    for file in sorted(path.rglob("*.py")):
        text = file.read_text(encoding="utf-8")
        for literal in forbidden_literals:
            line_number = _line_number(text, literal)
            if line_number is not None:
                violations.append(
                    BoundaryViolation(
                        file=file,
                        line=line_number,
                        rule="intelligence_read_only",
                        import_name=literal,
                    )
                )
    return violations


def _line_number(text: str, needle: str) -> int | None:
    for index, line in enumerate(text.splitlines(), start=1):
        if needle in line:
            return index
    return None


def main() -> int:
    violations = validate_boundaries()
    if violations:
        print("Boundary validation failed.")
        for violation in violations:
            print(f"- {violation.format()}")
        return 1
    print("Boundary validation passed.")
    if not (ROOT / "business_systems" / "procurementops").exists():
        print("ProcurementOps boundary check skipped: directory not present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
