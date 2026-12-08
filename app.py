"""OpenTicket — a simple, fully working ticketing system.

Free software under GPL-3.0. Built for vocational teaching and small business use.
"""
import os
import secrets
import uuid
from functools import wraps

from flask import (
    Flask, abort, current_app, flash, redirect, render_template, request,
    send_from_directory, session, url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from config import Config
from i18n import t
from mail import notify
from models import (
    CATEGORIES, PRIORITIES, ROLES, STATUSES, ROLE_ADMIN, ROLE_AGENT,
    STATUS_CLOSED, STATUS_IN_PROGRESS, STATUS_OPEN, STATUS_RESOLVED,
    STATUS_WAITING, Attachment, Comment, Ticket, User, db,
)

STATUS_LABELS = {
    STATUS_OPEN: "Open",
    STATUS_IN_PROGRESS: "In progress",
    STATUS_WAITING: "Waiting for customer",
    STATUS_RESOLVED: "Resolved",
    STATUS_CLOSED: "Closed",
}


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    os.makedirs(app.config["DATA_DIR"], exist_ok=True)
    os.makedirs(app.config["UPLOAD_DIR"], exist_ok=True)

    with app.app_context():
        db.create_all()
        ensure_admins()

    register_routes(app)
    register_template_helpers(app)

    return app


def ensure_admins():
    """Promote users listed in ADMIN_EMAILS to admin role."""
    for email in Config.ADMIN_EMAILS:
        user = User.query.filter_by(email=email.lower()).first()
        if user and user.role != ROLE_ADMIN:
            user.role = ROLE_ADMIN
    db.session.commit()


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def current_user():
    uid = session.get("user_id")
    return db.session.get(User, uid) if uid else None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user():
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def staff_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if not current_user().is_staff:
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def save_upload(file_storage, ticket, uploader, comment=None):
    original = secure_filename(file_storage.filename or "")
    if not original:
        return None
    stored = f"{uuid.uuid4().hex}_{original}"
    path = os.path.join(current_app.config["UPLOAD_DIR"], stored)
    file_storage.save(path)
    att = Attachment(
        ticket_id=ticket.id,
        comment_id=comment.id if comment else None,
        original_name=original,
        stored_name=stored,
        content_type=file_storage.mimetype or "application/octet-stream",
        size=os.path.getsize(path),
        uploaded_by_id=uploader.id,
    )
    db.session.add(att)
    return att


def ticket_visible(ticket, user):
    return user.is_staff or ticket.created_by_id == user.id


def staff_recipients():
    return User.query.filter(User.role.in_([ROLE_AGENT, ROLE_ADMIN])).all()


def system_comment(ticket, author, text_key, target_user=None):
    body = t(text_key) + (f" {target_user.name}" if target_user else "")
    comment = Comment(ticket_id=ticket.id, author_id=author.id, body=body, is_system=True)
    db.session.add(comment)


def notify_status_change(ticket, actor, old_status):
    new = STATUS_LABELS[ticket.status]
    old = STATUS_LABELS.get(old_status, old_status)
    recipients = {ticket.creator, ticket.assignee}
    notify(
        f"[#{ticket.id}] {ticket.subject} — {t('Status')}: {t(new)}",
        "emails/status_changed.txt",
        ticket,
        recipients - {actor},
        actor=actor, old_status=t(old), new_status=t(new),
    )


def notify_new_comment(ticket, comment):
    recipients = {ticket.creator, ticket.assignee}
    notify(
        f"[#{ticket.id}] {ticket.subject} — {t('New comment')}",
        "emails/new_comment.txt",
        ticket,
        recipients - {comment.author},
        comment=comment,
    )


def notify_new_ticket(ticket):
    notify(
        f"[#{ticket.id}] {t('New ticket')}: {ticket.subject}",
        "emails/new_ticket.txt",
        ticket,
        set(staff_recipients()) | {ticket.creator},
    )


# ---------------------------------------------------------------------------
# routes
# ---------------------------------------------------------------------------

def register_routes(app):

    @app.route("/set-lang/<lang>")
    def set_lang(lang):
        if lang in ("fi", "en"):
            session["lang"] = lang
        return redirect(request.referrer or url_for("tickets"))

    @app.route("/")
    @login_required
    def dashboard():
        user = current_user()
        base = Ticket.query if user.is_staff else Ticket.query.filter_by(created_by_id=user.id)
        stats = {
            "open": base.filter(Ticket.status == STATUS_OPEN).count(),
            "waiting": base.filter(Ticket.status == STATUS_WAITING).count(),
            "resolved": base.filter(Ticket.status == STATUS_RESOLVED).count(),
            "total": base.count(),
        }
        latest = base.order_by(Ticket.updated_at.desc()).limit(5).all()
        return render_template("dashboard.html", user=user, stats=stats, latest=latest)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if not name or not email or len(password) < 8:
                flash(t("This field is required"), "error")
            elif User.query.filter_by(email=email).first():
                flash(t("Email already registered"), "error")
            else:
                user = User(name=name, email=email, password_hash=generate_password_hash(password))
                db.session.add(user)
                db.session.commit()
                ensure_admins()
                session["user_id"] = user.id
                return redirect(url_for("dashboard"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            user = User.query.filter_by(email=email).first()
            if user and check_password_hash(user.password_hash, password):
                session["user_id"] = user.id
                dest = request.args.get("next") or url_for("dashboard")
                return redirect(dest)
            flash(t("Invalid email or password"), "error")
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/tickets")
    @login_required
    def tickets():
        user = current_user()
        query = Ticket.query
        if not user.is_staff:
            query = query.filter_by(created_by_id=user.id)
        search = request.args.get("q", "").strip()
        status = request.args.get("status", "")
        if search:
            like = f"%{search}%"
            query = query.filter(Ticket.subject.ilike(like) | Ticket.description.ilike(like))
        if status in STATUSES:
            query = query.filter_by(status=status)
        page = query.order_by(Ticket.updated_at.desc()).paginate(
            page=request.args.get("page", 1, type=int), per_page=20, error_out=False
        )
        return render_template(
            "tickets.html", page=page, statuses=STATUSES, status_labels=STATUS_LABELS,
            q=search, status=status,
        )

    @app.route("/tickets/new", methods=["GET", "POST"])
    @login_required
    def new_ticket():
        if request.method == "POST":
            subject = request.form.get("subject", "").strip()
            description = request.form.get("description", "").strip()
            if not subject or not description:
                flash(t("This field is required"), "error")
            else:
                ticket = Ticket(
                    subject=subject,
                    description=description,
                    category=request.form.get("category", "general"),
                    priority=request.form.get("priority", "normal"),
                    created_by_id=current_user().id,
                )
                db.session.add(ticket)
                db.session.flush()
                for f in request.files.getlist("attachments"):
                    if f and f.filename:
                        save_upload(f, ticket, current_user())
                db.session.commit()
                notify_new_ticket(ticket)
                flash(t("Ticket created"), "ok")
                return redirect(url_for("ticket_detail", ticket_id=ticket.id))
        return render_template("new_ticket.html", categories=CATEGORIES, priorities=PRIORITIES)

    @app.route("/tickets/<int:ticket_id>", methods=["GET", "POST"])
    @login_required
    def ticket_detail(ticket_id):
        ticket = Ticket.query.get_or_404(ticket_id)
        user = current_user()
        if not ticket_visible(ticket, user):
            abort(403)

        if request.method == "POST":
            action = request.form.get("action")

            if action == "comment":
                body = request.form.get("body", "").strip()
                if body:
                    comment = Comment(ticket_id=ticket.id, author_id=user.id, body=body)
                    db.session.add(comment)
                    db.session.flush()
                    for f in request.files.getlist("attachments"):
                        if f and f.filename:
                            save_upload(f, ticket, user, comment)
                    if user.is_staff and ticket.status == STATUS_WAITING:
                        ticket.status = STATUS_IN_PROGRESS
                    db.session.commit()
                    notify_new_comment(ticket, comment)
                    flash(t("Comment added"), "ok")
                    return redirect(url_for("ticket_detail", ticket_id=ticket.id))

            elif action == "status" and user.is_staff:
                new_status = request.form.get("status")
                if new_status in STATUSES and new_status != ticket.status:
                    old = ticket.status
                    ticket.status = new_status
                    system_comment(ticket, user, "changed the status to")
                    db.session.commit()
                    notify_status_change(ticket, user, old)
                    flash(t("Ticket updated"), "ok")
                return redirect(url_for("ticket_detail", ticket_id=ticket.id))

            elif action == "assign" and user.is_staff:
                assignee_id = request.form.get("assignee_id", type=int)
                if assignee_id == 0:
                    ticket.assignee_id = None
                    system_comment(ticket, user, "unassigned the ticket")
                else:
                    target = db.session.get(User, assignee_id)
                    if target and target.is_staff:
                        ticket.assignee_id = target.id
                        system_comment(ticket, user, "assigned the ticket to", target)
                db.session.commit()
                flash(t("Ticket updated"), "ok")
                return redirect(url_for("ticket_detail", ticket_id=ticket.id))

            elif action == "resolve":
                old = ticket.status
                ticket.status = STATUS_RESOLVED
                system_comment(ticket, user, "changed the status to")
                db.session.commit()
                notify_status_change(ticket, user, old)
                flash(t("Ticket updated"), "ok")
                return redirect(url_for("ticket_detail", ticket_id=ticket.id))

        staff = User.query.filter(User.role.in_([ROLE_AGENT, ROLE_ADMIN])).all() if user.is_staff else []
        return render_template(
            "ticket_detail.html", ticket=ticket, statuses=STATUSES, status_labels=STATUS_LABELS,
            staff=staff, user=user,
        )

    @app.route("/attachments/<int:attachment_id>")
    @login_required
    def download_attachment(attachment_id):
        att = Attachment.query.get_or_404(attachment_id)
        if not ticket_visible(att.ticket, current_user()):
            abort(403)
        return send_from_directory(
            current_app.config["UPLOAD_DIR"], att.stored_name, download_name=att.original_name
        )

    @app.route("/admin/users")
    @staff_required
    def admin_users():
        if not current_user().is_admin:
            abort(403)
        users = User.query.order_by(User.created_at.desc()).all()
        return render_template("admin_users.html", users=users, roles=ROLES)

    @app.route("/admin/users/<int:user_id>/role", methods=["POST"])
    @login_required
    def change_role(user_id):
        if not current_user().is_admin:
            abort(403)
        target = db.session.get(User, user_id)
        role = request.form.get("role")
        if target and role in ROLES:
            target.role = role
            db.session.commit()
            flash(t("Ticket updated"), "ok")
        return redirect(url_for("admin_users"))


def register_template_helpers(app):
    app.jinja_env.globals.update(
        t=t, current_user=current_user, roles=ROLES,
        categories=CATEGORIES, priorities=PRIORITIES,
        status_labels=STATUS_LABELS,
    )

    @app.template_filter("dt")
    def format_dt(value):
        return value.strftime("%d.%m.%Y %H:%M") if value else ""

    @app.template_filter("filesize")
    def filesize(size):
        if size >= 1024 * 1024:
            return f"{size / (1024 * 1024):.1f} MB"
        return f"{max(size / 1024, 1):.0f} kB"


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=True)
