from urllib.parse import urlparse
from flask import (
    Blueprint,
    render_template,
    request,
    session,
    redirect,
    url_for,
    Response,
    current_app,
    abort,
)
from backend.models import HeroSlide, ServiceItem, ClientLogo, Project, Vacancy

main_bp = Blueprint("main", __name__)


def _active_lang() -> str:
    q_lang = request.args.get("lang")
    if q_lang in ("en", "ar"):
        session["lang"] = q_lang
    return session.get("lang", "en")


@main_bp.route("/set-language/<lang>")
def set_language(lang: str):
    if lang in ("en", "ar"):
        session["lang"] = lang
    next_url = request.args.get("next") or request.referrer or url_for("main.home")
    parsed = urlparse(next_url)
    safe_target = parsed.path or "/"
    if parsed.query:
        safe_target = f"{safe_target}?{parsed.query}"
    return redirect(safe_target)


@main_bp.route("/")
def home():
    _active_lang()
    slides = HeroSlide.query.filter_by(is_active=True).order_by(HeroSlide.sort_order.asc()).all()
    services = ServiceItem.query.filter_by(is_active=True).order_by(ServiceItem.sort_order.asc()).all()
    clients = ClientLogo.query.filter_by(is_active=True).order_by(ClientLogo.sort_order.asc()).all()
    return render_template("home.html", slides=slides, services=services, clients=clients)


@main_bp.route("/about")
def about():
    _active_lang()
    projects = Project.query.filter_by(is_published=True).order_by(Project.created_at.desc()).all()
    return render_template("about.html", projects=projects)


@main_bp.route("/hseq")
def hseq():
    _active_lang()
    return render_template("hseq.html")


@main_bp.route("/services")
def services():
    _active_lang()
    items = ServiceItem.query.filter_by(is_active=True).order_by(ServiceItem.sort_order.asc()).all()
    selected_slug = request.args.get("category", items[0].category_slug if items else "")
    return render_template("services.html", services=items, selected_slug=selected_slug)


@main_bp.route("/services/<slug>")
def service_detail(slug: str):
    _active_lang()
    items = ServiceItem.query.filter_by(is_active=True).order_by(ServiceItem.sort_order.asc()).all()
    matched = next((s for s in items if s.category_slug == slug), None)
    if not matched:
        abort(404)
    return render_template("services.html", services=items, selected_slug=matched.category_slug, active_service=matched)


@main_bp.route("/clients")
def clients():
    _active_lang()
    client_list = ClientLogo.query.filter_by(is_active=True).order_by(ClientLogo.sort_order.asc()).all()
    return render_template("clients.html", clients=client_list)


@main_bp.route("/careers")
def careers():
    _active_lang()
    vacancies = Vacancy.query.filter_by(is_active=True).order_by(Vacancy.created_at.desc()).all()
    selected_position = request.args.get("position", "")
    return render_template("careers.html", vacancies=vacancies, selected_position=selected_position)


@main_bp.route("/contact")
def contact():
    _active_lang()
    prefill_subject = request.args.get("subject", "").strip()
    prefill_service = request.args.get("service", "").strip()
    if prefill_service and not prefill_subject:
        prefill_subject = f"Enquiry: {prefill_service}"
    return render_template(
        "contact.html",
        prefill_subject=prefill_subject,
        prefill_service=prefill_service,
    )


@main_bp.route("/terms")
def terms():
    _active_lang()
    return render_template("legal.html", legal_type="terms")


@main_bp.route("/privacy")
def privacy():
    _active_lang()
    return render_template("legal.html", legal_type="privacy")


@main_bp.route("/sitemap.xml")
def sitemap():
    base = current_app.config.get("SITE_URL", "https://mandmengg.com")
    routes = ["/", "/about", "/hseq", "/services", "/clients", "/careers", "/contact", "/terms", "/privacy"]
    for s in ServiceItem.query.filter_by(is_active=True).all():
        routes.append(f"/services/{s.category_slug}")
    xml_items = "\n".join(
        f"  <url><loc>{base}{r}</loc><changefreq>weekly</changefreq><priority>{'1.0' if r == '/' else '0.8'}</priority></url>"
        for r in routes
    )
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{xml_items}\n</urlset>'
    return Response(xml, mimetype="application/xml")


@main_bp.route("/robots.txt")
def robots():
    base = current_app.config.get("SITE_URL", "https://mandmengg.com")
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin/\n"
        "Disallow: /api/\n"
        f"Sitemap: {base}/sitemap.xml\n"
    )
    return Response(content, mimetype="text/plain")
