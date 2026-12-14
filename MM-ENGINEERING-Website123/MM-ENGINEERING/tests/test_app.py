import io
import pytest
from app import create_app
from backend.extensions import db
from backend.utils.seed import seed_database


@pytest.fixture
def client():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        seed_database()
        yield app.test_client()
        db.drop_all()


def _extract_csrf(html_bytes: bytes) -> str:
    text = html_bytes.decode("utf-8")
    marker = 'name="csrf_token" value="'
    start = text.find(marker) + len(marker)
    end = text.find('"', start)
    return text[start:end]


def test_public_pages_render(client):
    for route in ["/", "/about", "/hseq", "/services", "/clients", "/careers", "/contact", "/terms", "/privacy", "/sitemap.xml", "/robots.txt"]:
        resp = client.get(route)
        assert resp.status_code == 200, f"Failed route {route}"


def test_arabic_language_switch(client):
    resp = client.get("/set-language/ar?next=/", follow_redirects=True)
    assert resp.status_code == 200
    assert b'dir="rtl"' in resp.data
    assert b'lang="ar"' in resp.data


def test_enquiry_submission_and_validation(client):
    home_page = client.get("/contact")
    csrf = _extract_csrf(home_page.data)

    # Missing fields rejected
    bad = client.post("/api/enquiry", json={"csrf_token": csrf, "name": "Test"})
    assert bad.status_code == 400

    # Valid enquiry succeeds
    ok = client.post("/api/enquiry", json={
        "csrf_token": csrf,
        "website_url": "",
        "name": "Capt. Tariq",
        "mobile": "+971501234567",
        "email": "tariq@example.com",
        "subject": "Ship Repair Enquiry",
        "details": "Need hull plate inspection at Fujairah anchorage.",
    })
    assert ok.status_code == 201
    assert ok.get_json()["ok"] is True


def test_career_pdf_upload_validation(client):
    page = client.get("/careers")
    csrf = _extract_csrf(page.data)

    # Fake non-PDF rejected
    bad = client.post("/api/career", data={
        "csrf_token": csrf,
        "full_name": "Engineer Test",
        "mobile": "+971501234567",
        "email": "eng@example.com",
        "position_applied": "Marine Mechanical Engineer",
        "subject": "Application",
        "details": "8 years experience.",
        "resume": (io.BytesIO(b"not-a-pdf"), "cv.pdf"),
    }, content_type="multipart/form-data")
    assert bad.status_code == 400

    # Valid PDF header accepted
    ok = client.post("/api/career", data={
        "csrf_token": csrf,
        "full_name": "Engineer Test",
        "mobile": "+971501234567",
        "email": "eng@example.com",
        "position_applied": "Marine Mechanical Engineer",
        "subject": "Application",
        "details": "8 years experience.",
        "resume": (io.BytesIO(b"%PDF-1.4 sample resume content"), "cv.pdf"),
    }, content_type="multipart/form-data")
    assert ok.status_code == 201
    assert ok.get_json()["ok"] is True


def test_admin_auth_required(client):
    resp = client.get("/admin/")
    assert resp.status_code == 302
    assert "/admin/login" in resp.headers["Location"]


def test_dedicated_service_detail_urls(client):
    for slug in [
        "industrial-activities",
        "mechanical-items",
        "rigging",
        "ship-repair",
        "ship-conversion",
        "ship-building",
    ]:
        resp = client.get(f"/services/{slug}")
        assert resp.status_code == 200


def test_production_requires_strong_secret_key(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "short")
    with pytest.raises(RuntimeError):
        create_app("production")


def test_admin_login_and_change_password(client):
    login_page = client.get("/admin/login")
    csrf = _extract_csrf(login_page.data)
    resp = client.post("/admin/login", data={
        "csrf_token": csrf,
        "username": "admin",
        "password": "DevOnly!ChangeMe2026",
    }, follow_redirects=True)
    assert resp.status_code == 200
    assert b"Dashboard Overview" in resp.data

    pw_page = client.get("/admin/change-password")
    csrf2 = _extract_csrf(pw_page.data)
    resp2 = client.post("/admin/change-password", data={
        "csrf_token": csrf2,
        "current_password": "DevOnly!ChangeMe2026",
        "new_password": "UpdatedStrongPass!2026",
        "confirm_password": "UpdatedStrongPass!2026",
    }, follow_redirects=True)
    assert resp2.status_code == 200
    assert b"Admin password updated successfully." in resp2.data
