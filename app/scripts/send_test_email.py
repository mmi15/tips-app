"""Envía un correo de prueba para validar SMTP (.env)."""

from __future__ import annotations

import argparse
import sys

from app.services.mail import smtp_configured, send_email


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Envía un correo de prueba usando SMTP_* del entorno.",
    )
    parser.add_argument(
        "--to",
        required=True,
        help="Destinatario del correo de prueba",
    )
    args = parser.parse_args()

    if not smtp_configured():
        print(
            "Error: SMTP no configurado. Define SMTP_HOST (y SMTP_FROM o SMTP_USER) en .env.",
            file=sys.stderr,
        )
        sys.exit(1)

    subject = "Tips — prueba SMTP"
    text = (
        "Si lees esto, la configuración SMTP del servidor Tips funciona.\n\n"
        "Siguiente paso: activa el resumen diario en la app y ejecuta "
        "`python -m app.jobs.send_email_digest`."
    )
    html = (
        "<p>Si lees esto, la configuración <strong>SMTP</strong> del servidor Tips funciona.</p>"
        "<p>Siguiente paso: activa el resumen diario en la app y ejecuta "
        "<code>python -m app.jobs.send_email_digest</code>.</p>"
    )
    try:
        send_email(args.to, subject, text, html)
    except Exception as exc:
        print(f"Error al enviar: {exc!r}", file=sys.stderr)
        sys.exit(1)

    print(f"Correo de prueba enviado a {args.to!r}.")


if __name__ == "__main__":
    main()
