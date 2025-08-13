import tkinter as tk
from tkinter import ttk, messagebox
import datetime
from tkcalendar import Calendar
import sqlite3
# Add this method to the StudentInterface class

class StudentInterface:
    """Interface for students to mark their attendance"""
    
    def __init__(self, root, db_handler):
        """Initialize the student interface"""
        self.root = root
        self.db = db_handler
        self.today = datetime.datetime.now().strftime("%Y-%m-%d")
        
        # Window setup
        self.root.title("Student Bus Attendance")
        self.root.geometry("800x600")
        self.root.minsize(800, 600)
        
        # Create UI components
        self.create_widgets()
        self.load_students()
    
    def create_widgets(self):
        """Create the interface widgets"""
        # Header
        header_frame = tk.Frame(self.root, bg="#4a7abc", height=80)
        header_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            header_frame,
            text="Student Bus Attendance",
            font=("Arial", 20, "bold"),
            bg="#4a7abc",
            fg="white"
        )
        title_label.pack(pady=15)
        
        date_label = tk.Label(
            header_frame,
            text=f"Today: {self.today}",
            font=("Arial", 12),
            bg="#4a7abc",
            fg="white"
        )
        date_label.pack(pady=(0, 10))
        
        # Main content
        self.main_frame = tk.Frame(self.root, bg="#f0f0f0")
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Student list frame with scrollbar
        list_frame = tk.Frame(self.main_frame, bg="#f0f0f0")
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollable frame for student cards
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
        # Clear existing cards
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # Get students and attendance data
        students = self.db.get_all_students()
        attendance = self.db.get_attendance(self.today)
        
        # Create a dictionary for quick lookup of attendance status
        attendance_dict = {record["student_id"]: record for record in attendance}
        
        if not students:
            empty_label = tk.Label(
                self.scrollable_frame,
                text="No students found in the database.",
                font=("Arial", 14),
                bg="#f0f0f0"
            )
            empty_label.pack(pady=50)
            return
        
        # Create a card for each student
        for student in students:
            self.create_student_card(student, attendance_dict.get(student["id"]))
        
        # Update status bar
        present_count = sum(1 for a in attendance if a["status"] == "Present")
        absent_count = sum(1 for a in attendance if a["status"] == "Absent")
        not_recorded = len(students) - present_count - absent_count
        
        self.status_var.set(
            f"Students: {len(students)} | Present: {present_count} | Absent: {absent_count} | Not Recorded: {not_recorded}"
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
                    bg="#4a7abc",
                    fg="white"
                )
                initials_label.pack(fill=tk.BOTH, expand=True)
        except Exception:
            # Fallback for any error
            fallback_label = tk.Label(
                photo_frame,
                text="ST",
                font=("Arial", 24, "bold"),
                bg="#4a7abc",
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
        
        stop_label = tk.Label(
            info_frame,
            text=f"Bus Stop: {student['bus_stop']}",
            font=("Arial", 10),
            bg="white",
            anchor="w"
        )
        stop_label.pack(fill=tk.X, anchor="w")
        
        # Status display
        status_text = "Not Recorded"
        status_color = "#f0f0f0"  # Default gray
        
        if attendance:
            status_text = f"Status: {attendance['status']}"
            if attendance["verification_time"]:
                status_text += f" ({attendance['verification_time']})"
                
            if attendance["status"] == "Present":
                status_color = "#d4edda"  # Light green
            elif attendance["status"] == "Absent":
                status_color = "#f8d7da"  # Light red
        else:
            status_text = "Status: Not Recorded"
        
        status_frame = tk.Frame(info_frame, bg=status_color, bd=1, relief=tk.SUNKEN)
        status_frame.pack(fill=tk.X, pady=5)
        
        status_label = tk.Label(
            status_frame,
            text=status_text,
            font=("Arial", 10),
            bg=status_color,
            pady=3
        )
        status_label.pack()
        
        # Action buttons (right)
        button_frame = tk.Frame(card, bg="white")
        button_frame.pack(side=tk.RIGHT, padx=(10, 0))
        
        present_btn = ttk.Button(
            button_frame,
            text="I'll Take the Bus",
            command=lambda: self.mark_attendance(student, "Present")
        )
        present_btn.pack(pady=(0, 5))
        
        absent_btn = ttk.Button(
            button_frame,
            text="I Won't Take the Bus",
            command=lambda: self.mark_attendance(student, "Absent")
        )
        absent_btn.pack()
    
    def mark_attendance(self, student, status):
        """Mark a student's attendance status"""
        # Update database
        self.db.mark_attendance(student["id"], status, self.today)
        
        # Show confirmation message
        if status == "Present":
            messagebox.showinfo("Confirmation", f"{student['name']} will take the bus today.")
        else:
            messagebox.showinfo("Confirmation", f"{student['name']} will not take the bus today.")
        
        # Refresh the student list
        self.load_students()
        
        # Update status
        self.status_var.set(f"{student['name']} marked as {status} at {datetime.datetime.now().strftime('%H:%M:%S')}")
