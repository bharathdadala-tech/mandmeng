import os
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    send_from_directory,
    current_app,
    abort,
)
from sqlalchemy import or_
from backend.extensions import db, limiter
from backend.models import (
    User,
    Enquiry,
    CareerApplication,
    Vacancy,
    Project,
    HeroSlide,
    ServiceItem,
    ClientLogo,
    SiteTranslation,
)
from backend.services.upload_service import save_project_image
from backend.services.i18n_service import TRANSLATIONS
from backend.utils.security import admin_required, csrf_protect, clean_text

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("15 per minute", methods=["POST"])
@csrf_protect
def login():
    if session.get("admin_user_id") and session.get("admin_role") == "admin":
        return redirect(url_for("admin.dashboard"))

    if request.method == "POST":
        username = clean_text(request.form.get("username"), 80)
        password = request.form.get("password", "")
        user = User.query.filter(
            or_(User.username == username, User.email == username)
        ).first()
        if user and user.is_active and user.role == "admin" and user.check_password(password):
            session.permanent = True
            session["admin_user_id"] = user.id
            session["admin_username"] = user.username
            session["admin_role"] = user.role
            next_url = request.args.get("next") or url_for("admin.dashboard")
            if not next_url.startswith("/admin"):
                next_url = url_for("admin.dashboard")
            return redirect(next_url)
        flash("Invalid username or password.", "danger")

    return render_template("admin/login.html")


@admin_bp.route("/logout", methods=["POST"])
@csrf_protect
def logout():
    session.pop("admin_user_id", None)
    session.pop("admin_username", None)
    session.pop("admin_role", None)
    flash("You have been signed out.", "info")
    return redirect(url_for("admin.login"))


@admin_bp.route("/")
@admin_required
def dashboard():
    stats = {
        "total_enquiries": Enquiry.query.count(),
        "new_enquiries": Enquiry.query.filter_by(status="new").count(),
        "applications": CareerApplication.query.count(),
        "active_vacancies": Vacancy.query.filter_by(is_active=True).count(),
        "projects": Project.query.count(),
        "clients": ClientLogo.query.filter_by(is_active=True).count(),
        "slides": HeroSlide.query.filter_by(is_active=True).count(),
    }
    recent_enquiries = Enquiry.query.order_by(Enquiry.created_at.desc()).limit(6).all()
    recent_applications = CareerApplication.query.order_by(CareerApplication.created_at.desc()).limit(5).all()
    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_enquiries=recent_enquiries,
        recent_applications=recent_applications,
    )


@admin_bp.route("/enquiries", methods=["GET", "POST"])
@admin_required
@csrf_protect
def enquiries():
    if request.method == "POST":
        enq_id = request.form.get("enquiry_id", type=int)
        new_status = request.form.get("status", "")
        if enq_id and new_status in ("new", "in_progress", "resolved", "archived"):
            enq = db.session.get(Enquiry, enq_id)
            if enq:
                enq.status = new_status
                db.session.commit()
                flash("Enquiry status updated.", "success")
        return redirect(url_for("admin.enquiries"))

    q = clean_text(request.args.get("q"), 120)
    status_filter = clean_text(request.args.get("status"), 32)
    query = Enquiry.query
    if status_filter in ("new", "in_progress", "resolved", "archived"):
        query = query.filter_by(status=status_filter)
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(
                Enquiry.name.ilike(like),
                Enquiry.email.ilike(like),
                Enquiry.subject.ilike(like),
                Enquiry.details.ilike(like),
            )
        )
    items = query.order_by(Enquiry.created_at.desc()).all()
    return render_template("admin/enquiries.html", enquiries=items, q=q, status_filter=status_filter)


@admin_bp.route("/careers", methods=["GET", "POST"])
@admin_required
@csrf_protect
def careers():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "update_application":
            app_id = request.form.get("application_id", type=int)
            new_status = request.form.get("status", "")
            if app_id and new_status in ("received", "shortlisted", "interviewed", "rejected"):
                item = db.session.get(CareerApplication, app_id)
                if item:
                    item.status = new_status
                    db.session.commit()
                    flash("Application status updated.", "success")
        elif action == "create_vacancy":
            v = Vacancy(
                title_en=clean_text(request.form.get("title_en"), 160),
                title_ar=clean_text(request.form.get("title_ar"), 160) or clean_text(request.form.get("title_en"), 160),
                department_en=clean_text(request.form.get("department_en"), 120),
                department_ar=clean_text(request.form.get("department_ar"), 120) or clean_text(request.form.get("department_en"), 120),
                employment_type=clean_text(request.form.get("employment_type"), 60) or "Full-Time",
                description_en=clean_text(request.form.get("description_en"), 2000),
                description_ar=clean_text(request.form.get("description_ar"), 2000) or clean_text(request.form.get("description_en"), 2000),
                is_active=True,
            )
            if v.title_en and v.department_en and v.description_en:
                db.session.add(v)
                db.session.commit()
                flash("Vacancy published.", "success")
        elif action == "toggle_vacancy":
            vid = request.form.get("vacancy_id", type=int)
            v = db.session.get(Vacancy, vid) if vid else None
            if v:
                v.is_active = not v.is_active
                db.session.commit()
                flash("Vacancy visibility updated.", "success")
        return redirect(url_for("admin.careers"))

    applications = CareerApplication.query.order_by(CareerApplication.created_at.desc()).all()
    vacancies = Vacancy.query.order_by(Vacancy.created_at.desc()).all()
    return render_template("admin/careers.html", applications=applications, vacancies=vacancies)


