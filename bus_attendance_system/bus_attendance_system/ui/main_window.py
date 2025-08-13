import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import os
from datetime import datetime
from PIL import Image, ImageTk

# Updated imports to match your project structure
# You might need to adjust these paths based on your actual project structure
from .student_interface import StudentInterface
from .driver_interface import DriverInterface

class MainWindow:
    def __init__(self, root, db):
        self.root = root
        self.db = db
        
        # Create main application window
        self.root.title("Bus Attendance System")
        self.root.geometry("800x600")
        
        # Create a frame for buttons
        self.button_frame = tk.Frame(root, padx=20, pady=20)
        self.button_frame.pack(fill=tk.BOTH, expand=True)
        
        # Center the content
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        self.button_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Title
        title_label = tk.Label(
            self.button_frame,
            text="Bus Attendance System",
            font=("Arial", 24, "bold")
        )
        title_label.pack(pady=20)
        
        # Interface buttons
        student_btn = tk.Button(
            self.button_frame,
            text="Open Student Interface",
            command=self.open_student_interface,
            font=("Arial", 14),
            bg="#4a7abc",
            fg="white",
            padx=20,
            pady=10
        )
        student_btn.pack(pady=10, fill=tk.X)
        
        driver_btn = tk.Button(
            self.button_frame,
            text="Open Driver Interface",
            command=self.open_driver_interface,
            font=("Arial", 14),
            bg="#343a40",
            fg="white",
            padx=20,
            pady=10
        )
        driver_btn.pack(pady=10, fill=tk.X)
        
        # Exit button
        exit_btn = tk.Button(
            self.button_frame,
            text="Exit",
            command=self.root.destroy,
            font=("Arial", 14),
            bg="#dc3545",
            fg="white",
            padx=20,
            pady=10
        )
        exit_btn.pack(pady=20, fill=tk.X)
    
    def open_student_interface(self):
        student_window = tk.Toplevel(self.root)
        StudentInterface(student_window, self.db)
    
    def open_driver_interface(self):
        driver_window = tk.Toplevel(self.root)
        DriverInterface(driver_window, self.db)

# Keep the original main function for standalone usage
def main():
    # This is kept for backward compatibility
    from database.dbhandler import DatabaseHandler
    
    # Create database handler
    db = DatabaseHandler()
    db.add_sample_data()
    
    # Create main application window
    root = tk.Tk()
    app = MainWindow(root, db)
    
    # Start the application
    root.mainloop()
    
    # Clean up
    db.close()

if __name__ == "__main__":
    main()