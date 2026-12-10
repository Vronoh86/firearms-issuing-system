"""
GenAI Acknowledgement:
This test module was developed with assistance from Generative AI acting in the
capacity of a design assistant and code reviewer, in compliance with
CSC-44102 academic integrity guidelines.

Automated unit tests for JSON data store, caching, and atomic writes.
"""

import shutil
import tempfile
import unittest
from pathlib import Path

from core.data_store import JsonDataStore
from core.enums import DutyStatus, FirearmType
from core.models import Firearm, Officer


class TestJsonDataStore(unittest.TestCase):
    def setUp(self) -> None:
        self.test_dir = tempfile.mkdtemp()
        self.store = JsonDataStore(data_dir=self.test_dir)

    def tearDown(self) -> None:
        shutil.rmtree(self.test_dir)

    def test_seed_data_creation_on_fresh_init(self) -> None:
        # Fresh store should populate sample officers and firearms
        self.assertGreater(len(self.store.officers), 0)
        self.assertGreater(len(self.store.firearms), 0)

        # Verify physical files exist on disk
        self.assertTrue((Path(self.test_dir) / "officers.json").exists())
        self.assertTrue((Path(self.test_dir) / "firearms.json").exists())

    def test_save_and_reload_persistence(self) -> None:
        # Register new officer and firearm directly
        new_officer = Officer(
            "POL-999", "Test Sergeant", "Sergeant", DutyStatus.ACTIVE_DUTY
        )
        self.store.officers[new_officer.force_number] = new_officer
        self.store.save_officers()

        new_firearm = Firearm("TEST-SN-999", FirearmType.RIFLE, "5.56mm", 30)
        self.store.firearms[new_firearm.serial_number] = new_firearm
        self.store.save_firearms()

        # Initialize a separate instance reading the same directory
        reloaded_store = JsonDataStore(data_dir=self.test_dir)
        self.assertIn("POL-999", reloaded_store.officers)
        self.assertEqual(
            reloaded_store.officers["POL-999"].name, "Test Sergeant"
        )
        self.assertIn("TEST-SN-999", reloaded_store.firearms)
        self.assertEqual(
            reloaded_store.firearms["TEST-SN-999"].magazine_capacity, 30
        )

    def test_atomic_file_safety(self) -> None:
        # Atomic write should never leave orphaned .tmp files under normal execution
        self.store.save_all()
        tmp_files = list(Path(self.test_dir).glob("*.tmp"))
        self.assertEqual(len(tmp_files), 0)


if __name__ == "__main__":
    unittest.main()
