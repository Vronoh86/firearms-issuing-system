"""
GenAI Acknowledgement:
This module was developed with assistance from Generative AI acting in the
capacity of a design assistant and code reviewer, in compliance with
CSC-44102 academic integrity guidelines.

Text-Based Command-Line Interface (CLI) for the Police Firearms Issuing System (PFIS).
Organized as a modular, functional event loop using Python standard library only.
"""

import sys
from typing import Optional, List

from core.service import (
    ArmoryService,
    ArmoryError,
    OfficerNotFoundError,
    FirearmNotFoundError,
)
from core.enums import (
    DutyStatus,
    FirearmType,
    FirearmCondition,
    AssignmentStatus,
)
from core.models import FirearmAssignment

# -----------------------------------------------------------------------------
# Input & Formatting Helpers (Robust User Input Handling)
# -----------------------------------------------------------------------------


def print_header(title: str) -> None:
    """Displays a formatted section header."""
    line = "=" * 68
    print(f"\n{line}")
    print(f"  {title.upper()}")
    print(f"{line}")


def print_sub_header(title: str) -> None:
    """Displays a sub-section banner."""
    print(f"\n--- {title} ---")


def prompt_string(prompt_text: str, allow_empty: bool = False) -> str:
    """Prompts for a string with whitespace trimming and mandatory input validation."""
    while True:
        try:
            val = input(f"{prompt_text}: ").strip()
            if not val and not allow_empty:
                print("  [!] Input cannot be blank. Please try again.")
                continue
            return val
        except (KeyboardInterrupt, EOFError):
            print("\n  [Operation Cancelled]")
            return ""


def prompt_int(
    prompt_text: str,
    min_val: Optional[int] = None,
    max_val: Optional[int] = None,
) -> Optional[int]:
    """Prompts for an integer within an optional [
    min_val, max_val] range."""
    while True:
        raw = prompt_string(prompt_text)
        if not raw:
            return None
        try:
            val = int(raw)
            if min_val is not None and val < min_val:
                print(f"  [!] Value must be at least {min_val}.")
                continue
            if max_val is not None and val > max_val:
                print(f"  [!] Value must not exceed {max_val}.")
                continue
            return val
        except ValueError:
            print("  [!] Invalid input. Please enter a valid whole number.")


def prompt_choice(prompt_text: str, valid_choices: List[str]) -> str:
    """Prompts user to select from a predefined list of string keys."""
    lookup = {c.lower(): c for c in valid_choices}
    while True:
        val = prompt_string(prompt_text).lower()
        if val in lookup:
            return lookup[val]
        print(
            f"  [!] Invalid choice. Available options: {', '.join(valid_choices)}"
        )


def pause() -> None:
    """Pauses terminal output for user review."""
    input("\nPress [ENTER] to return to menu...")


# -----------------------------------------------------------------------------
# CLI Sub-Menu: Officer Management
# -----------------------------------------------------------------------------


def menu_officers(service: ArmoryService) -> None:
    """Handles officer registration, roster view, and duty status changes."""
    while True:
        print_header("Officer Management Roster")
        print("  1. Register New Police Officer")
        print("  2. View Full Officer Roster (Sorted)")
        print("  3. Look Up Officer by Force Number")
        print("  4. Update Officer Duty Status (Active, Suspended, Retired)")
        print("  0. Back to Main Menu")

        choice = prompt_string("\nSelect Option")
        if choice == "1":
            action_register_officer(service)
        elif choice == "2":
            action_list_officers(service)
        elif choice == "3":
            action_lookup_officer(service)
        elif choice == "4":
            action_update_officer_status(service)
        elif choice == "0":
            break
        else:
            print("  [!] Unrecognized option. Please select 0-4.")


def action_register_officer(service: ArmoryService) -> None:
    print_sub_header("Register New Officer")
    fn = prompt_string("Enter Force Number (e.g., POL-106)")
    if not fn:
        return
    name = prompt_string("Enter Full Name")
    if not name:
        return
    rank = (
        prompt_string("Enter Rank (Constable, Sergeant, Inspector, etc.)")
        or "Constable"
    )

    print("\nSelect Duty Status:")
    print("  1. Active Duty (Eligible for firearm issue)")
    print("  2. Suspended (Ineligible)")
    print("  3. Retired (Ineligible)")
    print("  4. Dismissed (Ineligible)")
    status_choice = prompt_string("Select (1-4)", allow_empty=True) or "1"
    status_map = {
        "1": DutyStatus.ACTIVE_DUTY,
        "2": DutyStatus.SUSPENDED,
        "3": DutyStatus.RETIRED,
        "4": DutyStatus.DISMISSED,
    }
    status = status_map.get(status_choice, DutyStatus.ACTIVE_DUTY)
    contact = prompt_string("Enter Contact Email / Phone", allow_empty=True)

    try:
        officer = service.register_officer(fn, name, rank, status, contact)
        print(
            f"\n  [SUCCESS] Officer '{officer.name}' ({officer.force_number}) successfully registered."
        )
    except ArmoryError as err:
        print(f"\n  [ERROR] {err}")
    pause()


