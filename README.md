# 🛠️ OficioOS: El Ecosistema Digital para Profesionales Independientes

**OficioOS** es una plataforma integral (Marketplace + Project Management + Fintech) diseñada para digitalizar y formalizar el trabajo de técnicos, contratistas y profesionales de los oficios en México. 

Desarrollado para el **Hackatón México 2026** (Organizado por Pey), OficioOS resuelve la fragmentación del trabajo informal conectando clientes con profesionales, gestionando proyectos por hitos y facilitando cobros digitales inmediatos mediante **CoDi**.

---

## 🎯 Estrategia para Ganar el Hackatón
1. **Integración Real:** No somos un simulador. Usamos la API de Pey en producción para generar QRs reales de CoDi.
2. **Seguridad Nivel Bancario:** Validación criptográfica de Webhooks (Standard Webhooks) e idempotencia para evitar fraudes o pagos duplicados.
3. **UX de Silicon Valley:** Interfaz de 3 columnas (estilo Upwork), mapa interactivo tipo Uber/Didi, y modales dinámicos.
4. **Impacto Social Real:** Democratizamos la tecnología para el obrero. La IA (DeepSeek) les ayuda a estructurar presupuestos y gestionar obras (Director de Obra IA), resolviendo la falta de educación administrativa en el sector.

---

## 🚀 Funcionalidades Actuales
*   **Marketplace de Doble Vía:** Perfiles especializados para Clientes y Profesionales con subida de imágenes para portafolio y certificaciones.
*   **Radar de Oportunidades:** Mapa (Leaflet + Esri) con filtros de radio en tiempo real y geolocalización.
*   **IA Agéntica (DeepSeek):** Asistente para estructurar cotizaciones desde mensajes de WhatsApp y "Director de Obra IA" que guía al trabajador paso a paso.
*   **Sistema de Propuestas:** Postulaciones con Cover Letter, adjuntando portafolio y certificaciones (visualización estilo Upwork para el cliente).
*   **Gestión de Proyectos (Workspace):** Línea de tiempo (Timeline), gestión por hitos, chat interno y subida de evidencias.
*   **Pagos Reales con CoDi:** Generación de QRs con la API de Pey.

---

## 🏗️ Arquitectura del Sistema
*   **Backend:** Python 3.12, Django, Django REST Framework.
*   **Base de Datos:** PostgreSQL (Producción) / SQLite (Local).
*   **Frontend:** Django Templates, Bootstrap 5, Chart.js, Leaflet.
*   **IA:** DeepSeek API.
*   **Fintech:** Pey API (CoDi) y `standardwebhooks`.
*   **Infraestructura:** Render (CI/CD desde GitHub).

---

## 🗺️ Roadmap para el Siguiente Chat (Post-Hackatón)
Si estás leyendo esto en un nuevo chat, el objetivo es escalar OficioOS a un producto comercial real. Las prioridades son:
1.  **Migrar a Microservicios:** Separar la pasarela de pagos del core de Django.
2.  **WebSockets:** Implementar chat en tiempo real (ahora es por recarga de página).
3.  **Modelo de Negocio Financiero:** Definir cómo cobrar comisión sin ser custodios del dinero (Split payments con Pey).
4.  **App Móvil:** React Native o Flutter para los profesionales en campo.
5.  **Verificación de Identidad:** Integrar API de KYC (Know Your Customer) para validar INE/CURP.

---
*Desarrollado con pasión por Oscar Ballen. Ayudando a formalizar el trabajo en México.*
---
© 2026 Oscar Ballen. Todos los derechos reservados.
Este proyecto está licenciado bajo la Licencia Apache 2.0. Consulta el archivo LICENSE para más detalles.