"""
Import Students from ishu.xlsx — Read Excel file, hash passwords, insert into Firestore.

Usage:
    .venv\\Scripts\\Activate.ps1
    python scripts/import_students.py [path_to_xlsx]

If no path is provided, defaults to 'ishu.xlsx' in project root.
Requires firebase_config.json in project root.
"""
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import firebase_admin
from firebase_admin import credentials, firestore
import pandas as pd
import bcrypt

# Initialize Firebase
config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'firebase_config.json')
if not firebase_admin._apps:
    cred = credentials.Certificate(config_path)
    firebase_admin.initialize_app(cred)
db = firestore.client()

DEFAULT_PASSWORD = 'student123'


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def import_students(xlsx_path: str, faculty_id: str = 'FAC2000'):
    """Read student data from ishu.xlsx and insert into Firestore.

    Expected format:
        Row 0: Title row (skipped)
        Row 1: Headers — S.NO., Roll Number, Name
        Row 2+: Student data

    Args:
        xlsx_path: Path to the Excel file
        faculty_id: Default faculty to assign students to
    """
    if not os.path.exists(xlsx_path):
        print(f"❌ File not found: {xlsx_path}")
        return

    print(f"📄 Reading: {xlsx_path}")

    # Read without header, we'll parse manually since row 0 is a title
    df = pd.read_excel(xlsx_path, engine='openpyxl', header=None)
    print(f"   Total rows in file: {len(df)}")

    # Find the header row (contains 'Roll Number' or 'S.NO.')
    header_row = None
    for i in range(min(5, len(df))):
        row_vals = [str(v).lower().strip() for v in df.iloc[i].tolist()]
        if any('roll' in v for v in row_vals) or any('s.no' in v for v in row_vals):
            header_row = i
            break

    if header_row is None:
        header_row = 1  # fallback
        print("   ⚠ Could not auto-detect header row, using row 1")

    headers = [str(v).strip() for v in df.iloc[header_row].tolist()]
    print(f"   Headers (row {header_row}): {[h for h in headers if h != 'nan']}")

    # Identify columns
    roll_col = None
    name_col = None
    for idx, h in enumerate(headers):
        h_lower = h.lower()
        if any(k in h_lower for k in ['roll', 'number', 'rollno', 'reg']):
            roll_col = idx
        elif any(k in h_lower for k in ['name', 'student']):
            name_col = idx

    # If name column not found by header, try the column after roll number
    if roll_col is not None and name_col is None:
        name_col = roll_col + 1

    # If neither found, try positional: col 1 = roll, col 2 = name
    if roll_col is None:
        roll_col = 1
    if name_col is None:
        name_col = 2

    print(f"   Using: Roll Number = col {roll_col}, Name = col {name_col}")

    hashed_pw = hash_password(DEFAULT_PASSWORD)
    created = 0
    skipped = 0

    # Data starts after header row
    for i in range(header_row + 1, len(df)):
        row = df.iloc[i]

        # Get roll number
        roll_val = row.iloc[roll_col] if roll_col < len(row) else None
        if pd.isna(roll_val) or str(roll_val).strip() == '' or str(roll_val) == 'nan':
            continue
        student_id = str(int(roll_val)) if isinstance(roll_val, float) else str(roll_val).strip()

        # Get name
        name_val = row.iloc[name_col] if name_col < len(row) else None
        if pd.isna(name_val) or str(name_val).strip() == '' or str(name_val) == 'nan':
            continue
        name = str(name_val).strip()

        # Skip if looks like a header or total row
        if 'roll' in name.lower() or 'total' in name.lower() or 's.no' in student_id.lower():
            continue

        email = f"{student_id}@college.edu.in"

        # Check if already exists
        existing = next(
            db.collection('students').where('student_id', '==', student_id).limit(1).stream(),
            None
        )
        if existing:
            print(f"  ⏭ Already exists: {student_id} ({name})")
            skipped += 1
            continue

        student_doc = {
            'student_id': student_id,
            'name': name,
            'department': 'CSM',
            'year': '3',
            'email': email,
            'password': hashed_pw,
            'faculty_id': faculty_id,
        }

        db.collection('students').add(student_doc)
        created += 1
        print(f"  ✅ Added: {student_id} — {name}")

    print(f"\n{'='*50}")
    print(f"Created: {created} | Skipped: {skipped}")
    print(f"\nDefault login: <roll_number> / {DEFAULT_PASSWORD}")
    if created > 0:
        print(f"Example: {student_id} / {DEFAULT_PASSWORD}")


if __name__ == '__main__':
    xlsx_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        'ishu.xlsx'
    )

    print("🔧 Student Import Script")
    print("=" * 50)
    import_students(xlsx_path)
