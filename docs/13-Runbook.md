# Runbook

## Local Development

- Start API: `uvicorn app.main:app --reload`
- Web UI: `http://127.0.0.1:8000/`
- API docs: `http://127.0.0.1:8000/docs`
- Load test data: `python -m app.scripts.seed_demo` (si existe en tu entorno)

## Job diario (ingesta + entregas + email)

Orden de ejecución en `python -m app.jobs.daily`:

1. Ingesta RSS → nuevos tips en BD.
2. Creación de `Delivery` para usuarios activos (canal app).
3. **Digest por email** solo si `SMTP_HOST` está definido.

```bash
# Job completo (recomendado una vez al día)
python -m app.jobs.daily

# Solo digest (sin ingest ni deliveries)
python -m app.jobs.send_email_digest

# Digest para una fecha concreta (asunto y rotación “del día”)
python -m app.jobs.send_email_digest --date 2026-06-01
```

### Cuándo se envía el correo

| Condición | Requisito |
|-----------|-----------|
| Servidor | `SMTP_HOST` (y `SMTP_FROM` o `SMTP_USER`) en `.env` |
| Usuario | `is_active`, `email_digest_enabled = true` |
| Contenido | Al menos un tip publicado seleccionable hoy (misma lógica que la app, TZ del usuario) |
| Registro en BD | **No** crea filas `Delivery` (solo aviso por email) |

El checkbox en la UI guarda la preferencia aunque SMTP no esté configurado; la API expone `email_digest_available` para avisar al usuario.

### Probar SMTP manualmente

1. Copia `.env.example` → `.env` y rellena las variables `SMTP_*`.
2. Envía un correo de prueba:

```bash
python -m app.scripts.send_test_email --to tu@email.com
```

3. Activa el digest en un usuario de prueba (UI o `PATCH /me/preferences` con `email_digest_enabled: true`).
4. Asegura suscripciones y tips publicados; ejecuta:

```bash
python -m app.jobs.send_email_digest
```

### Programar en Windows (Task Scheduler)

Ejemplo: todos los días a las 07:00, desde la carpeta del proyecto con el venv activado:

```powershell
schtasks /Create /TN "TipsDailyJob" /SC DAILY /ST 07:00 ^
  /TR "cmd /c cd /d C:\ruta\tips-app && .venv\Scripts\python.exe -m app.jobs.daily" ^
  /F
```

Ajusta la ruta y la hora. En producción usa la misma orden con variables de entorno del host (no commits `.env`).

### Programar en Linux (cron)

```cron
0 7 * * * cd /opt/tips-app && /opt/tips-app/.venv/bin/python -m app.jobs.daily >> /var/log/tips-daily.log 2>&1
```

## Health Checks

- Check ingestion logs for errors or failed sources.
- Verify at least one new tip per active topic daily.
- Tras configurar SMTP: `python -m app.scripts.send_test_email --to ops@tuempresa.com`

## Common Incidents

- **429 or timeout from AI API:** retry with exponential backoff.
- **Broken feeds:** disable or replace the source.
- **Duplicate tips:** check fingerprint logic.
- **No llegan emails:** revisar `SMTP_*`, logs `[EMAIL]`, que el usuario tenga digest activado y tips publicados para hoy.
- **Authentication failed (SMTP):** Gmail/Outlook suelen requerir “contraseña de aplicación”, no la contraseña de la cuenta.

## Maintenance

- Rotate API keys regularly.
- Backup database weekly.
