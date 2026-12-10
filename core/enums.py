"""
GenAI Acknowledgement:
This module was developed with assistance from Generative AI acting in the
capacity of a design assistant and code reviewer, in compliance with
CSC-44102 academic integrity guidelines.

Enumeration definitions for domain models in the Police Firearms Issuing System.
"""

from enum import Enum


class DutyStatus(str, Enum):
    """
    Represents the operational duty status of a police officer.
    Only officers with ACTIVE_DUTY status are permitted to check out weapons.
    """

    ACTIVE_DUTY = "ActiveDuty"
    SUSPENDED = "Suspended"
    RETIRED = "Retired"
    DISMISSED = "Dismissed"

    @property
    def display_name(self) -> str:
        """User-friendly representation of the status."""
        names = {
            "ActiveDuty": "Active Duty",
            "Suspended": "Suspended",
            "Retired": "Retired",
            "Dismissed": "Dismissed",
        }
        return names.get(self.value, self.value)

    @classmethod
    def from_string(cls, value: str) -> "DutyStatus":
        """Parse string case-insensitively into a DutyStatus enum member."""
        normalized = value.strip().replace(" ", "").lower()
        for member in cls:
            if (
                member.value.lower() == normalized
                or member.name.lower() == normalized
            ):
                return member
        raise ValueError(
            f"Invalid duty status: '{value}'. Allowed: {[m.value for m in cls]}"
        )


class FirearmType(str, Enum):
    """
    Categories of firearms stored and tracked within the police armory.
    """

    HANDGUN = "Handgun"
    RIFLE = "Rifle"
    SHOTGUN = "Shotgun"
    CARBINE = "Carbine"

    @property
    def display_name(self) -> str:
        return self.value

    @classmethod
    def from_string(cls, value: str) -> "FirearmType":
        normalized = value.strip().lower()
        for member in cls:
            if (
                member.value.lower() == normalized
                or member.name.lower() == normalized
            ):
                return member
        raise ValueError(
            f"Invalid firearm type: '{value}'. Allowed: {[m.value for m in cls]}"
        )


class FirearmCondition(str, Enum):
    """
    Operational maintenance status of a firearm.
    Weapons flagged with MAINTENANCE_REQUIRED are locked from being issued.
    """

    GOOD = "Good"
    MAINTENANCE_REQUIRED = "MaintenanceRequired"

    @property
    def display_name(self) -> str:
        names = {
            "Good": "Operational / Good",
            "MaintenanceRequired": "Maintenance Required",
        }
        return names.get(self.value, self.value)

    @classmethod
    def from_string(cls, value: str) -> "FirearmCondition":
        if value == "Operational / Good":
            return cls.GOOD
        normalized = value.strip().replace(" ", "").lower()
        for member in cls:
            if (
                member.value.lower() == normalized
                or member.name.lower() == normalized
            ):
                return member
        raise ValueError(
            f"Invalid condition: '{value}'. Allowed: {[m.value for m in cls]}"
        )


class AssignmentStatus(str, Enum):
    """
    Life-cycle state of a firearm assignment transaction.
    """

    ASSIGNED = "Assigned"
    RETURNED = "Returned"

    @property
    def display_name(self) -> str:
        return self.value

    @classmethod
    def from_string(cls, value: str) -> "AssignmentStatus":
        normalized = value.strip().lower()
        for member in cls:
            if (
                member.value.lower() == normalized
                or member.name.lower() == normalized
            ):
                return member
        raise ValueError(
            f"Invalid assignment status: '{value}'. Allowed: {[m.value for m in cls]}"
        )