def action_list_officers(service: ArmoryService) -> None:
    print_sub_header("Police Officer Roster")
    sort_choice = prompt_string(
        "Sort by (1) Name, (2) Force Number, (3) Rank [Default: Name]",
        allow_empty=True,
    )
    sort_key = "name"
    if sort_choice == "2":
        sort_key = "force_number"
    elif sort_choice == "3":
        sort_key = "rank"

    officers = service.list_all_officers(sort_by=sort_key)
    if not officers:
        print("  No officers currently registered in database.")
    else:
        print(
            f"\n{'Badge':<12} | {'Name':<22} | {'Rank':<14} | {'Duty Status':<14} | {'Eligible'}"
        )
        print("-" * 74)
        for off in officers:
            eligible_str = (
                "YES" if off.is_eligible_for_issue() else "NO (Locked)"
            )
            print(
                f"{off.force_number:<12} | {off.name:<22} | {off.rank:<14} | {off.duty_status.display_name:<14} | {eligible_str}"
            )
    pause()


def action_lookup_officer(service: ArmoryService) -> None:
    print_sub_header("Officer Lookup")
    fn = prompt_string("Enter Force Number")
    if not fn:
        return
    try:
        off = service.get_officer(fn)
        print(f"\n  Force Number : {off.force_number}")
        print(f"  Name         : {off.name}")
        print(f"  Rank         : {off.rank}")
        print(f"  Duty Status  : {off.duty_status.display_name}")
        print(f"  Contact      : {off.contact or 'N/A'}")
        print(
            f"  Eligible     : {'YES' if off.is_eligible_for_issue() else 'NO (Suspended/Inactive)'}"
        )

        active_asg = service.get_active_assignment_for_officer(off.force_number)
        if active_asg:
            print(
                f"  Active Weapon: {active_asg.firearm_serial_number} (Issued: {active_asg.assign_date})"
            )
        else:
            print("  Active Weapon: None (Armory clear)")
    except OfficerNotFoundError as err:
        print(f"\n  [ERROR] {err}")
    pause()


def action_update_officer_status(service: ArmoryService) -> None:
    print_sub_header("Update Officer Status")
    fn = prompt_string("Enter Force Number")
    if not fn:
        return
    try:
        off = service.get_officer(fn)
        print(
            f"  Current Status for {off.name}: {off.duty_status.display_name}"
        )
        print("\nSelect New Duty Status:")
        print("  1. Active Duty")
        print("  2. Suspended")
        print("  3. Retired")
        print("  4. Dismissed")
        choice = prompt_string("Select (1-4)")
        status_map = {
            "1": DutyStatus.ACTIVE_DUTY,
            "2": DutyStatus.SUSPENDED,
            "3": DutyStatus.RETIRED,
            "4": DutyStatus.DISMISSED,
        }
        new_status = status_map.get(choice)
        if not new_status:
            print("  [!] Invalid choice.")
            pause()
            return

        service.update_officer_status(off.force_number, new_status)
        print(
            f"\n  [SUCCESS] Status for Officer {off.name} updated to '{new_status.display_name}'."
        )
    except OfficerNotFoundError as err:
        print(f"\n  [ERROR] {err}")
    pause()


# -----------------------------------------------------------------------------
# CLI Sub-Menu: Firearm Inventory Management
# -----------------------------------------------------------------------------


def menu_inventory(service: ArmoryService) -> None:
    """Handles weapon registration, stock browsing, condition tracking, and search."""
    while True:
        print_header("Firearm Inventory Management")
        print("  1. Register New Weapon into Armory")
        print("  2. View Entire Weapon Inventory (Merge Sort)")
        print("  3. Search Weapon by Serial Number (Binary Search O(log n))")
        print("  4. Update Weapon Maintenance Condition")
        print("  0. Back to Main Menu")

        choice = prompt_string("\nSelect Option")
        if choice == "1":
            action_register_firearm(service)
        elif choice == "2":
            action_list_firearms(service)
        elif choice == "3":
            action_search_firearm(service)
        elif choice == "4":
            action_update_firearm_condition(service)
        elif choice == "0":
            break
        else:
            print("  [!] Unrecognized option.")


