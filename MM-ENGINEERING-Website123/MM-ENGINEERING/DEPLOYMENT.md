# Production & Staging Deployment Guide — M&M Engineering LLC

> **Important:** Deploy to a **staging URL** (e.g., `staging.mandmengg.com`) for management review first. Do not overwrite the existing `https://mandmengg.com/` production site until management approves DNS cutover.

## 1. MySQL Database Setup

```sql
SOURCE database/schema.sql;
CREATE USER 'mm_user'@'127.0.0.1' IDENTIFIED BY 'STRONG_PASSWORD_HERE';
GRANT ALL PRIVILEGES ON mm_engineering.* TO 'mm_user'@'127.0.0.1';
FLUSH PRIVILEGES;
```

## 2. Environment & Application Initialization

1. Copy `.env.example` to `.env` and populate production `SECRET_KEY`, `DB_*`, `MAIL_*`, `ADMIN_INITIAL_PASSWORD`, and `SITE_URL`.
2. Install dependencies in a virtual environment and seed initial data:
   ```bash
   pip install -r requirements.txt
   flask --app app init-db
   flask --app app seed-db
   ```
3. Immediately sign in to `/admin` and verify/rotate the initial admin password.

## 3. Gunicorn + Nginx + HTTPS

Run via Gunicorn behind Nginx:
```bash
gunicorn --workers 3 --bind 127.0.0.1:8000 wsgi:application
```

Configure Nginx to proxy `/` to `127.0.0.1:8000`, serve `/static/` directly with long-lived cache headers, enforce `client_max_body_size 10M;`, and provision TLS certificates using Let's Encrypt (`certbot --nginx -d staging.mandmengg.com`).

## 4. Backups & Rollback Plan

- **Database Backups:** Schedule daily `mysqldump --single-transaction mm_engineering | gzip > backup_$(date +%F).sql.gz` plus off-server retention.
- **Uploads Backups:** Back up `static/uploads/resumes/` and `static/uploads/projects/` daily.
- **Rollback:** Keep the previous hosting/DNS records documented with a lowered TTL (300s) prior to cutover so DNS can be reverted immediately if required.
