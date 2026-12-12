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
