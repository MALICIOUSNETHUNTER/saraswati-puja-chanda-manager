import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import os
import re
from datetime import datetime

# ─────────────────────────────────────────────
#  DATA FILE
# ─────────────────────────────────────────────
DATA_FILE = "chanda_records.csv"
FIELDNAMES = ["ID", "Name", "Branch", "Roll No", "Mobile No", "Amount (₹)", "Date", "Status"]

def load_records():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)

def save_all_records(records):
    with open(DATA_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(records)

def next_id(records):
    if not records:
        return 1
    return max(int(r["ID"]) for r in records) + 1

# ─────────────────────────────────────────────
#  VALIDATION
# ─────────────────────────────────────────────
def validate_mobile(mobile):
    return bool(re.fullmatch(r"[6-9]\d{9}", mobile))

def validate_amount(amount):
    try:
        v = float(amount)
        return v > 0
    except ValueError:
        return False

def validate_roll(roll):
    return len(roll.strip()) >= 2

# ─────────────────────────────────────────────
#  MAIN APPLICATION
# ─────────────────────────────────────────────
class ChandaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Saraswati Puja — Chanda Collection Manager")
        self.geometry("1100x700")
        self.minsize(900, 580)
        self.configure(bg="#0f0f1a")

        self._setup_styles()
        self._build_ui()
        self.refresh_table()

    # ── STYLES ──────────────────────────────
    def _setup_styles(self):
        self.GOLD    = "#f5c842"
        self.SAFFRON = "#ff7b00"
        self.WHITE   = "#f0eada"
        self.BG      = "#0f0f1a"
        self.PANEL   = "#1a1a2e"
        self.ENTRY   = "#12122a"
        self.GREEN   = "#4caf87"
        self.RED     = "#e05c5c"
        self.MUTED   = "#7a7a9a"

        style = ttk.Style(self)
        style.theme_use("clam")

        # Treeview
        style.configure("Treeview",
            background=self.PANEL, fieldbackground=self.PANEL,
            foreground=self.WHITE, rowheight=32,
            font=("Consolas", 10))
        style.configure("Treeview.Heading",
            background=self.GOLD, foreground="#0f0f1a",
            font=("Georgia", 10, "bold"), relief="flat")
        style.map("Treeview",
            background=[("selected", self.SAFFRON)],
            foreground=[("selected", "#0f0f1a")])

        # Scrollbar
        style.configure("Vertical.TScrollbar",
            background=self.PANEL, troughcolor=self.BG,
            arrowcolor=self.GOLD)

        # Combobox
        style.configure("TCombobox",
            fieldbackground=self.ENTRY, background=self.ENTRY,
            foreground=self.WHITE, arrowcolor=self.GOLD,
            insertcolor=self.WHITE)
        style.map("TCombobox",
            fieldbackground=[("readonly", self.ENTRY)],
            foreground=[("readonly", self.WHITE)])

    # ── BUILD UI ────────────────────────────
    def _build_ui(self):
        # ── Header ──
        header = tk.Frame(self, bg=self.PANEL, height=64)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(header, text="🪔", font=("Segoe UI Emoji", 22),
                 bg=self.PANEL, fg=self.GOLD).pack(side="left", padx=(18,6), pady=10)
        tk.Label(header,
                 text="SARASWATI PUJA  —  CHANDA COLLECTION MANAGER",
                 font=("Georgia", 14, "bold"),
                 bg=self.PANEL, fg=self.GOLD).pack(side="left", pady=10)
        tk.Label(header, text="🪔", font=("Segoe UI Emoji", 22),
                 bg=self.PANEL, fg=self.GOLD).pack(side="left", padx=6, pady=10)

        self.lbl_total = tk.Label(header, text="Total Collected: ₹0",
                                  font=("Georgia", 11, "bold"),
                                  bg=self.PANEL, fg=self.GREEN)
        self.lbl_total.pack(side="right", padx=22)
        self.lbl_count = tk.Label(header, text="Records: 0",
                                  font=("Georgia", 10),
                                  bg=self.PANEL, fg=self.MUTED)
        self.lbl_count.pack(side="right", padx=(0,10))

        # ── Main layout ──
        main = tk.Frame(self, bg=self.BG)
        main.pack(fill="both", expand=True, padx=12, pady=10)

        # Left panel – form
        left = tk.Frame(main, bg=self.PANEL, width=310, bd=0,
                        highlightthickness=1, highlightbackground=self.GOLD)
        left.pack(side="left", fill="y", padx=(0,10))
        left.pack_propagate(False)

        self._build_form(left)

        # Right panel – table + search
        right = tk.Frame(main, bg=self.BG)
        right.pack(side="left", fill="both", expand=True)

        self._build_search_bar(right)
        self._build_table(right)
        self._build_action_bar(right)

    # ── FORM ────────────────────────────────
    def _build_form(self, parent):
        tk.Label(parent, text="ADD / EDIT RECORD",
                 font=("Georgia", 11, "bold"),
                 bg=self.PANEL, fg=self.GOLD).pack(pady=(18, 4))
        tk.Frame(parent, height=1, bg=self.GOLD).pack(fill="x", padx=16, pady=(0,14))

        self.form_vars = {}
        fields = [
            ("Name *",      "name",     "e.g. Rohan Sharma"),
            ("Branch *",    "branch",   "e.g. CSE / ECE / ME"),
            ("Roll No *",   "roll",     "e.g. 21CSE001"),
            ("Mobile No *", "mobile",   "10-digit number"),
            ("Amount (₹)*", "amount",   "e.g. 200"),
            ("Status",      "status",   None),
        ]

        self.entries = {}
        for label, key, placeholder in fields:
            frm = tk.Frame(parent, bg=self.PANEL)
            frm.pack(fill="x", padx=16, pady=4)

            tk.Label(frm, text=label, font=("Segoe UI", 9),
                     bg=self.PANEL, fg=self.MUTED, anchor="w").pack(fill="x")

            if key == "status":
                var = tk.StringVar(value="Paid")
                cb = ttk.Combobox(frm, textvariable=var,
                                  values=["Paid", "Pending", "Partial"],
                                  state="readonly", font=("Segoe UI", 10))
                cb.pack(fill="x", ipady=4)
                self.entries[key] = cb
            else:
                var = tk.StringVar()
                ent = tk.Entry(frm, textvariable=var,
                               font=("Consolas", 10),
                               bg=self.ENTRY, fg=self.WHITE,
                               insertbackground=self.GOLD,
                               relief="flat", bd=4,
                               highlightthickness=1,
                               highlightbackground=self.MUTED,
                               highlightcolor=self.GOLD)
                ent.pack(fill="x", ipady=5)
                if placeholder:
                    self._add_placeholder(ent, var, placeholder)
                self.entries[key] = ent

            self.form_vars[key] = var

        # Buttons
        tk.Frame(parent, height=1, bg=self.GOLD).pack(fill="x", padx=16, pady=(16,8))

        btn_frame = tk.Frame(parent, bg=self.PANEL)
        btn_frame.pack(fill="x", padx=16, pady=4)

        self._btn(btn_frame, "➕  Add Record",   self.GOLD,    "#0f0f1a", self.add_record   ).pack(fill="x", pady=3, ipady=6)
        self._btn(btn_frame, "✏️  Update",        self.SAFFRON, "#0f0f1a", self.update_record).pack(fill="x", pady=3, ipady=6)
        self._btn(btn_frame, "🗑️  Delete",         self.RED,     self.WHITE, self.delete_record).pack(fill="x", pady=3, ipady=6)
        self._btn(btn_frame, "🔄  Clear Form",    self.PANEL,   self.MUTED, self.clear_form   ).pack(fill="x", pady=3, ipady=6)

        # Export
        tk.Frame(parent, height=1, bg=self.MUTED).pack(fill="x", padx=16, pady=(12,8))
        self._btn(btn_frame, "📤  Export to CSV", self.GREEN,   "#0f0f1a", self.export_csv   ).pack(fill="x", pady=3, ipady=6)

        # Hidden editing id
        self._editing_id = None

    def _btn(self, parent, text, bg, fg, cmd):
        return tk.Button(parent, text=text, font=("Segoe UI", 9, "bold"),
                         bg=bg, fg=fg, relief="flat", cursor="hand2",
                         activebackground=self.SAFFRON, activeforeground="#0f0f1a",
                         command=cmd, bd=0, padx=6)

    def _add_placeholder(self, entry, var, text):
        entry.insert(0, text)
        entry.config(fg="#555577")
        def on_focus_in(e):
            if var.get() == text:
                entry.delete(0, "end")
                entry.config(fg=self.WHITE)
        def on_focus_out(e):
            if var.get() == "":
                entry.insert(0, text)
                entry.config(fg="#555577")
        entry.bind("<FocusIn>",  on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
        self._placeholders = getattr(self, "_placeholders", {})
        self._placeholders[entry] = text

    def _get_field(self, key):
        """Get field value ignoring placeholder."""
        val = self.form_vars[key].get().strip()
        ph = getattr(self, "_placeholders", {}).get(self.entries.get(key), "")
        return "" if val == ph else val

    # ── SEARCH BAR ──────────────────────────
    def _build_search_bar(self, parent):
        bar = tk.Frame(parent, bg=self.BG)
        bar.pack(fill="x", pady=(0,8))

        tk.Label(bar, text="🔍", font=("Segoe UI Emoji", 12),
                 bg=self.BG, fg=self.GOLD).pack(side="left")

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh_table())
        ent = tk.Entry(bar, textvariable=self.search_var,
                       font=("Segoe UI", 10), bg=self.ENTRY, fg=self.WHITE,
                       insertbackground=self.GOLD, relief="flat", bd=4,
                       highlightthickness=1, highlightbackground=self.MUTED,
                       highlightcolor=self.GOLD)
        ent.pack(side="left", fill="x", expand=True, ipady=5, padx=(6,8))

        tk.Label(bar, text="Filter:",
                 font=("Segoe UI", 9), bg=self.BG, fg=self.MUTED).pack(side="left")
        self.filter_var = tk.StringVar(value="All")
        cb = ttk.Combobox(bar, textvariable=self.filter_var,
                          values=["All", "Paid", "Pending", "Partial"],
                          state="readonly", width=9, font=("Segoe UI", 9))
        cb.pack(side="left", padx=6)
        cb.bind("<<ComboboxSelected>>", lambda _: self.refresh_table())

    # ── TABLE ───────────────────────────────
    def _build_table(self, parent):
        frame = tk.Frame(parent, bg=self.BG)
        frame.pack(fill="both", expand=True)

        cols = FIELDNAMES
        self.tree = ttk.Treeview(frame, columns=cols, show="headings",
                                 selectmode="browse")

        widths = [50, 160, 90, 100, 110, 100, 95, 75]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col,
                              command=lambda c=col: self._sort_column(c))
            self.tree.column(col, width=w, anchor="center", minwidth=40)

        vsb = ttk.Scrollbar(frame, orient="vertical",
                            command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        hsb = tk.Scrollbar(frame, orient="horizontal",
                           command=self.tree.xview,
                           bg=self.PANEL, troughcolor=self.BG)
        self.tree.configure(xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # Row tags for status colouring
        self.tree.tag_configure("Paid",    foreground="#4cdf9e")
        self.tree.tag_configure("Pending", foreground="#e0b55c")
        self.tree.tag_configure("Partial", foreground="#a0a0ff")

        self._sort_dir = {}

    # ── ACTION BAR ──────────────────────────
    def _build_action_bar(self, parent):
        bar = tk.Frame(parent, bg=self.BG)
        bar.pack(fill="x", pady=(8,0))
        self.lbl_status = tk.Label(bar, text="Ready",
                                   font=("Segoe UI", 9, "italic"),
                                   bg=self.BG, fg=self.MUTED)
        self.lbl_status.pack(side="left")

    # ── TABLE OPERATIONS ────────────────────
    def refresh_table(self):
        records = load_records()
        query  = self.search_var.get().lower()
        filt   = self.filter_var.get()

        self.tree.delete(*self.tree.get_children())
        total = 0.0
        shown = 0

        for r in records:
            if filt != "All" and r["Status"] != filt:
                continue
            if query and not any(query in str(v).lower() for v in r.values()):
                continue
            tag = r.get("Status", "Paid")
            self.tree.insert("", "end", iid=r["ID"],
                             values=[r[f] for f in FIELDNAMES],
                             tags=(tag,))
            try:
                total += float(r["Amount (₹)"])
            except ValueError:
                pass
            shown += 1

        self.lbl_total.config(text=f"Total Collected: ₹{total:,.0f}")
        self.lbl_count.config(text=f"Records: {shown}")

    def on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        iid = sel[0]
        records = load_records()
        rec = next((r for r in records if r["ID"] == iid), None)
        if not rec:
            return
        self._editing_id = iid
        mapping = {
            "name":   "Name",
            "branch": "Branch",
            "roll":   "Roll No",
            "mobile": "Mobile No",
            "amount": "Amount (₹)",
            "status": "Status",
        }
        for key, col in mapping.items():
            entry = self.entries[key]
            val   = rec[col]
            if key == "status":
                self.form_vars[key].set(val)
            else:
                ph = getattr(self, "_placeholders", {}).get(entry, "")
                entry.config(fg=self.WHITE)
                self.form_vars[key].set(val)

    # ── CRUD ────────────────────────────────
    def _collect_form(self):
        return {k: self._get_field(k) for k in self.form_vars}

    def _validate(self, data):
        if not data["name"]:
            return "Name cannot be empty."
        if not data["branch"]:
            return "Branch cannot be empty."
        if not validate_roll(data["roll"]):
            return "Roll No must be at least 2 characters."
        if not validate_mobile(data["mobile"]):
            return "Mobile No must be a valid 10-digit Indian number."
        if not validate_amount(data["amount"]):
            return "Amount must be a positive number."
        return None

    def add_record(self):
        data = self._collect_form()
        err  = self._validate(data)
        if err:
            messagebox.showerror("Validation Error", err, parent=self)
            return

        records = load_records()

        # Duplicate check on roll + mobile
        for r in records:
            if r["Roll No"] == data["roll"] and r["Mobile No"] == data["mobile"]:
                if not messagebox.askyesno("Duplicate?",
                    f"A record with Roll No '{data['roll']}' and Mobile '{data['mobile']}' already exists.\nAdd anyway?",
                    parent=self):
                    return

        new_rec = {
            "ID":         str(next_id(records)),
            "Name":       data["name"],
            "Branch":     data["branch"],
            "Roll No":    data["roll"],
            "Mobile No":  data["mobile"],
            "Amount (₹)": data["amount"],
            "Date":       datetime.now().strftime("%d-%m-%Y"),
            "Status":     data["status"],
        }
        records.append(new_rec)
        save_all_records(records)
        self.refresh_table()
        self.clear_form()
        self._set_status(f"✅  Record added — ID {new_rec['ID']}", self.GREEN)

    def update_record(self):
        if not self._editing_id:
            messagebox.showwarning("No selection", "Select a record to update.", parent=self)
            return
        data = self._collect_form()
        err  = self._validate(data)
        if err:
            messagebox.showerror("Validation Error", err, parent=self)
            return

        records = load_records()
        for r in records:
            if r["ID"] == self._editing_id:
                r["Name"]       = data["name"]
                r["Branch"]     = data["branch"]
                r["Roll No"]    = data["roll"]
                r["Mobile No"]  = data["mobile"]
                r["Amount (₹)"] = data["amount"]
                r["Status"]     = data["status"]
                break
        save_all_records(records)
        self.refresh_table()
        self.clear_form()
        self._set_status(f"✏️  Record #{self._editing_id} updated.", self.SAFFRON)

    def delete_record(self):
        if not self._editing_id:
            messagebox.showwarning("No selection", "Select a record to delete.", parent=self)
            return
        if not messagebox.askyesno("Confirm Delete",
            f"Delete record #{self._editing_id}? This cannot be undone.",
            parent=self):
            return

        records = load_records()
        records = [r for r in records if r["ID"] != self._editing_id]
        save_all_records(records)
        self.refresh_table()
        self.clear_form()
        self._set_status("🗑️  Record deleted.", self.RED)

    def clear_form(self):
        self._editing_id = None
        ph_map = getattr(self, "_placeholders", {})
        placeholders_by_key = {
            "name":   "e.g. Rohan Sharma",
            "branch": "e.g. CSE / ECE / ME",
            "roll":   "e.g. 21CSE001",
            "mobile": "10-digit number",
            "amount": "e.g. 200",
        }
        for key, ph in placeholders_by_key.items():
            entry = self.entries[key]
            entry.delete(0, "end")
            entry.insert(0, ph)
            entry.config(fg="#555577")
        self.form_vars["status"].set("Paid")
        self.tree.selection_remove(*self.tree.selection())

    def export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"chanda_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            parent=self
        )
        if not path:
            return
        import shutil
        shutil.copy(DATA_FILE, path)
        messagebox.showinfo("Exported", f"Records exported to:\n{path}", parent=self)
        self._set_status("📤  Exported successfully.", self.GREEN)

    # ── SORTING ─────────────────────────────
    def _sort_column(self, col):
        records = load_records()
        rev = self._sort_dir.get(col, False)
        try:
            records.sort(key=lambda r: float(r[col]) if col == "Amount (₹)" else r[col].lower(),
                         reverse=rev)
        except Exception:
            records.sort(key=lambda r: r[col], reverse=rev)
        self._sort_dir[col] = not rev
        save_all_records(records)
        self.refresh_table()

    # ── HELPERS ─────────────────────────────
    def _set_status(self, msg, color=None):
        self.lbl_status.config(text=msg, fg=color or self.MUTED)
        self.after(4000, lambda: self.lbl_status.config(text="Ready", fg=self.MUTED))


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = ChandaApp()
    app.mainloop()