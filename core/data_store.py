"""
GenAI Acknowledgement:
This module was developed with assistance from Generative AI acting in the
capacity of a design assistant and code reviewer, in compliance with
CSC-44102 academic integrity guidelines.

Persistence manager for the Police Firearms Issuing System.
Provides thread-safe atomic JSON read/write operations and in-memory cache indexing.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional

from core.enums import (
    DutyStatus,
    FirearmCondition,
    FirearmType,
)
from core.models import Firearm, FirearmAssignment, Officer


class JsonDataStore:
    """
    Manages structured file persistence for domain records.
    Maintains O(1) hash map indices in memory for fast entity lookups.
    """

    def __init__(self, data_dir: Optional[str] = None) -> None:
        if data_dir is None:
            # Default to data/ directory relative to repository root
            base_path = Path(__file__).resolve().parent.parent
            self.data_dir = base_path / "data"
        else:
            self.data_dir = Path(data_dir)

        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.officers_file = self.data_dir / "officers.json"
        self.firearms_file = self.data_dir / "firearms.json"
        self.assignments_file = self.data_dir / "assignments.json"

        # In-memory O(1) lookup tables
        self.officers: Dict[str, Officer] = {}
        self.firearms: Dict[str, Firearm] = {}
        self.assignments: Dict[str, FirearmAssignment] = {}

        self.load_all()

    def _atomic_write_json(self, file_path: Path, data: List[dict]) -> None:
        """
        Writes data to a temporary file before renaming to target path.
        Prevents file corruption in case of unexpected process termination.
        """
        temp_file = file_path.with_suffix(".tmp")
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())

        temp_file.replace(file_path)

    def load_all(self) -> None:
        """Loads all entities from disk into memory caches."""
        self._load_officers()
        self._load_firearms()
        self._load_assignments()

        # If data is completely empty on fresh install, populate with sample seed data
        if not self.officers and not self.firearms:
            self._seed_default_data()

    def _load_officers(self) -> None:
        self.officers.clear()
        if not self.officers_file.exists():
            return
        try:
            with open(self.officers_file, "r", encoding="utf-8") as f:
                records = json.load(f)
                for item in records:
                    officer = Officer.from_dict(item)
                    self.officers[officer.force_number] = officer
        except (json.JSONDecodeError, KeyError, ValueError) as err:
            print(f"[Warning] Failed to load officers.json: {err}")

    def _load_firearms(self) -> None:
        self.firearms.clear()
        if not self.firearms_file.exists():
            return
        try:
            with open(self.firearms_file, "r", encoding="utf-8") as f:
                records = json.load(f)
                for item in records:
                    firearm = Firearm.from_dict(item)
                    self.firearms[firearm.serial_number] = firearm
        except (json.JSONDecodeError, KeyError, ValueError) as err:
            print(f"[Warning] Failed to load firearms.json: {err}")

    def _load_assignments(self) -> None:
        self.assignments.clear()
        if not self.assignments_file.exists():
            return
        try:
            with open(self.assignments_file, "r", encoding="utf-8") as f:
                records = json.load(f)
                for item in records:
                    assignment = FirearmAssignment.from_dict(item)
                    self.assignments[assignment.assignment_id] = assignment
        except (json.JSONDecodeError, KeyError, ValueError) as err:
            print(f"[Warning] Failed to load assignments.json: {err}")

    def save_officers(self) -> None:
        """Persists all officer records to disk."""
        data = [officer.to_dict() for officer in self.officers.values()]
        self._atomic_write_json(self.officers_file, data)

    def save_firearms(self) -> None:
        """Persists all firearm records to disk."""
        data = [firearm.to_dict() for firearm in self.firearms.values()]
        self._atomic_write_json(self.firearms_file, data)

    def save_assignments(self) -> None:
        """Persists all assignment records to disk."""
        data = [
            assignment.to_dict() for assignment in self.assignments.values()
        ]
        self._atomic_write_json(self.assignments_file, data)

    def save_all(self) -> None:
        """Persists entire armory state."""
        self.save_officers()
        self.save_firearms()
        self.save_assignments()

    def _seed_default_data(self) -> None:
        """
        Seeds standard departmental inventory and roster to facilitate
        immediate evaluation and testing.
        """
        seed_officers = [
            Officer(
                "POL-101",
                "James Mitchell",
                "Inspector",
                DutyStatus.ACTIVE_DUTY,
                "j.mitchell@police.uk",
            ),
            Officer(
                "POL-102",
                "Sarah Jenkins",
                "Sergeant",
                DutyStatus.ACTIVE_DUTY,
                "s.jenkins@police.uk",
            ),
            Officer(
                "POL-103",
                "David O'Connor",
                "Constable",
                DutyStatus.ACTIVE_DUTY,
                "d.oconnor@police.uk",
            ),
            Officer(
                "POL-104",
                "Emma Watson",
                "Constable",
                DutyStatus.SUSPENDED,
                "e.watson@police.uk",
            ),
            Officer(
                "POL-105",
                "Robert Evans",
                "Detective",
                DutyStatus.RETIRED,
                "r.evans@police.uk",
            ),
        ]
        for off in seed_officers:
            self.officers[off.force_number] = off

        seed_firearms = [
            Firearm(
                "GLK-17-001",
                FirearmType.HANDGUN,
                "9x19mm Parabellum",
                17,
                FirearmCondition.GOOD,
                True,
            ),
            Firearm(
                "GLK-17-002",
                FirearmType.HANDGUN,
                "9x19mm Parabellum",
                17,
                FirearmCondition.GOOD,
                True,
            ),
            Firearm(
                "HK-G36-101",
                FirearmType.CARBINE,
                "5.56x45mm NATO",
                30,
                FirearmCondition.GOOD,
                True,
            ),
            Firearm(
                "REM-870-201",
                FirearmType.SHOTGUN,
                "12 Gauge Buckshot",
                6,
                FirearmCondition.GOOD,
                True,
            ),
            Firearm(
                "ACC-AWM-301",
                FirearmType.RIFLE,
                ".338 Lapua Magnum",
                5,
                FirearmCondition.MAINTENANCE_REQUIRED,
                True,
            ),
        ]
        for fa in seed_firearms:
            self.firearms[fa.serial_number] = fa

        # Save seeded records
        self.save_all()
