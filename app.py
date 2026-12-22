"""Main Flask application for the Unique Fabricators Smart Company Portal."""

from datetime import datetime
from functools import wraps
import re
from typing import Callable
from urllib.parse import urlparse

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_wtf.csrf import CSRFError, CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from database import (
    create_user,
    get_user_by_email,
    get_user_by_id,
    init_db,
    update_user_full_name,
    update_user_password,
)

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
NAME_REGEX = re.compile(r"^[A-Za-z][A-Za-z\s.'\-]{1,99}$")

SERVICES_DATA = [
    {
        "id": "structural-fabrication",
        "title": "Structural Fabrication",
        "category": "Core Engineering",
        "description": (
            "Precision heavy and light structural steel fabrication tailored for "
            "diverse construction patterns, complex frameworks, and custom building profiles."
        ),
        "icon": "beam",
    },
    {
        "id": "design-engineering",
        "title": "Design & Engineering",
        "category": "Technical Planning",
        "description": (
            "Dedicated engineering design support translating architectural visions "
            "and structural load requirements into accurate fabrication drawings."
        ),
        "icon": "drafting",
    },
    {
        "id": "industrial-projects",
        "title": "Industrial Projects",
        "category": "Sector Execution",
        "description": (
            "End-to-end structural fabrication solutions for industrial facilities, "
            "institutional campuses, commercial complexes, and hospital buildings."
        ),
        "icon": "factory",
    },
    {
        "id": "process-management",
        "title": "Process Management",
        "category": "Workflow Control",
        "description": (
            "Structured workflow planning and coordination across detailing, material "
            "procurement, shop fabrication, and timely site delivery."
        ),
        "icon": "workflow",
    },
    {
        "id": "installation-services",
        "title": "Installation Services",
        "category": "On-Site Erection",
        "description": (
            "Coordinated on-site structural erection and assembly carried out with "
            "a strong focus on dimensional alignment, structural integrity, and safety."
        ),
        "icon": "crane",
    },
    {
        "id": "quality-assurance",
        "title": "Quality Assurance",
        "category": "Standards & Inspection",
        "description": (
            "Consistent inspection and quality control practices across every stage "
            "of fabrication to uphold reputation and customer satisfaction."
        ),
        "icon": "shield",
    },
]

PROJECT_FOCUS_AREAS = [
    {
        "title": "Industrial & PEB Structures",
        "scope": "Structural Steel",
        "summary": "Custom steel frameworks and wide-span roof trusses supporting modern manufacturing and warehousing layouts.",
        "image": "images/gallery_warehouse.jpg",
        "alt": "Modern wide-span industrial steel warehouse interior with roof trusses",
    },
    {
        "title": "Heavy Structural Frameworks",
        "scope": "Multi-Bay Construction",
        "summary": "Engineered steel column-and-beam assemblies designed for complex construction patterns and architectural profiles.",
        "image": "images/gallery_structure.jpg",
        "alt": "Heavy structural steel framework under clear blue sky",
    },
    {
        "title": "Precision Workshop Fabrication",
        "scope": "Shop Floor Execution",
        "summary": "Controlled welding, cutting, and assembly processes focused on durability, clean finish, and specification accuracy.",
        "image": "images/gallery_welding.jpg",
        "alt": "Industrial steel fabricator performing precision welding in safety gear",
    },
]

EXPERTISE_PILLARS = [
    {
        "title": "Structural Engineering",
        "description": "Solutions engineered for complex structural designs and varied construction patterns.",
    },
    {
        "title": "Quality & Precision",
        "description": "Strict focus on material integrity, fabrication accuracy, and long-term durability.",
    },
    {
        "title": "Customer Service",
        "description": "Responsive communication and dependable delivery centered on customer satisfaction.",
    },
    {
        "title": "Project Execution",
        "description": "Organized process management across engineering, shop fabrication, and installation.",
    },
]


def format_timestamp(raw_value: str | datetime | None) -> str:
    """Format an SQLite timestamp into a readable corporate date string."""
    if not raw_value:
        return "Not available"
    if isinstance(raw_value, datetime):
        return raw_value.strftime("%d %b %Y, %I:%M %p UTC")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            parsed = datetime.strptime(str(raw_value).strip(), fmt)
            if fmt == "%Y-%m-%d":
                return parsed.strftime("%d %b %Y")
            return parsed.strftime("%d %b %Y, %I:%M %p")
        except ValueError:
            continue
    return str(raw_value)


def is_safe_next_url(target: str | None) -> bool:
    """Ensure post-login redirect targets stay within this application."""
    if not target:
        return False
    parsed = urlparse(target)
    return parsed.scheme == "" and parsed.netloc == "" and target.startswith("/")


def validate_password_strength(password: str) -> list[str]:
    """Validate password complexity and return user-friendly error messages."""
    errors: list[str] = []
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long.")
    if len(password) > 128:
        errors.append("Password must not exceed 128 characters.")
    if not re.search(r"[A-Za-z]", password):
        errors.append("Password must contain at least one letter.")
    if not re.search(r"\d", password):
        errors.append("Password must contain at least one number.")
    return errors


