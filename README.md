# 🛠️ OficioOS: El Ecosistema Digital para Profesionales Independientes

**OficioOS** es una plataforma integral (Marketplace + Project Management + Fintech) diseñada para digitalizar y formalizar el trabajo de técnicos, contratistas y profesionales de los oficios en México.

Desarrollado para el **Hackatón México 2026** (Organizado por Pey), OficioOS resuelve la fragmentación del trabajo informal conectando clientes con profesionales, gestionando proyectos por hitos y facilitando cobros digitales inmediatos mediante **CoDi**.

---

## 🚀 Características Principales

*   **Marketplace de Doble Vía:** Perfiles especializados para Clientes y Profesionales (con portafolios, certificaciones y reseñas).
*   **Geolocalización (Radar):** Mapa interactivo (Leaflet) con filtros de radio de distancia para encontrar oportunidades locales.
*   **IA Agéntica (DeepSeek):** Un asistente que transforma mensajes informales de WhatsApp en cotizaciones estructuradas, evaluando habilidades y experiencia.
*   **Gestión de Proyectos (Workspace):** Línea de tiempo (Timeline), gestión por hitos, chat interno, y subida de evidencias fotográficas.
*   **Pagos Reales con CoDi:** Generación de QRs reales a través de la API de Pey.
*   **Seguridad Financiera:** Webhooks protegidos con validación criptográfica (Standard Webhooks) e idempotencia para confirmar pagos sin intervención humana.

---

## 🏗️ Arquitectura del Sistema

OficioOS está construido bajo un patrón de **Monolito Modular**, lo que permite un desarrollo rápido para el MVP, pero con límites de dominio claros (Domain-Driven Design) preparados para una futura migración a microservicios.

### Módulos Principales (Django Apps)
*   `users`: Gestión de identidades, perfiles profesionales y de clientes.
*   `marketplace`: Publicación de oportunidades, postulaciones y matching.
*   `workspace`: Gestión de proyectos, hitos, evidencias y comunicación.
*   `intelligence_payments`: Integración con LLMs (DeepSeek) y pasarela de pagos (Pey API).
*   `api`: Endpoints REST (DRF) para la comunicación asíncrona y Webhooks.

### Stack Tecnológico
*   **Backend:** Python 3.12, Django, Django REST Framework.
*   **Base de Datos:** PostgreSQL (Producción) / SQLite (Local).
*   **Frontend:** Django Templates, Bootstrap 5, Chart.js.
*   **Mapas:** Leaflet + Esri.
*   **IA:** DeepSeek API (Modelos de lenguaje).
*   **Fintech:** Pey API (CoDi) y validación de firmas con `standardwebhooks`.
*   **Infraestructura:** Render (CI/CD conectado a GitHub).

---

## ⚙️ Instalación y Ejecución Local

Si deseas correr el proyecto en tu entorno local, sigue estos pasos:

1. Clonar el repositorio:
   ```bash
   git clone https://github.com/OballenEC/OficioOS.git
   cd OficioOS
   ```

2. Crear y activar el entorno virtual:
   ```bash
   python -m venv venv
   # Windows:
   .\venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   ```

3. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```

4. Configurar variables de entorno (`.env`):
   ```env
   DEBUG=True
   SECRET_KEY=tu_secret_key
   DEEPSEEK_API_KEY=tu_api_key
   PEY_API_KEY=tu_api_key
   PEY_WEBHOOK_SECRET=tu_webhook_secret
   DATABASE_URL=sqlite:///db.sqlite3
   ```

5. Aplicar migraciones y cargar catálogo:
   ```bash
   python manage.py migrate
   python manage.py load_catalog
   ```

6. Iniciar el servidor:
   ```bash
   python manage.py runserver
   ```

---

## 🎯 Impacto y Visión Comercial

OficioOS no es solo una app de gestión. Es infraestructura para la economía informal.
Al integrar el cobro digital (CoDi) directamente en el flujo de trabajo del contratista, eliminamos la fricción del efectivo, permitimos la creación de un historial crediticio y profesionalizamos un sector que mueve miles de millones de pesos al año en México.

**Demo en vivo:** [https://oficioos.onrender.com](https://oficioos.onrender.com)

---
*Desarrollado con pasión por Oscar Ballen para el Hackatón México 2026.*
