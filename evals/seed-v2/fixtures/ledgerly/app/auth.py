import hashlib
import hmac
import os
import secrets
import time

ITERATIONS = 210_000
SESSION_SECONDS = 8 * 3600


class Unauthorized(Exception):
    pass


def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return salt, digest


def create_user(conn, email, password):
    salt, digest = hash_password(password)
    cur = conn.execute(
        "INSERT INTO users (email, password_salt, password_hash) VALUES (?, ?, ?)",
        (email, salt, digest),
    )
    conn.commit()
    return cur.lastrowid


def login(conn, email, password, now=None):
    now = now or int(time.time())
    row = conn.execute(
        "SELECT id, password_salt, password_hash FROM users WHERE email = ?", (email,)
    ).fetchone()
    if row is None:
        hash_password(password)  # equalize timing for unknown users
        raise Unauthorized("invalid credentials")
    _, digest = hash_password(password, row["password_salt"])
    if not hmac.compare_digest(digest, row["password_hash"]):
        raise Unauthorized("invalid credentials")
    token = secrets.token_urlsafe(32)
    conn.execute(
        "INSERT INTO sessions (token, user_id, expires_at) VALUES (?, ?, ?)",
        (token, row["id"], now + SESSION_SECONDS),
    )
    conn.commit()
    return token


def authenticate(conn, token, now=None):
    now = now or int(time.time())
    if not token:
        raise Unauthorized("missing token")
    row = conn.execute(
        "SELECT user_id, expires_at FROM sessions WHERE token = ?", (token,)
    ).fetchone()
    if row is None or row["expires_at"] < now:
        raise Unauthorized("invalid or expired session")
    return row["user_id"]
