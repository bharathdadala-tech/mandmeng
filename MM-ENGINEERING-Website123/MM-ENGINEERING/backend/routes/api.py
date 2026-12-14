from flask import Blueprint, request, jsonify, session
from backend.extensions import db, limiter
from backend.models import Enquiry, CareerApplication, Vacancy
from backend.services.email_service import send_enquiry_email, send_career_notification_email
from backend.services.upload_service import validate_and_save_resume
from backend.services.i18n_service import get_translations
from backend.utils.security import csrf_protect, clean_text, is_valid_email, is_valid_phone

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/enquiry", methods=["POST"])
@limiter.limit("10 per minute")
@csrf_protect
def submit_enquiry():
    lang = session.get("lang", "en")
    t = get_translations(lang)
    data = request.get_json(silent=True) if request.is_json else request.form

    # Honeypot spam check
    if clean_text(data.get("website_url"), 100):
        return jsonify({"ok": False, "message": "Spam verification failed."}), 400

    name = clean_text(data.get("name"), 120)
    mobile = clean_text(data.get("mobile"), 40)
    email = clean_text(data.get("email"), 150)
    subject = clean_text(data.get("subject"), 200)
    details = clean_text(data.get("details"), 4000)
    service_category = clean_text(data.get("service_category"), 100) or None

    if not all([name, mobile, email, subject, details]):
        return jsonify({"ok": False, "message": t["err_required"]}), 400
    if not is_valid_email(email):
        return jsonify({"ok": False, "message": t["err_email"]}), 400
    if not is_valid_phone(mobile):
        return jsonify({"ok": False, "message": t["err_phone"]}), 400

    enquiry = Enquiry(
        name=name,
        mobile=mobile,
        email=email,
        subject=subject,
        details=details,
        service_category=service_category,
        status="new",
        ip_address=request.remote_addr,
    )
    db.session.add(enquiry)
    db.session.commit()

    email_sent, email_error = send_enquiry_email(enquiry)
    enquiry.email_sent = email_sent
    enquiry.email_error = email_error
    db.session.commit()

    if email_sent:
        return jsonify({
            "ok": True,
            "email_sent": True,
            "enquiry_id": enquiry.id,
            "message": t["msg_enquiry_success"],
        }), 201

    return jsonify({
        "ok": True,
        "email_sent": False,
        "enquiry_id": enquiry.id,
        "message": t["msg_enquiry_saved_email_warn"],
    }), 201


@api_bp.route("/career", methods=["POST"])
@limiter.limit("10 per minute")
@csrf_protect
def submit_career():
    lang = session.get("lang", "en")
    t = get_translations(lang)

    # Honeypot spam check
    if clean_text(request.form.get("website_url"), 100):
        return jsonify({"ok": False, "message": "Spam verification failed."}), 400

    full_name = clean_text(request.form.get("full_name"), 120)
    mobile = clean_text(request.form.get("mobile"), 40)
    email = clean_text(request.form.get("email"), 150)
    position_applied = clean_text(request.form.get("position_applied"), 160)
    subject = clean_text(request.form.get("subject"), 200)
    details = clean_text(request.form.get("details"), 4000)
    vacancy_id_raw = request.form.get("vacancy_id")

    if not all([full_name, mobile, email, position_applied, subject, details]):
        return jsonify({"ok": False, "message": t["err_required"]}), 400
    if not is_valid_email(email):
        return jsonify({"ok": False, "message": t["err_email"]}), 400
    if not is_valid_phone(mobile):
        return jsonify({"ok": False, "message": t["err_phone"]}), 400

    resume_file = request.files.get("resume")
    ok, saved_or_err, orig_name = validate_and_save_resume(resume_file)
    if not ok:
        return jsonify({"ok": False, "message": saved_or_err}), 400

    vacancy_id = None
    if vacancy_id_raw and vacancy_id_raw.isdigit():
        v = db.session.get(Vacancy, int(vacancy_id_raw))
        if v:
            vacancy_id = v.id

    application = CareerApplication(
        vacancy_id=vacancy_id,
        full_name=full_name,
        mobile=mobile,
        email=email,
        position_applied=position_applied,
        subject=subject,
        details=details,
        resume_filename=saved_or_err,
        resume_original_name=orig_name,
        status="received",
    )
    db.session.add(application)
    db.session.commit()

    send_career_notification_email(application)

    return jsonify({
        "ok": True,
        "application_id": application.id,
        "message": t["msg_career_success"],
    }), 201
