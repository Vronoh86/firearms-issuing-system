"""
GenAI Acknowledgement:
This test module was developed with assistance from Generative AI acting in the
capacity of a design assistant and code reviewer, in compliance with
CSC-44102 academic integrity guidelines.

Automated unit tests for core domain models and dataclass validations.
"""

import unittest

from core.enums import (
    AssignmentStatus,
    DutyStatus,
    FirearmCondition,
    FirearmType,
)
from core.models import Firearm, FirearmAssignment, Officer


class TestModels(unittest.TestCase):
    def test_officer_creation_and_validation(self) -> None:
        officer = Officer(
            force_number=" pol-101 ",
            name="  Jane Doe  ",
            rank="Sergeant",
            duty_status=DutyStatus.ACTIVE_DUTY,
        )
        self.assertEqual(officer.force_number, "POL-101")
        self.assertEqual(officer.name, "Jane Doe")
        self.assertTrue(officer.is_eligible_for_issue())

        # Test empty badge / name validation
        with self.assertRaises(ValueError):
            Officer(force_number="", name="Valid Name")
        with self.assertRaises(ValueError):
            Officer(force_number="POL-999", name="   ")

    def test_officer_ineligibility(self) -> None:
        suspended = Officer(
            "POL-102", "Suspended Guy", duty_status=DutyStatus.SUSPENDED
        )
        self.assertFalse(suspended.is_eligible_for_issue())

        retired = Officer(
            "POL-103", "Retired Vet", duty_status=DutyStatus.RETIRED
        )
        self.assertFalse(retired.is_eligible_for_issue())

        dismissed = Officer(
            "POL-104", "Dismissed Person", duty_status=DutyStatus.DISMISSED
        )
        self.assertFalse(dismissed.is_eligible_for_issue())

    def test_firearm_creation_and_issuable(self) -> None:
        fa = Firearm(
            serial_number=" glk-17-001 ",
            firearm_type=FirearmType.HANDGUN,
            ammo_type="9mm Parabellum",
            magazine_capacity=17,
            condition=FirearmCondition.GOOD,
            is_available=True,
        )
        self.assertEqual(fa.serial_number, "GLK-17-001")
        self.assertTrue(fa.is_issuable())

        # When condition is Maintenance Required
        fa.condition = FirearmCondition.MAINTENANCE_REQUIRED
        self.assertFalse(fa.is_issuable())

        # When already issued
        fa.condition = FirearmCondition.GOOD
        fa.is_available = False
        self.assertFalse(fa.is_issuable())

    def test_assignment_ammo_spent_calculation(self) -> None:
        asg = FirearmAssignment(
            assignment_id="ASG-001",
            officer_force_number="POL-101",
            firearm_serial_number="GLK-17-001",
            ammo_assigned=17,
        )
        self.assertEqual(asg.status, AssignmentStatus.ASSIGNED)
        self.assertEqual(asg.calculate_ammo_used(), 0)

        # Process return with 10 unfired rounds returned
        asg.ammo_returned = 10
        asg.status = AssignmentStatus.RETURNED
        self.assertEqual(asg.calculate_ammo_used(), 7)

    def test_assignment_validation_rules(self) -> None:
        with self.assertRaises(ValueError):
            # Negative ammo assigned
            FirearmAssignment(
                "ASG-002", "POL-101", "GLK-17-001", ammo_assigned=-5
            )

        with self.assertRaises(ValueError):
            # Returned ammo greater than assigned ammo
            FirearmAssignment(
                "ASG-003",
                "POL-101",
                "GLK-17-001",
                ammo_assigned=10,
                ammo_returned=15,
            )


if __name__ == "__main__":
    unittest.main()
