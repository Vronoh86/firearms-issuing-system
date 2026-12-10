"""
GenAI Acknowledgement:
This module was developed with assistance from Generative AI acting in the
capacity of a design assistant and code reviewer, in compliance with
CSC-44102 academic integrity guidelines.

Core domain dataclasses for the Police Firearms Issuing System.
Encapsulates Officer, Firearm, and FirearmAssignment entities with validation.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any

from core.enums import (
    DutyStatus,
    FirearmType,
    FirearmCondition,
    AssignmentStatus,
)


@dataclass
class Officer:
    """
    Represents a police officer authorized to handle departmental armaments.
    """

    force_number: str
    name: str
    rank: str = "Constable"
    duty_status: DutyStatus = DutyStatus.ACTIVE_DUTY
    contact: str = ""

    def __post_init__(self) -> None:
        self.force_number = str(self.force_number).strip().upper()
        self.name = str(self.name).strip()
        self.rank = str(self.rank).strip()
        if isinstance(self.duty_status, str):
            self.duty_status = DutyStatus.from_string(self.duty_status)

        if not self.force_number:
            raise ValueError("Officer force number (badge) cannot be empty.")
        if not self.name:
            raise ValueError("Officer name cannot be empty.")

    def is_eligible_for_issue(self) -> bool:
        """
        Policy Rule: Only officers actively on duty with no pending suspensions
        or disciplinary dismissals are eligible to check out firearms.
        """
        return self.duty_status == DutyStatus.ACTIVE_DUTY

    def to_dict(self) -> Dict[str, Any]:
        """Serialize entity to JSON-compatible dictionary."""
        return {
            "force_number": self.force_number,
            "name": self.name,
            "rank": self.rank,
            "duty_status": self.duty_status.value,
            "contact": self.contact,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Officer":
        """Deserialize entity from JSON dictionary."""
        return cls(
            force_number=data["force_number"],
            name=data["name"],
            rank=data.get("rank", "Constable"),
            duty_status=DutyStatus.from_string(
                data.get("duty_status", DutyStatus.ACTIVE_DUTY.value)
            ),
            contact=data.get("contact", ""),
        )


@dataclass
class Firearm:
    """
    Represents an individual firearm stored in the departmental armory.
    """

    serial_number: str
    firearm_type: FirearmType
    ammo_type: str
    magazine_capacity: int
    condition: FirearmCondition = FirearmCondition.GOOD
    is_available: bool = True

    def __post_init__(self) -> None:
        self.serial_number = str(self.serial_number).strip().upper()
        self.ammo_type = str(self.ammo_type).strip()
        self.magazine_capacity = int(self.magazine_capacity)

        if isinstance(self.firearm_type, str):
            self.firearm_type = FirearmType.from_string(self.firearm_type)
        if isinstance(self.condition, str):
            self.condition = FirearmCondition.from_string(self.condition)

        if not self.serial_number:
            raise ValueError("Firearm serial number cannot be empty.")
        if self.magazine_capacity <= 0:
            raise ValueError("Magazine capacity must be a positive integer.")

    def is_issuable(self) -> bool:
        """
        A firearm may only be issued if it is currently flagged available
        and maintains an operational condition of GOOD.
        """
        return self.is_available and self.condition == FirearmCondition.GOOD

    def to_dict(self) -> Dict[str, Any]:
        """Serialize entity to JSON-compatible dictionary."""
        return {
            "serial_number": self.serial_number,
            "firearm_type": self.firearm_type.value,
            "ammo_type": self.ammo_type,
            "magazine_capacity": self.magazine_capacity,
            "condition": self.condition.value,
            "is_available": self.is_available,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Firearm":
        """Deserialize entity from JSON dictionary."""
        return cls(
            serial_number=data["serial_number"],
            firearm_type=FirearmType.from_string(data["firearm_type"]),
            ammo_type=data["ammo_type"],
            magazine_capacity=int(data["magazine_capacity"]),
            condition=FirearmCondition.from_string(
                data.get("condition", FirearmCondition.GOOD.value)
            ),
            is_available=bool(data.get("is_available", True)),
        )


@dataclass
class FirearmAssignment:
    """
    Represents an armory transaction where a weapon and ammunition are issued
    to an authorized officer, with full custodial check-in tracking.
    """

    assignment_id: str
    officer_force_number: str
    firearm_serial_number: str
    ammo_assigned: int
    assign_date: str = field(default_factory=lambda: datetime.now().isoformat())
    return_date: Optional[str] = None
    ammo_returned: Optional[int] = None
    return_condition: Optional[FirearmCondition] = None
    status: AssignmentStatus = AssignmentStatus.ASSIGNED
    notes: str = ""

    def __post_init__(self) -> None:
        self.assignment_id = str(self.assignment_id).strip().upper()
        self.officer_force_number = (
            str(self.officer_force_number).strip().upper()
        )
        self.firearm_serial_number = (
            str(self.firearm_serial_number).strip().upper()
        )
        self.ammo_assigned = int(self.ammo_assigned)

        if self.ammo_assigned < 0:
            raise ValueError("Assigned ammunition count cannot be negative.")

        if isinstance(self.status, str):
            self.status = AssignmentStatus.from_string(self.status)

        if self.return_condition is not None and isinstance(
            self.return_condition, str
        ):
            self.return_condition = FirearmCondition.from_string(
                self.return_condition
            )

        if self.ammo_returned is not None:
            self.ammo_returned = int(self.ammo_returned)
            if self.ammo_returned < 0:
                raise ValueError(
                    "Returned ammunition count cannot be negative."
                )
            if self.ammo_returned > self.ammo_assigned:
                raise ValueError(
                    f"Returned ammunition ({self.ammo_returned}) cannot exceed "
                    f"issued ammunition ({self.ammo_assigned})."
                )

    def calculate_ammo_used(self) -> int:
        """
        Calculates ammunition discharged during the deployment.
        Returns 0 if the weapon has not yet been checked back in.
        """
        if (
            self.ammo_returned is None
            or self.status != AssignmentStatus.RETURNED
        ):
            return 0
        return max(0, self.ammo_assigned - self.ammo_returned)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize entity to JSON-compatible dictionary."""
        return {
            "assignment_id": self.assignment_id,
            "officer_force_number": self.officer_force_number,
            "firearm_serial_number": self.firearm_serial_number,
            "ammo_assigned": self.ammo_assigned,
            "assign_date": self.assign_date,
            "return_date": self.return_date,
            "ammo_returned": self.ammo_returned,
            "return_condition": (
                self.return_condition.value if self.return_condition else None
            ),
            "status": self.status.value,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FirearmAssignment":
        """Deserialize entity from JSON dictionary."""
        return cls(
            assignment_id=data["assignment_id"],
            officer_force_number=data["officer_force_number"],
            firearm_serial_number=data["firearm_serial_number"],
            ammo_assigned=int(data["ammo_assigned"]),
            assign_date=data["assign_date"],
            return_date=data.get("return_date"),
            ammo_returned=(
                int(data["ammo_returned"])
                if data.get("ammo_returned") is not None
                else None
            ),
            return_condition=(
                FirearmCondition.from_string(data["return_condition"])
                if data.get("return_condition")
                else None
            ),
            status=AssignmentStatus.from_string(
                data.get("status", AssignmentStatus.ASSIGNED.value)
            ),
            notes=data.get("notes", ""),
        )
