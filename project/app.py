
# app.py

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
from tkcalendar import DateEntry
from PIL import Image, ImageTk
import cv2
from datetime import date, datetime

from auth import verify_admin

from face_engine import FaceEngine
from live import LiveSystem
import register
from config import CTX_ID


class App:

    def __init__(self, root):

        self.root = root
        self.root.title("Face Attendance System")
        self.root.geometry("1100x800")
        self.root.minsize(1000, 700)
        self.root.configure(bg="#ecf0f1")

        self.face_engine = FaceEngine(ctx_id=CTX_ID)

        self.build_login()


    # ---------- LOGIN ----------
    def build_login(self):

        self.clear()
        
        # Main container
        main_frame = tk.Frame(self.root, bg="#ecf0f1")
        main_frame.pack(expand=True, fill="both")
        
        # Login card
        login_card = tk.Frame(main_frame, bg="white", relief="raised", bd=3)
        login_card.place(relx=0.5, rely=0.5, anchor="center", width=450, height=400)
        
        # Header
        header_frame = tk.Frame(login_card, bg="#3498db", height=80)
        header_frame.pack(fill="x")
        
        tk.Label(
            header_frame,
            text="🔐 Admin Login",
            font=("Segoe UI", 24, "bold"),
            fg="white",
            bg="#3498db",
            pady=20
        ).pack()
        
        # Form
        form_frame = tk.Frame(login_card, bg="white")
        form_frame.pack(pady=40, padx=40)
        
        tk.Label(
            form_frame,
            text="Username",
            font=("Segoe UI", 11),
            bg="white",
            fg="#2c3e50"
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        self.user = tk.Entry(form_frame, font=("Segoe UI", 11), width=30, relief="solid", bd=1)
        self.user.grid(row=1, column=0, pady=(0, 20), ipady=8)
        
        tk.Label(
            form_frame,
            text="Password",
            font=("Segoe UI", 11),
            bg="white",
            fg="#2c3e50"
        ).grid(row=2, column=0, sticky="w", pady=(0, 5))
        
        self.passw = tk.Entry(form_frame, show="●", font=("Segoe UI", 11), width=30, relief="solid", bd=1)
        self.passw.grid(row=3, column=0, pady=(0, 25), ipady=8)
        
        login_btn = tk.Button(
            form_frame,
            text="Login",
            command=self.login,
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            width=28,
            height=2,
            relief="flat",
            cursor="hand2"
        )
        login_btn.grid(row=4, column=0)

    def _ask_admin_password(self):
        password = simpledialog.askstring(
            "Admin Authentication",
            "Enter admin password:",
            show="*",
            parent=self.root
        )

        if password is None:
            return False

        if not verify_admin("admin", password):
            messagebox.showerror("Authentication Failed", "Incorrect admin password.")
            return False
        return True


    def login(self):

        username = self.user.get()
        password = self.passw.get()

        if verify_admin(username, password):
            self.build_main()
        else:
            messagebox.showerror("Error", "Wrong login credentials!")


    # ---------- MAIN ----------
    def build_main(self):

        self.clear()
        
        # Header
        header_frame = tk.Frame(self.root, bg="#2c3e50", height=100)
        header_frame.pack(fill="x")
        
        tk.Label(
            header_frame,
            text="👤 Face Recognition Attendance System",
            font=("Segoe UI", 26, "bold"),
            fg="white",
            bg="#2c3e50",
            pady=25
        ).pack()
        
        # Main content area
        content_frame = tk.Frame(self.root, bg="#ecf0f1")
        content_frame.pack(expand=True, fill="both", pady=30, padx=40)
        
        # Section 1: Live Tracking
        section1 = tk.LabelFrame(
            content_frame,
            text="  📹 Live Tracking  ",
            font=("Segoe UI", 14, "bold"),
            bg="white",
            fg="#2c3e50",
            relief="raised",
            bd=2
        )
        section1.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 20), padx=10, ipady=10)
        
        self.create_button(
            section1,
            "🎥 Start Live Tracking",
            self.start_live,
            "#27ae60"
        ).grid(row=0, column=0, padx=15, pady=15)
        
        self.create_button(
            section1,
            "📱 Phone Camera Tracking",
            self.start_phone_live,
            "#16a085"
        ).grid(row=0, column=1, padx=15, pady=15)
        
        self.create_button(
            section1,
            "📊 View Attendance Records",
            self.open_attendance_menu,
            "#2980b9"
        ).grid(row=0, column=2, padx=15, pady=15)
        
        # Section 2: Registration
        section2 = tk.LabelFrame(
            content_frame,
            text="  ➕ Registration  ",
            font=("Segoe UI", 14, "bold"),
            bg="white",
            fg="#2c3e50",
            relief="raised",
            bd=2
        )
        section2.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(0, 20), padx=10, ipady=10)
        
        self.create_button(
            section2,
            "🎓 Register Student",
            self.reg_student,
            "#8e44ad"
        ).grid(row=0, column=0, padx=15, pady=15)
        
        self.create_button(
            section2,
            "👔 Register Employee",
            self.reg_emp,
            "#c0392b"
        ).grid(row=0, column=1, padx=15, pady=15)

        self.create_button(
            section2,
            "📁 Registered Records",
            self.open_registered_records_menu,
            "#f39c12"
        ).grid(row=0, column=2, padx=15, pady=15)

        self.create_button(
            section2,
            "❓ Unknown Faces",
            self.open_unknowns_menu,
            "#d35400"
        ).grid(row=1, column=1, padx=15, pady=15)
        
        # Configure grid weights
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_columnconfigure(2, weight=1)

    def create_button(self, parent, text, command, color):
        """Helper method to create styled buttons"""
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 12, "bold"),
            bg=color,
            fg="white",
            width=25,
            height=2,
            relief="flat",
            cursor="hand2",
            activebackground=color,
            activeforeground="white"
        )
        return btn

    def start_live(self):
        if self._ask_admin_password():
            LiveSystem(self.face_engine)

    def start_phone_live(self): 
        # force phone mode 
        if self._ask_admin_password():
            LiveSystem(self.face_engine, camera_index=99)


    def open_attendance_menu(self):
        if not self._ask_admin_password():
            return
        menu = tk.Toplevel(self.root)
        menu.title("Attendance Records")
        menu.geometry("520x320")
        menu.resizable(True, False)
        menu.configure(bg="white")
        
        # Header
        header = tk.Frame(menu, bg="#3498db", height=70)
        header.pack(fill="x")
        
        tk.Label(
            header,
            text="📊 View Attendance",
            font=("Segoe UI", 18, "bold"),
            fg="white",
            bg="#3498db",
            pady=18
        ).pack()
        
        # Buttons
        btn_frame = tk.Frame(menu, bg="white")
        btn_frame.pack(expand=True, pady=30)
        
        tk.Button(
            btn_frame,
            text="🎓 Student Attendance",
            command=lambda: self.open_attendance_table("student"),
            font=("Segoe UI", 12, "bold"),
            bg="#8e44ad",
            fg="white",
            width=25,
            height=2,
            relief="flat",
            cursor="hand2"
        ).pack(pady=10)
        
        tk.Button(
            btn_frame,
            text="👔 Employee Attendance",
            command=lambda: self.open_attendance_table("employee"),
            font=("Segoe UI", 12, "bold"),
            bg="#c0392b",
            fg="white",
            width=25,
            height=2,
            relief="flat",
            cursor="hand2"
        ).pack(pady=10)

    def open_registered_records_menu(self):
        if not self._ask_admin_password():
            return
        menu = tk.Toplevel(self.root)
        menu.title("Registered Records")
        menu.geometry("520x320")
        menu.resizable(True, False)
        menu.configure(bg="white")
        
        header = tk.Frame(menu, bg="#27ae60", height=70)
        header.pack(fill="x")
        
        tk.Label(
            header,
            text="📋 Registered Records",
            font=("Segoe UI", 18, "bold"),
            fg="white",
            bg="#27ae60",
            pady=18
        ).pack()
        
        btn_frame = tk.Frame(menu, bg="white")
        btn_frame.pack(expand=True, pady=30)

        tk.Button(
            btn_frame,
            text="👁️ Unknown Faces",
            command=self.open_unknowns_menu,
            font=("Segoe UI", 12, "bold"),
            bg="#d35400",
            fg="white",
            width=25,
            height=2,
            relief="flat",
            cursor="hand2"
        ).pack(pady=10)
        
        tk.Button(
            btn_frame,
            text="🎓 Registered Students",
            command=lambda: self.open_registered_people_table("student"),
            font=("Segoe UI", 12, "bold"),
            bg="#8e44ad",
            fg="white",
            width=25,
            height=2,
            relief="flat",
            cursor="hand2"
        ).pack(pady=10)
        
        tk.Button(
            btn_frame,
            text="👔 Registered Employees",
            command=lambda: self.open_registered_people_table("employee"),
            font=("Segoe UI", 12, "bold"),
            bg="#c0392b",
            fg="white",
            width=25,
            height=2,
            relief="flat",
            cursor="hand2"
        ).pack(pady=10)

    def open_unknowns_menu(self):
        if not self._ask_admin_password():
            return

        menu = tk.Toplevel(self.root)
        menu.title("Unknown Faces")
        menu.geometry("520x320")
        menu.resizable(True, False)
        menu.configure(bg="white")

        header = tk.Frame(menu, bg="#d35400", height=70)
        header.pack(fill="x")

        tk.Label(
            header,
            text="❓ Unknown Faces",
            font=("Segoe UI", 18, "bold"),
            fg="white",
            bg="#d35400",
            pady=18
        ).pack()

        btn_frame = tk.Frame(menu, bg="white")
        btn_frame.pack(expand=True, pady=30)

        tk.Button(
            btn_frame,
            text="📂 Open Unknowns Folder",
            command=lambda: self._open_unknowns_folder(menu),
            font=("Segoe UI", 12, "bold"),
            bg="#e67e22",
            fg="white",
            width=25,
            height=2,
            relief="flat",
            cursor="hand2"
        ).pack(pady=10)

        tk.Label(
            btn_frame,
            text="Unknown faces are captured automatically during live tracking.",
            font=("Segoe UI", 11),
            fg="#2c3e50",
            bg="white",
            wraplength=420,
            justify="center"
        ).pack(pady=10)

    def _open_unknowns_folder(self, parent):
        import subprocess
        import sys
        from pathlib import Path

        unknown_dir = Path(__file__).resolve().parent / "unknowns"
        if not unknown_dir.exists():
            messagebox.showinfo("No Unknowns", "No unknown faces have been captured yet.")
            return

        if sys.platform.startswith("win"):
            subprocess.Popen(["explorer", str(unknown_dir)])
        elif sys.platform.startswith("darwin"):
            subprocess.Popen(["open", str(unknown_dir)])
        else:
            subprocess.Popen(["xdg-open", str(unknown_dir)])

    def open_attendance_table(self, person_type):
        from models import get_attendance_records

        title = "Student Attendance" if person_type == "student" else "Employee Attendance"
        att_window = tk.Toplevel(self.root)
        att_window.title(title)
        att_window.geometry("1180x700")
        att_window.minsize(1080, 640)
        att_window.configure(bg="#ecf0f1")

        all_rows = get_attendance_records(person_type)

        def normalize_date(value):
            if isinstance(value, datetime):
                return value.date()
            if isinstance(value, date):
                return value
            if value is None:
                return None
            try:
                return datetime.strptime(str(value), "%Y-%m-%d").date()
            except ValueError:
                return None

        def format_value(value):
            if value is None:
                return ""
            if isinstance(value, datetime):
                return value.strftime("%Y-%m-%d %H:%M:%S")
            if isinstance(value, date):
                return value.strftime("%Y-%m-%d")
            return str(value)

        style = ttk.Style(att_window)
        style.theme_use("clam")
        style.configure(
            "Attendance.Treeview",
            background="white",
            fieldbackground="white",
            foreground="#2c3e50",
            rowheight=30,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Attendance.Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#dfe6e9",
            foreground="#2c3e50",
            relief="flat",
        )
        style.map("Attendance.Treeview.Heading", background=[("active", "#c8d6e5")])
        
        # Header
        header = tk.Frame(att_window, bg="#2c3e50", height=78)
        header.pack(fill="x")
        
        icon = "🎓" if person_type == "student" else "👔"
        subtitle = tk.Label(
            att_window,
            text="Filter by date and search by name to find exact attendance records.",
            font=("Segoe UI", 10),
            fg="#636e72",
            bg="#ecf0f1",
        )
        subtitle.pack(fill="x", padx=22, pady=(12, 4))

        tk.Label(
            header,
            text=f"{icon} {title}",
            font=("Segoe UI", 20, "bold"),
            fg="white",
            bg="#2c3e50",
            pady=16
        ).pack()

        controls = tk.Frame(att_window, bg="white", relief="raised", bd=2)
        controls.pack(fill="x", padx=20, pady=(0, 10))

        filter_card = tk.Frame(controls, bg="#ffffff")
        filter_card.pack(fill="x", padx=16, pady=14)

        tk.Label(
            filter_card,
            text="Date",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#2c3e50",
        ).grid(row=0, column=0, sticky="w", padx=(0, 10))

        date_picker = DateEntry(
            filter_card,
            width=14,
            date_pattern="yyyy-mm-dd",
            background="#2c3e50",
            foreground="white",
            borderwidth=1,
            selectbackground="#3498db",
            selectforeground="white",
            font=("Segoe UI", 10),
        )
        date_picker.grid(row=0, column=1, padx=(0, 20), pady=4, sticky="w")

        tk.Label(
            filter_card,
            text="Search name",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#2c3e50",
        ).grid(row=0, column=2, sticky="w", padx=(0, 10))

        search_var = tk.StringVar()
        search_entry = tk.Entry(
            filter_card,
            textvariable=search_var,
            font=("Segoe UI", 11),
            relief="solid",
            bd=1,
            width=28,
        )
        search_entry.grid(row=0, column=3, padx=(0, 14), pady=4, sticky="w")

        result_var = tk.StringVar(value="0 records shown")
        result_label = tk.Label(
            filter_card,
            textvariable=result_var,
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#16a085",
        )
        result_label.grid(row=0, column=4, padx=(10, 0), sticky="e")

        filter_card.grid_columnconfigure(5, weight=1)

        def clear_filters():
            search_var.set("")
            date_picker.set_date(date.today())
            refresh_table()

        def refresh_table(*_args):
            selected_date = date_picker.get_date()
            search_text = search_var.get().strip().lower()

            for item in tree.get_children():
                tree.delete(item)

            filtered_rows = []
            for row in all_rows:
                row_name = str(row[0]) if row[0] is not None else ""
                row_date = normalize_date(row[2])

                if row_date != selected_date:
                    continue
                if search_text and search_text not in row_name.lower():
                    continue

                filtered_rows.append(row)

            for row in filtered_rows:
                tree.insert(
                    "",
                    "end",
                    values=(row[0], row[1], format_value(row[2]), format_value(row[3]), format_value(row[4])),
                )

            if filtered_rows:
                result_var.set(f"{len(filtered_rows)} records shown")
            else:
                result_var.set("No records for the selected filter")

        btn_row = tk.Frame(filter_card, bg="white")
        btn_row.grid(row=1, column=0, columnspan=5, sticky="w", pady=(12, 2))

        tk.Button(
            btn_row,
            text="Filter Today",
            command=refresh_table,
            font=("Segoe UI", 10, "bold"),
            bg="#2980b9",
            fg="white",
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=6,
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            btn_row,
            text="Clear Search",
            command=clear_filters,
            font=("Segoe UI", 10, "bold"),
            bg="#7f8c8d",
            fg="white",
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=6,
        ).pack(side="left")

        # Table frame
        table_frame = tk.Frame(att_window, bg="white", relief="raised", bd=2)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        columns = ("name", "code", "date", "entry", "exit")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20, style="Attendance.Treeview")
        tree.heading("name", text="Name")
        tree.heading("code", text="Roll/Emp ID")
        tree.heading("date", text="Date")
        tree.heading("entry", text="Entry Time")
        tree.heading("exit", text="Exit Time")
        tree.column("name", width=220)
        tree.column("code", width=140)
        tree.column("date", width=120)
        tree.column("entry", width=180)
        tree.column("exit", width=180)
        tree.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y", pady=10)

        if all_rows:
            date_picker.set_date(date.today())
            search_var.trace_add("write", refresh_table)
            date_picker.bind("<<DateEntrySelected>>", refresh_table)
            refresh_table()
        else:
            tk.Label(
                att_window,
                text="No attendance records found.",
                font=("Segoe UI", 12),
                fg="gray",
                bg="#ecf0f1"
            ).pack(pady=8)

    def open_registered_people_table(self, person_type):
        from models import get_registered_students, get_registered_employees

        title = "Registered Students" if person_type == "student" else "Registered Employees"
        table_window = tk.Toplevel(self.root)
        table_window.title(title)
        table_window.geometry("1080x620")
        table_window.configure(bg="#ecf0f1")

        header = tk.Frame(table_window, bg="#34495e", height=70)
        header.pack(fill="x")

        tk.Label(
            header,
            text=title,
            font=("Segoe UI", 20, "bold"),
            fg="white",
            bg="#34495e",
            pady=18,
        ).pack()

        search_frame = tk.Frame(table_window, bg="#ecf0f1")
        search_frame.pack(fill="x", padx=20, pady=(16, 6))

        tk.Label(
            search_frame,
            text="Search by name:",
            font=("Segoe UI", 11, "bold"),
            bg="#ecf0f1",
            fg="#2c3e50",
        ).pack(side="left")

        search_var = tk.StringVar()
        search_entry = tk.Entry(
            search_frame,
            textvariable=search_var,
            font=("Segoe UI", 11),
            relief="solid",
            bd=1,
            width=34,
        )
        search_entry.pack(side="left", padx=(10, 10))

        result_var = tk.StringVar(value="0 records shown")
        result_label = tk.Label(
            search_frame,
            textvariable=result_var,
            font=("Segoe UI", 10, "bold"),
            bg="#ecf0f1",
            fg="#16a085",
        )
        result_label.pack(side="left", padx=(10, 0))

        table_frame = tk.Frame(table_window, bg="white", relief="raised", bd=2)
        table_frame.pack(fill="both", expand=True, padx=20, pady=12)

        columns = ("name", "code", "email")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=18)
        tree.heading("name", text="Name")
        tree.heading("code", text="Roll/Emp ID")
        tree.heading("email", text="Email")
        tree.column("name", width=320)
        tree.column("code", width=180)
        tree.column("email", width=360)
        tree.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y", pady=10)

        def refresh_people():
            query = search_var.get().strip()
            if person_type == "student":
                rows = get_registered_students(query)
            else:
                rows = get_registered_employees(query)

            for item in tree.get_children():
                tree.delete(item)

            for row in rows:
                tree.insert("", "end", values=row)

            result_var.set(f"{len(rows)} records shown")

        search_var.trace_add("write", lambda *_: refresh_people())
        refresh_people()

    # ---------- REGISTER ----------
    def reg_student(self):
        self.open_registration("student")

    def reg_emp(self):
        self.open_registration("employee")

    def open_registration(self, person_type):
        RegistrationDialog(self.root, self.face_engine, person_type)


    # ---------- UTIL ----------
    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()


