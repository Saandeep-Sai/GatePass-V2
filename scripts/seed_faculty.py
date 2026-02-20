"""
Seed Faculty Script — Generate 25 synthetic faculty entries using Faker.

Usage:
    python scripts/seed_faculty.py

Requires firebase_config.json in project root.
"""
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import firebase_admin
from firebase_admin import credentials, firestore
from faker import Faker
import bcrypt

fake = Faker('en_IN')

# Initialize Firebase
config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'firebase_config.json')
if not firebase_admin._apps:
    cred = credentials.Certificate(config_path)
    firebase_admin.initialize_app(cred)
db = firestore.client()

DEPARTMENTS = ['CSE', 'CSM', 'ECE', 'EEE', 'ME', 'CE']
DEFAULT_PASSWORD = 'password123'


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def generate_faculty(count: int = 25):
    """Generate synthetic faculty data and insert into Firestore."""
    hashed_pw = hash_password(DEFAULT_PASSWORD)
    created = 0

    for i in range(count):
        dept = DEPARTMENTS[i % len(DEPARTMENTS)]
        name = fake.name()
        faculty_id = f"FAC{2000 + i}"
        email = f"{faculty_id.lower()}@college.edu.in"

        # Check if already exists
        existing = next(
            db.collection('faculty').where('faculty_id', '==', faculty_id).limit(1).stream(),
            None
        )
        if existing:
            print(f"  ⏭ Already exists: {faculty_id} ({name})")
            continue

        faculty_doc = {
            'faculty_id': faculty_id,
            'name': name,
            'department': dept,
            'email': email,
            'password': hashed_pw,
        }

        db.collection('faculty').add(faculty_doc)
        created += 1
        print(f"  ✅ Added: {faculty_id} — {name} ({dept})")

    print(f"\n{'='*50}")
    print(f"Created {created} faculty members")
    print(f"Default login: faculty_id / {DEFAULT_PASSWORD}")
    print(f"Example: FAC2000 / {DEFAULT_PASSWORD}")


def seed_hod():
    """Seed a default HOD account."""
    hashed_pw = hash_password(DEFAULT_PASSWORD)

    existing = next(
        db.collection('hod').where('hod_id', '==', 'HOD001').limit(1).stream(),
        None
    )
    if existing:
        print("  ⏭ HOD already exists")
        return

    hod_doc = {
        'hod_id': 'HOD001',
        'name': 'Dr. S Rao Chintalapudi',
        'department': 'CSM',
        'email': 'hod@college.edu.in',
        'password': hashed_pw,
    }
    db.collection('hod').add(hod_doc)
    print("  ✅ Added HOD: HOD001 — Dr. S Rao Chintalapudi")


def seed_security():
    """Seed a default Security account."""
    hashed_pw = hash_password(DEFAULT_PASSWORD)

    existing = next(
        db.collection('security').where('security_id', '==', 'SEC001').limit(1).stream(),
        None
    )
    if existing:
        print("  ⏭ Security already exists")
        return

    security_doc = {
        'security_id': 'SEC001',
        'name': 'Gate Security',
        'email': 'security@college.edu.in',
        'password': hashed_pw,
    }
    db.collection('security').add(security_doc)
    print("  ✅ Added Security: SEC001 — Gate Security")


if __name__ == '__main__':
    print("🔧 Seeding Faculty Data...")
    print("=" * 50)
    generate_faculty(25)
    print("\n🔧 Seeding HOD Data...")
    print("=" * 50)
    seed_hod()
    print("\n🔧 Seeding Security Data...")
    print("=" * 50)
    seed_security()
    print("\n✅ Seeding complete!")
    print(f"\nLogin credentials:")
    print(f"  HOD:      HOD001 / {DEFAULT_PASSWORD}")
    print(f"  Faculty:  FAC2000 / {DEFAULT_PASSWORD}")
    print(f"  Security: SEC001 / {DEFAULT_PASSWORD}")

