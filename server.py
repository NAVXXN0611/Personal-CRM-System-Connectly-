import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import wraps
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

try:
    import psycopg
    from psycopg.rows import dict_row
except ImportError:  # Local SQLite-only development still works before dependencies are installed.
    psycopg = None
    dict_row = None


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_env_file():
    env_path = os.path.join(BASE_DIR, ".env")
    if not os.path.exists(env_path):
        return

    with open(env_path, "r", encoding="utf-8") as env_file:
        for raw_line in env_file:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def normalize_database_url(database_url):
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)

    parsed = urlparse(database_url)
    if parsed.scheme != "postgresql":
        return database_url

    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    if parsed.hostname and parsed.hostname.endswith(".neon.tech") and "sslmode" not in query:
        query["sslmode"] = "require"
    return urlunparse(parsed._replace(query=urlencode(query)))


load_env_file()

DATABASE_URL = normalize_database_url(os.getenv("DATABASE_URL", ""))
SQLITE_PATH = os.getenv("SQLITE_PATH", os.path.join(BASE_DIR, "crm.db"))
CONTACT_EXTRA_COLUMNS = {
    "profile_image": "TEXT",
    "location": "TEXT",
    "social_linkedin": "TEXT",
    "social_instagram": "TEXT",
    "social_github": "TEXT",
    "role": "TEXT",
    "birthday": "TEXT",
    "next_follow_up": "TEXT",
    "status": "TEXT",
    "priority": "TEXT",
    "first_met_at": "TEXT",
    "common_interests": "TEXT",
    "preferred_communication": "TEXT",
    "important_details": "TEXT",
    "how_met": "TEXT",
}
CONTACT_FIELDS = [
    "name",
    "email",
    "phone",
    "company",
    "relationship",
    "tags",
    "notes",
    "last_contacted",
    *CONTACT_EXTRA_COLUMNS.keys(),
]

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-personal-crm-secret")


def using_postgres():
    return DATABASE_URL.startswith(("postgres://", "postgresql://"))


@contextmanager
def get_connection():
    if using_postgres():
        if psycopg is None:
            raise RuntimeError("psycopg is required when DATABASE_URL points to PostgreSQL.")
        conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()
    else:
        conn = sqlite3.connect(SQLITE_PATH)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def placeholder(index):
    return "%s" if using_postgres() else "?"


def normalize_contact(row):
    item = dict(row)
    item["last_contacted"] = item.get("last_contacted") or ""
    item["next_follow_up"] = item.get("next_follow_up") or ""
    item["birthday"] = item.get("birthday") or ""
    item["tags"] = [tag.strip() for tag in (item.get("tags") or "").split(",") if tag.strip()]
    return item


def ensure_contact_columns(conn):
    if using_postgres():
        for column, column_type in CONTACT_EXTRA_COLUMNS.items():
            conn.execute(f"ALTER TABLE contacts ADD COLUMN IF NOT EXISTS {column} {column_type}")
        return

    existing = {row["name"] for row in conn.execute("PRAGMA table_info(contacts)").fetchall()}
    for column, column_type in CONTACT_EXTRA_COLUMNS.items():
        if column not in existing:
            conn.execute(f"ALTER TABLE contacts ADD COLUMN {column} {column_type}")