class RegistrationDialog:

    def __init__(self, parent, face_engine, person_type):
        self.face_engine = face_engine
        self.person_type = person_type
        self.window = tk.Toplevel(parent)
        title = "Register Student" if person_type == "student" else "Register Employee"
        self.window.title(title)
        self.window.geometry("520x480")
        self.window.resizable(False, False)
        self.window.grab_set()
        self.window.configure(bg="white")
        
        # Header
        header = tk.Frame(self.window, bg="#3498db" if person_type == "student" else "#e74c3c", height=70)
        header.pack(fill="x")
        
        icon = "🎓" if person_type == "student" else "👔"
        tk.Label(
            header,
            text=f"{icon} {title}",
            font=("Segoe UI", 18, "bold"),
            fg="white",
            bg="#3498db" if person_type == "student" else "#e74c3c",
            pady=18
        ).pack()

        # Form
        form = tk.Frame(self.window, bg="white")
        form.pack(padx=30, pady=20, fill="x")

        tk.Label(
            form,
            text="Name",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#2c3e50"
        ).grid(row=0, column=0, sticky="w", pady=(5, 5))
        self.name_var = tk.StringVar()
        tk.Entry(
            form,
            textvariable=self.name_var,
            width=45,
            font=("Segoe UI", 10),
            relief="solid",
            bd=1
        ).grid(row=0, column=1, pady=(5, 5), ipady=5)

        code_label = "Roll No" if person_type == "student" else "Employee ID"
        tk.Label(
            form,
            text=code_label,
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#2c3e50"
        ).grid(row=1, column=0, sticky="w", pady=(5, 5))
        self.code_var = tk.StringVar()
        tk.Entry(
            form,
            textvariable=self.code_var,
            width=45,
            font=("Segoe UI", 10),
            relief="solid",
            bd=1
        ).grid(row=1, column=1, pady=(5, 5), ipady=5)
        
        # Email field
        tk.Label(
            form,
            text="Email",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#2c3e50"
        ).grid(row=2, column=0, sticky="w", pady=(5, 5))
        self.email_var = tk.StringVar()
        tk.Entry(
            form,
            textvariable=self.email_var,
            width=45,
            font=("Segoe UI", 10),
            relief="solid",
            bd=1
        ).grid(row=2, column=1, pady=(5, 5), ipady=5)

        # Buttons
        button_frame = tk.Frame(self.window, bg="white")
        button_frame.pack(pady=20)

        tk.Button(
            button_frame,
            text="📁 Upload Image",
            width=20,
            height=2,
            command=self.upload_image,
            font=("Segoe UI", 11, "bold"),
            bg="#27ae60",
            fg="white",
            relief="flat",
            cursor="hand2"
        ).grid(row=0, column=0, padx=10)
        
        tk.Button(
            button_frame,
            text="📷 Use Camera",
            width=20,
            height=2,
            command=self.open_camera_window,
            font=("Segoe UI", 11, "bold"),
            bg="#2980b9",
            fg="white",
            relief="flat",
            cursor="hand2"
        ).grid(row=0, column=1, padx=10)

        self.status_label = tk.Label(
            self.window,
            text="Choose an image or capture from camera.",
            fg="gray",
            bg="white",
            font=("Segoe UI", 10)
        )
        self.status_label.pack(pady=(10, 0))

        self.camera_window = None
        self.cap = None
        self.camera_running = False
        self.last_frame = None
        self.preview_image = None

    def validate_fields(self):
        name = self.name_var.get().strip()
        code = self.code_var.get().strip()
        email = self.email_var.get().strip()

        if not name:
            messagebox.showerror("Missing information", "Please enter a name.")
            return None

        if not code:
            label = "roll number" if self.person_type == "student" else "employee ID"
            messagebox.showerror("Missing information", f"Please enter a {label}.")
            return None
        
        # Email is optional but validate format if provided
        if email and "@" not in email:
            messagebox.showerror("Invalid email", "Please enter a valid email address.")
            return None

        return name, code, email if email else None

    def upload_image(self):
        validated = self.validate_fields()
        if not validated:
            return

        name, code, email = validated
        image_paths = filedialog.askopenfilenames(
            title="Select face image(s)",
            filetypes=[("Image files", "*.jpg *.jpeg *.png")]
        )

        if not image_paths:
            return

        success, result = register.register_face_from_images(
            self.face_engine,
            self.person_type,
            name,
            code,
            image_paths,
            email
        )

        if success:
            messagebox.showinfo("Success", "Face(s) registered successfully!")
            self.close_camera()
            self.window.destroy()
        else:
            messagebox.showerror("Registration failed", result)

    def open_camera_window(self):
        validated = self.validate_fields()
        if not validated:
            return

        if self.camera_window is not None:
            return

        self.camera_window = tk.Toplevel(self.window)
        self.camera_window.title("Capture Face")
        self.camera_window.geometry("750x700")
        self.camera_window.resizable(False, False)
        self.camera_window.configure(bg="#ecf0f1")
        self.camera_window.protocol("WM_DELETE_WINDOW", self.close_camera)
        
        # Header
        header = tk.Frame(self.camera_window, bg="#2c3e50", height=60)
        header.pack(fill="x")
        
        tk.Label(
            header,
            text="📷 Position your face in front of the camera",
            font=("Segoe UI", 14, "bold"),
            fg="white",
            bg="#2c3e50",
            pady=15
        ).pack()
        
        # Video frame
        video_frame = tk.Frame(self.camera_window, bg="#34495e", relief="solid", bd=3)
        video_frame.pack(padx=20, pady=20)
        
        self.preview_label = tk.Label(video_frame, bg="#2c3e50")
        self.preview_label.pack(padx=5, pady=5)

        # Action buttons
        action_frame = tk.Frame(self.camera_window, bg="#ecf0f1")
        # action_frame.pack(pady=15)
        action_frame.pack(pady=10)   
        
        tk.Button(
            action_frame,
            text="📸 Capture (0/3)",
            width=18,
            height=2,
            command=self.capture_camera_image,
            font=("Segoe UI", 11, "bold"),
            bg="#27ae60",
            fg="white",
            relief="flat",
            cursor="hand2"
        ).grid(row=0, column=0, padx=10)
        
        tk.Button(
            action_frame,
            text="✗ Cancel",
            width=18,
            height=2,
            command=self.close_camera,
            font=("Segoe UI", 11, "bold"),
            bg="#e74c3c",
            fg="white",
            relief="flat",
            cursor="hand2"
        ).grid(row=0, column=1, padx=10)

        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            messagebox.showerror("Camera error", "Unable to open camera.")
            self.close_camera()
            return

        self.camera_running = True
        self.update_camera_frame()

    def update_camera_frame(self):
        if not self.camera_running or self.cap is None:
            return

        ret, frame = self.cap.read()
        if ret:
            self.last_frame = frame
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(frame_rgb)
            image.thumbnail((700, 420))
            self.preview_image = ImageTk.PhotoImage(image)
            self.preview_label.config(image=self.preview_image)
            self.preview_label.image = self.preview_image

        self.camera_window.after(30, self.update_camera_frame)

    # def capture_camera_image(self):
    #     if self.last_frame is None:
    #         messagebox.showerror("Capture failed", "No camera frame available.")
    #         return

    #     validated = self.validate_fields()
    #     if not validated:
    #         return

    #     name, code, email = validated

    #     success, result = register.register_face_from_frame(
    #         self.face_engine,
    #         self.person_type,
    #         name,
    #         code,
    #         self.last_frame,
    #         email
    #     )

    #     if success:
    #         messagebox.showinfo("Success", "Face registered successfully!")
    #         self.close_camera()
    #         self.window.destroy()
    #     else:
    #         messagebox.showerror("Registration failed", result)


    
   
    def capture_camera_image(self):

        if self.last_frame is None:
            messagebox.showerror("Capture failed", "No camera frame available.")
            return

        validated = self.validate_fields()
        if not validated:
            return

        name, code, email = validated

        # Store frame
        self.captured_frames.append(self.last_frame.copy())

        count = len(self.captured_frames)

        # Update button text
        for widget in self.camera_window.winfo_children():
            for child in widget.winfo_children():
                if isinstance(child, tk.Button) and "Capture" in child.cget("text"):
                    child.config(text=f"📸 Capture ({count}/{self.capture_limit})")

        self.status_label.config(text=f"Captured {count}/{self.capture_limit}")

        # Wait until enough captures
        if count < self.capture_limit:
            return

        # -------- REGISTER AFTER 3 CAPTURES --------
        success, result = register.register_face_from_images(
            self.face_engine,
            self.person_type,
            name,
            code,
            self.captured_frames,
            email
        )

        if success:
            messagebox.showinfo("Success", "Face registered with multiple angles!")
            self.close_camera()
            self.window.destroy()
        else:
            messagebox.showerror("Registration failed", result)
            self.captured_frames = []






    def close_camera(self):
        self.camera_running = False
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        if self.camera_window is not None:
            self.camera_window.destroy()
            self.camera_window = None


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
