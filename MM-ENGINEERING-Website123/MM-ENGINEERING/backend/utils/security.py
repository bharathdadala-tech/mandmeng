import hmac
import re
import secrets
from functools import wraps
from flask import session, request, abort, redirect, url_for, flash

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
PHONE_REGEX = re.compile(r"^\+?[0-9\s\-()]{7,20}$")


def get_csrf_token() -> str:
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def validate_csrf_token(submitted_token: str | None) -> bool:
    expected = session.get("_csrf_token")
    if not expected or not submitted_token:
        return False
    return hmac.compare_digest(str(expected), str(submitted_token))


def csrf_protect(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            token = (
                request.headers.get("X-CSRF-Token")
                or request.form.get("csrf_token")
                or (request.get_json(silent=True) or {}).get("csrf_token")
            )
            if not validate_csrf_token(token):
                abort(403, description="Invalid or missing CSRF token.")
        return fn(*args, **kwargs)
    return wrapper


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin_user_id") or session.get("admin_role") != "admin":
            flash("Please sign in to access the administration dashboard.", "warning")
            return redirect(url_for("admin.login", next=request.path))
        return fn(*args, **kwargs)
    return wrapper


def clean_text(value: str | None, max_len: int = 2000) -> str:
    if not value:
        return ""
    return value.strip()[:max_len]


def is_valid_email(email: str) -> bool:
    return bool(email and len(email) <= 150 and EMAIL_REGEX.match(email))


def is_valid_phone(phone: str) -> bool:
    return bool(phone and PHONE_REGEX.match(phone))