def action_register_firearm(service: ArmoryService) -> None:
    print_sub_header("Add New Firearm to Armory")
    sn = prompt_string("Enter Unique Serial Number (e.g., GLK-17-005)")
    if not sn:
        return

    print("\nSelect Firearm Type:")
    print("  1. Handgun / Sidearm")
    print("  2. Rifle")
    print("  3. Shotgun")
    print("  4. Carbine")
    t_choice = prompt_string("Select (1-4)")
    type_map = {
        "1": FirearmType.HANDGUN,
        "2": FirearmType.RIFLE,
        "3": FirearmType.SHOTGUN,
        "4": FirearmType.CARBINE,
    }
    f_type = type_map.get(t_choice, FirearmType.HANDGUN)

    ammo_type = prompt_string(
        "Enter Ammunition Type (e.g., 9x19mm Parabellum, 5.56x45mm NATO)"
    )
    capacity = (
        prompt_int("Enter Standard Magazine Capacity", min_val=1, max_val=100)
        or 15
    )

    print("\nInitial Weapon Condition:")
    print("  1. Operational / Good")
    print("  2. Maintenance Required")
    c_choice = prompt_string("Select (1-2)", allow_empty=True) or "1"
    cond = (
        FirearmCondition.GOOD
        if c_choice == "1"
        else FirearmCondition.MAINTENANCE_REQUIRED
    )

    try:
        fa = service.register_firearm(sn, f_type, ammo_type, capacity, cond)
        print(
            f"\n  [SUCCESS] Weapon '{fa.serial_number}' ({fa.firearm_type.value}) added to armory."
        )
    except ArmoryError as err:
        print(f"\n  [ERROR] {err}")
    pause()


def action_list_firearms(service: ArmoryService) -> None:
    print_sub_header("Armory Firearm Inventory")
    print("Sort Options:")
    print("  1. Serial Number")
    print("  2. Firearm Type")
    print("  3. Magazine Capacity")
    sort_choice = (
        prompt_string("Select Sort Option [Default: 1]", allow_empty=True)
        or "1"
    )
    sort_key = "serial_number"
    if sort_choice == "2":
        sort_key = "firearm_type"
    elif sort_choice == "3":
        sort_key = "magazine_capacity"

    weapons = service.list_all_firearms(sort_by=sort_key)
    if not weapons:
        print("  No firearms in armory.")
    else:
        print(
            f"\n{'Serial Number':<14} | {'Type':<10} | {'Calibre':<20} | {'Cap':<4} | {'Condition':<16} | {'Available'}"
        )
        print("-" * 76)
        for w in weapons:
            avail_str = "YES (Armory)" if w.is_available else "NO (Checked Out)"
            print(
                f"{w.serial_number:<14} | {w.firearm_type.value:<10} | {w.ammo_type:<20} | {w.magazine_capacity:<4} | {w.condition.display_name:<16} | {avail_str}"
            )
    pause()


def action_search_firearm(service: ArmoryService) -> None:
    print_sub_header("Search Firearm via Binary Search (LO1 Demonstration)")
    target = prompt_string("Enter exact Serial Number to locate")
    if not target:
        return

    result = service.binary_search_firearm_by_serial(target)
    if result:
        print("\n  [FOUND via O(log n) Binary Search]")
        print(f"  Serial Number    : {result.serial_number}")
        print(f"  Firearm Type     : {result.firearm_type.value}")
        print(f"  Ammunition Type  : {result.ammo_type}")
        print(f"  Capacity         : {result.magazine_capacity} rounds")
        print(f"  Condition        : {result.condition.display_name}")
        print(
            f"  Armory Status    : {'Available for issue' if result.is_issuable() else 'NOT Available (Issued or Maintenance)'}"
        )
    else:
        print(
            f"\n  [NOT FOUND] No firearm with serial number '{target.upper()}' exists in armory registry."
        )
    pause()


