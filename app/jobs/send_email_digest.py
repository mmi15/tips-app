"""Ejecutar solo el envío de digests por email (sin ingest ni batch deliveries)."""

from __future__ import annotations

import argparse
from datetime import date

from app.db.session import SessionLocal
from app.services.email_digest import run_email_digest


def _parse_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            f"Fecha inválida {value!r}; usa formato YYYY-MM-DD"
        ) from exc


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Envía el resumen diario por email a usuarios con digest activado.",
    )
    parser.add_argument(
        "--date",
        type=_parse_date,
        default=None,
        help="Fecha del digest (por defecto: hoy en el servidor)",
    )
    args = parser.parse_args()
    target = args.date or date.today()

    db = SessionLocal()
    try:
        run_email_digest(db, target_date=target)
    finally:
        db.close()


if __name__ == "__main__":
    main()
