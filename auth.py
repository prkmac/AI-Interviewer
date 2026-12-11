"""SQLite-backed authentication, account creation, and demo session helpers."""

from contextlib import contextmanager
import hashlib
import hmac
import re
import secrets
import sqlite3
import time
from pathlib import Path

DB_PATH = Path(__file__).with_name("auth.db")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PBKDF2_ITERATIONS = 200_000
SESSION_TTL_SECONDS = 7 * 24 * 60 * 60

DEMO_USER = {
    "id": 0,
    "full_name": "HR Demo Guest",
    "email": "demo@ai-interviewer.local",
    "is_demo": True,
}


@contextmanager
def _get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_auth_db() -> None:
    """Create users and sessions tables if they do not exist yet."""
    with _get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at INTEGER NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                created_at INTEGER NOT NULL,
                expires_at INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """
        )


def _normalize_email(email: str) -> str:
    return (email or "").strip().lower()


def _hash_password(password: str, salt_hex: str | None = None) -> tuple[str, str]:
    if salt_hex is None:
        salt = secrets.token_bytes(16)
        salt_hex = salt.hex()
    else:
        salt = bytes.fromhex(salt_hex)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS,
    )
    return salt_hex, digest.hex()


def _verify_password(password: str, salt_hex: str, expected_hash_hex: str) -> bool:
    _, actual_hash_hex = _hash_password(password, salt_hex)
    return hmac.compare_digest(actual_hash_hex, expected_hash_hex)


def validate_signup_inputs(
    full_name: str,
    email: str,
    password: str,
    confirm_password: str,
) -> tuple[bool, str]:
    """Validate account creation fields and return (is_valid, error_message)."""
    clean_name = " ".join((full_name or "").split())
    clean_email = _normalize_email(email)

    if len(clean_name) < 2 or len(clean_name) > 60:
        return False, "Please enter your full name (2 to 60 characters)."
    if not EMAIL_PATTERN.match(clean_email):
        return False, "Please enter a valid email address."
    if len(password or "") < 8:
        return False, "Password must be at least 8 characters long."
    if not any(ch.isalpha() for ch in password) or not any(ch.isdigit() for ch in password):
        return False, "Password must include at least one letter and one number."
    if password != confirm_password:
        return False, "Passwords do not match. Please re-enter them."
    return True, ""


def register_user(
    full_name: str,
    email: str,
    password: str,
    confirm_password: str,
) -> tuple[bool, str, dict | None]:
    """Create a new user account and return (success, message, user_dict)."""
    init_auth_db()
    valid, error_msg = validate_signup_inputs(full_name, email, password, confirm_password)
    if not valid:
        return False, error_msg, None

    clean_name = " ".join((full_name or "").split())
    clean_email = _normalize_email(email)
    salt_hex, hash_hex = _hash_password(password)
    now = int(time.time())

    try:
        with _get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO users (full_name, email, password_salt, password_hash, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (clean_name, clean_email, salt_hex, hash_hex, now),
            )
            user_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists. Please sign in instead.", None

    user = {
        "id": user_id,
        "full_name": clean_name,
        "email": clean_email,
        "is_demo": False,
    }
    return True, "Account created successfully.", user


def authenticate_user(email: str, password: str) -> tuple[bool, str, dict | None]:
    """Verify email and password against stored credentials."""
    init_auth_db()
    clean_email = _normalize_email(email)
    if not clean_email or not password:
        return False, "Please enter both your email address and password.", None
    if not EMAIL_PATTERN.match(clean_email):
        return False, "Please enter a valid email address.", None

    with _get_connection() as conn:
        row = conn.execute(
            "SELECT id, full_name, email, password_salt, password_hash FROM users WHERE email = ?",
            (clean_email,),
        ).fetchone()

    if row is None:
        return False, "Invalid email or password.", None
    if not _verify_password(password, row["password_salt"], row["password_hash"]):
        return False, "Invalid email or password.", None

    user = {
        "id": row["id"],
        "full_name": row["full_name"],
        "email": row["email"],
        "is_demo": False,
    }
    return True, "Signed in successfully.", user


def create_session(user_id: int) -> str:
    """Create a persistent opaque session token for an authenticated user."""
    init_auth_db()
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    expires_at = now + SESSION_TTL_SECONDS

    with _get_connection() as conn:
        conn.execute("DELETE FROM sessions WHERE expires_at < ?", (now,))
        conn.execute(
            "INSERT INTO sessions (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
            (token, user_id, now, expires_at),
        )
    return token


def get_user_by_session(token: str) -> dict | None:
    """Look up an active non-expired session token and return its user dict."""
    if not token:
        return None
    init_auth_db()
    now = int(time.time())

    with _get_connection() as conn:
        row = conn.execute(
            """
            SELECT u.id, u.full_name, u.email
            FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token = ? AND s.expires_at >= ?
            """,
            (token, now),
        ).fetchone()

    if row is None:
        return None
    return {
        "id": row["id"],
        "full_name": row["full_name"],
        "email": row["email"],
        "is_demo": False,
    }


def delete_session(token: str | None) -> None:
    """Invalidate a session token on sign-out."""
    if not token:
        return
    init_auth_db()
    with _get_connection() as conn:
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))


def get_demo_user() -> dict:
    """Return the virtual HR demo account profile."""
    return dict(DEMO_USER)