def action_update_firearm_condition(service: ArmoryService) -> None:
    print_sub_header("Update Maintenance Condition")
    sn = prompt_string("Enter Firearm Serial Number")
    if not sn:
        return
    try:
        fa = service.get_firearm(sn)
        print(
            f"  Current Condition for {fa.serial_number}: {fa.condition.display_name}"
        )
        print("\nSelect Updated Condition:")
        print("  1. Operational / Good")
        print("  2. Maintenance Required")
        choice = prompt_string("Select (1-2)")
        new_cond = (
            FirearmCondition.GOOD
            if choice == "1"
            else FirearmCondition.MAINTENANCE_REQUIRED
        )

        service.update_firearm_condition(fa.serial_number, new_cond)
        print(
            f"\n  [SUCCESS] Firearm {fa.serial_number} condition updated to '{new_cond.display_name}'."
        )
    except FirearmNotFoundError as err:
        print(f"\n  [ERROR] {err}")
    pause()


# -----------------------------------------------------------------------------
# CLI Sub-Menu: Issue & Return Desk
# -----------------------------------------------------------------------------


def menu_issuing(service: ArmoryService) -> None:
    """Handles weapon check-out, return, and ballistic rounds tally."""
    while True:
        print_header("Armory Issue & Return Desk")
        print("  1. Check Out / Issue Weapon to Officer")
        print("  2. Check In / Return Weapon from Officer")
        print("  3. View Currently Issued Weapons (Active Field Assignments)")
        print("  0. Back to Main Menu")

        choice = prompt_string("\nSelect Option")
        if choice == "1":
            action_issue_weapon(service)
        elif choice == "2":
            action_return_weapon(service)
        elif choice == "3":
            action_view_active_assignments(service)
        elif choice == "0":
            break
        else:
            print("  [!] Unrecognized option.")


def action_issue_weapon(service: ArmoryService) -> None:
    print_sub_header("Issue Firearm to Authorized Officer")
    fn = prompt_string("Enter Officer Force Number (e.g., POL-101)")
    if not fn:
        return

    # Look up officer to give feedback
    try:
        off = service.get_officer(fn)
        if not off.is_eligible_for_issue():
            print(
                f"\n  [POLICY VIOLATION] Officer {off.name} is {off.duty_status.display_name}. "
                "Weapons cannot be issued to non-active officers."
            )
            pause()
            return
    except OfficerNotFoundError as err:
        print(f"\n  [ERROR] {err}")
        pause()
        return

    sn = prompt_string("Enter Firearm Serial Number (e.g., GLK-17-001)")
    if not sn:
        return

    # Check firearm status
    try:
        fa = service.get_firearm(sn)
        if not fa.is_issuable():
            print(
                f"\n  [UNAVAILABLE] Weapon {fa.serial_number} cannot be issued. "
                f"(Available={fa.is_available}, Condition={fa.condition.display_name})"
            )
            pause()
            return
        default_ammo = fa.magazine_capacity
    except FirearmNotFoundError as err:
        print(f"\n  [ERROR] {err}")
        pause()
        return

    ammo = (
        prompt_int(
            f"Enter Ammunition Rounds Issued [Default: {default_ammo}]",
            min_val=1,
            max_val=100,
        )
        or default_ammo
    )
    notes = prompt_string(
        "Operational Notes / Duty Shift Details", allow_empty=True
    )

    try:
        asg = service.issue_firearm(
            off.force_number, fa.serial_number, ammo, notes
        )
        print("\n  ========================================================")
        print("  [TRANSACTION APPROVED] WEAPON ISSUANCE RECORDED")
        print("  ========================================================")
        print(f"  Assignment ID : {asg.assignment_id}")
        print(f"  Officer       : {off.name} ({off.force_number})")
        print(f"  Firearm       : {fa.serial_number} ({fa.firearm_type.value})")
        print(f"  Ammo Assigned : {asg.ammo_assigned} rounds ({fa.ammo_type})")
        print(f"  Timestamp     : {asg.assign_date}")
    except ArmoryError as err:
        print(f"\n  [ISSUANCE REJECTED] {err}")
    pause()


