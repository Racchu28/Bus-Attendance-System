import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import datetime
from PIL import Image, ImageTk
import os

class DatabaseHandler:
    """Handles all database operations for the bus attendance system"""
    
    def __init__(self, db_path='bus_attendance.db'):
        """Initialize database connection and ensure tables exist"""
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row  # Enable dictionary access to rows
        self.cursor = self.conn.cursor()
        self.setup_database()
        
    def setup_database(self):
        """Create necessary tables if they don't exist"""
        # Students table
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            image_path TEXT,
            bus_stop TEXT,
            contact_number TEXT
        )
        ''')
        
        # Attendance table
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            date TEXT NOT NULL,
            status TEXT DEFAULT 'Not Recorded',
            verification_time TEXT,
            FOREIGN KEY (student_id) REFERENCES students (id)
        )
        ''')
        
        self.conn.commit()
        
    def get_all_students(self):
        """Return all students in the database"""
        self.cursor.execute("SELECT * FROM students")
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_attendance(self, date):
        """Get attendance records for a specific date"""
        self.cursor.execute("""
            SELECT a.*, s.name, s.bus_stop, s.image_path
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            WHERE a.date = ?
        """, (date,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def mark_attendance(self, student_id, status, date):
        """Mark a student as present or absent for a specific date"""
        # Check if record exists
        self.cursor.execute(
            "SELECT id FROM attendance WHERE student_id = ? AND date = ?", 
            (student_id, date)
        )
        record = self.cursor.fetchone()
        
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        
        if record:
            # Update existing record
            self.cursor.execute(
                "UPDATE attendance SET status = ?, verification_time = ? WHERE id = ?",
                (status, current_time, record[0])
            )
        else:
            # Insert new record
            self.cursor.execute(
                "INSERT INTO attendance (student_id, date, status, verification_time) VALUES (?, ?, ?, ?)",
                (student_id, date, status, current_time)
            )
        
        self.conn.commit()
        return True
    
    def add_sample_data(self):
        """Add sample students if none exist"""
        self.cursor.execute("SELECT COUNT(*) FROM students")
        count = self.cursor.fetchone()[0]
        
        if count == 0:
            # Add sample students
            sample_students = [
                ("John Smith", "assets/student1.png", "Main St & 5th Ave", "555-1234"),
                ("Emma Johnson", "assets/student2.png", "Oak Road", "555-2345"),
                ("Michael Brown", "assets/student3.png", "Pine Street", "555-3456"),
                ("Sophia Davis", "assets/student4.png", "Cedar Lane", "555-4567"),
                ("William Wilson", "assets/student5.png", "Maple Drive", "555-5678")
            ]
            
            for student in sample_students:
                self.cursor.execute(
                    "INSERT INTO students (name, image_path, bus_stop, contact_number) VALUES (?, ?, ?, ?)",
                    student
                )
            
            self.conn.commit()
    
    def close(self):
        """Close the database connection"""
        if self.conn:
            self.conn.close()