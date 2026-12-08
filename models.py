"""Database models for OpenTicket."""
from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

ROLE_USER = "user"
ROLE_AGENT = "agent"
ROLE_ADMIN = "admin"
ROLES = [ROLE_USER, ROLE_AGENT, ROLE_ADMIN]

STATUS_OPEN = "open"
STATUS_IN_PROGRESS = "in_progress"
STATUS_WAITING = "waiting"
STATUS_RESOLVED = "resolved"
STATUS_CLOSED = "closed"
STATUSES = [STATUS_OPEN, STATUS_IN_PROGRESS, STATUS_WAITING, STATUS_RESOLVED, STATUS_CLOSED]

PRIORITIES = ["low", "normal", "high", "urgent"]
CATEGORIES = ["general", "hardware", "software", "network", "account", "other"]


def utcnow():
    return datetime.now(timezone.utc)


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=ROLE_USER)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    tickets = db.relationship("Ticket", foreign_keys="Ticket.created_by_id", backref="creator", lazy="dynamic")
    assigned = db.relationship("Ticket", foreign_keys="Ticket.assignee_id", backref="assignee", lazy="dynamic")

    @property
    def is_staff(self):
        return self.role in (ROLE_AGENT, ROLE_ADMIN)

    @property
    def is_admin(self):
        return self.role == ROLE_ADMIN


class Ticket(db.Model):
    __tablename__ = "tickets"
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(30), nullable=False, default="general")
    priority = db.Column(db.String(20), nullable=False, default="normal")
    status = db.Column(db.String(20), nullable=False, default=STATUS_OPEN, index=True)
    created_by_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    assignee_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    comments = db.relationship(
        "Comment", backref="ticket", lazy="dynamic", cascade="all, delete-orphan", order_by="Comment.created_at"
    )
    attachments = db.relationship(
        "Attachment", backref="ticket", lazy="dynamic", cascade="all, delete-orphan"
    )


class Comment(db.Model):
    __tablename__ = "comments"
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey("tickets.id"), nullable=False, index=True)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    body = db.Column(db.Text, nullable=False)
    is_system = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    author = db.relationship("User", foreign_keys=[author_id])
    attachments = db.relationship(
        "Attachment", backref="comment", lazy="dynamic", cascade="all, delete-orphan"
    )


class Attachment(db.Model):
    __tablename__ = "attachments"
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey("tickets.id"), nullable=False, index=True)
    comment_id = db.Column(db.Integer, db.ForeignKey("comments.id"))
    original_name = db.Column(db.String(255), nullable=False)
    stored_name = db.Column(db.String(255), nullable=False, unique=True)
    content_type = db.Column(db.String(120), default="application/octet-stream")
    size = db.Column(db.Integer, default=0)
    uploaded_by_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    uploaded_by = db.relationship("User", foreign_keys=[uploaded_by_id])