def action_return_weapon(service: ArmoryService) -> None:
    print_sub_header("Check In / Return Firearm")
    ident = prompt_string("Enter Assignment ID or Firearm Serial Number")
    if not ident:
        return

    # Locate assignment preview
    active_asg: Optional[FirearmAssignment] = None
    if ident.upper() in service.store.assignments:
        active_asg = service.store.assignments[ident.upper()]
    else:
        active_asg = service.get_active_assignment_for_firearm(ident.upper())

    if not active_asg:
        print(
            f"\n  [ERROR] No active unreturned assignment found for '{ident.upper()}'."
        )
        pause()
        return

    if active_asg.status == AssignmentStatus.RETURNED:
        print(
            f"\n  [!] Assignment {active_asg.assignment_id} is already returned on {active_asg.return_date}."
        )
        pause()
        return

    print(f"\n  Found Active Assignment: {active_asg.assignment_id}")
    print(f"  Officer Force Number   : {active_asg.officer_force_number}")
    print(f"  Firearm Serial Number  : {active_asg.firearm_serial_number}")
    print(f"  Ammunition Issued      : {active_asg.ammo_assigned} rounds")

    ammo_ret = prompt_int(
        f"Enter Ammunition Rounds Returned Unfired (0 to {active_asg.ammo_assigned})",
        min_val=0,
        max_val=active_asg.ammo_assigned,
    )
    if ammo_ret is None:
        return

    print("\nReport Weapon Condition Upon Return:")
    print("  1. Operational / Good")
    print("  2. Maintenance Required (Damage / Malfunction / Clean Required)")
    cond_choice = prompt_string("Select (1-2)")
    ret_cond = (
        FirearmCondition.GOOD
        if cond_choice == "1"
        else FirearmCondition.MAINTENANCE_REQUIRED
    )

    notes = prompt_string(
        "Return Incident / Ballistic Report Notes", allow_empty=True
    )

    try:
        completed_asg = service.return_firearm(
            active_asg.assignment_id,
            ammo_returned=ammo_ret,
            return_condition=ret_cond,
            notes=notes,
        )
        spent = completed_asg.calculate_ammo_used()
        print("\n  ========================================================")
        print("  [SUCCESS] WEAPON RETURN LOGGED AND INVENTORY RESTOCKED")
        print("  ========================================================")
        print(f"  Assignment ID   : {completed_asg.assignment_id}")
        print(f"  Rounds Issued   : {completed_asg.ammo_assigned}")
        print(f"  Rounds Returned : {completed_asg.ammo_returned}")
        print(f"  Rounds Expended : {spent} round(s)")
        print(
            f"  Return Condition: {completed_asg.return_condition.display_name if completed_asg.return_condition else 'N/A'}"
        )
        print(f"  Return Time     : {completed_asg.return_date}")
    except ArmoryError as err:
        print(f"\n  [RETURN FAILED] {err}")
    pause()


def action_view_active_assignments(service: ArmoryService) -> None:
    print_sub_header("Currently Issued Firearms (Active Field Deployments)")
    active = service.get_active_assignments()
    if not active:
        print(
            "  All departmental firearms are safely accounted for in the armory."
        )
    else:
        print(
            f"\n{'Assignment ID':<18} | {'Officer':<10} | {'Firearm':<14} | {'Ammo':<5} | {'Issue Date'}"
        )
        print("-" * 72)
        for a in active:
            print(
                f"{a.assignment_id:<18} | {a.officer_force_number:<10} | {a.firearm_serial_number:<14} | {a.ammo_assigned:<5} | {a.assign_date}"
            )
    pause()


# -----------------------------------------------------------------------------
# CLI Sub-Menu: Audit Logs & Ballistic Ammo Analytics
# -----------------------------------------------------------------------------


def menu_reports(service: ArmoryService) -> None:
    """Handles historical auditing, officer ammo consumption, and executive dashboard."""
    while True:
        print_header("Armory Audit Logs & Ballistics Analytics")
        print("  1. Armory Executive Dashboard (High-level KPIs)")
        print("  2. Full Issuance & Return Audit History")
        print("  3. Filter History by Officer Force Number")
        print("  4. Filter History by Firearm Serial Number")
        print("  5. Officer Ballistic Ammunition Consumption Report")
        print("  0. Back to Main Menu")

        choice = prompt_string("\nSelect Option")
        if choice == "1":
            action_dashboard_kpis(service)
        elif choice == "2":
            action_full_history(service)
        elif choice == "3":
            action_history_by_officer(service)
        elif choice == "4":
            action_history_by_firearm(service)
        elif choice == "5":
            action_officer_ammo_report(service)
        elif choice == "0":
            break
        else:
            print("  [!] Unrecognized option.")


