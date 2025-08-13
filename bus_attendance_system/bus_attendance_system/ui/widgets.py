import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os

class StudentCard(tk.Frame):
    """A custom widget to display student information in a card format."""
    
    def __init__(self, parent, student, attendance_status=None, command_confirm=None, command_absent=None):
        """
        Initialize the student card widget.
        
        Args:
            parent: The parent widget
            student: Dictionary containing student information
            attendance_status: Current attendance status (None, 'Present', 'Absent')
            command_confirm: Callback function when confirming presence
            command_absent: Callback function when marking absence
        """
        super().__init__(parent, bg="#ffffff", padx=10, pady=10, relief=tk.RAISED, bd=1)
        
        self.student = student
        self.attendance_status = attendance_status
        self.command_confirm = command_confirm
        self.command_absent = command_absent
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create and arrange widgets within the card."""
        # Photo frame
        photo_frame = tk.Frame(self, width=100, height=100, bg="#f0f0f0")
        photo_frame.pack(side=tk.LEFT, padx=(0, 10))
        photo_frame.pack_propagate(False)  # Maintain size
        
        # Load student photo
        self.photo = self._load_student_photo()
        
        # Display photo
        photo_label = tk.Label(photo_frame, image=self.photo, bg="#f0f0f0")
        photo_label.pack(fill=tk.BOTH, expand=True)
        
        # Info frame
        info_frame = tk.Frame(self, bg="#ffffff")
        info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Student name
        name_label = tk.Label(
            info_frame,
            text=self.student["name"],
            font=("Arial", 14, "bold"),
            bg="#ffffff",
            anchor="w"
        )
        name_label.pack(fill=tk.X, pady=(0, 5))
        
        # Bus stop
        bus_stop_label = tk.Label(
            info_frame,
            text=f"Bus Stop: {self.student['bus_stop']}",
            font=("Arial", 10),
            bg="#ffffff",
            anchor="w"
        )
        bus_stop_label.pack(fill=tk.X)
        
        # Status indicator
        status_color = "#f0f0f0"  # Default gray
        status_text = "Not Recorded"
        
        if self.attendance_status:
            if self.attendance_status.get("status") == "Present":
                status_color = "#ccffcc"  # Green
                status_text = f"Present ({self.attendance_status.get('time', '')})"
            elif self.attendance_status.get("status") == "Absent":
                status_color = "#ffcccc"  # Red
                status_text = f"Absent ({self.attendance_status.get('time', '')})"
        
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
        
        # Button frame
        button_frame = tk.Frame(info_frame, bg="#ffffff")
        button_frame.pack(fill=tk.X, pady=(5, 0))
        
    
        # Confirm button
        confirm_btn = ttk.Button(
            button_frame,
            text="✓ Confirm Present",
            command=self._on_confirm
        )
        confirm_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # Absent button
        absent_btn = ttk.Button(
            button_frame,
            text="✗ Mark Absent",
            command=self._on_absent
        )
        absent_btn.pack(side=tk.LEFT)
    
    def _load_student_photo(self):
        """Load the student's photo or a placeholder."""
        try:
            if self.student["image_path"] and os.path.exists(self.student["image_path"]):
                img = Image.open(self.student["image_path"])
                img = img.resize((80, 80), Image.LANCZOS)
                return ImageTk.PhotoImage(img)
            else:
                # Create placeholder with initials
                img = Image.new('RGB', (80, 80), color=(100, 149, 237))
                return ImageTk.PhotoImage(img)
        except Exception:
            # Fallback
            img = Image.new('RGB', (80, 80), color=(100, 149, 237))
            return ImageTk.PhotoImage(img)
    
    def _on_confirm(self):
        """Handle confirm present button click."""
        if self.command_confirm:
            self.command_confirm(self.student)
    
    def _on_absent(self):
        """Handle mark absent button click."""
        if self.command_absent:
            self.command_absent(self.student)