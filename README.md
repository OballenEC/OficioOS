# 🛠️ OficioOS: Ecosistema Digital para Profesionales

## 🚀 Últimos Avances (Sprint Final)
*   **Chat Unificado y Notificaciones:** Bandeja de entrada centralizada accesible desde cualquier pantalla (estilo WhatsApp Web) con badges de mensajes no leídos.
*   **Flujo de Pagos Diferenciado:** Los proyectos ahora distinguen entre "Anticipos" (se cobran antes de trabajar) y "Entregas" (requieren evidencia fotográfica antes del cobro).
*   **IA Dinámica (DeepSeek):** Los hitos ya no son estáticos. La IA analiza la descripción del trabajo y genera un desglose personalizado con montos lógicos.
*   **Blindaje de Seguridad:** Webhooks idempotentes (evitan cobros duplicados), contratos atómicos (previenen concurrencia) y API Key para WordPress.

## 🏗️ Arquitectura
*   Django + PostgreSQL + DRF
*   Bootstrap 5 + Leaflet (Mapas) + Chart.js
*   Integración con API Pey (CoDi) y DeepSeek

## 📌 Notas para el Siguiente Desarrollador
El sistema está en fase de Hackatón (Code Freeze). Las mejoras futuras incluyen WebSockets para el chat en tiempo real, geocodificación inversa (Google Maps) y validación KYC.

## 🛡️ Reliability, Concurrency & Payment Integrity

OficioOS is designed around transactional consistency and idempotent processing for critical marketplace and payment operations.

### Critical engineering safeguards
*   **Webhook idempotency:** Prevents duplicate payment registration using webhook identifiers and unique transaction references.
*   **Transactional contract creation:** Protects proposal acceptance and contract generation against concurrent requests.
*   **Payment reconciliation:** Separates payment notifications from financial state transitions, allowing verification of transaction identity, amount and payment status.
*   **Authorization boundaries:** Validates resource ownership and user permissions on sensitive operations.
*   **Failure handling:** Accounts for duplicate notifications, network interruptions, retries and out-of-order events.

### Reliability test scenarios
| Scenario | Expected behavior |
|---|---|
| Duplicate webhook | No duplicate financial record |
| Same transaction, different webhook ID | Transaction remains unique |
| Concurrent proposal acceptance | Only one contract is created |
| Unauthorized project access | Request is rejected |
| Payment notification retry | Existing payment state is preserved |
| Multiple payments for one QR | Transactions are reconciled individually |

**Engineering principle:** A successful HTTP response is not sufficient evidence of a successful financial operation. Every critical transition must be verifiable, durable and safe to retry.