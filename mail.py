"""SMTP email notifications. Safe to run without a mail server (MAIL_ENABLED=0)."""
import smtplib
from email.message import EmailMessage
from threading import Thread

from flask import current_app, render_template


def _send(app, to, subject, text):
    cfg = app.config
    if not cfg["MAIL_ENABLED"] or not to:
        return
    msg = EmailMessage()
    msg["From"] = cfg["MAIL_FROM"]
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(text)
    try:
        with smtplib.SMTP(cfg["MAIL_HOST"], cfg["MAIL_PORT"], timeout=15) as smtp:
            if cfg["MAIL_USE_TLS"]:
                smtp.starttls()
            if cfg["MAIL_USER"]:
                smtp.login(cfg["MAIL_USER"], cfg["MAIL_PASSWORD"])
            smtp.send_message(msg)
    except Exception as exc:
        app.logger.error("Mail send failed to %s: %s", to, exc)


def send_async(app, to, subject, text):
    if app.config["MAIL_ENABLED"] and to:
        Thread(target=_send, args=(app, to, subject, text), daemon=True).start()


def notify(subject, template, ticket, recipients, **ctx):
    """Render an email template and send it to all recipients asynchronously."""
    app = current_app._get_current_object()
    to = sorted({u.email for u in recipients if u and u.email})
    if not to:
        return
    body = render_template(template, ticket=ticket, **ctx)
    for addr in to:
        send_async(app, addr, subject, body)
