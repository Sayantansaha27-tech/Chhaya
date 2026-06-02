"""MongoDB persistence for Agent BlackBox governance artifacts."""

from __future__ import annotations

from typing import Any

from shared.mongodb.client import get_mongo_database
from shared.mongodb.indexes import ensure_agent_blackbox_indexes
from shared.mongodb.serialization import mongo_safe_document, without_mongo_id

from backend.app.blackbox_core.audit_artifact import CoreGovernancePackage
from backend.app.blackbox_core.evidence_summary import build_evidence_summary
from backend.app.blackbox_core.storage_repository import CoreStorageError


class MongoGovernancePackageRepository:
    storage_mode = "mongodb"

    def __init__(self, db=None) -> None:
        self.db = db if db is not None else get_mongo_database()
        ensure_agent_blackbox_indexes(self.db)
        self.packages = self.db["abb_governance_packages"]

    def save_package(self, package: CoreGovernancePackage) -> str:
        episode_id = package.episode.episode_id
        document = {
            "package_id": package.package_id,
            "episode_id": episode_id,
            "created_at": package.created_at.isoformat(),
            "business_system_id": package.episode.business_system_id,
            "agent_id": package.episode.agent_id,
            "governance_status": package.governance_status,
            "package": mongo_safe_document(package),
        }
        self.packages.update_one({"episode_id": episode_id}, {"$set": document}, upsert=True)
        self._persist_tool_attempts(package)
        self._persist_decision(package)
        self._persist_risks(package)
        self._persist_controls(package)
        self._persist_evidence_summary(package)
        self._persist_audit_event(package)
        return f"mongodb://abb_governance_packages/{package.package_id}"

    def exists(self, episode_id: str) -> bool:
        return self.packages.find_one({"episode_id": episode_id}) is not None

    def load_package(self, episode_id: str) -> CoreGovernancePackage:
        document = self.packages.find_one({"episode_id": episode_id})
        if not document:
            raise CoreStorageError(f"Core governance package not found for episode {episode_id}.")
        return CoreGovernancePackage.model_validate(without_mongo_id(document)["package"])

    def list_packages(self) -> list[CoreGovernancePackage]:
        documents = sorted(
            list(self.packages.find({})),
            key=lambda document: document.get("created_at", ""),
            reverse=True,
        )
        return [
            CoreGovernancePackage.model_validate(without_mongo_id(document)["package"])
            for document in documents
        ]

    def load_latest_package(self) -> CoreGovernancePackage:
        packages = self.list_packages()
        if not packages:
            raise CoreStorageError("No core governance package found.")
        return packages[0]

    def _persist_tool_attempts(self, package: CoreGovernancePackage) -> None:
        for attempt in package.tool_attempts:
            document = mongo_safe_document(attempt)
            document["episode_id"] = package.episode.episode_id
            document["created_at"] = package.created_at.isoformat()
            self.db["abb_tool_attempts"].update_one(
                {"tool_attempt_id": attempt.tool_attempt_id},
                {"$set": document},
                upsert=True,
            )

    def _persist_decision(self, package: CoreGovernancePackage) -> None:
        if package.governance_decision is None:
            return
        decision = mongo_safe_document(package.governance_decision)
        decision.update(
            {
                "episode_id": package.episode.episode_id,
                "package_id": package.package_id,
                "created_at": package.created_at.isoformat(),
                "can_execute": package.governance_decision.decision in {"allow", "allow_with_warning"},
            }
        )
        self.db["abb_governance_decisions"].update_one(
            {"episode_id": package.episode.episode_id},
            {"$set": decision},
            upsert=True,
        )

    def _persist_risks(self, package: CoreGovernancePackage) -> None:
        for risk in package.risk_signals:
            document = mongo_safe_document(risk)
            document["episode_id"] = package.episode.episode_id
            document["package_id"] = package.package_id
            self.db["abb_risk_signals"].update_one(
                {"risk_signal_id": risk.risk_signal_id},
                {"$set": document},
                upsert=True,
            )

    def _persist_controls(self, package: CoreGovernancePackage) -> None:
        for control in package.safety_controls:
            document = mongo_safe_document(control)
            document["episode_id"] = package.episode.episode_id
            document["package_id"] = package.package_id
            self.db["abb_safety_controls"].update_one(
                {"control_id": control.control_id},
                {"$set": document},
                upsert=True,
            )

    def _persist_evidence_summary(self, package: CoreGovernancePackage) -> None:
        summary = build_evidence_summary(package).model_dump(mode="json")
        summary["episode_id"] = package.episode.episode_id
        summary["package_id"] = package.package_id
        self.db["abb_evidence_summaries"].update_one(
            {"episode_id": package.episode.episode_id},
            {"$set": summary},
            upsert=True,
        )

    def _persist_audit_event(self, package: CoreGovernancePackage) -> None:
        event = {
            "audit_event_id": f"AUD-{package.package_id}",
            "episode_id": package.episode.episode_id,
            "package_id": package.package_id,
            "event_type": "governance_package_saved",
            "created_at": package.created_at.isoformat(),
        }
        self.db["abb_audit_events"].update_one(
            {"audit_event_id": event["audit_event_id"]},
            {"$set": event},
            upsert=True,
        )
