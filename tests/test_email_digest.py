"""Tests del digest por email (sin SMTP real)."""

from datetime import date
from unittest.mock import patch, MagicMock

from sqlalchemy import select

from app.db.session import SessionLocal
from app.db.models import User
from app.services.email_digest import send_daily_email_digests, run_email_digest


def test_send_digest_skips_without_smtp():
    db = SessionLocal()
    try:
        with patch("app.services.email_digest.smtp_configured", return_value=False):
            n = send_daily_email_digests(db, date.today())
        assert n == 0
    finally:
        db.close()


def test_run_email_digest_prints_when_no_smtp(capsys):
    db = SessionLocal()
    try:
        with patch("app.services.email_digest.smtp_configured", return_value=False):
            n = run_email_digest(db, target_date=date.today())
        assert n == 0
        out = capsys.readouterr().out
        assert "SMTP" in out or "omit" in out.lower()
    finally:
        db.close()


def test_send_digest_emails_opted_in_users_with_tips():
    db = SessionLocal()
    try:
        user = db.execute(
            select(User).where(User.email == "digest-only@example.com")
        ).scalar_one_or_none()
        if user is None:
            user = User(
                email="digest-only@example.com",
                hashed_password="x",
                is_active=True,
                email_digest_enabled=True,
                locale="es",
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        else:
            user.email_digest_enabled = True
            user.is_active = True
            db.add(user)
            db.commit()

        fake_tip = MagicMock()
        fake_tip.title = "Tip email"
        fake_tip.body = "Cuerpo"
        fake_tip.topic = MagicMock(name="Test")

        with patch("app.services.email_digest.smtp_configured", return_value=True), patch(
            "app.services.email_digest.pick_daily_bundle",
            return_value=[(MagicMock(name="Test"), [fake_tip])],
        ), patch("app.services.email_digest.send_email") as mock_send:
            n = send_daily_email_digests(db, date(2026, 6, 1))

        assert n == 1
        mock_send.assert_called_once()
        assert mock_send.call_args[0][0] == "digest-only@example.com"
    finally:
        db.close()


def test_send_digest_skips_user_without_tips():
    db = SessionLocal()
    try:
        user = User(
            email="digest-empty@example.com",
            hashed_password="x",
            is_active=True,
            email_digest_enabled=True,
        )
        db.add(user)
        db.commit()

        with patch("app.services.email_digest.smtp_configured", return_value=True), patch(
            "app.services.email_digest.pick_daily_bundle",
            return_value=[],
        ), patch("app.services.email_digest.send_email") as mock_send:
            n = send_daily_email_digests(db, date.today())

        assert n == 0
        mock_send.assert_not_called()
    finally:
        db.close()
