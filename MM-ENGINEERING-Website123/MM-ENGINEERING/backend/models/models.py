import json
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from backend.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(32), nullable=False, default="admin")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Enquiry(db.Model):
    __tablename__ = "enquiries"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    mobile = db.Column(db.String(40), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    details = db.Column(db.Text, nullable=False)
    service_category = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(32), nullable=False, default="new", index=True)
    email_sent = db.Column(db.Boolean, nullable=False, default=False)
    email_error = db.Column(db.String(255), nullable=True)
    ip_address = db.Column(db.String(45), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)


class Vacancy(db.Model):
    __tablename__ = "vacancies"

    id = db.Column(db.Integer, primary_key=True)
    title_en = db.Column(db.String(160), nullable=False)
    title_ar = db.Column(db.String(160), nullable=False)
    department_en = db.Column(db.String(120), nullable=False)
    department_ar = db.Column(db.String(120), nullable=False)
    location_en = db.Column(db.String(120), nullable=False, default="Port of Fujairah, UAE")
    location_ar = db.Column(db.String(120), nullable=False, default="ميناء الفجيرة، الإمارات العربية المتحدة")
    employment_type = db.Column(db.String(60), nullable=False, default="Full-Time")
    description_en = db.Column(db.Text, nullable=False)
    description_ar = db.Column(db.Text, nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    applications = db.relationship("CareerApplication", backref="vacancy", lazy=True)


class CareerApplication(db.Model):
    __tablename__ = "career_applications"

    id = db.Column(db.Integer, primary_key=True)
    vacancy_id = db.Column(db.Integer, db.ForeignKey("vacancies.id", ondelete="SET NULL"), nullable=True)
    full_name = db.Column(db.String(120), nullable=False)
    mobile = db.Column(db.String(40), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    position_applied = db.Column(db.String(160), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    details = db.Column(db.Text, nullable=False)
    resume_filename = db.Column(db.String(255), nullable=False)
    resume_original_name = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(32), nullable=False, default="received", index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)


class Project(db.Model):
    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)
    title_en = db.Column(db.String(180), nullable=False)
    title_ar = db.Column(db.String(180), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    client_name = db.Column(db.String(150), nullable=True)
    location_en = db.Column(db.String(140), nullable=False, default="Port of Fujairah, UAE")
    location_ar = db.Column(db.String(140), nullable=False, default="ميناء الفجيرة، الإمارات العربية المتحدة")
    summary_en = db.Column(db.Text, nullable=False)
    summary_ar = db.Column(db.Text, nullable=False)
    image_path = db.Column(db.String(255), nullable=True)
    completion_year = db.Column(db.String(10), nullable=True)
    is_published = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)


class HeroSlide(db.Model):
    __tablename__ = "hero_slides"

    id = db.Column(db.Integer, primary_key=True)
    sort_order = db.Column(db.Integer, nullable=False, default=1)
    title_en = db.Column(db.String(180), nullable=False)
    title_ar = db.Column(db.String(180), nullable=False)
    subtitle_en = db.Column(db.Text, nullable=False)
    subtitle_ar = db.Column(db.Text, nullable=False)
    image_path = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)


class ServiceItem(db.Model):
    __tablename__ = "service_items"

    id = db.Column(db.Integer, primary_key=True)
    category_slug = db.Column(db.String(80), unique=True, nullable=False)
    title_en = db.Column(db.String(140), nullable=False)
    title_ar = db.Column(db.String(140), nullable=False)
    summary_en = db.Column(db.Text, nullable=False)
    summary_ar = db.Column(db.Text, nullable=False)
    details_json_en = db.Column(db.Text, nullable=False)
    details_json_ar = db.Column(db.Text, nullable=False)
    icon_name = db.Column(db.String(60), nullable=False, default="cog")
    sort_order = db.Column(db.Integer, nullable=False, default=1)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    def get_details(self, lang: str = "en") -> list:
        raw = self.details_json_ar if lang == "ar" else self.details_json_en
        try:
            return json.loads(raw)
        except Exception:
            return []


class ClientLogo(db.Model):
    __tablename__ = "client_logos"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    logo_path = db.Column(db.String(255), nullable=False)
    sort_order = db.Column(db.Integer, nullable=False, default=1)
    is_active = db.Column(db.Boolean, nullable=False, default=True)


class SiteTranslation(db.Model):
    __tablename__ = "site_translations"

    id = db.Column(db.Integer, primary_key=True)
    key_name = db.Column(db.String(120), unique=True, nullable=False)
    text_en = db.Column(db.Text, nullable=False)
    text_ar = db.Column(db.Text, nullable=False)
    section = db.Column(db.String(60), nullable=False, default="general")
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)
