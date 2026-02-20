"""
Firestore CRUD operations — single point of contact with the database.
"""
from firebase_admin import firestore


def get_db():
    """Get Firestore client instance."""
    return firestore.client()


# ── User lookups ────────────────────────────────────────────────
def find_user(collection: str, id_field: str, user_id: str):
    """Find a single user document by their ID field.
    Returns (doc_id, doc_dict) or (None, None).
    """
    db = get_db()
    docs = db.collection(collection).where(id_field, '==', user_id).limit(1).stream()
    doc = next(docs, None)
    if doc:
        return doc.id, doc.to_dict()
    return None, None


def get_all_docs(collection: str) -> list[dict]:
    """Return all documents in a collection as a list of dicts with _id."""
    db = get_db()
    return [{'_id': doc.id, **doc.to_dict()} for doc in db.collection(collection).stream()]


# ── Request operations ──────────────────────────────────────────
def create_request(data: dict) -> str:
    """Insert a new request document. Returns the document ID."""
    db = get_db()
    _, doc_ref = db.collection('requests').add(data)
    return doc_ref.id


def get_request(doc_id: str) -> dict | None:
    """Get a single request by document ID."""
    db = get_db()
    doc = db.collection('requests').document(doc_id).get()
    if doc.exists:
        return {'_id': doc.id, **doc.to_dict()}
    return None


def update_request(doc_id: str, fields: dict):
    """Update specific fields on a request document."""
    db = get_db()
    db.collection('requests').document(doc_id).update(fields)


def get_requests_by_field(field: str, value, order_by: str = None) -> list[dict]:
    """Query requests where field == value."""
    db = get_db()
    query = db.collection('requests').where(field, '==', value)
    results = []
    for doc in query.stream():
        results.append({'_id': doc.id, **doc.to_dict()})
    return results


def get_requests_by_filters(filters: list[tuple]) -> list[dict]:
    """Query requests with multiple (field, op, value) filters.
    Example: [('status', '==', 'pending_hod'), ('role', '==', 'faculty')]
    """
    db = get_db()
    query = db.collection('requests')
    for field, op, value in filters:
        query = query.where(field, op, value)
    return [{'_id': doc.id, **doc.to_dict()} for doc in query.stream()]


def find_request_by_key(key: str):
    """Find a request document by its validation key.
    Returns (doc_id, doc_dict) or (None, None).
    """
    db = get_db()
    doc = next(
        db.collection('requests').where('key', '==', key).limit(1).stream(),
        None
    )
    if doc:
        return doc.id, doc.to_dict()
    return None, None


# ── User management ────────────────────────────────────────────
def add_user(collection: str, data: dict) -> str:
    """Add a user document to a collection. Returns doc ID."""
    db = get_db()
    _, doc_ref = db.collection(collection).add(data)
    return doc_ref.id


def update_user(collection: str, doc_id: str, fields: dict):
    """Update fields on a user document."""
    db = get_db()
    db.collection(collection).document(doc_id).update(fields)
