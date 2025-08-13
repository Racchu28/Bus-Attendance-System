import os
import csv
import sqlite3  # Import SQLite3
from datetime import datetime, timedelta
from PIL import Image, ImageTk, ImageDraw, ImageFont



def create_placeholder_image(size=(100, 100), text="AB"):
    """Create a simple placeholder image with initials."""
    # Create a blank image with blue background
    img = Image.new('RGB', size, color=(74, 122, 188))
    draw = ImageDraw.Draw(img)
    
    # Try to load a font, or use default
    try:
        font = ImageFont.truetype("arial.ttf", size[0] // 3)
    except IOError:
        font = ImageFont.load_default()
    
    # Calculate text position for compatibility with different PIL versions
    try:
        text_width, text_height = draw.textsize(text, font=font)
    except AttributeError:
        # For newer PIL versions
        text_width, text_height = draw.textbbox((0, 0), text, font=font)[2:4]
    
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

def connect_db():
    """Connect to the SQLite database and return a connection."""
    conn = sqlite3.connect("database/bus_attendance.db")
    conn.row_factory = sqlite3.Row  # Ensures dictionary-like access
    return conn


def fetch_attendance_records():
    """Fetch attendance records from the database."""
    conn = connect_db()
    cursor = conn.cursor()

    query = """
    SELECT students.id, students.name, attendance.status
    FROM students
    LEFT JOIN attendance ON students.id = attendance.student_id
    """
    cursor.execute(query)
    
    records = [dict(row) for row in cursor.fetchall()]  # Convert rows to dictionaries

    conn.close()
    return records


def resize_image(image_path, size=(100, 100)):
    """Resize an image to the specified size."""
    try:
        img = Image.open(image_path)
        img = img.resize(size, Image.LANCZOS)
        return img
    except Exception as e:
        print(f"Error resizing image {image_path}: {e}")
        return create_placeholder_image(size)





def convert_to_tk_image(pil_image):
    """Convert PIL Image to a Tkinter-compatible PhotoImage."""
    return ImageTk.PhotoImage(pil_image)


def get_date_range(days=7, from_date=None):
    """Get a range of dates."""
    from_date = from_date or datetime.now()
    return [(from_date - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(days)]


def export_to_csv(data, headers, filename):
    """Export data to a CSV file."""
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    with open(filename, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(data)

    return filename




def format_time(time_str):
    """Format time string for display."""
    if not time_str:
        return ""

    try:
        time_obj = datetime.strptime(time_str, "%H:%M:%S")
        return time_obj.strftime("%I:%M %p")  # 12-hour format with AM/PM
    except ValueError:
        return time_str


def calculate_attendance_stats(total_students):
    """Calculate attendance statistics from the database."""
    attendance_records = fetch_attendance_records()  # Fetch data from DB

    present_count = sum(1 for record in attendance_records if record.get("status") == "Present")
    absent_count = sum(1 for record in attendance_records if record.get("status") == "Absent")

    not_recorded = total_students - present_count - absent_count

    return {
        "total": total_students,
        "present": present_count,
        "absent": absent_count,
        "not_recorded": not_recorded,
        "present_percentage": round(present_count / total_students * 100 if total_students > 0 else 0, 1),
        "absent_percentage": round(absent_count / total_students * 100 if total_students > 0 else 0, 1),
        "not_recorded_percentage": round(not_recorded / total_students * 100 if total_students > 0 else 0, 1)
    }