@admin_bp.route("/resumes/<path:filename>")
@admin_required
def download_resume(filename):
    resume_dir = current_app.config["RESUME_UPLOAD_FOLDER"]
    safe_path = os.path.basename(filename)
    if not os.path.exists(os.path.join(resume_dir, safe_path)):
        abort(404)
    return send_from_directory(resume_dir, safe_path, as_attachment=True)


@admin_bp.route("/projects", methods=["GET", "POST"])
@admin_required
@csrf_protect
def projects():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "create_project":
            img_path = None
            file = request.files.get("image")
            if file and file.filename:
                ok, res = save_project_image(file)
                if ok:
                    img_path = res
                else:
                    flash(res, "danger")
                    return redirect(url_for("admin.projects"))

            p = Project(
                title_en=clean_text(request.form.get("title_en"), 180),
                title_ar=clean_text(request.form.get("title_ar"), 180) or clean_text(request.form.get("title_en"), 180),
                category=clean_text(request.form.get("category"), 80) or "Ship Repair",
                client_name=clean_text(request.form.get("client_name"), 150) or None,
                completion_year=clean_text(request.form.get("completion_year"), 10) or None,
                summary_en=clean_text(request.form.get("summary_en"), 2000),
                summary_ar=clean_text(request.form.get("summary_ar"), 2000) or clean_text(request.form.get("summary_en"), 2000),
                image_path=img_path,
                is_published=True,
            )
            if p.title_en and p.summary_en:
                db.session.add(p)
                db.session.commit()
                flash("Project added to portfolio.", "success")
        elif action == "toggle_project":
            pid = request.form.get("project_id", type=int)
            p = db.session.get(Project, pid) if pid else None
            if p:
                p.is_published = not p.is_published
                db.session.commit()
                flash("Project status updated.", "success")
        elif action == "delete_project":
            pid = request.form.get("project_id", type=int)
            p = db.session.get(Project, pid) if pid else None
            if p:
                db.session.delete(p)
                db.session.commit()
                flash("Project removed.", "info")
        return redirect(url_for("admin.projects"))

    items = Project.query.order_by(Project.created_at.desc()).all()
    return render_template("admin/projects.html", projects=items)


@admin_bp.route("/slides", methods=["GET", "POST"])
@admin_required
@csrf_protect
def slides():
    if request.method == "POST":
        slide_id = request.form.get("slide_id", type=int)
        slide = db.session.get(HeroSlide, slide_id) if slide_id else None
        if slide:
            slide.title_en = clean_text(request.form.get("title_en"), 180) or slide.title_en
            slide.title_ar = clean_text(request.form.get("title_ar"), 180) or slide.title_ar
            slide.subtitle_en = clean_text(request.form.get("subtitle_en"), 500) or slide.subtitle_en
            slide.subtitle_ar = clean_text(request.form.get("subtitle_ar"), 500) or slide.subtitle_ar
            slide.is_active = request.form.get("is_active") == "on"
            db.session.commit()
            flash("Homepage slide updated.", "success")
        return redirect(url_for("admin.slides"))

    items = HeroSlide.query.order_by(HeroSlide.sort_order.asc()).all()
    return render_template("admin/slides.html", slides=items)


@admin_bp.route("/content", methods=["GET", "POST"])
@admin_required
@csrf_protect
def content():
    if request.method == "POST":
        key_name = clean_text(request.form.get("key_name"), 120)
        text_en = clean_text(request.form.get("text_en"), 4000)
        text_ar = clean_text(request.form.get("text_ar"), 4000)
        if key_name in TRANSLATIONS["en"] and text_en and text_ar:
            row = SiteTranslation.query.filter_by(key_name=key_name).first()
            if not row:
                row = SiteTranslation(key_name=key_name, text_en=text_en, text_ar=text_ar, section="custom")
                db.session.add(row)
            else:
                row.text_en = text_en
                row.text_ar = text_ar
            db.session.commit()
            flash(f"Updated bilingual content for '{key_name}'.", "success")
        return redirect(url_for("admin.content"))

    editable_keys = [
        "home_intro_title",
        "home_intro_p1",
        "home_intro_p2",
        "vision_text",
        "mission_text",
        "md_quote",
        "facilities_desc",
    ]
    overrides = {r.key_name: r for r in SiteTranslation.query.all()}
    rows = []
    for k in editable_keys:
        ov = overrides.get(k)
        rows.append({
            "key_name": k,
            "text_en": ov.text_en if ov else TRANSLATIONS["en"].get(k, ""),
            "text_ar": ov.text_ar if ov else TRANSLATIONS["ar"].get(k, ""),
        })
    services = ServiceItem.query.order_by(ServiceItem.sort_order.asc()).all()
    clients = ClientLogo.query.order_by(ClientLogo.sort_order.asc()).all()
    return render_template("admin/content.html", rows=rows, services=services, clients=clients)


@admin_bp.route("/change-password", methods=["GET", "POST"])
@admin_required
@csrf_protect
def change_password():
    if request.method == "POST":
        current_pw = request.form.get("current_password", "")
        new_pw = request.form.get("new_password", "")
        confirm_pw = request.form.get("confirm_password", "")
        user = db.session.get(User, session["admin_user_id"])

        if not user or not user.check_password(current_pw):
            flash("Current password is incorrect.", "danger")
        elif len(new_pw) < 8:
            flash("New password must be at least 8 characters long.", "danger")
        elif new_pw != confirm_pw:
            flash("New password and confirmation do not match.", "danger")
        else:
            user.set_password(new_pw)
            db.session.commit()
            flash("Admin password updated successfully.", "success")
            return redirect(url_for("admin.change_password"))

    return render_template("admin/change_password.html")
