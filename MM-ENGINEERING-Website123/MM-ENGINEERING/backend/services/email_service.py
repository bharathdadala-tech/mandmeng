import logging
from datetime import datetime, timezone
from flask import current_app
from flask_mail import Message
from backend.extensions import mail

logger = logging.getLogger(__name__)


def send_enquiry_email(enquiry) -> tuple[bool, str | None]:
    """Send customer enquiry details to configured recipient via SMTP."""
    recipient = current_app.config.get("CONTACT_RECIPIENT_EMAIL")
    username = current_app.config.get("MAIL_USERNAME")
    password = current_app.config.get("MAIL_PASSWORD")

    if not recipient:
        return False, "CONTACT_RECIPIENT_EMAIL is not configured."

    if not current_app.config.get("MAIL_SUPPRESS_SEND") and (not username or not password):
        return False, "SMTP credentials (MAIL_USERNAME / MAIL_PASSWORD) are not configured."

    submitted_at = (
        enquiry.created_at.strftime("%Y-%m-%d %H:%M:%S UTC")
        if enquiry.created_at
        else datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    )

    msg = Message(
        subject=f"[M&M Engineering Website Enquiry] {enquiry.subject}",
        recipients=[recipient],
        reply_to=enquiry.email,
    )
    msg.body = (
        "New Website Enquiry — M&M Engineering LLC\n"
        "=========================================\n"
        f"Name:       {enquiry.name}\n"
        f"Mobile:     {enquiry.mobile}\n"
        f"Email:      {enquiry.email}\n"
        f"Subject:    {enquiry.subject}\n"
        f"Submitted:  {submitted_at}\n\n"
        "Enquiry Details:\n"
        f"{enquiry.details}\n"
    )
    msg.html = f"""
    <div style="font-family: Arial, sans-serif; color: #092E50; max-width: 640px; border: 1px solid #e2e8f0; border-radius: 8px; overflow: hidden;">
      <div style="background: #092E50; color: #FFFFFF; padding: 18px 24px; border-bottom: 3px solid #C49A45;">
        <h2 style="margin: 0; font-size: 18px;">New Website Enquiry — M&amp;M Engineering LLC</h2>
      </div>
      <div style="padding: 24px; background: #FFFFFF;">
        <table style="width: 100%; border-collapse: collapse; margin-bottom: 16px;">
          <tr><td style="padding: 8px 0; font-weight: bold; width: 140px;">Name:</td><td style="padding: 8px 0;">{enquiry.name}</td></tr>
          <tr><td style="padding: 8px 0; font-weight: bold;">Mobile Number:</td><td style="padding: 8px 0;">{enquiry.mobile}</td></tr>
          <tr><td style="padding: 8px 0; font-weight: bold;">Email Address:</td><td style="padding: 8px 0;">{enquiry.email}</td></tr>
          <tr><td style="padding: 8px 0; font-weight: bold;">Subject:</td><td style="padding: 8px 0;">{enquiry.subject}</td></tr>
          <tr><td style="padding: 8px 0; font-weight: bold;">Submitted At:</td><td style="padding: 8px 0;">{submitted_at}</td></tr>
        </table>
        <div style="background: #F5F7FA; padding: 16px; border-left: 4px solid #C49A45; border-radius: 4px;">
          <p style="margin: 0 0 6px 0; font-weight: bold;">Details:</p>
          <p style="margin: 0; white-space: pre-wrap;">{enquiry.details}</p>
        </div>
      </div>
    </div>
    """

    try:
        mail.send(msg)
        return True, None
    except Exception as exc:
        logger.exception("Failed to send enquiry email")
        return False, str(exc)[:250]


def send_career_notification_email(application) -> tuple[bool, str | None]:
    """Notify HR/management when a career application is submitted."""
    recipient = current_app.config.get("CONTACT_RECIPIENT_EMAIL")
    username = current_app.config.get("MAIL_USERNAME")
    password = current_app.config.get("MAIL_PASSWORD")

    if not recipient or (not current_app.config.get("MAIL_SUPPRESS_SEND") and (not username or not password)):
        return False, "SMTP not configured"

    msg = Message(
        subject=f"[Career Application] {application.position_applied} — {application.full_name}",
        recipients=[recipient],
        reply_to=application.email,
    )
    msg.body = (
        "New Career Application — M&M Engineering LLC\n"
        f"Full Name: {application.full_name}\n"
        f"Mobile:    {application.mobile}\n"
        f"Email:     {application.email}\n"
        f"Position:  {application.position_applied}\n"
        f"Subject:   {application.subject}\n"
        f"Resume:    {application.resume_original_name}\n\n"
        f"Details:\n{application.details}\n"
    )
    try:
        mail.send(msg)
        return True, None
    except Exception as exc:
        logger.exception("Failed to send career notification email")
        return False, str(exc)[:250]
