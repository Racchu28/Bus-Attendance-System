import os
import sys
import tkinter as tk
from tkinter import messagebox
from PIL import Image

# Add relative imports
if __name__ == "__main__":
    # Ensure the project root is in the Python path
    script_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, script_dir)

# Import project modules 
from database.dbhandler import DatabaseHandler
from ui.main_window import MainWindow
from utils.config_settings import Config

def setup_environment():
    """Initialize the application environment."""
    # Create necessary directories
    os.makedirs("assets/images", exist_ok=True)
    os.makedirs("exports", exist_ok=True)
    
    # Initialize database
    db = DatabaseHandler("bus_attendance.db")
    
    # Check if the database has sample data
    if not db.get_all_students():
        create_sample_data(db)
    
    return db

def create_placeholder_image(size=(100, 100), text="AB"):
    """Create a simple placeholder image with initials."""
    from PIL import Image, ImageDraw, ImageFont
    
    # Create a blank image with blue background
    img = Image.new('RGB', size, color=(74, 122, 188))
    draw = ImageDraw.Draw(img)
    
    # Try to load a font, or use default
    try:
        font = ImageFont.truetype("arial.ttf", size[0] // 3)
    except IOError:
        font = ImageFont.load_default()
    
    # Calculate text position
    text_width, text_height = draw.textsize(text, font=font)
    position = ((size[0] - text_width) // 2, (size[1] - text_height) // 2)
    
    # Draw the text
    draw.text(position, text, fill="white", font=font)
    
    return img

def get_initials(name):
    """Get initials from a name."""
    parts = name.split()
    initials = ""
    for part in parts:
        if part:
            initials += part[0].upper()
    return initials[:2]  # Return at most 2 characters

def create_sample_data(db):
    """Create sample data for testing."""
    # Default image path
    images_dir = "assets/images"
    os.makedirs(images_dir, exist_ok=True)
    
    # Sample students
    sample_students = [
        {"name": "Alice Johnson", "bus_stop": "Main Street", "contact": "555-0101"},
        {"name": "Bob Smith", "bus_stop": "Oak Avenue", "contact": "555-0102"},
        {"name": "Charlie Brown", "bus_stop": "Pine Road", "contact": "555-0103"},
        {"name": "Diana Miller", "bus_stop": "Cedar Lane", "contact": "555-0104"},
        {"name": "Evan Wilson", "bus_stop": "Maple Drive", "contact": "555-0105"}
    ]
    
    for i, student in enumerate(sample_students, 1):
        # Create placeholder image for this student
        img_path = os.path.join(images_dir, f"student{i}.png")
        if not os.path.exists(img_path):
            # Generate placeholder with student's initials
            initials = get_initials(student["name"])
            img = create_placeholder_image(size=(100, 100), text=initials)
            img.save(img_path)
        
        # Add student to database
        db.add_student(
            name=student["name"],
            image_path=img_path,
            bus_stop=student["bus_stop"],
            contact_number=student["contact"],
            parent_contact=f"parent-{student['contact']}",
            grade=f"{i+5}"  # Assign some grade
        )
    
    messagebox.showinfo(
        "Sample Data Created",
        "Sample student data has been created for demonstration purposes."
    )

def main():
    """Main application entry point."""
    # Initialize database and setup environment
    dbhandler = setup_environment()
    
    # Create main window
    root = tk.Tk()
    app = MainWindow(root, dbhandler)
    root.mainloop()

if __name__ == "__main__":
    main()