def create_app(test_config: dict | None = None) -> Flask:
    """Application factory for the Unique Fabricators portal."""
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    # Ensure database schema exists at startup
    init_db(app.config.get("DATABASE_PATH"))

    CSRFProtect(app)

    @app.context_processor
    def inject_company_context() -> dict:
        """Expose branding details and current year to all templates."""
        return {
            "company": {
                "name": app.config["COMPANY_NAME"],
                "website": app.config["COMPANY_WEBSITE"],
                "email": app.config["COMPANY_EMAIL"],
                "alt_email": app.config["COMPANY_ALT_EMAIL"],
                "phone": app.config["COMPANY_PHONE"],
                "address": app.config["COMPANY_ADDRESS"],
                "tagline": app.config["COMPANY_TAGLINE"],
                "short_tagline": app.config["COMPANY_SHORT_TAGLINE"],
                "description": app.config["COMPANY_DESCRIPTION"],
            },
            "current_year": datetime.now().year,
        }

    @app.after_request
    def apply_security_headers(response):
        """Attach baseline HTTP security headers."""
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault(
            "Referrer-Policy", "strict-origin-when-cross-origin"
        )
        return response

    @app.errorhandler(CSRFError)
    def handle_csrf_error(_error: CSRFError):
        flash(
            "Your session form token expired or was invalid. Please try submitting again.",
            "error",
        )
        fallback = (
            url_for("dashboard") if session.get("user_id") else url_for("login")
        )
        return redirect(request.referrer or fallback)

    @app.errorhandler(404)
    def handle_not_found(_error):
        if session.get("user_id"):
            flash("The requested page was not found.", "warning")
            return redirect(url_for("dashboard"))
        return redirect(url_for("login"))

    def get_current_user():
        """Load the authenticated user record from SQLite."""
        user_id = session.get("user_id")
        if not user_id:
            return None
        user = get_user_by_id(user_id, db_path=app.config.get("DATABASE_PATH"))
        if not user:
            session.clear()
            return None
        user["created_at_formatted"] = format_timestamp(user.get("created_at"))
        user["initials"] = "".join(
            part[0].upper() for part in user["full_name"].split()[:2] if part
        ) or "UF"
        return user

    def login_required(view: Callable) -> Callable:
        """Protect authenticated routes from anonymous access."""

        @wraps(view)
        def wrapped(*args, **kwargs):
            user = get_current_user()
            if not user:
                flash("Please sign in to access the Unique Fabricators portal.", "warning")
                return redirect(url_for("login", next=request.path))
            return view(*args, **kwargs)

        return wrapped

    @app.route("/")
    def index():
        if session.get("user_id"):
            return redirect(url_for("dashboard"))
        return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if session.get("user_id") and get_current_user():
            return redirect(url_for("dashboard"))

        entered_email = ""
        remember_checked = False
        next_url = request.args.get("next") or request.form.get("next") or ""

        if request.method == "POST":
            entered_email = (request.form.get("email") or "").strip().lower()
            password = request.form.get("password") or ""
            remember_checked = request.form.get("remember") == "on"

            if not entered_email or not password:
                flash("Please enter both your email address and password.", "error")
            elif not EMAIL_REGEX.match(entered_email):
                flash("Please enter a valid email address.", "error")
            else:
                user = get_user_by_email(
                    entered_email, db_path=app.config.get("DATABASE_PATH")
                )
                if user and check_password_hash(user["password_hash"], password):
                    session.clear()
                    session["user_id"] = user["id"]
                    session["user_name"] = user["full_name"]
                    session["user_email"] = user["email"]
                    session.permanent = remember_checked

                    flash(
                        f"Welcome back, {user['full_name']}! You have signed in successfully.",
                        "success",
                    )
                    if is_safe_next_url(next_url):
                        return redirect(next_url)
                    return redirect(url_for("dashboard"))

                flash(
                    "Invalid email address or password. Please check your credentials and try again.",
                    "error",
                )

        return render_template(
            "login.html",
            entered_email=entered_email,
            remember_checked=remember_checked,
            next_url=next_url if is_safe_next_url(next_url) else "",
        )

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if session.get("user_id") and get_current_user():
            return redirect(url_for("dashboard"))

        form_data = {"full_name": "", "email": ""}

        if request.method == "POST":
            full_name = " ".join((request.form.get("full_name") or "").split())
            email = (request.form.get("email") or "").strip().lower()
            password = request.form.get("password") or ""
            confirm_password = request.form.get("confirm_password") or ""

            form_data = {"full_name": full_name, "email": email}
            errors: list[str] = []

            if not full_name:
                errors.append("Full name is required.")
            elif not NAME_REGEX.match(full_name):
                errors.append(
                    "Full name must be 2–100 characters and contain only letters, spaces, dots, hyphens, or apostrophes."
                )

            if not email:
                errors.append("Email address is required.")
            elif len(email) > 254 or not EMAIL_REGEX.match(email):
                errors.append("Please enter a valid email address.")

            errors.extend(validate_password_strength(password))

            if not confirm_password:
                errors.append("Please confirm your password.")
            elif password != confirm_password:
                errors.append("Password and Confirm Password do not match.")

            if not errors:
                existing_user = get_user_by_email(
                    email, db_path=app.config.get("DATABASE_PATH")
                )
                if existing_user:
                    errors.append(
                        "An account with this email address is already registered. Please sign in instead."
                    )

            if errors:
                for message in errors:
                    flash(message, "error")
            else:
                password_hash = generate_password_hash(password)
                success, _user_id, error_code = create_user(
                    full_name=full_name,
                    email=email,
                    password_hash=password_hash,
                    db_path=app.config.get("DATABASE_PATH"),
                )
                if success:
                    flash(
                        "Registration successful! Your Unique Fabricators account has been created. Please sign in.",
                        "success",
                    )
                    return redirect(url_for("login"))

                if error_code == "duplicate_email":
                    flash(
                        "An account with this email address is already registered. Please sign in instead.",
                        "error",
                    )
                else:
                    flash(
                        "We could not create your account right now due to a database error. Please try again.",
                        "error",
                    )

        return render_template("register.html", form_data=form_data)

    @app.route("/forgot-password", methods=["GET", "POST"])
    def forgot_password():
        submitted = False
        entered_email = ""
        if request.method == "POST":
            entered_email = (request.form.get("email") or "").strip().lower()
            if not entered_email or not EMAIL_REGEX.match(entered_email):
                flash("Please enter a valid registered email address.", "error")
            else:
                submitted = True
                flash(
                    "Password reset emails are not enabled in this local deployment. "
                    "Please contact the Unique Fabricators administrator directly for account assistance.",
                    "info",
                )
        return render_template(
            "forgot_password.html", submitted=submitted, entered_email=entered_email
        )

    @app.route("/home")
    @login_required
    def home():
        user = get_current_user()
        return render_template(
            "home.html",
            user=user,
            services=SERVICES_DATA,
            gallery_items=PROJECT_FOCUS_AREAS,
            expertise_pillars=EXPERTISE_PILLARS,
            active_page="home",
        )

    @app.route("/dashboard")
    @login_required
    def dashboard():
        user = get_current_user()
        return render_template(
            "home.html",
            user=user,
            services=SERVICES_DATA,
            gallery_items=PROJECT_FOCUS_AREAS,
            expertise_pillars=EXPERTISE_PILLARS,
            active_page="dashboard",
        )

    @app.route("/profile", methods=["GET", "POST"])
    @login_required
    def profile():
        user = get_current_user()
        assert user is not None

        if request.method == "POST":
            action = request.form.get("action") or ""
            if action == "update_name":
                new_name = " ".join((request.form.get("full_name") or "").split())
                if not new_name or not NAME_REGEX.match(new_name):
                    flash(
                        "Full name must be 2–100 characters and contain only letters, spaces, dots, hyphens, or apostrophes.",
                        "error",
                    )
                else:
                    ok, _err = update_user_full_name(
                        user["id"],
                        new_name,
                        db_path=app.config.get("DATABASE_PATH"),
                    )
                    if ok:
                        session["user_name"] = new_name
                        flash("Your display name has been updated.", "success")
                        return redirect(url_for("profile"))
                    flash("Unable to update your name right now. Please try again.", "error")

            elif action == "change_password":
                current_password = request.form.get("current_password") or ""
                new_password = request.form.get("new_password") or ""
                confirm_new_password = request.form.get("confirm_new_password") or ""

                if not current_password or not check_password_hash(
                    user["password_hash"], current_password
                ):
                    flash("Your current password is incorrect.", "error")
                else:
                    pw_errors = validate_password_strength(new_password)
                    if new_password != confirm_new_password:
                        pw_errors.append("New password and confirmation do not match.")
                    if current_password == new_password:
                        pw_errors.append(
                            "New password must be different from your current password."
                        )

                    if pw_errors:
                        for err in pw_errors:
                            flash(err, "error")
                    else:
                        new_hash = generate_password_hash(new_password)
                        ok, _err = update_user_password(
                            user["id"],
                            new_hash,
                            db_path=app.config.get("DATABASE_PATH"),
                        )
                        if ok:
                            flash("Your password has been updated securely.", "success")
                            return redirect(url_for("profile"))
                        flash(
                            "Unable to update your password right now. Please try again.",
                            "error",
                        )

        return render_template("profile.html", user=user, active_page="profile")

    @app.route("/logout", methods=["GET", "POST"])
    def logout():
        was_logged_in = bool(session.get("user_id"))
        session.clear()
        if was_logged_in:
            flash("You have been logged out securely.", "success")
        return redirect(url_for("login"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5000)
