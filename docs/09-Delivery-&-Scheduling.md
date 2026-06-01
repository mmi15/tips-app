# Delivery & Scheduling

## Daily Selection

- For each active subscription, pick the most recent, undelivered tip.
- Ensure one tip per topic per day (free plan: max 3 topics).

## Delivery Window (MVP)

- **In-app:** when the user requests `/me/tips/today`.
- Delivery is registered in the database once retrieved (`channel=app`).

## Delivery Record

- Create a Delivery entry with:
  - user_id, topic_id, tip_id
  - delivered_at timestamp
  - channel = `app`
  - status = `sent`

## Email digest (v1.2 — Fase D)

- **Trigger:** end of `python -m app.jobs.daily`, or standalone `python -m app.jobs.send_email_digest`.
- **Opt-in:** `User.email_digest_enabled` (UI checkbox “Resumen diario por email”).
- **Selection:** same `pick_daily_bundle` as the app, using the user’s `iana_timezone` and plan limits; only **published** tips.
- **Does not** write `Delivery` rows (email is a separate channel).
- **Requires** server SMTP env vars (`SMTP_HOST`, etc.). See `.env.example` and `docs/13-Runbook.md`.

## Future Channels

- Push notifications (Firebase/OneSignal).
