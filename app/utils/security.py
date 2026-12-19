import os
import re
import uuid
import hashlib
import secrets
from datetime import datetime, timezone, timedelta
from werkzeug.utils import secure_filename
from app.extensions import db
from app.models import PasswordResetToken, User

ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}


def allowed_file(filename):
    if not filename or '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def generate_safe_filename(original_filename):
    """
    Prevents path traversal and filename collisions by prefixing with a UUID
    and sanitizing the base name.
    """
    cleaned = secure_filename(original_filename)
    if not cleaned:
        cleaned = "dataset"
    unique_id = uuid.uuid4().hex[:12]
    name, ext = os.path.splitext(cleaned)
    return f"{name}_{unique_id}{ext.lower()}"


def validate_file_security(file_storage, max_size_bytes=16 * 1024 * 1024):
    """
    Validates file extension and basic magic bytes/header content.
    Returns (is_valid, error_message).
    """
    if not file_storage or not file_storage.filename:
        return False, "No file was selected."

    if not allowed_file(file_storage.filename):
        return False, "Invalid file format. Only CSV (.csv) and Excel (.xlsx, .xls) files are allowed."

    # Check content length if available
    file_storage.seek(0, os.SEEK_END)
    size = file_storage.tell()
    file_storage.seek(0)

    if size > max_size_bytes:
        return False, f"File exceeds the maximum allowed size of {max_size_bytes // (1024 * 1024)}MB."

    if size == 0:
        return False, "The uploaded file is empty."

    # Validate header signature to prevent executable file disguises
    header = file_storage.read(512)
    file_storage.seek(0)

    # Windows PE / executable check
    if header.startswith(b'MZ'):
        return False, "Executable files cannot be uploaded."

    # ELF binary check
    if header.startswith(b'\x7fELF'):
        return False, "Binary executable files cannot be uploaded."

    return True, None


def hash_token(raw_token):
    return hashlib.sha256(raw_token.encode('utf-8')).hexdigest()


def generate_reset_token(user, expires_in_minutes=60):
    """
    Creates a secure, time-limited password reset token.
    Stores the SHA256 hash in the database to prevent database leakage exploits.
    """
    raw_token = secrets.token_urlsafe(32)
    token_hashed = hash_token(raw_token)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=expires_in_minutes)

    reset_record = PasswordResetToken(
        user_id=user.id,
        token_hash=token_hashed,
        expires_at=expires_at,
        used=False
    )
    db.session.add(reset_record)
    db.session.commit()

    return raw_token


def verify_reset_token(raw_token):
    """
    Verifies a reset token. Returns user if valid, else None.
    """
    if not raw_token:
        return None
    token_hashed = hash_token(raw_token)
    token_record = PasswordResetToken.query.filter_by(token_hash=token_hashed).first()
    if token_record and token_record.is_valid():
        return db.session.get(User, token_record.user_id), token_record
    return None, None


def get_client_ip(request):
    """Safely extract remote client IP address."""
    x_forwarded_for = request.headers.get('X-Forwarded-For')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.remote_addr or '127.0.0.1'


def is_strong_password(password):
    """
    Enforces strong password rules:
    - At least 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one number
    - At least one special symbol
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter (A-Z)."
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter (a-z)."
    if not re.search(r'\d', password):
        return False, "Password must contain at least one digit (0-9)."
    if not re.search(r'[!@#$%^&*(),.?":{}|<>\-_]', password):
        return False, "Password must contain at least one special character (!@#$%^&* etc.)."
    return True, None
