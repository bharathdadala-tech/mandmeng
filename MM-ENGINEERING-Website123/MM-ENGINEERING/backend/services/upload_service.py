import os
import uuid
from flask import current_app
from werkzeug.utils import secure_filename

PDF_MAGIC = b"%PDF-"
ZIP_MAGIC = b"PK\x03\x04"  # DOCX files are ZIP archives


def validate_and_save_resume(file_storage) -> tuple[bool, str, str]:
    """
    Validate PDF/DOCX resume by extension, size, and magic bytes.
    Returns (ok, saved_filename_or_error, original_filename).
    """
    if not file_storage or not file_storage.filename:
        return False, "Please attach your resume (PDF or DOCX).", ""

    original_name = secure_filename(file_storage.filename)
    if "." not in original_name:
        return False, "Invalid file name. Only PDF and DOCX files are accepted.", original_name

    ext = original_name.rsplit(".", 1)[1].lower()
    allowed = current_app.config.get("ALLOWED_RESUME_EXTENSIONS", {"pdf", "docx"})
    if ext not in allowed:
        return False, "Unsupported file format. Only PDF and DOCX resumes are accepted.", original_name

    # Read header + measure size safely
    stream = file_storage.stream
    stream.seek(0, os.SEEK_END)
    size_bytes = stream.tell()
    stream.seek(0)

    max_mb = int(current_app.config.get("MAX_RESUME_SIZE_MB", 5))
    if size_bytes == 0:
        return False, "Uploaded file is empty.", original_name
    if size_bytes > max_mb * 1024 * 1024:
        return False, f"Resume exceeds the maximum allowed size of {max_mb} MB.", original_name

    header = stream.read(8)
    stream.seek(0)

    if ext == "pdf" and not header.startswith(PDF_MAGIC):
        return False, "File content does not match a valid PDF document.", original_name
    if ext == "docx" and not header.startswith(ZIP_MAGIC):
        return False, "File content does not match a valid DOCX document.", original_name

    upload_dir = current_app.config["RESUME_UPLOAD_FOLDER"]
    os.makedirs(upload_dir, exist_ok=True)
    unique_name = f"{uuid.uuid4().hex}_{original_name}"
    dest_path = os.path.join(upload_dir, unique_name)
    file_storage.save(dest_path)

    return True, unique_name, original_name


def save_project_image(file_storage) -> tuple[bool, str]:
    """Validate and save an uploaded project image (PNG/JPG/WEBP)."""
    if not file_storage or not file_storage.filename:
        return False, ""
    original_name = secure_filename(file_storage.filename)
    if "." not in original_name:
        return False, "Invalid image filename."
    ext = original_name.rsplit(".", 1)[1].lower()
    if ext not in current_app.config.get("ALLOWED_IMAGE_EXTENSIONS", {"png", "jpg", "jpeg", "webp"}):
        return False, "Unsupported image format. Use PNG, JPG, or WEBP."

    upload_dir = current_app.config["PROJECT_UPLOAD_FOLDER"]
    os.makedirs(upload_dir, exist_ok=True)
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    file_storage.save(os.path.join(upload_dir, unique_name))
    return True, f"uploads/projects/{unique_name}"
