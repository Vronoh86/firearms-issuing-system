"""
GenAI Acknowledgement:
This test module was developed with assistance from Generative AI acting in the
capacity of a design assistant and code reviewer, in compliance with
CSC-44102 academic integrity guidelines.

Automated unit tests for ArmoryService and domain invariants.
"""

import shutil
import tempfile
import unittest

from core.algorithms import binary_search, merge_sort
from core.data_store import JsonDataStore
from core.enums import (
    AssignmentStatus,
    DutyStatus,
    FirearmCondition,
    FirearmType,
)
from core.service import (
    ArmoryService,
    FirearmUnavailableError,
    OfficerIneligibleError,
)


class TestArmoryService(unittest.TestCase):
    def setUp(self) -> None:
        self.test_dir = tempfile.mkdtemp()
        self.store = JsonDataStore(data_dir=self.test_dir)
        self.service = ArmoryService(data_store=self.store)

    def tearDown(self) -> None:
        shutil.rmtree(self.test_dir)

    def test_officer_registration_and_eligibility(self) -> None:
        active_off = self.service.register_officer(
            force_number="TST-001",
            name="John Miller",
            duty_status=DutyStatus.ACTIVE_DUTY,
        )
        self.assertTrue(active_off.is_eligible_for_issue())

        suspended_off = self.service.register_officer(
            force_number="TST-002",
            name="Alice Cooper",
            duty_status=DutyStatus.SUSPENDED,
        )
        self.assertFalse(suspended_off.is_eligible_for_issue())

    def test_firearm_issuance_invariants(self) -> None:
        # Register eligible officer and firearm
        self.service.register_officer(
            "TST-010", "Active Cop", duty_status=DutyStatus.ACTIVE_DUTY
        )
        self.service.register_firearm(
            "GLK-17-TEST", FirearmType.HANDGUN, "9mm", 17, FirearmCondition.GOOD
        )

        # Successful issue
        asg = self.service.issue_firearm(
            "TST-010", "GLK-17-TEST", ammo_assigned=17
        )
        self.assertEqual(asg.status, AssignmentStatus.ASSIGNED)
        self.assertFalse(self.service.get_firearm("GLK-17-TEST").is_available)

        # Invariant 1: Cannot double-issue the same firearm
        self.service.register_officer(
            "TST-011", "Second Cop", duty_status=DutyStatus.ACTIVE_DUTY
        )
        with self.assertRaises(FirearmUnavailableError):
            self.service.issue_firearm(
                "TST-011", "GLK-17-TEST", ammo_assigned=17
            )

        # Invariant 2: Officer cannot check out a second weapon
        self.service.register_firearm(
            "HK-G36-TEST",
            FirearmType.CARBINE,
            "5.56mm",
            30,
            FirearmCondition.GOOD,
        )
        with self.assertRaises(OfficerIneligibleError):
            self.service.issue_firearm(
                "TST-010", "HK-G36-TEST", ammo_assigned=30
            )

    def test_ineligible_officer_cannot_be_issued(self) -> None:
        self.service.register_officer(
            "TST-020", "Suspended Cop", duty_status=DutyStatus.SUSPENDED
        )
        self.service.register_firearm(
            "REM-TEST", FirearmType.SHOTGUN, "12ga", 6, FirearmCondition.GOOD
        )

        with self.assertRaises(OfficerIneligibleError):
            self.service.issue_firearm("TST-020", "REM-TEST", ammo_assigned=6)

    def test_maintenance_firearm_cannot_be_issued(self) -> None:
        self.service.register_officer(
            "TST-030", "Good Cop", duty_status=DutyStatus.ACTIVE_DUTY
        )
        self.service.register_firearm(
            "BROKEN-01",
            FirearmType.HANDGUN,
            "9mm",
            15,
            condition=FirearmCondition.MAINTENANCE_REQUIRED,
        )

        with self.assertRaises(FirearmUnavailableError):
            self.service.issue_firearm("TST-030", "BROKEN-01", ammo_assigned=15)

    def test_firearm_return_and_ammo_calculation(self) -> None:
        self.service.register_officer(
            "TST-040", "Patrol Officer", duty_status=DutyStatus.ACTIVE_DUTY
        )
        self.service.register_firearm(
            "GLK-99", FirearmType.HANDGUN, "9mm", 17, FirearmCondition.GOOD
        )

        asg = self.service.issue_firearm("TST-040", "GLK-99", ammo_assigned=17)

        # Return weapon with 12 rounds returned (5 rounds fired)
        returned_asg = self.service.return_firearm(
            asg.assignment_id,
            ammo_returned=12,
            return_condition=FirearmCondition.GOOD,
        )

        self.assertEqual(returned_asg.status, AssignmentStatus.RETURNED)
        self.assertEqual(returned_asg.calculate_ammo_used(), 5)
        self.assertTrue(self.service.get_firearm("GLK-99").is_available)

        # Verify officer ammo statistics breakdown
        stats = self.service.calculate_ammo_usage_by_officer("TST-040")
        self.assertEqual(stats["total_ammo_issued"], 17)
        self.assertEqual(stats["total_ammo_returned"], 12)
        self.assertEqual(stats["total_ammo_expended"], 5)

    def test_merge_sort_and_binary_search(self) -> None:
        nums = [89, 12, 45, 1, 99, 23, 7]
        sorted_nums = merge_sort(nums)
        self.assertEqual(sorted_nums, [1, 7, 12, 23, 45, 89, 99])

        # Binary search
        idx = binary_search(sorted_nums, target=45)
        self.assertEqual(idx, 4)

        missing_idx = binary_search(sorted_nums, target=100)
        self.assertEqual(missing_idx, -1)


if __name__ == "__main__":
    unittest.main()