def init_db():
    with get_connection() as conn:
        if using_postgres():
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS contacts (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    phone TEXT,
                    company TEXT,
                    relationship TEXT,
                    tags TEXT,
                    notes TEXT,
                    last_contacted TEXT,
                    profile_image TEXT,
                    location TEXT,
                    social_linkedin TEXT,
                    social_instagram TEXT,
                    social_github TEXT,
                    role TEXT,
                    birthday TEXT,
                    next_follow_up TEXT,
                    status TEXT,
                    priority TEXT,
                    first_met_at TEXT,
                    common_interests TEXT,
                    preferred_communication TEXT,
                    important_details TEXT,
                    how_met TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
        else:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS contacts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    phone TEXT,
                    company TEXT,
                    relationship TEXT,
                    tags TEXT,
                    notes TEXT,
                    last_contacted TEXT,
                    profile_image TEXT,
                    location TEXT,
                    social_linkedin TEXT,
                    social_instagram TEXT,
                    social_github TEXT,
                    role TEXT,
                    birthday TEXT,
                    next_follow_up TEXT,
                    status TEXT,
                    priority TEXT,
                    first_met_at TEXT,
                    common_interests TEXT,
                    preferred_communication TEXT,
                    important_details TEXT,
                    how_met TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
        ensure_contact_columns(conn)


def seed_db():
    sample_contacts = [
        {
            "name": "Aarav Mehta",
            "email": "aarav@example.com",
            "phone": "+91 98765 43210",
            "company": "Northstar Labs",
            "relationship": "Investor",
            "tags": "warm, priority",
            "notes": "Interested in quarterly product updates and hiring milestones.",
            "last_contacted": "2026-06-12",
            "role": "Angel investor",
            "location": "Bengaluru",
            "birthday": "1990-09-14",
            "next_follow_up": "2026-06-28",
            "status": "Important",
            "priority": "High",
            "social_linkedin": "https://www.linkedin.com/",
            "social_instagram": "https://www.instagram.com/",
            "social_github": "",
            "first_met_at": "Startup mixer",
            "common_interests": "AI products, early-stage startups",
            "preferred_communication": "Email",
            "important_details": "Likes concise investor updates.",
            "how_met": "Met during a founder networking event.",
        },
        {
            "name": "Maya Iyer",
            "email": "maya@example.com",
            "phone": "+91 99887 76655",
            "company": "Freelance",
            "relationship": "Mentor",
            "tags": "career, design",
            "notes": "Schedule a check-in after the new portfolio launch.",
            "last_contacted": "2026-06-03",
            "role": "Product designer",
            "location": "Chennai",
            "birthday": "1988-02-21",
            "next_follow_up": "2026-07-03",
            "status": "Need follow-up",
            "priority": "Medium",
            "social_linkedin": "https://www.linkedin.com/",
            "social_instagram": "",
            "social_github": "https://github.com/",
            "first_met_at": "Design webinar",
            "common_interests": "Portfolio reviews, UX writing",
            "preferred_communication": "Message",
            "important_details": "Prefers Friday afternoon calls.",
            "how_met": "Joined the same online design workshop.",
        },
        {
            "name": "Dev Kapoor",
            "email": "dev@example.com",
            "phone": "+91 91234 56789",
            "company": "CloudWorks",
            "relationship": "Client",
            "tags": "active, crm",
            "notes": "Waiting on feedback for the dashboard workflow.",
            "last_contacted": "2026-06-18",
            "role": "Operations lead",
            "location": "Hyderabad",
            "birthday": "1993-12-05",
            "next_follow_up": "2026-06-23",
            "status": "Active",
            "priority": "High",
            "social_linkedin": "https://www.linkedin.com/",
            "social_instagram": "",
            "social_github": "",
            "first_met_at": "Fiverr",
            "common_interests": "Automation, dashboards",
            "preferred_communication": "WhatsApp",
            "important_details": "Needs weekly project summaries.",
            "how_met": "Converted from a Fiverr project inquiry.",
        },
    ]

    with get_connection() as conn:
        count_row = conn.execute("SELECT COUNT(*) AS count FROM contacts").fetchone()
        if dict(count_row)["count"] > 0:
            return

        created_at = now_iso()
        for contact in sample_contacts:
            values = [contact.get(field, "") for field in CONTACT_FIELDS] + [created_at, created_at]
            markers = ", ".join(placeholder(i) for i in range(1, len(values) + 1))
            conn.execute(
                f"""
                INSERT INTO contacts
                ({", ".join(CONTACT_FIELDS)}, created_at, updated_at)
                VALUES ({markers})
                """,
                values,
            )


def validate_contact(payload):
    errors = {}
    name = (payload.get("name") or "").strip()
    email = (payload.get("email") or "").strip()

    if not name:
        errors["name"] = "Name is required."
    if not email or "@" not in email:
        errors["email"] = "A valid email is required."

    if errors:
        return None, errors

    tags = payload.get("tags", "")
    if isinstance(tags, list):
        tags = ", ".join(tag.strip() for tag in tags if str(tag).strip())

    contact = {field: (payload.get(field) or "").strip() for field in CONTACT_FIELDS}
    contact["name"] = name
    contact["email"] = email
    contact["relationship"] = contact["relationship"] or "Contact"
    contact["status"] = contact["status"] or "Active"
    contact["priority"] = contact["priority"] or "Medium"
    contact["tags"] = tags.strip()
    return contact, None


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("user_id"):
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required."}), 401
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped_view


def get_user_by_email(email):
    with get_connection() as conn:
        row = conn.execute(f"SELECT * FROM users WHERE email = {placeholder(1)}", [email]).fetchone()
    return dict(row) if row else None


def all_contacts():
    with get_connection() as conn:
        return [normalize_contact(row) for row in conn.execute("SELECT * FROM contacts ORDER BY updated_at DESC, name ASC").fetchall()]


def get_contact(contact_id):
    with get_connection() as conn:
        row = conn.execute(f"SELECT * FROM contacts WHERE id = {placeholder(1)}", [contact_id]).fetchone()
    return normalize_contact(row) if row else None


def contact_health(contact):
    days = days_since(contact.get("last_contacted"))
    if contact.get("priority") == "High" and days > 21:
        return 58
    if days <= 14:
        return 92
    if days <= 30:
        return 74
    return 46


def days_since(value):
    if not value:
        return 999
    try:
        then = datetime.fromisoformat(value).replace(tzinfo=None)
    except ValueError:
        return 999
    return (datetime.now() - then).days


def build_app_context(page_key="dashboard"):
    contacts = all_contacts()
    reconnect = [contact for contact in contacts if days_since(contact.get("last_contacted")) >= 30]
    followups = [contact for contact in contacts if contact.get("next_follow_up")]
    important = [contact for contact in contacts if contact.get("priority") == "High" or contact.get("status") == "Important"]
    categories = {}
    for contact in contacts:
        key = contact.get("relationship") or "Contact"
        categories[key] = categories.get(key, 0) + 1

    return {
        "page_key": page_key,
        "user_name": session.get("user_name", "there"),
        "contacts": contacts,
        "followups": followups,
        "important": important,
        "reconnect": reconnect,
        "categories": categories,
        "recent": contacts[:5],
        "stats": {
            "total_contacts": len(contacts),
            "upcoming_followups": len(followups),
            "important_people": len(important),
            "reconnect_count": len(reconnect),
            "health_score": round(sum(contact_health(contact) for contact in contacts) / len(contacts)) if contacts else 0,
            "completed_followups": max(1, len(contacts) - len(reconnect)),
            "missed_followups": len(reconnect),
            "client_conversion": 67,
        },
        "tasks": [
            {"title": "Send portfolio to recruiter", "contact": "Maya Iyer", "due": "2026-06-24", "priority": "High", "status": "Pending"},
            {"title": "Follow up with client", "contact": "Dev Kapoor", "due": "2026-06-23", "priority": "High", "status": "In Progress"},
            {"title": "Update Fiverr buyer", "contact": "CloudWorks", "due": "2026-06-27", "priority": "Medium", "status": "Pending"},
            {"title": "Call project teammate", "contact": "Aarav Mehta", "due": "2026-07-01", "priority": "Low", "status": "Completed"},
        ],
        "notes": [
            {"title": "Meeting note", "contact": "Dev Kapoor", "tag": "client", "date": "2026-06-18", "body": "Discussed dashboard workflow and pending feedback."},
            {"title": "Interview note", "contact": "Recruiter", "tag": "career", "date": "2026-06-16", "body": "Send resume and project portfolio."},
            {"title": "College networking", "contact": "Maya Iyer", "tag": "mentor", "date": "2026-06-12", "body": "Ask for review on portfolio layout."},
        ],
        "leads": [
            {"name": "Fiverr CRM Lead", "service": "Dashboard build", "budget": "$350", "source": "Fiverr", "status": "Contacted", "next": "2026-06-24"},
            {"name": "Startup Founder", "service": "Automation setup", "budget": "$700", "source": "LinkedIn", "status": "Proposal Sent", "next": "2026-06-27"},
            {"name": "Portfolio Client", "service": "Website redesign", "budget": "$500", "source": "Referral", "status": "New", "next": "2026-06-29"},
        ],
        "communications": [
            {"contact": "Dev Kapoor", "date": "2026-06-18", "type": "Meeting", "summary": "Reviewed CRM dashboard scope.", "outcome": "Waiting for feedback", "next": "Send summary"},
            {"contact": "Maya Iyer", "date": "2026-06-03", "type": "Message", "summary": "Shared portfolio draft.", "outcome": "Review promised", "next": "Follow up"},
            {"contact": "Aarav Mehta", "date": "2026-06-12", "type": "Email", "summary": "Sent product milestone update.", "outcome": "Positive response", "next": "Monthly update"},
        ],
    }


@app.before_request
def ensure_database():
    init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = ""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or "@" not in email or len(password) < 6:
            error = "Enter your name, a valid email, and a password with at least 6 characters."
        elif get_user_by_email(email):
            error = "An account with this email already exists."
        else:
            created_at = now_iso()
            values = [name, email, generate_password_hash(password), created_at]
            markers = ", ".join(placeholder(i) for i in range(1, len(values) + 1))
            with get_connection() as conn:
                if using_postgres():
                    user = conn.execute(
                        f"""
                        INSERT INTO users (name, email, password_hash, created_at)
                        VALUES ({markers})
                        RETURNING id, name, email
                        """,
                        values,
                    ).fetchone()
                else:
                    cursor = conn.execute(
                        f"INSERT INTO users (name, email, password_hash, created_at) VALUES ({markers})",
                        values,
                    )
                    user = conn.execute("SELECT id, name, email FROM users WHERE id = ?", [cursor.lastrowid]).fetchone()

            session["user_id"] = dict(user)["id"]
            session["user_name"] = dict(user)["name"]
            return redirect(url_for("workspace"))

    return render_template("auth.html", mode="signup", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_user_by_email(email)

        if not user or not check_password_hash(user["password_hash"], password):
            error = "Email or password is incorrect."
        else:
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            next_url = request.args.get("next") or url_for("workspace")
            return redirect(next_url if next_url.startswith("/") else url_for("workspace"))

    return render_template("auth.html", mode="login", error=error)


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/workspace")
@login_required
def workspace():
    return redirect(url_for("dashboard"))


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("app_page.html", title="Dashboard", **build_app_context("dashboard"))


@app.route("/contacts")
@login_required
def contacts_page():
    return render_template("app_page.html", title="Contacts", **build_app_context("contacts"))


@app.route("/contacts/new")
@login_required
def add_contact_page():
    return render_template("app_page.html", title="Add Contact", **build_app_context("add_contact"))


@app.route("/contacts/<int:contact_id>")
@login_required
def contact_details(contact_id):
    contact = get_contact(contact_id)
    if contact is None:
        return redirect(url_for("contacts_page"))
    return render_template("app_page.html", title=contact["name"], contact=contact, **build_app_context("contact_details"))


@app.route("/follow-ups")
@login_required
def followups_page():
    return render_template("app_page.html", title="Follow-Ups", **build_app_context("followups"))


@app.route("/tasks")
@login_required
def tasks_page():
    return render_template("app_page.html", title="Tasks", **build_app_context("tasks"))


@app.route("/notes")
@login_required
def notes_page():
    return render_template("app_page.html", title="Notes", **build_app_context("notes"))


@app.route("/calendar")
@login_required
def calendar_page():
    return render_template("app_page.html", title="Calendar", **build_app_context("calendar"))


@app.route("/communication")
@login_required
def communication_page():
    return render_template("app_page.html", title="Communication History", **build_app_context("communication"))


@app.route("/leads")
@login_required
def leads_page():
    return render_template("app_page.html", title="Leads / Clients", **build_app_context("leads"))


@app.route("/analytics")
@login_required
def analytics_page():
    return render_template("app_page.html", title="Analytics", **build_app_context("analytics"))


@app.route("/settings")
@login_required
def settings_page():
    return render_template("app_page.html", title="Settings", **build_app_context("settings"))


@app.get("/api/health")
def health():
    parsed = urlparse(DATABASE_URL)
    return jsonify(
        {
            "ok": True,
            "database": "postgresql" if using_postgres() else "sqlite",
            "host": parsed.hostname if using_postgres() else "local",
        }
    )


@app.get("/api/contacts")
@login_required
def list_contacts():
    search = f"%{request.args.get('q', '').strip()}%"
    relationship = request.args.get("relationship", "").strip()
    status = request.args.get("status", "").strip()
    sort = request.args.get("sort", "recent").strip()
    sql = """
        SELECT * FROM contacts
        WHERE (name LIKE {0} OR email LIKE {0} OR company LIKE {0} OR tags LIKE {0} OR role LIKE {0})
    """.format(placeholder(1))
    params = [search, search, search, search, search]

    if relationship:
        sql += f" AND relationship = {placeholder(len(params) + 1)}"
        params.append(relationship)
    if status:
        sql += f" AND status = {placeholder(len(params) + 1)}"
        params.append(status)

    order_by = {
        "name": "name ASC",
        "priority": "CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END, name ASC",
        "followup": "next_follow_up ASC, name ASC",
        "recent": "updated_at DESC, name ASC",
    }.get(sort, "updated_at DESC, name ASC")
    sql += f" ORDER BY {order_by}"

    with get_connection() as conn:
        contacts = [normalize_contact(row) for row in conn.execute(sql, params).fetchall()]
    return jsonify(contacts)


@app.get("/api/contacts/<int:contact_id>")
@login_required
def read_contact(contact_id):
    contact = get_contact(contact_id)
    if contact is None:
        return jsonify({"error": "Contact not found."}), 404
    return jsonify(contact)


@app.post("/api/contacts")
@login_required
def create_contact():
    contact, errors = validate_contact(request.get_json(silent=True) or {})
    if errors:
        return jsonify({"errors": errors}), 400

    timestamp = now_iso()
    values = [contact[field] for field in CONTACT_FIELDS] + [timestamp, timestamp]
    markers = ", ".join(placeholder(i) for i in range(1, len(values) + 1))

    with get_connection() as conn:
        if using_postgres():
            created = conn.execute(
                f"""
                INSERT INTO contacts
                ({", ".join(CONTACT_FIELDS)}, created_at, updated_at)
                VALUES ({markers})
                RETURNING *
                """,
                values,
            ).fetchone()
        else:
            cursor = conn.execute(
                f"""
                INSERT INTO contacts
                ({", ".join(CONTACT_FIELDS)}, created_at, updated_at)
                VALUES ({markers})
                """,
                values,
            )
            created = conn.execute("SELECT * FROM contacts WHERE id = ?", [cursor.lastrowid]).fetchone()

    return jsonify(normalize_contact(created)), 201


@app.put("/api/contacts/<int:contact_id>")
@login_required
def update_contact(contact_id):
    contact, errors = validate_contact(request.get_json(silent=True) or {})
    if errors:
        return jsonify({"errors": errors}), 400

    values = [contact[field] for field in CONTACT_FIELDS] + [now_iso(), contact_id]
    assignments = [f"{field} = {placeholder(index)}" for index, field in enumerate(CONTACT_FIELDS, start=1)]
    assignments.append(f"updated_at = {placeholder(len(CONTACT_FIELDS) + 1)}")

    with get_connection() as conn:
        if using_postgres():
            updated = conn.execute(
                f"UPDATE contacts SET {', '.join(assignments)} WHERE id = {placeholder(len(CONTACT_FIELDS) + 2)} RETURNING *",
                values,
            ).fetchone()
        else:
            conn.execute(
                f"UPDATE contacts SET {', '.join(assignments)} WHERE id = {placeholder(len(CONTACT_FIELDS) + 2)}",
                values,
            )
            updated = conn.execute("SELECT * FROM contacts WHERE id = ?", [contact_id]).fetchone()

    if updated is None:
        return jsonify({"error": "Contact not found."}), 404

    return jsonify(normalize_contact(updated))


@app.delete("/api/contacts/<int:contact_id>")
@login_required
def delete_contact(contact_id):
    with get_connection() as conn:
        existing = conn.execute(f"SELECT id FROM contacts WHERE id = {placeholder(1)}", [contact_id]).fetchone()
        if existing is None:
            return jsonify({"error": "Contact not found."}), 404
        conn.execute(f"DELETE FROM contacts WHERE id = {placeholder(1)}", [contact_id])
    return jsonify({"deleted": True, "id": contact_id})


@app.delete("/api/contacts")
@login_required
def reset_contacts():
    with get_connection() as conn:
        conn.execute("DELETE FROM contacts")
    return jsonify({"deleted": True})


with app.app_context():
    init_db()
    seed_db()
