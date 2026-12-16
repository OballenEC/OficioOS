# OficioOS — Agentes del Oficio | Hackatón México 2026

Marketplace y gestor de proyectos para técnicos y oficios independientes en México, con IA para estructurar solicitudes en hitos presupuestales y pagos digitales CoDi vía API de Pey.

## Enlaces de entrega
- **Demo en video (YouTube No listado):** https://youtu.be/JM-gE5h8-zA
- **Despliegue público (Render):** https://oficioos.onrender.com
- **Repositorio:** https://github.com/OballenEC/OficioOS
- **Credenciales de prueba:** usuario `admin` / contraseña `admin123`
- **Login:** https://oficioos.onrender.com/users/login/
- **Admin Django:** https://oficioos.onrender.com/admin/

> Nota: Render en plan gratuito puede tardar ~50 segundos en despertar en la primera petición.

## Arquitectura y stack
- **Backend:** Django 6.1 + Django REST Framework
- **Base de datos:** PostgreSQL en Render (`DATABASE_URL`); SQLite como fallback local
- **IA:** DeepSeek API (`deepseek-chat`, salida JSON) para transformar solicitudes informales en hitos presupuestales
- **Pagos:** Pey API / CoDi (`POST /codi/qr`) con persistencia de `qr_string` y webhook `/api/webhook/pey/`
- **Frontend:** Bootstrap 5, Chart.js, Leaflet (tiles Esri)
- **Integración:** OficioOS Connect para WordPress (`/api/v1/wordpress/jobs/`)

## Apps principales
- `users`: perfiles cliente/profesional, credenciales, portafolio, recomendaciones y permisos por rol.
- `marketplace`: categorías/especialidades (12 categorías, 50 especialidades), solicitudes de trabajo, propuestas y enlaces públicos.
- `workspace`: proyectos, hitos con evidencia, chat y transacciones de pago.
- `api`: webhook de Pey y endpoint para WordPress.

## Nota de demostración híbrida
La demostración audiovisual combina:
- **Entorno local:** recorrido de UX, perfiles, catálogo de especialidades, workspace, hitos y agente de IA con DeepSeek.
- **Render (producción):** generación de QR CoDi real vía API de Pey con PostgreSQL persistente y cobro verificado de $1.00 MXN en la app bancaria.

## Nota técnica del webhook
`PeyWebhookView` implementa:
- Idempotencia por `webhook-id` y `transaction_id` (`already_processed`).
- Validación de monto exacto con `Decimal`.
- Bloqueo transaccional con `select_for_update()` para evitar doble cobro.

La validación criptográfica de firma (`standardwebhooks`) está cubierta en `test_webhook.py` y no se afirma como habilitada en producción en esta entrega.
