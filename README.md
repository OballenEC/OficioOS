# 🛠️ OficioOS: El Ecosistema Digital para Profesionales Independientes

**OficioOS** es una plataforma integral (Marketplace + SaaS de Gestión + Fintech) diseñada para digitalizar y formalizar el trabajo de técnicos, contratistas y profesionales de los oficios en México.

Desarrollado para el **Hackatón México 2026** (Organizado por Pey), OficioOS resuelve la fragmentación del trabajo informal conectando clientes con profesionales, gestionando proyectos por hitos y facilitando cobros digitales inmediatos mediante **CoDi**.

---

## 🏆 Estrategia para Ganar el Hackatón
OficioOS no es un clon de Upwork; es una **Infraestructura** con impacto social real.
1. **Integración Real y Segura:** No somos un simulador. Usamos la API de Pey en producción para generar QRs reales de CoDi, con validación criptográfica de Webhooks (Standard Webhooks) e idempotencia.
2. **IA para la Inclusión:** Nuestro "Director de Obra IA" (DeepSeek) ayuda a los trabajadores que no saben administrar, guiándolos en la gestión de materiales, fases y riesgos.
3. **Modelo B2B Revolucionario:** A través de **OficioOS Connect** (Plugin de WordPress), los profesionales pueden traer a sus propios clientes desde su sitio web a la plataforma, resolviendo el problema de adquisición del marketplace.
4. **UX de Silicon Valley:** Interfaz de 3 columnas, Radar Geográfico tipo Uber/Didi, y modales dinámicos.

---

## 🚀 Módulos y Funcionalidades Actuales

### 1. Identidad y Onboarding
*   Landing Page con selección de rol ("Quiero trabajar" vs "Quiero contratar").
*   Registro con separación de roles (Cliente/Profesional).
*   Perfiles públicos con subida real de imágenes (Portafolio y Certificaciones).
*   Edición de perfil con selección de especialidades (Catálogo jerárquico).

### 2. Marketplace y Radar
*   Publicación de ofertas con IA (DeepSeek estructura el mensaje de WhatsApp).
*   Radar Geográfico (Leaflet + Esri) con filtro de distancia en tiempo real.
*   Matching inteligente basado en especialidades (50%), habilidades (30%), ubicación (10%) y experiencia (10%).
*   Envío de propuestas con Cover Letter, portafolio adjunto y precio.

### 3. Contratos y Propuestas Seguras
*   **Enlaces Compartibles:** Generación de tokens criptográficos (`secrets.token_urlsafe`) para que el cliente vea la propuesta sin iniciar sesión. Expiran en 7 días.
*   **Aceptación Atómica:** Uso de `transaction.atomic` y `UniqueConstraint` para evitar contratos duplicados si el cliente hace doble clic.
*   **Contratos Inmutables:** Se congela el precio y el alcance al momento de aceptar.

### 4. Workspace (Gestión de Proyectos)
*   Timeline de ejecución con hitos y estados (Pendiente, Entregado, Pagado).
*   Chat interno entre cliente y profesional.
*   Subida de evidencias reales (imágenes) por cada hito.
*   **Director de Obra IA:** Guía paso a paso de ejecución, riesgos y consejos.

### 5. Pagos Reales (CoDi - Pey)
*   Generación de QRs únicos por cada Hito (`MIL-{id}`).
*   Webhook protegido con validación de firma criptográfica.
*   Idempotencia para evitar doble procesamiento de pagos.
*   Dashboard financiero con gráficas (Chart.js) de ingresos cobrados vs pendientes.

### 6. Integración B2B (WordPress)
*   Endpoint REST seguro (`/api/v1/wordpress/jobs/`) protegido por API Key.
*   Código fuente del plugin PHP (`OficioOS Connect`) incluido en el repositorio.

---

## 🏗️ Arquitectura y Stack Tecnológico
*   **Backend:** Python 3.12, Django, Django REST Framework.
*   **Base de Datos:** PostgreSQL (Render) / SQLite (Local).
*   **Frontend:** Django Templates, Bootstrap 5, Chart.js, Leaflet (Mapas).
*   **IA:** DeepSeek API (LLM).
*   **Fintech:** Pey API (CoDi) y `standardwebhooks`.
*   **Despliegue:** Render (CI/CD conectado a GitHub).

---

## ⚙️ Instalación y Ejecución Local
1. Clonar el repositorio e instalar dependencias:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Configurar variables de entorno (`.env`):
   ```env
   DEBUG=True
   SECRET_KEY=tu_secret_key
   DEEPSEEK_API_KEY=tu_api_key
   PEY_API_KEY=tu_api_key
   PEY_WEBHOOK_SECRET=tu_webhook_secret
   WORDPRESS_API_KEY=oficioos_secret_key_2026
   ```
3. Aplicar migraciones y cargar catálogo:
   ```bash
   python manage.py migrate
   python manage.py load_catalog
   ```
4. Iniciar el servidor:
   ```bash
   python manage.py runserver
   ```

---

## 🗺️ Roadmap para el Siguiente Chat (Continuidad del Desarrollo)
Si eres un agente de IA o desarrollador leyendo esto en el futuro, el MVP está terminado y congelado (Code Freeze) para el Hackatón. Las siguientes prioridades para convertirlo en un unicornio son:
1.  **Migrar a Microservicios:** Separar el módulo de pagos (Pey) del core del Marketplace.
2.  **WebSockets:** Implementar chat en tiempo real (actualmente se actualiza al recargar).
3.  **KYC (Know Your Customer):** Integrar validación de INE para dar el badge de "Identidad Verificada" de forma real.
4.  **Pasarela de Suscripciones:** Cobrar una mensualidad a los profesionales por usar el "Director de Obra IA" o el plugin de WordPress.
5.  **App Móvil:** Desarrollar en React Native o Flutter para los trabajadores en campo.

---
© 2026 Oscar Ballen. Todos los derechos reservados.
Licenciado bajo Apache 2.0.
