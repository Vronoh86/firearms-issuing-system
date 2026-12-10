"""
GenAI Acknowledgement:
This module was developed with assistance from Generative AI acting in the
capacity of a design assistant and code reviewer, in compliance with
CSC-44102 academic integrity guidelines.

ArmoryService encapsulates all domain business logic, invariant enforcement,
and transactional safety for the Police Firearms Issuing System (LO2 & LO3).
"""

from datetime import datetime
from typing import List, Optional, Dict, Any

from core.enums import (
    DutyStatus,
    FirearmType,
    FirearmCondition,
    AssignmentStatus,
)
from core.models import Officer, Firearm, FirearmAssignment
from core.data_store import JsonDataStore
from core.algorithms import merge_sort, binary_search, linear_search_filter


class ArmoryError(Exception):
    """Base exception for armory domain errors."""

    pass


class OfficerNotFoundError(ArmoryError):
    pass


class OfficerIneligibleError(ArmoryError):
    pass


class FirearmNotFoundError(ArmoryError):
    pass


class FirearmUnavailableError(ArmoryError):
    pass


class AssignmentNotFoundError(ArmoryError):
    pass


class ArmoryValidationError(ArmoryError):
    pass


class ArmoryService:
    """
    Central service orchestrating all business logic and invariants of the armory.
    Both CLI and GUI interfaces interact with the system via this unified API.
    """

    def __init__(self, data_store: Optional[JsonDataStore] = None) -> None:
        self.store = data_store if data_store is not None else JsonDataStore()

    # -------------------------------------------------------------------------
    # Officer Management
    # -------------------------------------------------------------------------

    def register_officer(
        self,
        force_number: str,
        name: str,
        rank: str = "Constable",
        duty_status: DutyStatus = DutyStatus.ACTIVE_DUTY,
        contact: str = "",
    ) -> Officer:
        """
        Registers a new officer into the department database.
        Enforces unique force badge numbers.
        """
        fn = force_number.strip().upper()
        if fn in self.store.officers:
            raise ArmoryValidationError(
                f"Officer with Force Number '{fn}' is already registered."
            )

        officer = Officer(
            force_number=fn,
            name=name,
            rank=rank,
            duty_status=duty_status,
            contact=contact,
        )
        self.store.officers[fn] = officer
        self.store.save_officers()
        return officer

    def update_officer_status(
        self, force_number: str, new_status: DutyStatus
    ) -> Officer:
        """
        Updates an officer's duty status (e.g., ActiveDuty, Suspended, Retired).
        """
        officer = self.get_officer(force_number)
        officer.duty_status = new_status
        self.store.save_officers()
        return officer

    def get_officer(self, force_number: str) -> Officer:
        """Retrieves officer by primary key in O(1) time."""
        fn = force_number.strip().upper()
        if fn not in self.store.officers:
            raise OfficerNotFoundError(f"Officer '{fn}' does not exist.")
        return self.store.officers[fn]

    def list_all_officers(
        self, sort_by: str = "name", reverse: bool = False
    ) -> List[Officer]:
        """Returns all officers sorted using custom Merge Sort (O(n log n))."""
        officers_list = list(self.store.officers.values())
        return merge_sort(
            officers_list,
            key=lambda o: (
                getattr(o, sort_by).lower()
                if isinstance(getattr(o, sort_by), str)
                else getattr(o, sort_by)
            ),
            reverse=reverse,
        )

    # -------------------------------------------------------------------------
    # Firearm Inventory Management
    # -------------------------------------------------------------------------

    def register_firearm(
        self,
        serial_number: str,
        firearm_type: FirearmType,
        ammo_type: str,
        magazine_capacity: int,
        condition: FirearmCondition = FirearmCondition.GOOD,
    ) -> Firearm:
        """
        Adds a new firearm to armory inventory with serial number uniqueness.
        """
        sn = serial_number.strip().upper()
        if sn in self.store.firearms:
            raise ArmoryValidationError(
                f"Firearm with Serial Number '{sn}' already exists in inventory."
            )

        firearm = Firearm(
            serial_number=sn,
            firearm_type=firearm_type,
            ammo_type=ammo_type,
            magazine_capacity=magazine_capacity,
            condition=condition,
            is_available=True,
        )
        self.store.firearms[sn] = firearm
        self.store.save_firearms()
        return firearm

    def update_firearm_condition(
        self, serial_number: str, condition: FirearmCondition
    ) -> Firearm:
        """Updates maintenance condition of a firearm."""
        firearm = self.get_firearm(serial_number)
        firearm.condition = condition
        self.store.save_firearms()
        return firearm

    def get_firearm(self, serial_number: str) -> Firearm:
        """Retrieves firearm by serial number in O(1) time."""
        sn = serial_number.strip().upper()
        if sn not in self.store.firearms:
            raise FirearmNotFoundError(
                f"Firearm '{sn}' does not exist in inventory."
            )
        return self.store.firearms[sn]

    def list_all_firearms(
        self, sort_by: str = "serial_number", reverse: bool = False
    ) -> List[Firearm]:
        """Returns all firearms sorted using custom Merge Sort (O(n log n))."""
        firearms_list = list(self.store.firearms.values())
        return merge_sort(
            firearms_list,
            key=lambda f: (
                getattr(f, sort_by).lower()
                if isinstance(getattr(f, sort_by), str)
                else getattr(f, sort_by)
            ),
            reverse=reverse,
        )

    def binary_search_firearm_by_serial(
        self, target_serial: str
    ) -> Optional[Firearm]:
        """
        Searches for a firearm by serial number using custom Binary Search (O(log n)).
        Demonstrates LO1 explicit algorithm criteria.
        """
        target = target_serial.strip().upper()
        sorted_firearms = self.list_all_firearms(sort_by="serial_number")
        idx = binary_search(
            sorted_firearms, target=target, key=lambda f: f.serial_number
        )
        return sorted_firearms[idx] if idx != -1 else None

    # -------------------------------------------------------------------------
    # Issue & Return System (Invariants & Validation)
    # -------------------------------------------------------------------------

    def get_active_assignment_for_officer(
        self, force_number: str
    ) -> Optional[FirearmAssignment]:
        """Checks if an officer currently has an unreturned weapon."""
        fn = force_number.strip().upper()
        for asg in self.store.assignments.values():
            if (
                asg.officer_force_number == fn
                and asg.status == AssignmentStatus.ASSIGNED
            ):
                return asg
        return None

    def get_active_assignment_for_firearm(
        self, serial_number: str
    ) -> Optional[FirearmAssignment]:
        """Checks if a firearm currently has an active unreturned assignment."""
        sn = serial_number.strip().upper()
        for asg in self.store.assignments.values():
            if (
                asg.firearm_serial_number == sn
                and asg.status == AssignmentStatus.ASSIGNED
            ):
                return asg
        return None

    def issue_firearm(
        self,
        officer_force_number: str,
        firearm_serial_number: str,
        ammo_assigned: int,
        notes: str = "",
    ) -> FirearmAssignment:
        """
        Issues a firearm and ammunition to an officer.

        Strict Invariants Enforced:
        1. Officer must exist and be on ACTIVE_DUTY.
        2. Officer cannot have another weapon currently checked out.
        3. Firearm must exist, be marked available, and be in GOOD condition.
        4. Ammunition count must be positive.
        """
        # Validate Officer
        officer = self.get_officer(officer_force_number)
        if not officer.is_eligible_for_issue():
            raise OfficerIneligibleError(
                f"Officer {officer.force_number} ({officer.name}) is not eligible for firearm issue. "
                f"Current Status: '{officer.duty_status.display_name}'. Only Active Duty officers permitted."
            )

        # Invariant: Officer cannot have multiple active weapons
        active_officer_asg = self.get_active_assignment_for_officer(
            officer.force_number
        )
        if active_officer_asg:
            raise OfficerIneligibleError(
                f"Officer {officer.force_number} already has an active weapon issued "
                f"(Serial: {active_officer_asg.firearm_serial_number}). Return existing weapon first."
            )

        # Validate Firearm
        firearm = self.get_firearm(firearm_serial_number)
        if not firearm.is_available:
            raise FirearmUnavailableError(
                f"Firearm {firearm.serial_number} is already currently checked out."
            )
        if firearm.condition != FirearmCondition.GOOD:
            raise FirearmUnavailableError(
                f"Firearm {firearm.serial_number} is flagged as '{firearm.condition.display_name}' "
                f"and cannot be issued until inspected and certified by an armorer."
            )

        # Validate Ammunition
        ammo_count = int(ammo_assigned)
        if ammo_count <= 0:
            raise ArmoryValidationError(
                "Assigned ammunition must be at least 1 round."
            )

        # Create Assignment Transaction
        seq_num = len(self.store.assignments) + 1
        asg_id = f"ASG-{datetime.now().strftime('%Y%m')}-{seq_num:04d}"

        assignment = FirearmAssignment(
            assignment_id=asg_id,
            officer_force_number=officer.force_number,
            firearm_serial_number=firearm.serial_number,
            ammo_assigned=ammo_count,
            assign_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            status=AssignmentStatus.ASSIGNED,
            notes=notes.strip(),
        )

        # Update firearm state
        firearm.is_available = False

        # Persist atomic transaction
        self.store.assignments[asg_id] = assignment
        self.store.save_firearms()
        self.store.save_assignments()

        return assignment

    def return_firearm(
        self,
        identifier: str,
        ammo_returned: int,
        return_condition: FirearmCondition,
        notes: str = "",
    ) -> FirearmAssignment:
        """
        Processes return of an issued firearm back into the armory.

        Parameters:
            identifier: Either assignment_id or firearm_serial_number.
            ammo_returned: Rounds returned unfired.
            return_condition: GOOD or MAINTENANCE_REQUIRED.
            notes: Return or malfunction notes.
        """
        clean_id = identifier.strip().upper()

        # Locate assignment either by assignment_id or by firearm serial number
        assignment: Optional[FirearmAssignment] = None
        if clean_id in self.store.assignments:
            assignment = self.store.assignments[clean_id]
        else:
            assignment = self.get_active_assignment_for_firearm(clean_id)

        if not assignment:
            raise AssignmentNotFoundError(
                f"No active assignment found for identifier '{clean_id}'."
            )

        if assignment.status != AssignmentStatus.ASSIGNED:
            raise ArmoryValidationError(
                f"Assignment {assignment.assignment_id} is already marked as RETURNED on {assignment.return_date}."
            )

        # Validate ammunition counts
        returned_count = int(ammo_returned)
        if returned_count < 0:
            raise ArmoryValidationError(
                "Returned ammunition count cannot be negative."
            )
        if returned_count > assignment.ammo_assigned:
            raise ArmoryValidationError(
                f"Returned ammunition ({returned_count}) exceeds originally issued count ({assignment.ammo_assigned})."
            )

        # Update assignment record
        assignment.status = AssignmentStatus.RETURNED
        assignment.return_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        assignment.ammo_returned = returned_count
        assignment.return_condition = return_condition
        if notes:
            assignment.notes = (
                f"{assignment.notes} | Return Notes: {notes.strip()}".strip(
                    " | "
                )
            )

        # Update firearm inventory state
        firearm = self.get_firearm(assignment.firearm_serial_number)
        firearm.is_available = True
        firearm.condition = return_condition

        # Persist atomic changes
        self.store.save_firearms()
        self.store.save_assignments()

        return assignment

    # -------------------------------------------------------------------------
    # Search, History & Analytics
    # -------------------------------------------------------------------------

    def get_active_assignments(self) -> List[FirearmAssignment]:
        """Returns all currently issued unreturned firearms."""
        return linear_search_filter(
            list(self.store.assignments.values()),
            predicate=lambda a: a.status == AssignmentStatus.ASSIGNED,
        )

    def get_returned_assignments(self) -> List[FirearmAssignment]:
        """Returns all completed/returned assignment records."""
        return linear_search_filter(
            list(self.store.assignments.values()),
            predicate=lambda a: a.status == AssignmentStatus.RETURNED,
        )

    def get_assignment_history(
        self,
        officer_force_number: Optional[str] = None,
        firearm_serial_number: Optional[str] = None,
        sort_by: str = "assign_date",
        reverse: bool = True,
    ) -> List[FirearmAssignment]:
        """
        Retrieves full assignment logs with optional filters and Merge Sort ordering.
        """
        records = list(self.store.assignments.values())

        if officer_force_number:
            fn = officer_force_number.strip().upper()
            records = linear_search_filter(
                records, predicate=lambda a: a.officer_force_number == fn
            )

        if firearm_serial_number:
            sn = firearm_serial_number.strip().upper()
            records = linear_search_filter(
                records, predicate=lambda a: a.firearm_serial_number == sn
            )

        return merge_sort(
            records,
            key=lambda a: getattr(a, sort_by) or "",
            reverse=reverse,
        )

    def calculate_ammo_usage_by_officer(
        self, force_number: str
    ) -> Dict[str, Any]:
        """
        Computes total ammunition issued, returned, and discharged by an officer.
        """
        officer = self.get_officer(force_number)
        officer_assignments = self.get_assignment_history(
            officer_force_number=officer.force_number
        )

        total_issued = 0
        total_returned = 0
        total_expended = 0
        active_assigned_ammo = 0

        for asg in officer_assignments:
            total_issued += asg.ammo_assigned
            if (
                asg.status == AssignmentStatus.RETURNED
                and asg.ammo_returned is not None
            ):
                total_returned += asg.ammo_returned
                total_expended += asg.calculate_ammo_used()
            else:
                active_assigned_ammo += asg.ammo_assigned

        return {
            "force_number": officer.force_number,
            "officer_name": officer.name,
            "rank": officer.rank,
            "duty_status": officer.duty_status.display_name,
            "total_deployments": len(officer_assignments),
            "total_ammo_issued": total_issued,
            "total_ammo_returned": total_returned,
            "total_ammo_expended": total_expended,
            "active_ammo_in_field": active_assigned_ammo,
        }

    def get_armory_dashboard_summary(self) -> Dict[str, Any]:
        """
        Provides high-level KPI metrics for armory command oversight.
        """
        total_officers = len(self.store.officers)
        active_officers = sum(
            1
            for o in self.store.officers.values()
            if o.duty_status == DutyStatus.ACTIVE_DUTY
        )

        total_firearms = len(self.store.firearms)
        available_firearms = sum(
            1
            for f in self.store.firearms.values()
            if f.is_available and f.condition == FirearmCondition.GOOD
        )
        issued_firearms = sum(
            1 for f in self.store.firearms.values() if not f.is_available
        )
        maintenance_firearms = sum(
            1
            for f in self.store.firearms.values()
            if f.condition == FirearmCondition.MAINTENANCE_REQUIRED
        )

        total_assignments = len(self.store.assignments)
        active_assignments = len(self.get_active_assignments())

        total_ammo_fired = sum(
            a.calculate_ammo_used()
            for a in self.store.assignments.values()
            if a.status == AssignmentStatus.RETURNED
        )

        return {
            "total_officers": total_officers,
            "active_officers": active_officers,
            "total_firearms": total_firearms,
            "available_firearms": available_firearms,
            "issued_firearms": issued_firearms,
            "maintenance_firearms": maintenance_firearms,
            "total_assignments": total_assignments,
            "active_assignments": active_assignments,
            "total_ammo_expended": total_ammo_fired,
        }