def action_dashboard_kpis(service: ArmoryService) -> None:
    print_sub_header("Executive Armory Dashboard")
    summary = service.get_armory_dashboard_summary()
    print(
        f"  Total Officers Registered   : {summary['total_officers']} (Active Duty: {summary['active_officers']})"
    )
    print(f"  Total Firearms in Fleet     : {summary['total_firearms']}")
    print(f"  - Available in Armory       : {summary['available_firearms']}")
    print(f"  - Currently Issued to Field : {summary['issued_firearms']}")
    print(f"  - In Maintenance / Damaged  : {summary['maintenance_firearms']}")
    print(
        f"  Total Deployment History    : {summary['total_assignments']} transactions"
    )
    print(
        f"  Total Live Ammo Discharged  : {summary['total_ammo_expended']} rounds expended"
    )
    pause()


def action_full_history(service: ArmoryService) -> None:
    print_sub_header("Complete Custodial Audit Log")
    history = service.get_assignment_history(
        sort_by="assign_date", reverse=True
    )
    _display_assignment_table(history)
    pause()


def action_history_by_officer(service: ArmoryService) -> None:
    print_sub_header("Audit History Filtered by Officer")
    fn = prompt_string("Enter Officer Force Number")
    if not fn:
        return
    history = service.get_assignment_history(officer_force_number=fn)
    _display_assignment_table(history)
    pause()


def action_history_by_firearm(service: ArmoryService) -> None:
    print_sub_header("Audit History Filtered by Firearm")
    sn = prompt_string("Enter Firearm Serial Number")
    if not sn:
        return
    history = service.get_assignment_history(firearm_serial_number=sn)
    _display_assignment_table(history)
    pause()


def _display_assignment_table(records: List[FirearmAssignment]) -> None:
    if not records:
        print("  No transactions found matching criteria.")
        return
    print(
        f"\n{'ID':<18} | {'Officer':<9} | {'Firearm':<12} | {'Issued':<6} | {'Ret.':<5} | {'Fired':<5} | {'Status'}"
    )
    print("-" * 76)
    for r in records:
        ret_str = str(r.ammo_returned) if r.ammo_returned is not None else "-"
        fired_str = (
            str(r.calculate_ammo_used())
            if r.status == AssignmentStatus.RETURNED
            else "-"
        )
        print(
            f"{r.assignment_id:<18} | {r.officer_force_number:<9} | {r.firearm_serial_number:<12} | {r.ammo_assigned:<6} | {ret_str:<5} | {fired_str:<5} | {r.status.value}"
        )


def action_officer_ammo_report(service: ArmoryService) -> None:
    print_sub_header("Officer Ammunition Usage Analysis")
    fn = prompt_string("Enter Officer Force Number")
    if not fn:
        return
    try:
        report = service.calculate_ammo_usage_by_officer(fn)
        print(
            f"\n  Officer Name         : {report['officer_name']} ({report['rank']})"
        )
        print(f"  Force Number         : {report['force_number']}")
        print(f"  Duty Status          : {report['duty_status']}")
        print(f"  Total Deployments    : {report['total_deployments']}")
        print(f"  Total Ammo Assigned  : {report['total_ammo_issued']} rounds")
        print(
            f"  Total Ammo Returned  : {report['total_ammo_returned']} rounds"
        )
        print(
            f"  Total Ammo Discharged: {report['total_ammo_expended']} rounds"
        )
        print(
            f"  Current Live in Field: {report['active_ammo_in_field']} rounds"
        )
    except OfficerNotFoundError as err:
        print(f"\n  [ERROR] {err}")
    pause()


# -----------------------------------------------------------------------------
# Main Application Loop
# -----------------------------------------------------------------------------


def run_cli() -> None:
    """Entry point for the text-based command-line interface."""
    service = ArmoryService()

    while True:
        print_header("Police Firearms Issuing System (PFIS) — Terminal Console")
        print("  1. Officer Management Roster")
        print("  2. Firearm Inventory Management")
        print("  3. Issue & Return Desk")
        print("  4. Armory Audit Logs & Ballistics Analytics")
        print("  0. Exit System")

        choice = prompt_string("\nSelect Main Option")
        if choice == "1":
            menu_officers(service)
        elif choice == "2":
            menu_inventory(service)
        elif choice == "3":
            menu_issuing(service)
        elif choice == "4":
            menu_reports(service)
        elif choice == "0":
            print("\n  Thank you for using PFIS. Exiting securely...\n")
            sys.exit(0)
        else:
            print("  [!] Unrecognized choice. Please select 0, 1, 2, 3, or 4.")


if __name__ == "__main__":
    run_cli()
