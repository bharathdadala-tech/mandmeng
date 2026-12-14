# M&M Engineering LLC — Corporate Website

Official bilingual (English / Arabic RTL) web platform for **M&M Engineering LLC** (Port of Fujairah, UAE), built with Python Flask, SQLAlchemy, MySQL, and responsive HTML5/CSS3/JS.

## Quick Local Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your SECRET_KEY, MySQL credentials, and Gmail SMTP App Password
flask --app app init-db
flask --app app seed-db
python3 app.py
```

Visit `http://127.0.0.1:5000` (and `/admin` for the Administration Dashboard).

## Gmail SMTP Configuration

1. Enable **2-Step Verification** on the Google account used for sending notifications.
2. Generate a **Google App Password** (16 characters) under *Google Account → Security → App Passwords*.
3. Set in `.env`:
   - `MAIL_SERVER=smtp.gmail.com`
   - `MAIL_PORT=587`
   - `MAIL_USE_TLS=true`
   - `MAIL_USERNAME=your-sender@gmail.com`
   - `MAIL_PASSWORD=your-16-char-app-password`
   - `CONTACT_RECIPIENT_EMAIL=technical@mandmengg.com`

Never commit `.env` or hardcode passwords in source code.

## Running Tests

```bash
pytest -v
```
