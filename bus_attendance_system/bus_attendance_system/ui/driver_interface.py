
import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import os
from PIL import Image, ImageTk
class DriverInterface:
    """Interface for drivers to verify student attendance"""
    
    def __init__(self, root, db_handler):
        """Initialize the driver interface"""
        self.root = root
        self.db = db_handler
        self.today = datetime.datetime.now().strftime("%Y-%m-%d")
        
        # Window setup
        self.root.title("Driver Bus Attendance")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)
        
        # Create UI components
        self.create_widgets()
        self.load_students()
    
    def create_widgets(self):
        """Create the interface widgets"""
        # Header
        header_frame = tk.Frame(self.root, bg="#343a40", height=80)
        header_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            header_frame,
            text="Driver Bus Attendance",
            font=("Arial", 20, "bold"),
            bg="#343a40",
            fg="white"
        )
        title_label.pack(pady=15)
        
        # Sub-header with date and refresh button
        subheader = tk.Frame(header_frame, bg="#343a40")
        subheader.pack(fill=tk.X, pady=(0, 10))
        
        date_label = tk.Label(
            subheader,
            text=f"Today: {self.today}",
            font=("Arial", 12),
            bg="#343a40",
            fg="white"
        )
        date_label.pack(side=tk.LEFT, padx=20)
        
        refresh_btn = ttk.Button(
            subheader,
            text="Refresh List",
            command=self.load_students
        )
        refresh_btn.pack(side=tk.RIGHT, padx=20)
        
        # Main content with filtering options
        filter_frame = tk.Frame(self.root, bg="#f8f9fa", padx=10, pady=10)
        filter_frame.pack(fill=tk.X)
        
        # Filter label
        tk.Label(
            filter_frame,
            text="Filter by:",
            font=("Arial", 10, "bold"),
            bg="#f8f9fa"
        ).pack(side=tk.LEFT, padx=(10, 5))
        
        # Status filter
        self.status_filter = tk.StringVar(value="All")
        status_options = ["All", "Present", "Absent", "Not Recorded"]
        
        status_menu = ttk.Combobox(
            filter_frame,
            textvariable=self.status_filter,
            values=status_options,
            width=15,
            state="readonly"
        )
        status_menu.pack(side=tk.LEFT, padx=5)
        status_menu.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        
        # Student list frame with scrollbar
        self.main_frame = tk.Frame(self.root, bg="#f0f0f0")
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Scrollable frame for student cards
        list_frame = tk.Frame(self.main_frame, bg="#f0f0f0")
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(list_frame, bg="#f0f0f0")
        scrollbar = tk.Scrollbar(list_frame, orient="vertical", command=self.canvas.yview)
        
        self.scrollable_frame = tk.Frame(self.canvas, bg="#f0f0f0")
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Summary frame
        summary_frame = tk.Frame(self.root, bg="#e9ecef", padx=10, pady=10)
        summary_frame.pack(fill=tk.X)
        
        self.summary_var = tk.StringVar(value="Loading...")
        summary_label = tk.Label(
            summary_frame,
            textvariable=self.summary_var,
            font=("Arial", 10, "bold"),
            bg="#e9ecef"
        )
        summary_label.pack()
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def load_students(self):
        """Load and display student cards"""
        # Get students and attendance data
        students = self.db.get_all_students()
        attendance = self.db.get_attendance(self.today)
        
        # Create a dictionary for quick lookup of attendance status
        attendance_dict = {record["student_id"]: record for record in attendance}
        
        # Store data for filtering
        self.students = students
        self.attendance_dict = attendance_dict
        
        # Apply any active filters
        self.apply_filters()
    
    def apply_filters(self):
        """Apply filters to the student list"""
        # Clear existing cards
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        if not self.students:
            empty_label = tk.Label(
                self.scrollable_frame,
                text="No students found in the database.",
                font=("Arial", 14),
                bg="#f0f0f0"
            )
            empty_label.pack(pady=50)
            return
        
        # Filter based on status
        status_filter = self.status_filter.get()
        filtered_students = []
        
        for student in self.students:
            attendance = self.attendance_dict.get(student["id"])
            
            if status_filter == "All":
                filtered_students.append((student, attendance))
            elif status_filter == "Present" and attendance and attendance["status"] == "Present":
                filtered_students.append((student, attendance))
            elif status_filter == "Absent" and attendance and attendance["status"] == "Absent":
                filtered_students.append((student, attendance))
            elif status_filter == "Not Recorded" and (not attendance or attendance["status"] == "Not Recorded"):
                filtered_students.append((student, attendance))
        
        # Create cards for filtered students
        for student, attendance in filtered_students:
            self.create_student_card(student, attendance)
        
        # Update summary
        present_count = sum(1 for s_id, a in self.attendance_dict.items() if a["status"] == "Present")
        absent_count = sum(1 for s_id, a in self.attendance_dict.items() if a["status"] == "Absent")
        not_recorded = len(self.students) - present_count - absent_count
        
        self.summary_var.set(
            f"Total Students: {len(self.students)} | Present: {present_count} | Absent: {absent_count} | Not Recorded: {not_recorded}"
        )
    
    def create_student_card(self, student, attendance):
        """Create a card widget for a student"""
        card = tk.Frame(
            self.scrollable_frame,
            bg="white",
            relief=tk.RAISED,
            bd=1,
            padx=15,
            pady=15
        )
        card.pack(fill=tk.X, pady=5, padx=10)
        
        # Student photo (left)
        photo_frame = tk.Frame(card, bg="#f0f0f0", width=80, height=80)
        photo_frame.pack(side=tk.LEFT, padx=(0, 15))
        photo_frame.pack_propagate(False)
        
        # Load student image or use placeholder
        try:
            img_path = student["image_path"]
            if img_path and os.path.exists(img_path):
                img = Image.open(img_path).resize((70, 70))
                photo = ImageTk.PhotoImage(img)
                
                photo_label = tk.Label(photo_frame, image=photo, bg="#f0f0f0")
                photo_label.image = photo  # Prevent garbage collection
                photo_label.pack(fill=tk.BOTH, expand=True)
            else:
                # Use colored block with initials
                initials = student["name"][0:2].upper() if student["name"] else "ST"
                initials_label = tk.Label(
                    photo_frame,
                    text=initials,
                    font=("Arial", 24, "bold"),
                    bg="#343a40",
                    fg="white"
                )
                initials_label.pack(fill=tk.BOTH, expand=True)
        except Exception:
            # Fallback for any error
            fallback_label = tk.Label(
                photo_frame,
                text="ST",
                font=("Arial", 24, "bold"),
                bg="#343a40",
                fg="white"
            )
            fallback_label.pack(fill=tk.BOTH, expand=True)
        
        # Student info (middle)
        info_frame = tk.Frame(card, bg="white")
        info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        name_label = tk.Label(
            info_frame,
            text=student["name"],
            font=("Arial", 14, "bold"),
            bg="white",
            anchor="w"
        )
        name_label.pack(fill=tk.X, anchor="w")
        
        contact_label = tk.Label(
            info_frame,
            text=f"Contact: {student.get('contact_number', 'N/A')}",
            font=("Arial", 10),
            bg="white",
            anchor="w"
        )
        contact_label.pack(fill=tk.X, anchor="w")
        
        stop_label = tk.Label(
            info_frame,
            text=f"Bus Stop: {student['bus_stop']}",
            font=("Arial", 10),
            bg="white",
            anchor="w"
        )
        stop_label.pack(fill=tk.X, anchor="w")
        
        # Status indicator
        status_frame = tk.Frame(info_frame, bg="white")
        status_frame.pack(fill=tk.X, pady=5)
        
        status_text = "Not Recorded"
        status_color = "#f0f0f0"  # Default gray
        
        if attendance:
            status_text = attendance["status"]
            if attendance["verification_time"]:
                status_text += f" ({attendance['verification_time']})"
                
            if attendance["status"] == "Present":
                status_color = "#28a745"  # Green
                status_text = f"Status: {status_text}"
            elif attendance["status"] == "Absent":
                status_color = "#dc3545"  # Red
                status_text = f"Status: {status_text}"
            else:
                status_text = f"Status: {status_text}"
        else:
            status_text = "Status: Not Recorded"
        
        status_label = tk.Label(
            status_frame,
            text=status_text,
            font=("Arial", 10, "bold"),
            fg=status_color,
            bg="white",
            anchor="w"
        )
        status_label.pack(fill=tk.X)
        
        # Student expectation label
        expectation_text = "Student set to: "
        if attendance and attendance["status"] == "Present":
            expectation_text += "Take the bus today"
            expectation_color = "#28a745"  # Green
        elif attendance and attendance["status"] == "Absent":
            expectation_text += "NOT take the bus today"
            expectation_color = "#dc3545"  # Red
        else:
            expectation_text += "Not confirmed"
            expectation_color = "#6c757d"  # Gray
        
        expectation_label = tk.Label(
            status_frame,
            text=expectation_text,
            font=("Arial", 9),
            fg=expectation_color,
            bg="white",
            anchor="w"
        )
        expectation_label.pack(fill=tk.X)
        
        # Action buttons (right)
        button_frame = tk.Frame(card, bg="white")
        button_frame.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Create buttons with different colors
        present_btn = tk.Button(
            button_frame,
            text="Verify Present",
            command=lambda: self.verify_student(student, "Present"),
            bg="#28a745",
            fg="white",
            padx=10
        )
        present_btn.pack(pady=(0, 5))
        
        absent_btn = tk.Button(
            button_frame,
            text="Mark Absent",
            command=lambda: self.verify_student(student, "Absent"),
            bg="#dc3545",
            fg="white",
            padx=10
        )
        absent_btn.pack()
    
    def verify_student(self, student, status):
        """Verify a student's attendance status"""
        # Update database
        self.db.mark_attendance(student["id"], status, self.today)
        
        # Show confirmation message
        if status == "Present":
            messagebox.showinfo("Verification", f"{student['name']} has been verified as present.")
        else:
            messagebox.showinfo("Verification", f"{student['name']} has been marked as absent.")
        
        # Refresh the student list
        self.load_students()
        
        # Update status
        self.status_var.set(f"{student['name']} marked as {status} at {datetime.datetime.now().strftime('%H:%M:%S')}")
