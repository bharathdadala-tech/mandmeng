import json
import os
from backend.extensions import db
from backend.models import User, HeroSlide, ServiceItem, ClientLogo, Vacancy


def seed_database():
    """Idempotent seed of verified M&M Engineering LLC data."""
    # 1. Admin User (requires explicit ADMIN_INITIAL_PASSWORD in production)
    admin_username = os.environ.get("ADMIN_USERNAME", "admin")
    admin_email = os.environ.get("ADMIN_EMAIL", "admin@mandmengg.com")
    admin_password = os.environ.get("ADMIN_INITIAL_PASSWORD")

    if not User.query.filter_by(username=admin_username).first():
        if not admin_password:
            env_name = os.environ.get("FLASK_ENV", "development")
            if env_name == "production":
                raise RuntimeError(
                    "ADMIN_INITIAL_PASSWORD environment variable must be set before seeding in production."
                )
            admin_password = "DevOnly!ChangeMe2026"
        admin = User(username=admin_username, email=admin_email, role="admin", is_active=True)
        admin.set_password(admin_password)
        db.session.add(admin)

    # 2. Hero Slides (5 slides)
    if HeroSlide.query.count() == 0:
        slides = [
            HeroSlide(
                sort_order=1,
                title_en="Marine Engineering Excellence",
                title_ar="التميز في الهندسة البحرية",
                subtitle_en="Professional ship repair, maintenance and marine engineering solutions across UAE ports and anchorages.",
                subtitle_ar="حلول احترافية لإصلاح وصيانة السفن والهندسة البحرية في موانئ ومراسي الإمارات.",
                image_path="images/hero-1.webp",
                is_active=True,
            ),
            HeroSlide(
                sort_order=2,
                title_en="Industrial Engineering Solutions",
                title_ar="حلول الهندسة الصناعية",
                subtitle_en="Fabrication, installation, mechanical repairs, and C.S, S.S & HDPE pipeline works.",
                subtitle_ar="التصنيع والتركيب والإصلاحات الميكانيكية وتمديدات الأنابيب الصناعية.",
                image_path="images/hero-2.webp",
                is_active=True,
            ),
            HeroSlide(
                sort_order=3,
                title_en="Ship Repair and Conversion",
                title_ar="إصلاح وتحويل السفن",
                subtitle_en="Reliable marine repair, refurbishment, double hull conversion, and FSO/FPSO vessel conversion services.",
                subtitle_ar="خدمات موثوقة لإصلاح السفن وتجديدها وتحويل الناقلات إلى FSO/FPSO.",
                image_path="images/hero-3.webp",
                is_active=True,
            ),
            HeroSlide(
                sort_order=4,
                title_en="Quality, Safety and Reliability",
                title_ar="الجودة والسلامة والموثوقية",
                subtitle_en="Committed to international quality and occupational safety standards — ISO 9001:2015 & ISO 45001:2018.",
                subtitle_ar="ملتزمون بالمعايير الدولية للجودة والسلامة المهنية وفق ISO 9001:2015 وISO 45001:2018.",
                image_path="images/hero-4.webp",
                is_active=True,
            ),
            HeroSlide(
                sort_order=5,
                title_en="24/7 Marine Engineering Support",
                title_ar="دعم هندسي بحري على مدار الساعة",
                subtitle_en="100 experienced technical personnel and a 2,000 m² workshop inside the Port of Fujairah.",
                subtitle_ar="100 مختص فني وورشة بمساحة 2,000 متر مربع داخل ميناء الفجيرة لخدمتكم 24/7.",
                image_path="images/hero-5.webp",
                is_active=True,
            ),
        ]
        db.session.add_all(slides)

    # 3. Services (6 core categories with exact sub-activities from Section 9)
    if ServiceItem.query.count() == 0:
        services = [
            ServiceItem(
                category_slug="industrial-activities",
                title_en="Industrial Activities",
                title_ar="الأنشطة الصناعية",
                summary_en="Custom steel fabrication, installation, and industrial pipeline engineering in Carbon Steel, Stainless Steel, and HDPE.",
                summary_ar="تصنيع وتركيب الهياكل الفولاذية والخزانات وتمديدات أنابيب النفط والكيماويات والمياه والبخار.",
                details_json_en=json.dumps([
                    "Structural items",
                    "Sheds",
                    "Tanks",
                    "Platforms",
                    "Oil pipelines",
                    "Chemical pipelines",
                    "Water pipelines",
                    "Steam pipelines",
                ]),
                details_json_ar=json.dumps([
                    "العناصر الإنشائية الفولاذية",
                    "المستودعات والمظلات الصناعية",
                    "تصنيع وإصلاح الخزانات",
                    "المنصات الصناعية",
                    "خطوط أنابيب النفط",
                    "خطوط أنابيب الكيماويات",
                    "خطوط أنابيب المياه",
                    "خطوط أنابيب البخار",
                ]),
                icon_name="industry",
                sort_order=1,
            ),
            ServiceItem(
                category_slug="mechanical-items",
                title_en="Mechanical Items",
                title_ar="الأعمال الميكانيكية",
                summary_en="Supply, installation, repair, and overhauling of marine & industrial pumps, valves, boilers, coolers, and furnaces.",
                summary_ar="توريد وتركيب وإصلاح وصيانة المضخات والصمامات والغلايات والمبردات والمكثفات والأفران.",
                details_json_en=json.dumps([
                    "Pump supply and installation",
                    "Pump repair and overhauling",
                    "Valve repair",
                    "Boiler repairs",
                    "Boiler re-tubing",
                    "Coolers and condensers",
                    "Furnace repairs",
                ]),
                details_json_ar=json.dumps([
                    "توريد وتركيب المضخات",
                    "إصلاح وتجديد المضخات",
                    "إصلاح الصمامات",
                    "إصلاح الغلايات",
                    "إعادة تبديل أنابيب الغلايات",
                    "المبردات والمكثفات",
                    "إصلاح الأفران الصناعية",
                ]),
                icon_name="cogs",
                sort_order=2,
            ),
            ServiceItem(
                category_slug="rigging",
                title_en="Rigging",
                title_ar="أعمال الرفع والمناولة الثقيلة",
                summary_en="Precision manoeuvring and safe installation of heavy marine machinery, industrial equipment, and steel structures.",
                summary_ar="مناولة وتركيب المعدات الثقيلة والهياكل الصناعية والبحرية بأعلى معايير السلامة.",
                details_json_en=json.dumps([
                    "Heavy equipment manoeuvring",
                    "Heavy equipment installation",
                    "Structural installation",
                ]),
                details_json_ar=json.dumps([
                    "مناولة وتحريك المعدات الثقيلة",
                    "تركيب المعدات الثقيلة",
                    "تركيب الهياكل الفولاذية",
                ]),
                icon_name="crane",
                sort_order=3,
            ),
            ServiceItem(
                category_slug="ship-repair",
                title_en="Ship Repair",
                title_ar="إصلاح السفن",
                summary_en="24/7 afloat, berth, and anchorage vessel repair covering hull, deck, tanks, piping, winches, cranes, and surface preparation.",
                summary_ar="إصلاح السفن على مدار الساعة للهيكل والسطح والخزانات والأنابيب والرافعات وأعمال الطلاء والسقالات.",
                details_json_en=json.dumps([
                    "Hull repairs",
                    "Shell repairs",
                    "Deck repairs",
                    "Accommodation repairs",
                    "Tank repairs",
                    "Pipe repairs",
                    "Equipment and deck-item repairs",
                    "Windlass and mooring winches",
                    "Cranes and davits",
                    "Anchor and chain connections",
                    "Boiler repairs",
                    "Chipping",
                    "Hydro blasting",
                    "Painting",
                    "Staging and scaffolding",
                ]),
                details_json_ar=json.dumps([
                    "إصلاح بدن السفينة",
                    "إصلاح الألواح الخارجية",
                    "إصلاح سطح السفينة",
                    "إصلاح مقصورات الإقامة",
                    "إصلاح الخزانات",
                    "إصلاح الأنابيب البحرية",
                    "إصلاح معدات وتجهيزات السطح",
                    "أوناش المرساة والربط",
                    "الرافعات وقوارب النجاة",
                    "توصيلات المرساة والسلاسل",
                    "إصلاح الغلايات البحرية",
                    "أعمال التكسير وإزالة الصدأ",
                    "التنظيف بالضغط المائي العالي",
                    "الطلاء البحري",
                    "أعمال السقالات",
                ]),
                icon_name="ship",
                sort_order=4,
            ),
            ServiceItem(
                category_slug="ship-conversion",
                title_en="Ship Conversion",
                title_ar="تحويل السفن",
                summary_en="Complex vessel modification, double hull upgrades, hull extensions, and tanker conversions to FSO/FPSO units.",
                summary_ar="تعديل وتطوير السفن وتمديد البدن والتحويل ثنائي البدن وتحويل الناقلات إلى وحدات FSO/FPSO.",
                details_json_en=json.dumps([
                    "Double hull conversions",
                    "Hull extensions",
                    "Tanker vessel conversions to FSO/FPSO",
                    "Modules and equipment installation",
                ]),
                details_json_ar=json.dumps([
                    "تحويل السفن إلى بدن مزدوج",
                    "تمديد بدن السفن",
                    "تحويل الناقلات إلى وحدات FSO/FPSO",
                    "تركيب الوحدات والمعدات البحرية",
                ]),
                icon_name="exchange",
                sort_order=5,
            ),
            ServiceItem(
                category_slug="ship-building",
                title_en="Ship Building",
                title_ar="بناء السفن والمنصات",
                summary_en="Construction of modular barges, offshore platforms, heavy steel structures, and prefabricated vessel panels.",
                summary_ar="بناء الصنادل المعيارية والمنصات البحرية وتصنيع الهياكل الفولاذية وألواح السفن.",
                details_json_en=json.dumps([
                    "Modular barges",
                    "Offshore platforms",
                    "Steel structures",
                    "Vessel panels",
                ]),
                details_json_ar=json.dumps([
                    "بناء الصنادل المعيارية",
                    "المنصات البحرية",
                    "تصنيع الهياكل الفولاذية",
                    "تصنيع ألواح السفن",
                ]),
                icon_name="anchor",
                sort_order=6,
            ),
        ]
        db.session.add_all(services)

    # 4. Authentic Client Logos (14 verified clients from company screenshot)
    if ClientLogo.query.count() == 0:
        clients = [
            ("Golden Fleet Ship Management", "images/clients/golden-fleet.webp", 1),
            ("Prime Tankers LLC", "images/clients/prime-tankers.webp", 2),
            ("ENOC", "images/clients/enoc.webp", 3),
            ("Albwardy Damen", "images/clients/albwardy-damen.webp", 4),
            ("Safe Seas Ship Management FZE", "images/clients/safe-seas.webp", 5),
            ("Red Sea Marine Services", "images/clients/red-sea-marine.webp", 6),
            ("Samudhra Marine Engineering", "images/clients/samudhra-marine.webp", 7),
            ("AAG Marine Management", "images/clients/aag-marine.webp", 8),
            ("JOME Engineering L.L.C.", "images/clients/jome-engineering.webp", 9),
            ("Goltens", "images/clients/goltens.webp", 10),
            ("Amwaj Ship Management LLC", "images/clients/amwaj-ship-management.webp", 11),
            ("Eastern Maritime Company", "images/clients/eastern-maritime.webp", 12),
            ("Indogulf Ship Management LLC", "images/clients/indogulf-ship-management.webp", 13),
            ("Abu Dhabi Ports", "images/clients/abu-dhabi-ports.webp", 14),
        ]
        for name, path, order in clients:
            db.session.add(ClientLogo(name=name, logo_path=path, sort_order=order, is_active=True))

    # 5. Initial Vacancies
    if Vacancy.query.count() == 0:
        vacancies = [
            Vacancy(
                title_en="Marine Mechanical Engineer",
                title_ar="مهندس ميكانيكا بحرية",
                department_en="Ship Repair & Mechanical",
                department_ar="إصلاح السفن والأعمال الميكانيكية",
                employment_type="Full-Time",
                description_en="Lead pump, valve, boiler, and deck machinery overhauls onboard vessels at Port of Fujairah and anchorage.",
                description_ar="قيادة أعمال صيانة وتجديد المضخات والصمامات والغلايات ومعدات السطح على متن السفن في ميناء ومرسى الفجيرة.",
                is_active=True,
            ),
            Vacancy(
                title_en="Certified Marine Welder / Fabricator",
                title_ar="لحام وفني تصنيع هياكل بحرية معتمد",
                department_en="Steel Fabrication & Hull Repair",
                department_ar="التصنيع الفولاذي وإصلاح البدن",
                employment_type="Full-Time",
                description_en="Execute hull plate renewals, structural steel fabrication, and CS/SS pipeline welding to class standards.",
                description_ar="تنفيذ أعمال استبدال ألواح البدن وتصنيع الهياكل الفولاذية ولحام أنابيب الكربون ستيل والستانلس ستيل.",
                is_active=True,
            ),
            Vacancy(
                title_en="HSE Officer (Marine & Industrial)",
                title_ar="مسؤول الصحة والسلامة والبيئة",
                department_en="HSEQ",
                department_ar="الصحة والسلامة والبيئة والجودة",
                employment_type="Full-Time",
                description_en="Oversee ISO 45001:2018 compliance, risk assessments, toolbox talks, and safe work permits across workshop and vessel sites.",
                description_ar="الإشراف على الامتثال لمعيار ISO 45001:2018 وتقييم المخاطر وتصاريح العمل الآمن في الورشة وعلى السفن.",
                is_active=True,
            ),
        ]
        db.session.add_all(vacancies)

    db.session.commit()
