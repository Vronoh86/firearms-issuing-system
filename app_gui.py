"""
GenAI Acknowledgement:
This module was developed with assistance from Generative AI acting in the
capacity of a design assistant and code reviewer, in compliance with
CSC-44102 academic integrity guidelines.

Graphical User Interface (GUI) for the Police Firearms Issuing System (PFIS).

Implemented strictly with Python standard library Tkinter and TTK widgets.
Shares identical core domain logic with the CLI application via ArmoryService.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime

from core.service import (
    ArmoryService,
    ArmoryError,
    OfficerNotFoundError,
)
from core.enums import (
    DutyStatus,
    FirearmType,
    FirearmCondition,
    AssignmentStatus,
)


class ArmoryGUI(tk.Tk):
    """
    Main application window providing an integrated graphical workspace
    for police armory custody, inventory, and ballistic tracking.
    """

    def __init__(self) -> None:
        super().__init__()

        self.title("Police Firearms Issuing System (PFIS)")
        self.geometry("1100x750")
        self.minsize(950, 650)

        # Initialize shared domain service
        self.service = ArmoryService()

        # Configure theme styling
        self._setup_styles()

        # Build window layout
        self._create_header()
        self._create_notebook()
        self._create_statusbar()

        # Initial data loading
        self.refresh_all_views()

    # -------------------------------------------------------------------------
    # Styling & Visual Architecture
    # -------------------------------------------------------------------------

    def _setup_styles(self) -> None:
        self.style = ttk.Style(self)
        # Attempt to use modern native theme
        available_themes = self.style.theme_names()
        if "clam" in available_themes:
            self.style.theme_use("clam")

        self.style.configure(
            "Header.TLabel",
            font=("Helvetica", 16, "bold"),
            foreground="#1a252f",
        )
        self.style.configure(
            "SubHeader.TLabel", font=("Helvetica", 10), foreground="#7f8c8d"
        )
        self.style.configure(
            "CardTitle.TLabel",
            font=("Helvetica", 10, "bold"),
            foreground="#34495e",
        )
        self.style.configure(
            "CardValue.TLabel",
            font=("Helvetica", 20, "bold"),
            foreground="#2980b9",
        )
        self.style.configure("Treeview.Heading", font=("Helvetica", 10, "bold"))
        self.style.configure("Treeview", font=("Helvetica", 9), rowheight=24)

    def _create_header(self) -> None:
        header_frame = ttk.Frame(self, padding=(16, 12, 16, 8))
        header_frame.pack(fill=tk.X)

        title_lbl = ttk.Label(
            header_frame,
            text="POLICE FIREARMS ISSUING SYSTEM",
            style="Header.TLabel",
        )
        title_lbl.pack(side=tk.LEFT)

        subtitle_lbl = ttk.Label(
            header_frame,
            text="Armory Custody & Ballistics Accountability Manager",
            style="SubHeader.TLabel",
        )
        subtitle_lbl.pack(side=tk.LEFT, padx=12, pady=(4, 0))

        # Live clock label
        self.clock_lbl = ttk.Label(
            header_frame, font=("Helvetica", 10, "bold"), foreground="#2c3e50"
        )
        self.clock_lbl.pack(side=tk.RIGHT)
        self._update_clock()

    def _update_clock(self) -> None:
        now_str = datetime.now().strftime("%Y-%m-%d  %H:%M:%S")
        self.clock_lbl.config(text=f"System Time: {now_str}")
        self.after(1000, self._update_clock)

    def _create_statusbar(self) -> None:
        self.status_bar = ttk.Label(
            self,
            text="Ready — Connected to Armory JSON Store",
            relief=tk.SUNKEN,
            anchor=tk.W,
            padding=(8, 4),
            font=("Helvetica", 9),
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def set_status(self, text: str) -> None:
        self.status_bar.config(
            text=f"{datetime.now().strftime('%H:%M:%S')} — {text}"
        )

    # -------------------------------------------------------------------------
    # Notebook Tabs Architecture
    # -------------------------------------------------------------------------

    def _create_notebook(self) -> None:
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 8))

        # Tab 1: Dashboard
        self.tab_dashboard = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(self.tab_dashboard, text="  Dashboard Overview  ")
        self._build_dashboard_tab()

        # Tab 2: Officer Roster
        self.tab_officers = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(self.tab_officers, text="  Officer Roster  ")
        self._build_officers_tab()

        # Tab 3: Firearm Inventory
        self.tab_firearms = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(self.tab_firearms, text="  Firearm Inventory  ")
        self._build_firearms_tab()

        # Tab 4: Issue & Return Desk
        self.tab_desk = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(self.tab_desk, text="  Issue & Return Desk  ")
        self._build_desk_tab()

        # Tab 5: Custodial History & Ammo Analytics
        self.tab_history = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(
            self.tab_history, text="  Audit History & Ballistics  "
        )
        self._build_history_tab()

        # Tab 6: Algorithm Explorer (LO1 Demonstration)
        self.tab_algorithms = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(
            self.tab_algorithms, text="  Algorithm Explorer (LO1)  "
        )
        self._build_algorithms_tab()

    # -------------------------------------------------------------------------
    # Tab 1: Dashboard Tab
    # -------------------------------------------------------------------------

    def _build_dashboard_tab(self) -> None:
        # KPI Card Container
        cards_frame = ttk.LabelFrame(
            self.tab_dashboard,
            text=" Armory Key Performance Indicators (KPIs) ",
            padding=14,
        )
        cards_frame.pack(fill=tk.X, pady=(0, 14))

        self.kpi_labels = {}
        metrics = [
            ("active_officers", "Active Officers", "0"),
            ("total_firearms", "Total Firearms", "0"),
            ("available_firearms", "Available in Armory", "0"),
            ("issued_firearms", "Issued in Field", "0"),
            ("maintenance_firearms", "In Maintenance", "0"),
            ("total_ammo_expended", "Ammo Expended", "0 rds"),
        ]

        for i, (key, label, default) in enumerate(metrics):
            card = ttk.Frame(cards_frame, padding=10, relief=tk.GROOVE)
            card.grid(row=0, column=i, padx=6, pady=6, sticky="nsew")
            cards_frame.columnconfigure(i, weight=1)

            t_lbl = ttk.Label(card, text=label, style="CardTitle.TLabel")
            t_lbl.pack(anchor=tk.CENTER)

            v_lbl = ttk.Label(card, text=default, style="CardValue.TLabel")
            v_lbl.pack(anchor=tk.CENTER, pady=(6, 0))
            self.kpi_labels[key] = v_lbl

        # Quick Actions Frame
        actions_frame = ttk.LabelFrame(
            self.tab_dashboard, text=" Armory Quick Actions ", padding=14
        )
        actions_frame.pack(fill=tk.X, pady=(0, 14))

        ttk.Button(
            actions_frame,
            text="+ Check Out Weapon",
            command=lambda: self.notebook.select(self.tab_desk),
        ).pack(side=tk.LEFT, padx=6)
        ttk.Button(
            actions_frame,
            text="✓ Check In Weapon",
            command=lambda: self.notebook.select(self.tab_desk),
        ).pack(side=tk.LEFT, padx=6)
        ttk.Button(
            actions_frame,
            text="+ Register Officer",
            command=self._dialog_register_officer,
        ).pack(side=tk.LEFT, padx=6)
        ttk.Button(
            actions_frame,
            text="+ Add Weapon",
            command=self._dialog_register_firearm,
        ).pack(side=tk.LEFT, padx=6)
        ttk.Button(
            actions_frame,
            text="⟳ Refresh Armory State",
            command=self.refresh_all_views,
        ).pack(side=tk.RIGHT, padx=6)

        # Active Deployments Snapshot
        active_frame = ttk.LabelFrame(
            self.tab_dashboard,
            text=" Currently Issued Weapons (Live Field Snapshot) ",
            padding=10,
        )
        active_frame.pack(fill=tk.BOTH, expand=True)

        cols = ("id", "officer", "firearm", "ammo", "issued_at")
        self.dash_tree = ttk.Treeview(
            active_frame, columns=cols, show="headings", height=8
        )
        self.dash_tree.heading("id", text="Assignment ID")
        self.dash_tree.heading("officer", text="Officer Badge")
        self.dash_tree.heading("firearm", text="Firearm Serial")
        self.dash_tree.heading("ammo", text="Live Ammo")
        self.dash_tree.heading("issued_at", text="Issue Timestamp")

        self.dash_tree.column("id", width=160)
        self.dash_tree.column("officer", width=120)
        self.dash_tree.column("firearm", width=140)
        self.dash_tree.column("ammo", width=90)
        self.dash_tree.column("issued_at", width=180)

        dash_scroll = ttk.Scrollbar(
            active_frame, orient=tk.VERTICAL, command=self.dash_tree.yview
        )
        self.dash_tree.configure(yscrollcommand=dash_scroll.set)
        self.dash_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        dash_scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def _refresh_dashboard(self) -> None:
        summary = self.service.get_armory_dashboard_summary()
        self.kpi_labels["active_officers"].config(
            text=f"{summary['active_officers']} / {summary['total_officers']}"
        )
        self.kpi_labels["total_firearms"].config(
            text=str(summary["total_firearms"])
        )
        self.kpi_labels["available_firearms"].config(
            text=str(summary["available_firearms"])
        )
        self.kpi_labels["issued_firearms"].config(
            text=str(summary["issued_firearms"])
        )
        self.kpi_labels["maintenance_firearms"].config(
            text=str(summary["maintenance_firearms"])
        )
        self.kpi_labels["total_ammo_expended"].config(
            text=f"{summary['total_ammo_expended']} rds"
        )

        for item in self.dash_tree.get_children():
            self.dash_tree.delete(item)

        for asg in self.service.get_active_assignments():
            self.dash_tree.insert(
                "",
                tk.END,
                values=(
                    asg.assignment_id,
                    asg.officer_force_number,
                    asg.firearm_serial_number,
                    f"{asg.ammo_assigned} rounds",
                    asg.assign_date,
                ),
            )

    # -------------------------------------------------------------------------
    # Tab 2: Officers Roster Tab
    # -------------------------------------------------------------------------

    def _build_officers_tab(self) -> None:
        toolbar = ttk.Frame(self.tab_officers)
        toolbar.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(toolbar, text="Search Roster:").pack(
            side=tk.LEFT, padx=(0, 6)
        )
        self.officer_search_var = tk.StringVar()
        self.officer_search_var.trace_add("write", lambda *_: self._refresh_officers())
        ttk.Entry(toolbar, textvariable=self.officer_search_var, width=22).pack(
            side=tk.LEFT, padx=4
        )

        ttk.Button(
            toolbar,
            text="+ Register Officer",
            command=self._dialog_register_officer,
        ).pack(side=tk.RIGHT, padx=4)
        ttk.Button(
            toolbar,
            text="Update Duty Status",
            command=self._dialog_update_officer_status,
        ).pack(side=tk.RIGHT, padx=4)

        # Officers Table
        tree_frame = ttk.Frame(self.tab_officers)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        cols = (
            "badge",
            "name",
            "rank",
            "status",
            "eligible",
            "active_weapon",
            "contact",
        )
        self.officer_tree = ttk.Treeview(
            tree_frame, columns=cols, show="headings"
        )
        self.officer_tree.heading("badge", text="Force Badge")
        self.officer_tree.heading("name", text="Full Name")
        self.officer_tree.heading("rank", text="Rank")
        self.officer_tree.heading("status", text="Duty Status")
        self.officer_tree.heading("eligible", text="Eligibility")
        self.officer_tree.heading("active_weapon", text="Current Weapon")
        self.officer_tree.heading("contact", text="Contact Email")

        self.officer_tree.column("badge", width=110)
        self.officer_tree.column("name", width=180)
        self.officer_tree.column("rank", width=120)
        self.officer_tree.column("status", width=130)
        self.officer_tree.column("eligible", width=120)
        self.officer_tree.column("active_weapon", width=140)
        self.officer_tree.column("contact", width=180)

        sb = ttk.Scrollbar(
            tree_frame, orient=tk.VERTICAL, command=self.officer_tree.yview
        )
        self.officer_tree.configure(yscrollcommand=sb.set)
        self.officer_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

    def _refresh_officers(self) -> None:
        for item in self.officer_tree.get_children():
            self.officer_tree.delete(item)

        query = self.officer_search_var.get().strip().lower()
        officers = self.service.list_all_officers(sort_by="name")

        for off in officers:
            if (
                query
                and query not in off.name.lower()
                and query not in off.force_number.lower()
            ):
                continue

            active_asg = self.service.get_active_assignment_for_officer(
                off.force_number
            )
            wep_str = (
                active_asg.firearm_serial_number
                if active_asg
                else "None (Clear)"
            )
            eligible_str = (
                "Eligible"
                if off.is_eligible_for_issue()
                else "Locked (Non-Active)"
            )

            self.officer_tree.insert(
                "",
                tk.END,
                values=(
                    off.force_number,
                    off.name,
                    off.rank,
                    off.duty_status.display_name,
                    eligible_str,
                    wep_str,
                    off.contact or "N/A",
                ),
            )

    def _dialog_register_officer(self) -> None:
        win = tk.Toplevel(self)
        win.title("Register New Officer")
        win.geometry("400x340")
        win.transient(self)
        win.grab_set()

        frame = ttk.Frame(win, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Force Number / Badge:").grid(
            row=0, column=0, sticky=tk.W, pady=4
        )
        fn_entry = ttk.Entry(frame)
        fn_entry.grid(row=0, column=1, sticky=tk.EW, pady=4)

        ttk.Label(frame, text="Full Name:").grid(
            row=1, column=0, sticky=tk.W, pady=4
        )
        name_entry = ttk.Entry(frame)
        name_entry.grid(row=1, column=1, sticky=tk.EW, pady=4)

        ttk.Label(frame, text="Rank:").grid(
            row=2, column=0, sticky=tk.W, pady=4
        )
        rank_cb = ttk.Combobox(
            frame,
            values=[
                "Constable",
                "Sergeant",
                "Inspector",
                "Detective",
                "Superintendent",
            ],
        )
        rank_cb.set("Constable")
        rank_cb.grid(row=2, column=1, sticky=tk.EW, pady=4)

        ttk.Label(frame, text="Duty Status:").grid(
            row=3, column=0, sticky=tk.W, pady=4
        )
        status_cb = ttk.Combobox(
            frame, values=[s.display_name for s in DutyStatus]
        )
        status_cb.set(DutyStatus.ACTIVE_DUTY.display_name)
        status_cb.grid(row=3, column=1, sticky=tk.EW, pady=4)

        ttk.Label(frame, text="Contact Email / Phone:").grid(
            row=4, column=0, sticky=tk.W, pady=4
        )
        contact_entry = ttk.Entry(frame)
        contact_entry.grid(row=4, column=1, sticky=tk.EW, pady=4)

        frame.columnconfigure(1, weight=1)

        def save():
            fn = fn_entry.get().strip()
            name = name_entry.get().strip()
            rank = rank_cb.get().strip()
            contact = contact_entry.get().strip()
            status = DutyStatus.from_string(status_cb.get())

            if not fn or not name:
                messagebox.showerror(
                    "Error", "Badge number and name are required.", parent=win
                )
                return
            try:
                self.service.register_officer(fn, name, rank, status, contact)
                messagebox.showinfo(
                    "Success",
                    f"Officer {name} registered successfully.",
                    parent=win,
                )
                win.destroy()
                self.refresh_all_views()
            except ArmoryError as e:
                messagebox.showerror("Error", str(e), parent=win)

        ttk.Button(frame, text="Register Officer", command=save).grid(
            row=5, column=0, columnspan=2, pady=16
        )

    def _dialog_update_officer_status(self) -> None:
        selected = self.officer_tree.selection()
        if not selected:
            messagebox.showwarning(
                "Select Officer", "Please select an officer from the roster."
            )
            return

        values = self.officer_tree.item(selected[0], "values")
        badge = values[0]
        officer = self.service.get_officer(badge)

        win = tk.Toplevel(self)
        win.title(f"Update Duty Status — {officer.name}")
        win.geometry("360x200")
        win.transient(self)
        win.grab_set()

        frame = ttk.Frame(win, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            frame,
            text=f"Officer: {officer.name} ({officer.force_number})",
            font=("Helvetica", 10, "bold"),
        ).pack(anchor=tk.W, pady=(0, 10))
        ttk.Label(frame, text="Select Updated Status:").pack(anchor=tk.W)

        status_cb = ttk.Combobox(
            frame, values=[s.display_name for s in DutyStatus], state="readonly"
        )
        status_cb.set(officer.duty_status.display_name)
        status_cb.pack(fill=tk.X, pady=8)

        def update():
            new_status = DutyStatus.from_string(status_cb.get())
            self.service.update_officer_status(officer.force_number, new_status)
            messagebox.showinfo(
                "Updated",
                f"Status updated to '{new_status.display_name}'.",
                parent=win,
            )
            win.destroy()
            self.refresh_all_views()

        ttk.Button(frame, text="Confirm Status Change", command=update).pack(
            pady=12
        )

    # -------------------------------------------------------------------------
    # Tab 3: Firearm Inventory Tab
    # -------------------------------------------------------------------------

    def _build_firearms_tab(self) -> None:
        toolbar = ttk.Frame(self.tab_firearms)
        toolbar.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(toolbar, text="Filter Inventory:").pack(
            side=tk.LEFT, padx=(0, 6)
        )
        self.firearm_search_var = tk.StringVar()
        self.firearm_search_var.trace_add("write", lambda *_: self._refresh_firearms())
        ttk.Entry(toolbar, textvariable=self.firearm_search_var, width=20).pack(
            side=tk.LEFT, padx=4
        )

        ttk.Button(
            toolbar, text="+ Add Firearm", command=self._dialog_register_firearm
        ).pack(side=tk.RIGHT, padx=4)
        ttk.Button(
            toolbar,
            text="Toggle Maintenance",
            command=self._toggle_firearm_condition,
        ).pack(side=tk.RIGHT, padx=4)

        # Firearms Table
        tree_frame = ttk.Frame(self.tab_firearms)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        cols = (
            "serial",
            "type",
            "calibre",
            "capacity",
            "condition",
            "availability",
        )
        self.firearm_tree = ttk.Treeview(
            tree_frame, columns=cols, show="headings"
        )
        self.firearm_tree.heading("serial", text="Serial Number")
        self.firearm_tree.heading("type", text="Category")
        self.firearm_tree.heading("calibre", text="Calibre / Ammo")
        self.firearm_tree.heading("capacity", text="Capacity")
        self.firearm_tree.heading("condition", text="Condition")
        self.firearm_tree.heading("availability", text="Armory Status")

        self.firearm_tree.column("serial", width=140)
        self.firearm_tree.column("type", width=120)
        self.firearm_tree.column("calibre", width=180)
        self.firearm_tree.column("capacity", width=90)
        self.firearm_tree.column("condition", width=160)
        self.firearm_tree.column("availability", width=160)

        sb = ttk.Scrollbar(
            tree_frame, orient=tk.VERTICAL, command=self.firearm_tree.yview
        )
        self.firearm_tree.configure(yscrollcommand=sb.set)
        self.firearm_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

    def _refresh_firearms(self) -> None:
        for item in self.firearm_tree.get_children():
            self.firearm_tree.delete(item)

        query = self.firearm_search_var.get().strip().lower()
        weapons = self.service.list_all_firearms(sort_by="serial_number")

        for w in weapons:
            if (
                query
                and query not in w.serial_number.lower()
                and query not in w.firearm_type.value.lower()
            ):
                continue

            avail_str = "Available" if w.is_available else "Issued (Field)"
            if not w.is_available:
                asg = self.service.get_active_assignment_for_firearm(
                    w.serial_number
                )
                if asg:
                    avail_str = f"Issued to {asg.officer_force_number}"

            self.firearm_tree.insert(
                "",
                tk.END,
                values=(
                    w.serial_number,
                    w.firearm_type.value,
                    w.ammo_type,
                    f"{w.magazine_capacity} rds",
                    w.condition.display_name,
                    avail_str,
                ),
            )

    def _dialog_register_firearm(self) -> None:
        win = tk.Toplevel(self)
        win.title("Add New Firearm")
        win.geometry("400x320")
        win.transient(self)
        win.grab_set()

        frame = ttk.Frame(win, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Serial Number:").grid(
            row=0, column=0, sticky=tk.W, pady=4
        )
        sn_entry = ttk.Entry(frame)
        sn_entry.grid(row=0, column=1, sticky=tk.EW, pady=4)

        ttk.Label(frame, text="Firearm Type:").grid(
            row=1, column=0, sticky=tk.W, pady=4
        )
        type_cb = ttk.Combobox(
            frame, values=[t.value for t in FirearmType], state="readonly"
        )
        type_cb.set(FirearmType.HANDGUN.value)
        type_cb.grid(row=1, column=1, sticky=tk.EW, pady=4)

        ttk.Label(frame, text="Ammunition Type:").grid(
            row=2, column=0, sticky=tk.W, pady=4
        )
        ammo_entry = ttk.Entry(frame)
        ammo_entry.insert(0, "9x19mm Parabellum")
        ammo_entry.grid(row=2, column=1, sticky=tk.EW, pady=4)

        ttk.Label(frame, text="Magazine Capacity:").grid(
            row=3, column=0, sticky=tk.W, pady=4
        )
        cap_entry = ttk.Entry(frame)
        cap_entry.insert(0, "17")
        cap_entry.grid(row=3, column=1, sticky=tk.EW, pady=4)

        ttk.Label(frame, text="Initial Condition:").grid(
            row=4, column=0, sticky=tk.W, pady=4
        )
        cond_cb = ttk.Combobox(
            frame,
            values=[c.display_name for c in FirearmCondition],
            state="readonly",
        )
        cond_cb.set(FirearmCondition.GOOD.display_name)
        cond_cb.grid(row=4, column=1, sticky=tk.EW, pady=4)

        frame.columnconfigure(1, weight=1)

        def save():
            sn = sn_entry.get().strip()
            f_type = FirearmType.from_string(type_cb.get())
            ammo = ammo_entry.get().strip()
            cond = FirearmCondition.from_string(cond_cb.get())
            try:
                cap = int(cap_entry.get().strip())
                self.service.register_firearm(sn, f_type, ammo, cap, cond)
                messagebox.showinfo(
                    "Success", f"Firearm {sn} added to inventory.", parent=win
                )
                win.destroy()
                self.refresh_all_views()
            except ValueError:
                messagebox.showerror(
                    "Error", "Magazine capacity must be an integer.", parent=win
                )
            except ArmoryError as e:
                messagebox.showerror("Error", str(e), parent=win)

        ttk.Button(frame, text="Add Firearm", command=save).grid(
            row=5, column=0, columnspan=2, pady=16
        )

    def _toggle_firearm_condition(self) -> None:
        selected = self.firearm_tree.selection()
        if not selected:
            messagebox.showwarning(
                "Select Firearm", "Please select a firearm from the inventory."
            )
            return

        values = self.firearm_tree.item(selected[0], "values")
        serial = values[0]
        weapon = self.service.get_firearm(serial)

        new_cond = (
            FirearmCondition.MAINTENANCE_REQUIRED
            if weapon.condition == FirearmCondition.GOOD
            else FirearmCondition.GOOD
        )
        self.service.update_firearm_condition(weapon.serial_number, new_cond)
        self.set_status(
            f"Updated {weapon.serial_number} condition to {new_cond.display_name}"
        )
        self.refresh_all_views()

    # -------------------------------------------------------------------------
    # Tab 4: Issue & Return Desk Tab
    # -------------------------------------------------------------------------

    def _build_desk_tab(self) -> None:
        container = ttk.Frame(self.tab_desk)
        container.pack(fill=tk.BOTH, expand=True)

        # Left Column: Check Out / Issue Form
        issue_box = ttk.LabelFrame(
            container, text=" Issue Firearm (Armory Check-Out) ", padding=14
        )
        issue_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        ttk.Label(issue_box, text="Select Eligible Officer:").pack(
            anchor=tk.W, pady=2
        )
        self.issue_officer_cb = ttk.Combobox(issue_box, state="readonly")
        self.issue_officer_cb.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(issue_box, text="Select Available Firearm:").pack(
            anchor=tk.W, pady=2
        )
        self.issue_firearm_cb = ttk.Combobox(issue_box, state="readonly")
        self.issue_firearm_cb.pack(fill=tk.X, pady=(0, 10))
        self.issue_firearm_cb.bind(
            "<<ComboboxSelected>>", self._on_issue_firearm_selected
        )

        ttk.Label(issue_box, text="Ammunition Rounds Issued:").pack(
            anchor=tk.W, pady=2
        )
        self.issue_ammo_entry = ttk.Entry(issue_box)
        self.issue_ammo_entry.insert(0, "17")
        self.issue_ammo_entry.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(issue_box, text="Duty Assignment Notes:").pack(
            anchor=tk.W, pady=2
        )
        self.issue_notes_entry = ttk.Entry(issue_box)
        self.issue_notes_entry.pack(fill=tk.X, pady=(0, 14))

        ttk.Button(
            issue_box,
            text="Execute Check-Out",
            command=self._action_issue_weapon,
        ).pack(fill=tk.X, pady=4)

        # Right Column: Check In / Return Form
        return_box = ttk.LabelFrame(
            container, text=" Return Firearm (Armory Check-In) ", padding=14
        )
        return_box.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0))

        ttk.Label(return_box, text="Select Active Field Assignment:").pack(
            anchor=tk.W, pady=2
        )
        self.return_asg_cb = ttk.Combobox(return_box, state="readonly")
        self.return_asg_cb.pack(fill=tk.X, pady=(0, 10))
        self.return_asg_cb.bind(
            "<<ComboboxSelected>>", self._on_return_asg_selected
        )

        ttk.Label(return_box, text="Ammunition Rounds Returned Unfired:").pack(
            anchor=tk.W, pady=2
        )
        self.return_ammo_entry = ttk.Entry(return_box)
        self.return_ammo_entry.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(return_box, text="Inspected Firearm Condition:").pack(
            anchor=tk.W, pady=2
        )
        self.return_cond_cb = ttk.Combobox(
            return_box,
            values=[c.display_name for c in FirearmCondition],
            state="readonly",
        )
        self.return_cond_cb.set(FirearmCondition.GOOD.display_name)
        self.return_cond_cb.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(return_box, text="Return / Incident Notes:").pack(
            anchor=tk.W, pady=2
        )
        self.return_notes_entry = ttk.Entry(return_box)
        self.return_notes_entry.pack(fill=tk.X, pady=(0, 14))

        ttk.Button(
            return_box,
            text="Execute Check-In",
            command=self._action_return_weapon,
        ).pack(fill=tk.X, pady=4)

    def _refresh_desk_dropdowns(self) -> None:
        # Populate officers eligible for issue (Active duty and not holding weapon)
        eligible_officers = []
        for off in self.service.list_all_officers(sort_by="name"):
            if (
                off.is_eligible_for_issue()
                and not self.service.get_active_assignment_for_officer(
                    off.force_number
                )
            ):
                eligible_officers.append(
                    f"{off.force_number} - {off.name} ({off.rank})"
                )
        self.issue_officer_cb["values"] = eligible_officers
        if eligible_officers:
            self.issue_officer_cb.set(eligible_officers[0])
        else:
            self.issue_officer_cb.set("")

        # Populate available firearms
        available_weapons = []
        for fa in self.service.list_all_firearms(sort_by="serial_number"):
            if fa.is_issuable():
                available_weapons.append(
                    f"{fa.serial_number} - {fa.firearm_type.value} ({fa.ammo_type})"
                )
        self.issue_firearm_cb["values"] = available_weapons
        if available_weapons:
            self.issue_firearm_cb.set(available_weapons[0])
            self._on_issue_firearm_selected()
        else:
            self.issue_firearm_cb.set("")

        # Populate active assignments for return
        active_asgs = []
        for asg in self.service.get_active_assignments():
            active_asgs.append(
                f"{asg.assignment_id} | {asg.officer_force_number} | {asg.firearm_serial_number}"
            )
        self.return_asg_cb["values"] = active_asgs
        if active_asgs:
            self.return_asg_cb.set(active_asgs[0])
            self._on_return_asg_selected()
        else:
            self.return_asg_cb.set("")
            self.return_ammo_entry.delete(0, tk.END)

    def _on_issue_firearm_selected(self, *_) -> None:
        val = self.issue_firearm_cb.get()
        if val:
            sn = val.split(" - ")[0].strip()
            fa = self.service.get_firearm(sn)
            self.issue_ammo_entry.delete(0, tk.END)
            self.issue_ammo_entry.insert(0, str(fa.magazine_capacity))

    def _on_return_asg_selected(self, *_) -> None:
        val = self.return_asg_cb.get()
        if val:
            asg_id = val.split(" | ")[0].strip()
            asg = self.service.store.assignments.get(asg_id)
            if asg:
                self.return_ammo_entry.delete(0, tk.END)
                self.return_ammo_entry.insert(0, str(asg.ammo_assigned))

    def _action_issue_weapon(self) -> None:
        off_val = self.issue_officer_cb.get()
        fa_val = self.issue_firearm_cb.get()

        if not off_val or not fa_val:
            messagebox.showwarning(
                "Incomplete Form",
                "Please select both an officer and a firearm.",
            )
            return

        fn = off_val.split(" - ")[0].strip()
        sn = fa_val.split(" - ")[0].strip()
        notes = self.issue_notes_entry.get().strip()

        try:
            ammo = int(self.issue_ammo_entry.get().strip())
            asg = self.service.issue_firearm(fn, sn, ammo, notes)
            messagebox.showinfo(
                "Firearm Checked Out",
                f"Successfully issued {asg.firearm_serial_number} to {asg.officer_force_number}.\n"
                f"Ammunition Assigned: {asg.ammo_assigned} rounds\n"
                f"Assignment ID: {asg.assignment_id}",
            )
            self.issue_notes_entry.delete(0, tk.END)
            self.refresh_all_views()
        except ValueError:
            messagebox.showerror(
                "Error", "Ammunition count must be a valid whole number."
            )
        except ArmoryError as err:
            messagebox.showerror("Issuance Error", str(err))

    def _action_return_weapon(self) -> None:
        asg_val = self.return_asg_cb.get()
        if not asg_val:
            messagebox.showwarning(
                "Select Assignment",
                "Please select an active assignment to process return.",
            )
            return

        asg_id = asg_val.split(" | ")[0].strip()
        ret_cond = FirearmCondition.from_string(self.return_cond_cb.get())
        notes = self.return_notes_entry.get().strip()

        try:
            ammo_ret = int(self.return_ammo_entry.get().strip())
            completed = self.service.return_firearm(
                asg_id, ammo_ret, ret_cond, notes
            )
            expended = completed.calculate_ammo_used()
            messagebox.showinfo(
                "Weapon Returned",
                f"Firearm {completed.firearm_serial_number} successfully returned to armory.\n"
                f"Rounds Issued: {completed.ammo_assigned}\n"
                f"Rounds Returned: {completed.ammo_returned}\n"
                f"Ballistic Rounds Expended: {expended} rds\n"
                f"Condition: {completed.return_condition.display_name if completed.return_condition else 'Good'}",
            )
            self.return_notes_entry.delete(0, tk.END)
            self.refresh_all_views()
        except ValueError:
            messagebox.showerror(
                "Error", "Returned ammunition count must be an integer."
            )
        except ArmoryError as err:
            messagebox.showerror("Return Error", str(err))

    # -------------------------------------------------------------------------
    # Tab 5: Custodial History & Ballistics Analytics Tab
    # -------------------------------------------------------------------------

    def _build_history_tab(self) -> None:
        toolbar = ttk.Frame(self.tab_history)
        toolbar.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(toolbar, text="Filter by Badge:").pack(
            side=tk.LEFT, padx=(0, 4)
        )
        self.hist_officer_entry = ttk.Entry(toolbar, width=12)
        self.hist_officer_entry.pack(side=tk.LEFT, padx=4)

        ttk.Label(toolbar, text="Filter by Serial:").pack(
            side=tk.LEFT, padx=(10, 4)
        )
        self.hist_firearm_entry = ttk.Entry(toolbar, width=14)
        self.hist_firearm_entry.pack(side=tk.LEFT, padx=4)

        ttk.Button(
            toolbar, text="Filter History", command=self._refresh_history
        ).pack(side=tk.LEFT, padx=6)
        ttk.Button(
            toolbar, text="Reset Filters", command=self._reset_history_filters
        ).pack(side=tk.LEFT, padx=4)
        ttk.Button(
            toolbar,
            text="Officer Ammo Report",
            command=self._dialog_officer_ammo_report,
        ).pack(side=tk.RIGHT, padx=4)

        # History Treeview
        tree_frame = ttk.Frame(self.tab_history)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        cols = (
            "id",
            "officer",
            "firearm",
            "issued_ammo",
            "returned_ammo",
            "spent_ammo",
            "status",
            "issue_time",
            "return_time",
        )
        self.history_tree = ttk.Treeview(
            tree_frame, columns=cols, show="headings"
        )
        self.history_tree.heading("id", text="Assignment ID")
        self.history_tree.heading("officer", text="Officer")
        self.history_tree.heading("firearm", text="Firearm")
        self.history_tree.heading("issued_ammo", text="Issued")
        self.history_tree.heading("returned_ammo", text="Returned")
        self.history_tree.heading("spent_ammo", text="Expended")
        self.history_tree.heading("status", text="Status")
        self.history_tree.heading("issue_time", text="Issued Date")
        self.history_tree.heading("return_time", text="Returned Date")

        self.history_tree.column("id", width=140)
        self.history_tree.column("officer", width=90)
        self.history_tree.column("firearm", width=110)
        self.history_tree.column("issued_ammo", width=70)
        self.history_tree.column("returned_ammo", width=70)
        self.history_tree.column("spent_ammo", width=70)
        self.history_tree.column("status", width=90)
        self.history_tree.column("issue_time", width=140)
        self.history_tree.column("return_time", width=140)

        sb = ttk.Scrollbar(
            tree_frame, orient=tk.VERTICAL, command=self.history_tree.yview
        )
        self.history_tree.configure(yscrollcommand=sb.set)
        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

    def _refresh_history(self) -> None:
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        fn = self.hist_officer_entry.get().strip() or None
        sn = self.hist_firearm_entry.get().strip() or None

        records = self.service.get_assignment_history(
            officer_force_number=fn, firearm_serial_number=sn
        )
        for r in records:
            ret_str = (
                str(r.ammo_returned) if r.ammo_returned is not None else "-"
            )
            spent_str = (
                str(r.calculate_ammo_used())
                if r.status == AssignmentStatus.RETURNED
                else "-"
            )
            ret_date = r.return_date if r.return_date else "In Field"

            self.history_tree.insert(
                "",
                tk.END,
                values=(
                    r.assignment_id,
                    r.officer_force_number,
                    r.firearm_serial_number,
                    r.ammo_assigned,
                    ret_str,
                    spent_str,
                    r.status.value,
                    r.assign_date,
                    ret_date,
                ),
            )

    def _reset_history_filters(self) -> None:
        self.hist_officer_entry.delete(0, tk.END)
        self.hist_firearm_entry.delete(0, tk.END)
        self._refresh_history()

    def _dialog_officer_ammo_report(self) -> None:
        fn = simpledialog.askstring(
            "Officer Ammo Report",
            "Enter Officer Badge (Force Number):",
            parent=self,
        )
        if not fn:
            return
        try:
            report = self.service.calculate_ammo_usage_by_officer(fn)
            msg = (
                f"BALLISTICS AUDIT REPORT\n"
                f"====================================\n"
                f"Officer Name        : {report['officer_name']}\n"
                f"Force Number        : {report['force_number']}\n"
                f"Rank                : {report['rank']}\n"
                f"Duty Status         : {report['duty_status']}\n"
                f"Deployments Logged  : {report['total_deployments']}\n"
                f"Total Ammo Issued   : {report['total_ammo_issued']} rounds\n"
                f"Total Ammo Returned : {report['total_ammo_returned']} rounds\n"
                f"Live Rounds Expended: {report['total_ammo_expended']} rounds\n"
                f"Active in Field     : {report['active_ammo_in_field']} rounds\n"
            )
            messagebox.showinfo("Officer Ammo Analytics", msg, parent=self)
        except OfficerNotFoundError as e:
            messagebox.showerror("Error", str(e), parent=self)

    # -------------------------------------------------------------------------
    # Tab 6: Algorithm Explorer (LO1 Demonstration)
    # -------------------------------------------------------------------------

    def _build_algorithms_tab(self) -> None:
        container = ttk.Frame(self.tab_algorithms, padding=10)
        container.pack(fill=tk.BOTH, expand=True)

        desc = (
            "LO1 Demo: Algorithms\n"
            "This interactive panel evaluates custom algorithm implementations:\n"
            "• Merge Sort: Divide-and-conquer sorting with guaranteed O(n log n) time and O(n) space.\n"
            "• Binary Search: Logarithmic search O(log n) over sorted registries."
        )
        ttk.Label(
            container,
            text=desc,
            justify=tk.LEFT,
            font=("Helvetica", 9, "italic"),
        ).pack(anchor=tk.W, pady=(0, 10))

        # Merge Sort Panel
        ms_frame = ttk.LabelFrame(
            container,
            text=" Custom Merge Sort Engine (O(n log n)) ",
            padding=12,
        )
        ms_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(ms_frame, text="Sort Firearms by:").grid(
            row=0, column=0, sticky=tk.W, padx=4
        )
        self.algo_sort_key_cb = ttk.Combobox(
            ms_frame,
            values=["serial_number", "magazine_capacity", "ammo_type"],
            state="readonly",
        )
        self.algo_sort_key_cb.set("serial_number")
        self.algo_sort_key_cb.grid(row=0, column=1, padx=4)

        self.algo_reverse_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            ms_frame, text="Descending Order", variable=self.algo_reverse_var
        ).grid(row=0, column=2, padx=8)

        ttk.Button(
            ms_frame,
            text="Execute Merge Sort",
            command=self._execute_merge_sort_demo,
        ).grid(row=0, column=3, padx=8)
        self.algo_sort_result_lbl = ttk.Label(
            ms_frame,
            text="",
            font=("Helvetica", 9, "bold"),
            foreground="#2980b9",
        )
        self.algo_sort_result_lbl.grid(
            row=1, column=0, columnspan=5, sticky=tk.W, pady=(6, 0)
        )

        # Binary Search Panel
        bs_frame = ttk.LabelFrame(
            container,
            text=" Custom Binary Search Engine (O(log n)) ",
            padding=12,
        )
        bs_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(bs_frame, text="Target Serial Number:").grid(
            row=0, column=0, sticky=tk.W, padx=4
        )
        self.algo_bs_target_entry = ttk.Entry(bs_frame, width=18)
        self.algo_bs_target_entry.insert(0, "GLK-17-001")
        self.algo_bs_target_entry.grid(row=0, column=1, padx=4)

        ttk.Button(
            bs_frame,
            text="Execute Binary Search",
            command=self._execute_binary_search_demo,
        ).grid(row=0, column=2, padx=8)
        self.algo_bs_result_lbl = ttk.Label(
            bs_frame,
            text="",
            font=("Helvetica", 9, "bold"),
            foreground="#27ae60",
        )
        self.algo_bs_result_lbl.grid(
            row=1, column=0, columnspan=3, sticky=tk.W, pady=(6, 0)
        )

    def _execute_merge_sort_demo(self) -> None:
        key = self.algo_sort_key_cb.get()
        rev = self.algo_reverse_var.get()
        sorted_list = self.service.list_all_firearms(sort_by=key, reverse=rev)
        keys_preview = [getattr(w, key) for w in sorted_list]
        self.algo_sort_result_lbl.config(
            text=f"Sorted {len(sorted_list)} weapons by '{key}' in O(n log n). Result: {keys_preview}"
        )

    def _execute_binary_search_demo(self) -> None:
        target = self.algo_bs_target_entry.get().strip()
        weapon = self.service.binary_search_firearm_by_serial(target)
        if weapon:
            self.algo_bs_result_lbl.config(
                foreground="#27ae60",
                text=f"Match Found in O(log n): Serial={weapon.serial_number}, Type={weapon.firearm_type.value}, Ammo={weapon.ammo_type}",
            )
        else:
            self.algo_bs_result_lbl.config(
                foreground="#c0392b",
                text=f"Target '{target}' NOT found in sorted armory inventory.",
            )

    # -------------------------------------------------------------------------
    # Global Refresh Coordinator
    # -------------------------------------------------------------------------

    def refresh_all_views(self) -> None:
        """Synchronizes all tabs with underlying JSON store."""
        self._refresh_dashboard()
        self._refresh_officers()
        self._refresh_firearms()
        self._refresh_desk_dropdowns()
        self._refresh_history()
        self.set_status("All views synchronized with JSON store.")


def run_gui() -> None:
    """Entry point to launch the graphical desktop interface."""
    app = ArmoryGUI()
    app.mainloop()


if __name__ == "__main__":
    run_gui()
