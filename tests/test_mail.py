"""Tests del módulo SMTP (sin servidor real)."""

import os
from unittest.mock import patch

from app.services.mail import smtp_configured, build_tip_digest_bodies


def test_smtp_configured_false_when_empty(monkeypatch):
    monkeypatch.delenv("SMTP_HOST", raising=False)
    monkeypatch.setenv("SMTP_HOST", "")
    assert smtp_configured() is False


def test_smtp_configured_true_when_host_set(monkeypatch):
    monkeypatch.setenv("SMTP_HOST", "smtp.test.local")
    assert smtp_configured() is True


def test_build_tip_digest_bodies_escapes_html():
    class FakeTopic:
        name = "Nutrición <test>"

    class FakeTip:
        title = "Hola & <b>"
        body = "Línea\n<script>"
        topic = FakeTopic()

    text, html_doc = build_tip_digest_bodies([FakeTip()], "2026-06-01")
    assert "Hola & <b>" in text
    assert "<script>" not in html_doc
    assert "&lt;b&gt;" in html_doc or "Hola" in html_doc


def test_send_email_raises_without_host(monkeypatch):
    from app.services.mail import send_email

    monkeypatch.setenv("SMTP_HOST", "")
    try:
        send_email("a@b.com", "s", "t")
        raised = False
    except RuntimeError as exc:
        raised = True
        assert "SMTP_HOST" in str(exc)
    assert raised
