"""Tests for shared MongoDB configuration and client fail-closed behavior."""

from __future__ import annotations

import os
import unittest
from unittest.mock import Mock, patch

from shared.mongodb.client import MongoDBUnavailable, get_mongo_client, reset_mongo_client_cache
from shared.mongodb.config import load_mongodb_config, mask_mongodb_uri
from shared.mongodb.health import mongodb_status
from shared.mongodb.indexes import ensure_agent_memory_indexes, reset_index_guard

from backend.tests.fake_mongo import FakeMongoDatabase


class MongoDBClientTest(unittest.TestCase):
    def tearDown(self) -> None:
        reset_mongo_client_cache(close=True)
        reset_index_guard()

    def test_config_defaults_to_disabled_local_modes(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            config = load_mongodb_config(load_env_files=False)

        self.assertFalse(config.enabled)
        self.assertEqual("agent_blackbox_dev", config.database)
        self.assertEqual("local_json", config.agent_blackbox_storage_mode)
        self.assertEqual("local_json", config.procurementops_storage_mode)

    def test_placeholder_uri_is_not_configured(self) -> None:
        with patch.dict(
            os.environ,
            {
                "MONGODB_ENABLED": "true",
                "MONGODB_URI": "mongodb+srv://<username>:<password>@<cluster-url>",
            },
            clear=True,
        ):
            config = load_mongodb_config(load_env_files=False)

        self.assertTrue(config.enabled)
        self.assertFalse(config.has_configured_uri)
        self.assertFalse(config.ready)

    def test_client_raises_when_disabled_or_unconfigured(self) -> None:
        with patch.dict(os.environ, {"MONGODB_ENABLED": "false"}, clear=True):
            config = load_mongodb_config(load_env_files=False)
            with self.assertRaises(MongoDBUnavailable):
                get_mongo_client(config)

        with patch.dict(os.environ, {"MONGODB_ENABLED": "true"}, clear=True):
            config = load_mongodb_config(load_env_files=False)
            with self.assertRaises(MongoDBUnavailable):
                get_mongo_client(config)

    def test_status_reports_disabled_without_connecting(self) -> None:
        with patch.dict(os.environ, {"MONGODB_ENABLED": "false"}, clear=True):
            status = mongodb_status(
                owner="agent_blackbox",
                storage_mode="local_json",
                config=load_mongodb_config(load_env_files=False),
            )

        self.assertFalse(status["mongodb_enabled"])
        self.assertFalse(status["connected"])
        self.assertEqual("MONGODB_ENABLED is false", status["reason"])

    def test_mongodb_uri_masking_hides_credentials(self) -> None:
        masked = mask_mongodb_uri("mongodb+srv://user:password@example.mongodb.net/?appName=app")

        self.assertEqual("mongodb+srv://***:***@example.mongodb.net/?appName=app", masked)
        self.assertNotIn("password", masked)

    def test_client_cache_reuses_client_for_same_config(self) -> None:
        with patch.dict(
            os.environ,
            {
                "MONGODB_ENABLED": "true",
                "MONGODB_URI": "mongodb://user:password@example.test",
                "MONGODB_DATABASE": "agent_blackbox_test",
            },
            clear=True,
        ):
            config = load_mongodb_config(load_env_files=False)
            client = Mock()
            with patch("pymongo.MongoClient", return_value=client) as mongo_client:
                first = get_mongo_client(config)
                second = get_mongo_client(config)

        self.assertIs(first, second)
        self.assertEqual(1, mongo_client.call_count)

    def test_reset_client_cache_closes_and_clears(self) -> None:
        with patch.dict(
            os.environ,
            {
                "MONGODB_ENABLED": "true",
                "MONGODB_URI": "mongodb://user:password@example.test",
                "MONGODB_DATABASE": "agent_blackbox_test",
            },
            clear=True,
        ):
            config = load_mongodb_config(load_env_files=False)
            first_client = Mock()
            second_client = Mock()
            with patch("pymongo.MongoClient", side_effect=[first_client, second_client]) as mongo_client:
                self.assertIs(get_mongo_client(config), first_client)
                reset_mongo_client_cache(close=True)
                self.assertIs(get_mongo_client(config), second_client)

        first_client.close.assert_called_once()
        self.assertEqual(2, mongo_client.call_count)

    def test_index_guard_prevents_repeated_create_index_calls(self) -> None:
        db = FakeMongoDatabase()

        ensure_agent_memory_indexes(db)
        first_count = sum(len(db[name].indexes) for name in db.collection_names())
        ensure_agent_memory_indexes(db)
        second_count = sum(len(db[name].indexes) for name in db.collection_names())

        self.assertGreater(first_count, 0)
        self.assertEqual(first_count, second_count)

    def test_index_guard_force_reruns_create_index_calls(self) -> None:
        db = FakeMongoDatabase()

        ensure_agent_memory_indexes(db)
        first_count = sum(len(db[name].indexes) for name in db.collection_names())
        ensure_agent_memory_indexes(db, force=True)
        second_count = sum(len(db[name].indexes) for name in db.collection_names())

        self.assertGreater(second_count, first_count)

    def test_status_fast_uses_selected_counts_and_full_uses_all_counts(self) -> None:
        db = FakeMongoDatabase()
        with patch.dict(os.environ, {"MONGODB_ENABLED": "true", "MONGODB_URI": "mongodb://example.test"}, clear=True):
            config = load_mongodb_config(load_env_files=False)
            fast = mongodb_status(
                owner="procurementops",
                storage_mode="mongodb",
                config=config,
                db=db,
                ensure_indexes=False,
            )
            full = mongodb_status(
                owner="procurementops",
                storage_mode="mongodb",
                config=config,
                db=db,
                ensure_indexes=False,
                full=True,
            )

        self.assertEqual("fast", fast["status_mode"])
        self.assertEqual("selected", fast["count_scope"])
        self.assertNotIn("proc_vendors", fast["collections"])
        self.assertEqual("full", full["status_mode"])
        self.assertIn("proc_vendors", full["collections"])


if __name__ == "__main__":
    unittest.main()
